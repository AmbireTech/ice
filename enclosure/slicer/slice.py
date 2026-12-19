#!/usr/bin/env python3
"""Slice parts for an mSLA printer the way a reference slice did it (see derive.py, README.md).

  python3 slice.py --profile PROFILE_DIR --part NAME=FILE.stl [--part ...] --out FILE.pwsz
                   [--variant A|B] [--coupon COUPON.stl] [--work DIR] [--printer printers/X.json]

For every part named in the profile:
  pose      the profile's rotation and compensation scale. A changed model is first registered to
            the reference model (translation only, on the surfaces the two share), so unchanged
            geometry lands exactly where the reference's supports expect it; if its lowest point
            then sits lower than the reference's, part and supports are lifted by whole layers.
  model     cut at every layer's middle, a pixel on when its centre is inside. No anti-aliasing.
  supports  the reference's own support and base pixels, carried over. Where the changed model's
            surface has moved away from a contact, the tip is run on to the new surface; new
            lowest points that nothing holds get a pillar of their own (or are reported).
  variant B adds supports along each part's starting edge (edge.py).
A coupon, if given, goes flat on the plate at scale 1, at a place derived from the profile alone.

Layers are cached per file under --work and a rerun resumes.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import trimesh
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edge  # noqa: E402
import supports  # noqa: E402
import pwsz  # noqa: E402
from pwsz import log, placed  # noqa: E402

HERE = Path(__file__).resolve().parent
TOUCH = 0.3            # how far a generated tip runs into the model, mm
SAME = 0.05            # surfaces closer than this are "unchanged", mm
SPECK = 12             # pixels


# ───────────────────────────────────────────────────────────── pose of a (changed) model

def register(ref_mesh, new_mesh):
    """Translation d (model axes) that lays the new model's unchanged surfaces on the reference's:
    m_new = m_ref + d. Point-to-plane, robust to the parts that changed. Returns (d, share unchanged)."""
    if len(ref_mesh.vertices) == len(new_mesh.vertices) and np.allclose(ref_mesh.vertices, new_mesh.vertices, atol=1e-6):
        return np.zeros(3), 1.0
    pts, fi = trimesh.sample.sample_surface(ref_mesh, 6000, seed=3)
    d = np.zeros(3)
    for _ in range(25):
        cp, dist, tri = trimesh.proximity.closest_point(new_mesh, pts + d)
        n = new_mesh.face_normals[tri]
        r = np.einsum("ij,ij->i", cp - (pts + d), n)
        w = 1.0 / (1.0 + (r / 0.05) ** 2)
        a = (n * w[:, None]).T @ n
        step = np.linalg.solve(a + 1e-9 * np.eye(3), (n * (w * r)[:, None]).sum(0))
        d += step
        if np.linalg.norm(step) < 1e-5:
            break
    if np.linalg.norm(d) < 0.01:                 # the same coordinates: the fit's noise is not a shift
        d = np.zeros(3)
    _, dist, _ = trimesh.proximity.closest_point(new_mesh, pts + d)
    return d, float((dist < SAME).mean())


def lowest_points(mesh):
    """Points where a placed model starts in mid-air: vertices no neighbour is below, with nothing of
    the part just under them."""
    v = mesh.vertices
    nb = mesh.vertex_neighbors
    idx = np.array([i for i in range(len(v)) if all(v[j, 2] >= v[i, 2] - 1e-6 for j in nb[i])], int)
    if len(idx):
        idx = idx[~mesh.contains(v[idx] - [0, 0, 0.03])]
    return v[idx].reshape(-1, 3)


def lowest_new_points(mesh, ref_mesh_placed, same=0.3, spacing=2.0):
    """Lowest points of the placed model that the reference model did not have at that place."""
    new, old = lowest_points(mesh), lowest_points(ref_mesh_placed)
    if len(new) and len(old):
        d = np.linalg.norm(new[:, None, :] - old[None, :, :], axis=2).min(1)
        new = new[d > same]
    keep = []
    for p in new[np.argsort(new[:, 2])] if len(new) else []:
        if all(np.linalg.norm(p - q) > spacing for q in keep):
            keep.append(p)
    return np.array(keep).reshape(-1, 3)


def surface_hits(mesh, contacts, reach=4.0):
    """Where each contact's tip line meets a placed model: the first surface along its direction from
    its last traced point (None if none within reach)."""
    org = np.array([c["from"] for c in contacts]) - np.array([c["dir"] for c in contacts]) * 0.3
    u = np.array([c["dir"] for c in contacts])
    loc, ray, _ = mesh.ray.intersects_location(org, u, multiple_hits=False)
    out = [None] * len(contacts)
    for p, i in zip(loc, ray):
        if np.linalg.norm(p - org[i]) <= reach + 0.3:
            out[i] = p
    return out


def adapt_contacts(contacts, ref_mesh, mesh):
    """Each reference contact against the model being sliced. The contact's place is where its tip
    line meets the reference model; on the new model that surface is unchanged, nearer (buried: the
    tip ends inside the part), farther (extended: a bar is added to the new surface) or gone (lost)."""
    tally = {"unchanged": 0, "buried": 0, "extended": 0, "lost": 0}
    if not contacts:
        return [], [], tally
    h_ref = surface_hits(ref_mesh, contacts)
    same = ref_mesh is mesh
    h_new = h_ref if same else surface_hits(mesh, contacts, reach=8.0)
    segs, out = [], []
    for c, a, b in zip(contacts, h_ref, h_new):
        c = dict(c)
        u = np.array(c["dir"])
        if a is None:                              # the tip line misses the model: keep the traced estimate
            a = np.array(c["at"])
            c["place"] = "estimated"
            if not same:
                _, dist, _ = trimesh.proximity.closest_point(mesh, [a])
                b = a if dist[0] < 0.3 else None
        c["at"] = np.asarray(a).tolist()
        if b is None:
            c["state"] = "lost"
        else:
            move = float((np.asarray(b) - a) @ u)
            if abs(move) < SAME:
                c["state"] = "unchanged"
            elif move < 0:
                c["state"] = "buried"
            else:
                lo, hi = a - u * 0.5, np.asarray(b) + u * TOUCH
                if lo[2] > hi[2]:
                    lo, hi = hi, lo
                if hi[2] - lo[2] > 1e-3:           # thinner where it starts inside the old tip, so it does not show beside it
                    d_lo, d_hi = (0.75 * c["d"], c["d"]) if u[2] > 0 else (c["d"], 0.75 * c["d"])
                    segs.append([*lo, d_lo, *hi, d_hi])
                c["state"], c["moved_mm"], c["at"] = "extended", move, np.asarray(b).tolist()
        tally[c["state"]] += 1
        out.append(c)
    return out, segs, tally


# ───────────────────────────────────────────────────────────── coupon

def coupon_place(profile, pdir, coupon, clearance=3.0, rim=0.5, grid=0.25):
    """Where the coupon goes: the free spot on the plate farthest from the profile's parts (their
    reference footprint, supports included) and from the plate's rim. From the profile alone, so
    every file sliced with it carries the coupon in the same place. Returns (turn, (x, y) of its
    bbox corner, clearance to the parts), or None if it does not fit."""
    w, h = int(pwsz.RES_X * pwsz.PX / grid), int(pwsz.RES_Y * pwsz.PY / grid)
    occ = np.zeros((h, w), np.uint8)
    for name, part in profile["parts"].items():
        d = np.load(pdir / part["supports"])
        x0, y0, x1, y1 = d["window"]
        foot = np.unpackbits(d["footprint"], axis=1)
        ys, xs = np.nonzero(foot)
        occ[np.clip(((ys + y0) * pwsz.PY / grid).astype(int), 0, h - 1), np.clip(((xs + x0) * pwsz.PX / grid).astype(int), 0, w - 1)] = 1
        lo, hi = np.array(part["placed_bounds"])
        occ[int(lo[1] / grid):int(hi[1] / grid) + 1, int(lo[0] / grid):int(hi[0] / grid) + 1] = 1
    free = ndimage.distance_transform_edt(occ == 0) * grid      # clearance to the parts; the plate's rim needs only `rim`
    best = None
    for turn in (0, 180):                     # a half turn keeps each bar on its own printer axis
        c = coupon.copy()
        c.apply_transform(trimesh.transformations.rotation_matrix(np.radians(turn), [0, 0, 1]))
        sec = c.section(plane_origin=[0, 0, c.bounds[0][2] + 0.05], plane_normal=[0, 0, 1])
        lo = c.bounds[0][:2]
        cw, ch = int(np.ceil(c.extents[0] / grid)) + 1, int(np.ceil(c.extents[1] / grid)) + 1
        if ch > h or cw > w:
            continue
        foot = np.zeros((ch, cw), np.uint8)
        for ring in sec.discrete:
            cv2.fillPoly(foot, [np.round((ring[:, :2] - lo) / grid).astype(np.int32)], 1)
        # the smallest clearance under the footprint, for every position: an erosion of the free-distance map
        worst = cv2.erode(free.astype(np.float32), foot, anchor=(0, 0), borderType=cv2.BORDER_CONSTANT, borderValue=0)
        m = int(np.ceil(rim / grid))
        worst = worst[m:h - ch + 1 - m, m:w - cw + 1 - m]
        if worst.size == 0:
            continue
        ok = np.argwhere(worst >= clearance)
        if len(ok) == 0:
            continue
        # of the places clear of the parts, the one farthest from the plate's rim
        edge_d = np.minimum.reduce([ok[:, 0], worst.shape[0] - 1 - ok[:, 0], ok[:, 1], worst.shape[1] - 1 - ok[:, 1]])
        score = np.minimum(worst[ok[:, 0], ok[:, 1]], (edge_d + m) * grid * 4)
        iy, ix = ok[int(score.argmax())]
        if best is None or score.max() > best[3]:
            best = (turn, (float((ix + m) * grid), float((iy + m) * grid)), float(worst[iy, ix]), float(score.max()))
    return best[:3] if best else None


# ───────────────────────────────────────────────────────────── raster

_G = {}


def _raster_init(job_file):
    """A worker's own copy of the job: placed meshes, generated primitives, and the profile's support
    volumes opened lazily (a worker reads only the layers it rasters)."""
    job = json.loads(Path(job_file).read_text())
    work = Path(job_file).parent
    parts = {}
    for n, p in job["parts"].items():
        parts[n] = dict(p, mesh=placed(trimesh.load(p["stl"]), p["pose"]), vox=np.load(p["supports"]) if p["supports"] else None,
                        segs=np.load(work / f"generated_{n}.npy"), pads=np.array(p["pads"]).reshape(-1, 2))
    coupon = None
    if job["coupon"]:
        coupon = trimesh.load(job["coupon"]["path"])
        coupon.apply_transform(np.array(job["coupon"]["transform"]))
    _G.update(parts=parts, coupon=coupon, key=bytes.fromhex(job["key"]), ldir=work / "layers")


def _raster_chunk(job):
    a, b = job
    ldir, key = _G["ldir"], _G["key"]
    LH = pwsz.LH
    heights = list((np.arange(a, b) + 0.5) * LH)
    secs = {n: p["mesh"].section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=heights) for n, p in _G["parts"].items()}
    csec = _G["coupon"].section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=heights) if _G["coupon"] is not None else None
    out = []
    for k in range(a, b):
        f = ldir / f"{k:05d}.bin"
        if f.exists():
            blob = f.read_bytes()
            if blob[:16] == key:
                out.append((k, np.frombuffer(blob[16:16 + 8 * (len(_G['parts']) + 2)], np.int64).tolist()))
                continue
        frame = np.zeros((pwsz.RES_Y, pwsz.RES_X), np.uint8)
        counts = []
        z = (k + 0.5) * LH
        for n, p in _G["parts"].items():
            x0, y0, x1, y1 = p["window"]
            sec = secs[n][k - a]
            sub = pwsz.raster([] if sec is None else list(sec.polygons_full), (x0, y0, x1, y1))
            for ring in pwsz.segment_rings(p["segs"], z):
                pwsz.fill_ring(sub, ring, (x0, y0, x1, y1))
            for ring in pwsz.pad_rings(p["pads"], z, p["pad_rule"]):
                pwsz.fill_ring(sub, ring, (x0, y0, x1, y1))
            kv = k if k < p["base_layers"] else max(k - p["lift_layers"], p["base_layers"])
            if kv < p["vox_layers"]:
                own = sub.copy()
                sub |= np.unpackbits(p["vox"][f"L{kv}"], axis=1)[:, :x1 - x0]
                if p["changed"]:
                    # a changed model leaves specks of the reference behind where its surface moved a few
                    # pixels: drop the carried pixels that now form a blob of their own smaller than SPECK
                    nc, lab, st, _ = cv2.connectedComponentsWithStats(sub, connectivity=8)
                    small = np.nonzero(st[:, cv2.CC_STAT_AREA] < SPECK)[0]
                    small = small[small > 0]
                    if len(small):
                        drop = np.isin(lab, small)
                        keep = np.unique(lab[drop & (own > 0)])      # blobs with model or generated pixels stay
                        sub[drop & ~np.isin(lab, keep)] = 0
            if (frame[y0:y1, x0:x1] & sub).any():
                raise SystemExit(f"layer {k}: the part {n} overlaps another part")
            frame[y0:y1, x0:x1] |= sub
            counts.append(int(sub.sum()))
        if csec is not None and csec[k - a] is not None:
            lo, hi = _G["coupon"].bounds
            win = pwsz.window(lo, hi, pad=4)
            sub = pwsz.raster(list(csec[k - a].polygons_full), win)
            if (frame[win[1]:win[3], win[0]:win[2]] & sub).any():
                raise SystemExit(f"layer {k}: the coupon overlaps a part")
            frame[win[1]:win[3], win[0]:win[2]] |= sub
            counts.append(int(sub.sum()))
        else:
            counts.append(0)
        counts = [int(frame.sum())] + counts
        tmp = f.with_suffix(".part")
        tmp.write_bytes(key + np.array(counts, np.int64).tobytes() + pwsz.rle(frame))
        tmp.replace(f)
        out.append((k, counts))
    return out


def _part_carry(args, pdir, pp, ref, new, LH):
    """One part with the reference's own support pixels carried over (the minimal-change file)."""
    d, same = register(ref, new)
    pose = json.loads(json.dumps(pp["pose"]))
    pose["c0"] = (np.array(pose["c0"]) + d).tolist()
    mesh = placed(new, pose)
    ref_lo = pp["placed_bounds"][0][2]
    drop = ref_lo - mesh.bounds[0][2]            # the new model reaches lower than the reference did
    lift_layers = int(np.ceil(drop / LH - 1e-6)) if drop > 0.02 else 0
    if lift_layers:
        pose["t"][2] += lift_layers * LH
        mesh = placed(new, pose)
    lift = np.array([0, 0, lift_layers * LH])
    ref_placed = placed(ref, dict(pp["pose"], t=(np.array(pp["pose"]["t"]) + lift).tolist()))
    contacts = [dict(c, at=(np.array(c["at"]) + lift).tolist(), **{"from": (np.array(c["from"]) + lift).tolist()}) for c in pp["contacts"]]
    contacts, segs, tally = adapt_contacts(contacts, ref_placed, mesh if same < 1.0 else ref_placed)
    sup = np.load(pdir / pp["supports"])
    base_top = pp["base_layers"] * LH
    pillars = [np.array(p["segments"]) + np.r_[lift, 0, lift, 0] for p in pp["pillars"]]
    for p in pillars:                       # a lifted pillar keeps its foot on the base
        p[0, 2] = base_top
    rp = {"compensation": np.round(pose["S"], 4).tolist(), "registration_shift_model_mm": np.round(d, 4).tolist(), "reference_surface_unchanged": round(same, 4),
          "lift_layers": lift_layers, "lowest_point_mm": round(float(mesh.bounds[0][2]), 3), "reference_lowest_point_mm": round(ref_lo, 3),
          "placed_bounds": np.round(mesh.bounds, 3).tolist(), "reference_placed_bounds": np.round(pp["placed_bounds"], 3).tolist(),
          "contacts_reference": len(pp["contacts"]), "contacts_adapted": tally, "window": [int(v) for v in sup["window"]]}
    gen = edge.Generated(mesh, base_top, sup, pp["window"], lift_layers, pp["base_layers"], contacts, pillars)
    if same < 1.0:
        new_low = lowest_new_points(mesh, ref_placed)
        rp["new_lowest_points"] = gen.support_points(new_low, "new lowest point")
    if args.variant == "B":
        rp["starting_edge"] = gen.starting_edge()
    rp["generated"] = gen.summary()
    all_segs = np.array(segs + gen.segs, float).reshape(-1, 8)
    rp["contacts_total"] = len([c for c in contacts if c["state"] != "lost"]) + len(gen.contacts)
    job = {"pose": pose, "window": [int(v) for v in sup["window"]], "supports": str(pdir / pp["supports"]),
           "vox_layers": int(sup["layers"]), "changed": bool(same < 1.0), "pads": gen.pads, "pad_rule": gen.pad_rule, "lift_layers": lift_layers,
           "base_layers": pp["base_layers"]}
    return job, rp, mesh, all_segs, {"carried": contacts, "generated": gen.contacts}


def pose_from_angles(spec, pp, mesh, comp):
    """A pose from angles: "rx,ry,rz" in degrees (the model turned about its own x, then the plate's y,
    then the plate's z... as scipy's extrinsic 'xyz'), optionally ",x,y" (the placed bounding box's centre
    on the plate, mm) and ",z" (its lowest point). Defaults: where the reference had the part."""
    from scipy.spatial.transform import Rotation as Rot
    v = [float(x) for x in spec.split(",")]
    if len(v) not in (3, 5, 6):
        raise SystemExit(f"--pose {spec}: give rx,ry,rz[,x,y[,z]]")
    r = Rot.from_euler("xyz", v[:3], degrees=True).as_matrix()
    lo, hi = np.array(pp["placed_bounds"])
    cx, cy = v[3:5] if len(v) >= 5 else (lo[:2] + hi[:2]) / 2
    z = v[5] if len(v) == 6 else lo[2]
    pose = {"R": r.tolist(), "S": list(comp), "t": [0.0, 0.0, 0.0], "c0": [0.0, 0.0, 0.0]}
    b = placed(mesh, pose).bounds
    pose["t"] = [float(cx - (b[0][0] + b[1][0]) / 2), float(cy - (b[0][1] + b[1][1]) / 2), float(z - b[0][2])]
    return pose


def _part_generate(profile, pdir, name, pp, ref, new, rules, pose_spec):
    """One part with supports generated from the rules."""
    from scipy.spatial.transform import Rotation as Rot
    if pose_spec:
        pose = pose_from_angles(pose_spec, pp, new, pp["pose"]["S"])
        d, same = np.zeros(3), None
    else:                                        # the profile's pose; a changed model keeps its shared surfaces in place
        d, same = register(ref, new)
        pose = json.loads(json.dumps(pp["pose"]))
        pose["c0"] = (np.array(pose["c0"]) + d).tolist()
        mesh = placed(new, pose)
        drop = pp["placed_bounds"][0][2] - mesh.bounds[0][2]
        if abs(drop) > 0.02:                     # keep the reference's height of the lowest point above the plate
            pose["t"][2] += drop
    mesh = placed(new, pose)
    cdir = profile.get("cosmetic_faces", {}).get(name)
    cplate = None if cdir is None else np.array(pose["R"]) @ np.array(cdir, float)
    out = supports.generate(mesh, rules, cplate)
    segs = np.array(out["segs"], float).reshape(-1, 8)
    pads = np.array(out["pads"]).reshape(-1, 2)
    side = rules["pad_side"] + rules["pad_grow"] * rules["base_height"]
    lo = np.minimum(mesh.bounds[0][:2], np.r_[segs[:, [0, 4]].min() if len(segs) else 1e9, segs[:, [1, 5]].min() if len(segs) else 1e9] - 2)
    hi = np.maximum(mesh.bounds[1][:2], np.r_[segs[:, [0, 4]].max() if len(segs) else -1e9, segs[:, [1, 5]].max() if len(segs) else -1e9] + 2)
    if len(pads):
        lo, hi = np.minimum(lo, pads.min(0) - side / 2), np.maximum(hi, pads.max(0) + side / 2)
    pw = pp["window"]
    w = pwsz.window(lo, hi, pad=40)
    win = [min(w[0], pw[0]), min(w[1], pw[1]), max(w[2], pw[2]), max(w[3], pw[3])]
    E, e, org = out["ridge"]
    gen_pts = [c["at"] for c in out["contacts"]]
    # the reference's contacts, placed where their tips meet the reference model: data to compare with, not used to build
    ref_placed = placed(ref, pp["pose"])
    hits = surface_hits(ref_placed, pp["contacts"])
    ref_pts = [np.asarray(h if h is not None else c["at"]).tolist() for h, c in zip(hits, pp["contacts"])]
    compare = None
    if same is not None:
        Er, er, orgr = supports.ridge(ref_placed, rules["edge_max_slope_deg"])
        compare = {"reference_contacts": len(ref_pts), "reference_spacing": supports.spacing_stats(ref_pts, Er, er, orgr),
                   "reference_to_nearest_generated_mm": supports.nearest(ref_pts, gen_pts),
                   "generated_to_nearest_reference_mm": supports.nearest(gen_pts, ref_pts)}
    angles = Rot.from_matrix(np.array(pose["R"])).as_euler("xyz", degrees=True) if np.linalg.det(np.array(pose["R"])) > 0 else None
    rp = {"compensation": np.round(pose["S"], 4).tolist(), "pose_angles_deg": None if angles is None else np.round(angles, 3).tolist(),
          "registration_shift_model_mm": np.round(d, 4).tolist(), "reference_surface_unchanged": None if same is None else round(same, 4),
          "lift_layers": 0, "lowest_point_mm": round(float(mesh.bounds[0][2]), 3), "reference_lowest_point_mm": round(pp["placed_bounds"][0][2], 3),
          "placed_bounds": np.round(mesh.bounds, 3).tolist(), "reference_placed_bounds": np.round(pp["placed_bounds"], 3).tolist(),
          "window": [int(v) for v in win], "generated": out["summary"], "spacing": supports.spacing_stats(gen_pts, E, e, org),
          "compare": compare, "contacts_total": len(gen_pts)}
    job = {"pose": pose, "window": [int(v) for v in win], "supports": None, "vox_layers": 0, "changed": False, "pads": out["pads"],
           "pad_rule": out["pad_rule"], "lift_layers": 0, "base_layers": int(round(rules["base_height"] / pwsz.LH))}
    return job, rp, mesh, segs, {"carried": [], "generated": out["contacts"], "reference": ref_pts}


# ───────────────────────────────────────────────────────────── main

def run(args):
    pdir = args.profile
    profile = json.loads((pdir / "profile.json").read_text())
    printer = args.printer or HERE / "printers" / profile["printer"]
    pwsz.use_printer(printer, profile["layer_height"])
    LH = pwsz.LH
    stls = dict(p.split("=", 1) for p in args.part)
    missing = set(profile["parts"]) - set(stls)
    if missing or set(stls) - set(profile["parts"]):
        raise SystemExit(f"the profile's parts are {sorted(profile['parts'])}; given {sorted(stls)}")
    work = args.work or args.out.with_suffix(".work")
    (work / "layers").mkdir(parents=True, exist_ok=True)
    report = {"out": args.out.name, "profile": str(pdir), "reference": profile["reference"], "variant": args.variant, "parts": {}}
    rules = dict(supports.RULES)
    rules.update(profile.get("support_rules", {}))
    for kv in args.set or []:
        k, v = kv.split("=", 1)
        if k not in rules:
            raise SystemExit(f"--set {k}: no such rule; the rules are {sorted(rules)}")
        rules[k] = float(v)
    report["supports"] = args.supports
    if args.supports == "generate":
        report["support_rules"] = rules
    poses = dict(p.split("=", 1) for p in args.pose or [])
    parts, tops, hashes = {}, {}, []
    for name, pp in profile["parts"].items():
        new = trimesh.load(stls[name])
        if not new.is_watertight:
            raise SystemExit(f"{stls[name]} is not watertight")
        ref = trimesh.load(pdir / pp["reference_stl"])
        if args.supports == "carry":
            if name in poses:
                raise SystemExit("--pose needs generated supports: carried ones only fit the reference's pose")
            job, rp, mesh, segs, contacts = _part_carry(args, pdir, pp, ref, new, LH)
        else:
            job, rp, mesh, segs, contacts = _part_generate(profile, pdir, name, pp, ref, new, rules, poses.get(name))
        job["stl"] = str(stls[name])
        parts[name] = job
        tops[name] = float(mesh.bounds[1][2])
        hashes.append(mesh.vertices.tobytes() + segs.tobytes() + json.dumps(job, sort_keys=True).encode())
        report["parts"][name] = rp
        (work / f"pose_{name}.json").write_text(json.dumps(job["pose"], indent=1))
        (work / f"contacts_{name}.json").write_text(json.dumps(contacts, indent=1))
        np.save(work / f"generated_{name}.npy", segs)
        log(f"{name}: {json.dumps(rp)[:1500]}")

    coupon, cjob = None, None
    if args.coupon:
        coupon = trimesh.load(args.coupon)
        spot = coupon_place(profile, pdir, coupon)
        if spot is None:
            report["coupon"] = "left out: it does not fit on the plate beside the parts at their reference positions"
            coupon = None
            log("coupon: " + report["coupon"])
        else:
            turn, (cx, cy), clear = spot
            t = trimesh.transformations.rotation_matrix(np.radians(turn), [0, 0, 1])
            coupon.apply_transform(t)
            shift = trimesh.transformations.translation_matrix([cx - coupon.bounds[0][0], cy - coupon.bounds[0][1], -coupon.bounds[0][2]])
            coupon.apply_transform(shift)
            cjob = {"path": str(args.coupon), "transform": (shift @ t).tolist()}
            report["coupon"] = {"file": Path(args.coupon).name, "scale": 1.0, "turned_deg": turn, "bbox_corner_mm": [cx, cy],
                                "clearance_to_parts_mm": round(clear, 2), "bounds": np.round(coupon.bounds, 3).tolist()}
            hashes.append(coupon.vertices.tobytes())
            log(f"coupon: {report['coupon']}")

    top = max(list(tops.values()) + ([coupon.bounds[1][2]] if coupon is not None else []))
    n = int(np.ceil(top / LH - 0.5))            # layers are cut at their middle: the last one whose middle is in material
    report["layers"], report["reference_layers"] = n, profile["layers"]
    key = hashlib.sha256(b"".join(hashes) + profile["reference"].encode()).digest()[:16]
    job_file = work / "job.json"
    job_file.write_text(json.dumps({"parts": parts, "coupon": cjob, "key": key.hex()}, indent=1))
    step = 12
    counts = {}
    with pwsz.pool(args.procs, _raster_init, (str(job_file),)) as pool:
        for i, res in enumerate(pool.imap_unordered(_raster_chunk, [(a, min(a + step, n)) for a in range(0, n, step)])):
            counts.update(dict(res))
            if i % 10 == 0:
                log(f"  rastered {len(counts)}/{n} layers")
    px_area = pwsz.PX * pwsz.PY
    areas = [counts[k][0] * px_area for k in range(n)]
    blobs = [(work / "layers" / f"{k:05d}.bin").read_bytes()[16 + 8 * (len(parts) + 2):] for k in range(n)]
    tdir = pdir / "template"
    template = {"print_info.json": (tdir / "print_info.json").read_bytes(), "scene.slice": (tdir / "scene.slice").read_bytes(),
                "software_info.conf": (tdir / "software_info.conf").read_bytes(),
                "anycubic_photon_resins.pwsp": (tdir / "anycubic_photon_resins.pwsp").read_bytes(),
                "preview_images/preview_0.png": (tdir / "preview_0.png").read_bytes(),
                "preview_images/preview_1.png": (tdir / "preview_1.png").read_bytes()}
    info = pwsz.write_pwsz(args.out, template, blobs, areas, pwsz.controller_for(n, profile["layer_table"]))
    names = list(parts) + ["coupon"]
    report["first_layer_mm2"] = {nm: round(counts[0][1 + i] * px_area, 1) for i, nm in enumerate(names)}
    report["first_layer_mm2"]["total"] = round(areas[0], 1)
    report["volume_ml"], report["print_time_s"] = round(info["volume"], 2), info["print_time"]
    np.save(work / "counts.npy", np.array([counts[k] for k in range(n)]))
    (work / "slice_report.json").write_text(json.dumps(report, indent=1))
    log(f"{args.out}: {n} layers, {info['volume']:.1f} ml")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", type=Path, required=True)
    ap.add_argument("--printer", type=Path, help="default: printers/<the profile's printer>")
    ap.add_argument("--part", action="append", required=True, metavar="NAME=FILE.stl")
    ap.add_argument("--supports", choices=("generate", "carry"), default="generate",
                    help="generate: from the rules (default); carry: the reference's own support pixels")
    ap.add_argument("--set", action="append", metavar="RULE=VALUE", help="override a support rule (see supports.py RULES)")
    ap.add_argument("--pose", action="append", metavar="NAME=rx,ry,rz[,x,y[,z]]", help="pose a part by angles instead of the profile's pose")
    ap.add_argument("--variant", choices="AB", default="A", help="with --supports carry: B adds starting-edge supports")
    ap.add_argument("--coupon", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--work", type=Path, help="cache folder (default: OUT with .work)")
    ap.add_argument("--procs", type=int, default=8)
    run(ap.parse_args())


if __name__ == "__main__":
    main()
