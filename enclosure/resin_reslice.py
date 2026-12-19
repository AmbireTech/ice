#!/usr/bin/env python3
"""Carry one of the owner's CHITUBOX slices over to a newer model, changing as little as possible.

  a reference .pwsz (sliced by the owner in CHITUBOX, printed well)
  + the model it was sliced from (a git revision of enclosure/out/{shell,bezel}.stl)
  + today's model
  ->  a .pwsz that is the reference, layer for layer, except where the model itself changed

Nothing is generated here: orientation, supports, raft, exposure and lift are the reference's own.
The layers are CHITUBOX's bytes wherever the old and the new model cut the same; where they
differ, the old model's pixels go and the new model's come in, and the supports stay.

  1. fit    Each half's pose in the reference is recovered from its layers (rotation, shrink
            scale, place), by fitting the old model into the volume. Saved beside the reference's
            name in enclosure/resin/poses/, so it runs once per reference.
  2. patch  Old and new model are cut at every layer in that pose. Where the two cuts differ:
            new model in, and the reference's pixels out where they were old model that is now
            air. Everything else is copied.
  3. check  Every new-model pixel added is held from the layer below (no new island, no
            overhang past 45 deg), and the report says how much changed and where.

  python3 enclosure/resin_reslice.py REF.pwsz --ref-model 6de6511 --out NEW.pwsz

Needs trimesh, numpy, scipy, opencv, shapely (python3, not the enclosure venv).
"""
import argparse
import io
import itertools
import json
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np
import trimesh
from scipy import ndimage, optimize
from scipy.spatial.transform import Rotation as Rot

HERE = Path(__file__).resolve().parent
RES_X, RES_Y = 13312, 5120
PX, PY, LH = 0.0168, 0.024703, 0.1          # mm per pixel as the fit uses them; layer height
VOX = 0.1                                    # the fit's voxel, mm
TOL_PX = 3                                   # the fit may be this far out: old-model pixels within it of new model stay
PARTS = ("shell", "bezel")


def log(*a):
    print(*a, flush=True)


def unrle(data):
    w = np.frombuffer(data, dtype=">u2")
    img = np.repeat((w >> 12).astype(np.uint8), (w & 0xFFF).astype(np.int64))
    if img.size != RES_X * RES_Y:
        raise SystemExit(f"a layer decodes to {img.size} pixels, not {RES_X * RES_Y}")
    return (img.reshape(RES_Y, RES_X) > 0).astype(np.uint8)


def rle(frame):
    """A layer as CHITUBOX stores it: 16-bit big-endian words, colour (0 or 15) in the top 4 bits,
    run length in the low 12."""
    flat = frame.reshape(-1)
    edges = np.flatnonzero(flat[1:] != flat[:-1]) + 1
    starts = np.concatenate([[0], edges])
    runs = np.diff(np.concatenate([starts, [flat.size]]))
    cols = (flat[starts] > 0).astype(np.uint16) * 15
    full, rest = np.divmod(runs, 4095)
    count = full + (rest > 0)
    idx = np.repeat(np.arange(len(runs)), count)
    words = np.full(len(idx), 4095, np.uint16)
    last = np.cumsum(count) - 1
    words[last[rest > 0]] = rest[rest > 0]
    words |= (cols[idx] << 12)
    return words.astype(">u2").tobytes()


def model_at(rev, part):
    """A half's STL at a git revision, or today's file for rev 'work'."""
    if rev == "work":
        return trimesh.load(HERE / "out" / f"{part}.stl")
    data = subprocess.run(["git", "-C", str(HERE), "show", f"{rev}:enclosure/out/{part}.stl"],
                          check=True, capture_output=True).stdout
    return trimesh.load(io.BytesIO(data), file_type="stl")


# ───────────────────────────────────────────────────────────── 1. fit

def volume(z, names):
    """The reference's layers at VOX: (z, y, x) bool."""
    ow, oh = int(RES_X * PX / VOX), int(RES_Y * PY / VOX)
    vol = np.zeros((len(names), oh, ow), bool)
    for i, n in enumerate(names):
        vol[i] = cv2.resize(unrle(z.read(n)) * 255, (ow, oh), interpolation=cv2.INTER_AREA) > 127
        if i % 200 == 0:
            log(f"  reading layer {i}/{len(names)}")
    return vol, RES_X / ow * PX, RES_Y / oh * PY


def fit(vol, vx, vy, meshes):
    """p_plate = S * (R @ (m - c0)) + t for each half; R may mirror (the screen's image is one)."""
    rng = np.random.default_rng(1)
    top = vol.any(0)
    cols = np.nonzero(top.any(0))[0]
    gaps = np.diff(cols)
    split = cols[gaps.argmax()] + gaps.max() // 2
    cube = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1, -1], repeat=3):
            m = np.zeros((3, 3))
            for i, (p, s) in enumerate(zip(perm, signs)):
                m[i, p] = s
            cube.append(m)
    pts = {}
    for part, mesh in meshes.items():
        lo, hi = mesh.bounds
        p = rng.uniform(lo, hi, (180000, 3))
        ins = p[mesh.contains(p)][:30000]
        sp, fi = trimesh.sample.sample_surface(mesh, 30000)
        pts[part] = (ins - mesh.centroid, sp + mesh.face_normals[fi] * 0.3 - mesh.centroid, mesh.centroid)
    poses = {}
    for sl in (slice(0, split), slice(split, None)):
        sub = vol[:, :, sl].astype(np.float32)
        x0 = sl.start or 0

        def sampler(v):
            return lambda p: ndimage.map_coordinates(v, np.stack([p[:, 2] / LH - 0.5, p[:, 1] / vy - 0.5, p[:, 0] / vx - 0.5]),
                                                     order=1, mode="constant", cval=0.0)
        k = 8
        co = sub[:sub.shape[0] // k * k, :sub.shape[1] // k * k, :sub.shape[2] // k * k]
        co = co.reshape(co.shape[0] // k, k, co.shape[1] // k, k, co.shape[2] // k, k).mean((1, 3, 5))
        f_co = np.fft.rfftn(co)
        soft, raw = sampler(ndimage.gaussian_filter(sub, 1.5)), sampler(sub)
        best = None
        for part, (ins, outp, c0) in pts.items():
            cands = []
            for m in cube:
                for lean in (-22, 22):
                    for ax in "xy":
                        r = Rot.from_euler(ax, lean, degrees=True).as_matrix() @ m
                        p = ins @ r.T
                        lo = p.min(0)
                        ijk = np.floor((p - lo) / np.array([vx, vy, LH]) / k).astype(int)[:, ::-1]
                        if (ijk.max(0) >= np.array(co.shape)).any():
                            continue
                        tmpl = np.zeros(co.shape, np.float32)
                        np.add.at(tmpl, tuple(ijk.T), 1.0)
                        cc = np.fft.irfftn(f_co * np.conj(np.fft.rfftn(tmpl)), co.shape)
                        pk = np.unravel_index(cc.argmax(), cc.shape)
                        if any(pk[i] + ijk.max(0)[i] >= co.shape[i] for i in range(3)):
                            continue
                        cands.append((cc.max() / len(p), r, np.array([pk[2] * k * vx, pk[1] * k * vy, pk[0] * k * LH]) - lo))
            cands.sort(key=lambda c: -c[0])

            def cost(r0, t0, f, scale):
                def c(q):
                    r = Rot.from_rotvec(q[:3]).as_matrix() @ r0
                    s = np.array(q[6:9]) if scale else np.ones(3)
                    return -(f((ins @ r.T) * s + t0 + q[3:6]).mean() - 0.5 * f((outp @ r.T) * s + t0 + q[3:6]).mean())
                return c
            for _, r0, t0 in cands[:4]:
                q = optimize.minimize(cost(r0, t0, soft, False), np.zeros(6), method="Powell", options={"xtol": 1e-3, "ftol": 1e-5}).x
                r1, t1 = Rot.from_rotvec(q[:3]).as_matrix() @ r0, t0 + q[3:6]
                q = optimize.minimize(cost(r1, t1, raw, True), np.r_[np.zeros(6), 1.005, 1.005, 1.003], method="Powell",
                                      options={"xtol": 1e-4, "ftol": 1e-7}).x
                r2, t2, s = Rot.from_rotvec(q[:3]).as_matrix() @ r1, t1 + q[3:6], q[6:9]
                inside, outside = float(raw((ins @ r2.T) * s + t2).mean()), float(raw((outp @ r2.T) * s + t2).mean())
                log(f"  {part}: inside {inside:.4f}, outside {outside:.4f}, scale {np.round(s, 4)}")
                if best is None or inside - 0.5 * outside > best[0]:
                    best = (inside - 0.5 * outside, part, r2, t2 + np.array([x0 * vx, 0, 0]), s, c0, inside, outside)
        _, part, r, t, s, c0, inside, outside = best
        if part in poses:
            raise SystemExit(f"both halves on the plate fit the {part} best: the fit failed")
        poses[part] = {"R": r.tolist(), "S": s.tolist(), "t": t.tolist(), "c0": c0.tolist(), "inside": inside, "outside": outside}
    return poses


def placed(mesh, pose):
    m = mesh.copy()
    a = np.diag(pose["S"]) @ np.array(pose["R"])
    m.vertices = (m.vertices - np.array(pose["c0"])) @ a.T + np.array(pose["t"])
    if np.linalg.det(a) < 0:
        m.invert()
    return m


def describe(pose, part):
    """The pose in words: where the half's own axes point on the plate (z up)."""
    r = np.array(pose["R"])
    up = r[2]                                   # plate-up as seen in model axes: (east, north, front)
    north, front = r[:, 1], r[:, 2]
    lean = np.degrees(np.arccos(abs(north[2])))
    out = front if part == "bezel" else -front  # the user-facing face's normal
    return {"stands_on": "south end" if north[2] > 0 else "north end",
            "long_axis_off_vertical_deg": round(float(lean), 2),
            "user_face_elevation_deg": round(float(np.degrees(np.arcsin(out[2]))), 2),
            "sideways_tilt_deg": round(float(np.degrees(np.arcsin(r[2, 0]))), 2),
            "plate_up_in_model_axes_east_north_front": np.round(up, 4).tolist(),
            "mirrored_in_the_file": bool(np.linalg.det(r) < 0)}


# ───────────────────────────────────────────────────────────── 2. patch

def cuts(mesh, nz):
    heights = (np.arange(nz) + 0.5) * LH
    out = []
    for sec in mesh.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=list(heights)):
        if sec is None:
            out.append([])
            continue
        t = sec.metadata["to_3D"]
        if not np.allclose(t[:3, :3], np.eye(3), atol=1e-9) or not np.allclose(t[:2, 3], 0, atol=1e-9):
            raise SystemExit("section_multiplane: the sections are not in the mesh's own x, y")
        out.append(sorted(sec.polygons_full, key=lambda p: -p.area))
    return out


def raster(polys, win):
    x0, y0, x1, y1 = win
    img = np.zeros((y1 - y0, x1 - x0), np.uint8)
    to_px = lambda c: np.round((np.asarray(c)[:, :2] / (PX, PY) - (x0, y0)) * 16 - 8).astype(np.int32)
    for p in polys:
        cv2.fillPoly(img, [to_px(p.exterior.coords)], 1, cv2.LINE_8, 4)
        for h in p.interiors:
            cv2.fillPoly(img, [to_px(h.coords)], 0, cv2.LINE_8, 4)
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ref", type=Path)
    ap.add_argument("--ref-model", required=True, help="git revision of the model the reference was sliced from")
    ap.add_argument("--new-model", default="work", help="git revision of the new model (default: enclosure/out as it is)")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--refit", action="store_true")
    args = ap.parse_args()

    z = zipfile.ZipFile(args.ref)
    names = sorted((n for n in z.namelist() if n.startswith("layer_images/")), key=lambda n: int(n.split("_")[-1].split(".")[0]))
    nz = len(names)
    old = {p: model_at(args.ref_model, p) for p in PARTS}
    pose_file = HERE / "resin" / "poses" / (args.ref.stem + ".json")
    if pose_file.exists() and not args.refit:
        poses = json.loads(pose_file.read_text())["poses"]
    else:
        log("fitting the old model into the reference's layers")
        vol, vx, vy = volume(z, names)
        poses = fit(vol, vx, vy, old)
        del vol
        pose_file.parent.mkdir(parents=True, exist_ok=True)
        pose_file.write_text(json.dumps({"reference": args.ref.name, "model": args.ref_model, "poses": poses,
                                         "in_words": {p: describe(poses[p], p) for p in PARTS}}, indent=1))
    for p in PARTS:
        log(f"{p}: {json.dumps(describe(poses[p], p))}; fit: {poses[p]['inside']:.4f} of the model inside the reference, "
            f"scale {np.round(poses[p]['S'], 4).tolist()}")
        if poses[p]["inside"] < 0.995:
            raise SystemExit(f"the {p}'s fit leaves {100 * (1 - poses[p]['inside']):.2f} % of the model outside the reference's material")
    if args.out is None:
        return

    new = {p: model_at(args.new_model, p) for p in PARTS}
    report = {"reference": args.ref.name, "reference_model": args.ref_model, "new_model": args.new_model, "layers": nz,
              "poses": {p: describe(poses[p], p) for p in PARTS}}
    plan = {}                                   # layer -> [(window, old raster, new raster)]
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * TOL_PX + 1, 2 * TOL_PX + 1))
    for p in PARTS:
        mo, mn = placed(old[p], poses[p]), placed(new[p], poses[p])
        lo = np.minimum(mo.bounds[0], mn.bounds[0])
        hi = np.maximum(mo.bounds[1], mn.bounds[1])
        if hi[2] > nz * LH + 0.2:
            raise SystemExit(f"the new {p} stands {hi[2]:.2f} mm tall: taller than the reference's {nz} layers")
        win = (max(int(lo[0] / PX) - 8, 0), max(int(lo[1] / PY) - 8, 0), min(int(hi[0] / PX) + 8, RES_X), min(int(hi[1] / PY) + 8, RES_Y))
        co, cn = cuts(mo, nz), cuts(mn, nz)
        for k in range(nz):
            ro, rn = raster(co[k], win), raster(cn[k], win)
            if (ro != rn).any():
                plan.setdefault(k, []).append((win, ro, rn))
        log(f"{p}: cut at {nz} layers")

    blobs, areas = [], []
    scene = z.read("scene.slice")
    rec0 = 16 + 64 + struct.calcsize("<4IfI6fI") + 256 + 8
    old_areas = [struct.unpack_from("<f", scene, rec0 + i * 64 + 4)[0] for i in range(nz)]
    px_area = None
    prev = None
    added_px = removed_px = changed = 0
    unsupported = []
    for k in range(nz):
        blob = z.read(names[k])
        if k not in plan and (k - 1) not in plan:
            blobs.append(blob)
            areas.append(old_areas[k])
            prev = None
            continue
        ref = unrle(blob)
        out = ref.copy()
        fresh = np.zeros_like(ref)
        for (x0, y0, x1, y1), ro, rn in plan.get(k, []):
            r = out[y0:y1, x0:x1]
            gone = (cv2.dilate(ro, ker) > 0) & ~(cv2.dilate(rn, ker) > 0)     # old model, nowhere near new model
            new_r = (rn > 0) | ((r > 0) & ~gone)
            fresh[y0:y1, x0:x1] = new_r & ~(r > 0)
            out[y0:y1, x0:x1] = new_r
        if px_area is None and ref.any():
            px_area = old_areas[k] / float(ref.sum())
        added_px += int((out & ~ref & 1).sum())
        removed_px += int((ref & ~out & 1).sum())
        # every added pixel must be held from the layer below: within one layer's 45 deg reach of material there
        if k in plan and fresh.any():
            below = prev if prev is not None else unrle(z.read(names[k - 1])) if k else np.ones_like(ref)
            reach = cv2.dilate(below, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(LH / PX) + 3, 2 * int(LH / PY) + 3)))
            hang = fresh & ~reach & 1
            if hang.any():
                n, _, st, cen = cv2.connectedComponentsWithStats(hang, connectivity=8)
                for i in range(1, n):
                    if st[i, cv2.CC_STAT_AREA] * PX * PY > 0.02:
                        unsupported.append({"layer": k, "x_mm": round(float(cen[i][0] * PX), 2), "y_mm": round(float(cen[i][1] * PY), 2),
                                            "area_mm2": round(float(st[i, cv2.CC_STAT_AREA] * PX * PY), 3)})
        prev = out
        if (out != ref).any():
            changed += 1
            blobs.append(rle(out))
            areas.append(old_areas[k] + (int(out.sum()) - int(ref.sum())) * (px_area or PX * PY))
        else:
            blobs.append(blob)
            areas.append(old_areas[k])
        if k % 50 == 0:
            log(f"  layer {k}/{nz}")

    report.update({"layers_changed": changed, "layers_identical_to_the_reference": nz - changed,
                   "added_mm3": round(added_px * PX * PY * LH, 2), "removed_mm3": round(removed_px * PX * PY * LH, 2),
                   "added_pixels_not_held_from_below": unsupported[:200], "not_held_count": len(unsupported)})

    # the container: the reference's own files, with the changed layers and their areas
    scene = bytearray(scene)
    vols = bytearray(z.read("calc_layer_volumes.data"))
    vrec = struct.calcsize("<Iff8If")
    for i, a in enumerate(areas):
        struct.pack_into("<f", scene, rec0 + i * 64 + 4, a)
        struct.pack_into("<f", scene, rec0 + i * 64 + 28, a)
        struct.pack_into("<f", vols, 16 + i * vrec + vrec - 4, a)
    info = json.loads(z.read("print_info.json"))
    ml = sum(areas) * LH / 1000
    info["cost"] = info["cost"] * ml / info["volume"]
    info["volume"] = ml
    index = {n: i for i, n in enumerate(names)}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as o:
        for n in z.namelist():                  # the reference's order
            if n.startswith("layer_images/"):
                o.writestr(n, blobs[index[n]])
            elif n == "scene.slice":
                o.writestr(n, bytes(scene))
            elif n == "calc_layer_volumes.data":
                o.writestr(n, bytes(vols))
            elif n == "print_info.json":
                o.writestr(n, json.dumps(info, indent=4))
            else:
                o.writestr(n, z.read(n))
    args.out.write_bytes(buf.getvalue())
    report["volume_ml"] = round(ml, 2)
    args.out.with_name(args.out.stem + "_report.json").write_text(json.dumps(report, indent=1))
    log(json.dumps({k: v for k, v in report.items() if k != "added_pixels_not_held_from_below"}, indent=1))
    if unsupported:
        log(f"{len(unsupported)} added patch(es) are not held from below: see the report")
        sys.exit(2)
    log(f"{args.out}: written")


if __name__ == "__main__":
    main()
