#!/usr/bin/env python3
"""Derive a slicing profile from a reference slice that printed well.

  a reference .pwsz + the STLs it was sliced from  ->  PROFILE_DIR/profile.json (+ data files)

A profile is everything slice.py needs to imitate the reference on the same or a changed model:

  settings    the reference's resin/machine file and previews verbatim, its per-layer exposure
              and lift table as a rule ("these head layers, then this normal layer")
  parts       each named part's pose on the plate: rotation, compensation scale, place, fitted
              into the reference's layers (coarse on 0.1 mm voxels, then at full resolution)
  supports    per part, every pixel the reference has besides the model (supports and base), as a
              bit volume, plus what was recognised in it: the contacts with the model and the
              round bars that could be traced (used to add or extend supports, not to redraw them)

Objects on the reference's plate that match none of the given STLs are listed and left out.
Each stage caches under --work and is skipped on a rerun.

  python3 derive.py REF.pwsz --printer printers/X.json --out PROFILE_DIR --work DIR
                     --part NAME=FILE.stl [--part ...] [--compensation 1.009,1.009,1.005]
                     [--cosmetic NAME=0,0,1 ...]
"""
import argparse
import itertools
import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
import trimesh
from scipy import ndimage, optimize
from scipy.spatial.transform import Rotation as Rot

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pwsz  # noqa: E402
from pwsz import Pwsz, log, placed, raster  # noqa: E402

VOX = 0.1
MODEL_GROW = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 5))     # ~0.05 mm: the fit's slack at the model's edge
NEAR = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 5))
RING = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 9))
MIN_PX = 30


# ───────────────────────────────────────────────────────────── 1. objects and coarse poses

def volume(ref, work):
    f = work / "vol01.npz"
    ow, oh = int(pwsz.RES_X * pwsz.PX / VOX), int(pwsz.RES_Y * pwsz.PY / VOX)
    if f.exists():
        d = np.load(f)
        vol = np.unpackbits(d["v"])[:int(np.prod(d["shape"]))].reshape(d["shape"]).astype(bool)
    else:
        vol = np.zeros((ref.n, oh, ow), bool)
        for i in range(ref.n):
            vol[i] = cv2.resize(ref.layer(i) * 255, (ow, oh), interpolation=cv2.INTER_AREA) > 127
            if i % 200 == 0:
                log(f"  reading layer {i}/{ref.n}")
        np.savez_compressed(f, v=np.packbits(vol), shape=vol.shape)
    return vol, pwsz.RES_X / ow * pwsz.PX, pwsz.RES_Y / oh * pwsz.PY


def objects(vol):
    """The separate objects on the plate: (label image, [slices])."""
    lab, _ = ndimage.label(ndimage.binary_dilation(vol.any(0), iterations=5))
    return lab, ndimage.find_objects(lab)


def fit_object(sub, vx, vy, meshes):
    """The coarse fit of one object's 0.1 mm sub-volume: best (part, R, t, S, c0) over the candidate
    meshes. p_plate = S * (R @ (m - c0)) + t. Orientations tried: the 48 axis flips (mirrors too:
    a slicer may mirror the image) times leans of 0-45 deg about both level axes."""
    LH = pwsz.LH
    rng = np.random.default_rng(1)
    cube = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1, -1], repeat=3):
            m = np.zeros((3, 3))
            for i, (p, s) in enumerate(zip(perm, signs)):
                m[i, p] = s
            cube.append(m)
    subf = sub.astype(np.float32)

    def sampler(v):
        return lambda p: ndimage.map_coordinates(v, np.stack([p[:, 2] / LH - 0.5, p[:, 1] / vy - 0.5, p[:, 0] / vx - 0.5]),
                                                 order=1, mode="constant", cval=0.0)
    k = 8
    co = np.pad(subf, [(0, (-s) % k) for s in sub.shape])
    co = co.reshape(co.shape[0] // k, k, co.shape[1] // k, k, co.shape[2] // k, k).mean((1, 3, 5))
    f_co = np.fft.rfftn(co)
    soft, raw = sampler(ndimage.gaussian_filter(subf, 1.5)), sampler(subf)
    best = None
    steps = (-45, -30, -15, 0, 15, 30, 45)
    for part, mesh in meshes.items():
        lo, hi = mesh.bounds
        p = rng.uniform(lo, hi, (180000, 3))
        c0 = mesh.centroid
        ins_all = p[mesh.contains(p)][:30000] - c0
        sp, fi = trimesh.sample.sample_surface(mesh, 30000)
        out_all = sp + mesh.face_normals[fi] * 0.3 - c0
        cands = []
        for m in cube:
            for la, lb in itertools.product(steps, steps):
                r = Rot.from_euler("xy", [la, lb], degrees=True).as_matrix() @ m
                q = ins_all @ r.T
                lo_q = q.min(0)
                ijk = np.floor((q - lo_q) / np.array([vx, vy, LH]) / k).astype(int)[:, ::-1]
                if (ijk.max(0) >= np.array(co.shape)).any():
                    continue
                tmpl = np.zeros(co.shape, np.float32)
                np.add.at(tmpl, tuple(ijk.T), 1.0)
                cc = np.fft.irfftn(f_co * np.conj(np.fft.rfftn(tmpl)), co.shape)
                pk = np.unravel_index(cc.argmax(), cc.shape)
                if any(pk[i] + ijk.max(0)[i] >= co.shape[i] for i in range(3)):
                    continue
                cands.append((cc.max() / len(q), r, np.array([pk[2] * k * vx, pk[1] * k * vy, pk[0] * k * LH]) - lo_q))
        cands.sort(key=lambda c: -c[0])

        def cost(r0, t0, f, ins, outp):
            def c(q):
                r = Rot.from_rotvec(q[:3]).as_matrix() @ r0
                return -(f((ins @ r.T) + t0 + q[3:6]).mean() - 0.5 * f((outp @ r.T) + t0 + q[3:6]).mean())
            return c
        for _, r0, t0 in cands[:10]:
            res = optimize.minimize(cost(r0, t0, soft, ins_all[::6], out_all[::6]), np.zeros(6), method="Powell",
                                    options={"xtol": 1e-3, "ftol": 1e-5})
            r1, t1 = Rot.from_rotvec(res.x[:3]).as_matrix() @ r0, t0 + res.x[3:6]
            score = -cost(r1, t1, raw, ins_all, out_all)(np.zeros(6))
            if best is None or score > best[0]:
                best = (score, part, r1, t1, c0)
        log(f"    {part}: best coarse score so far {best[0]:.3f}" if best else f"    {part}: does not fit the object's box")
    return best


# ───────────────────────────────────────────────────────────── 2. the pose at full resolution

def _pack_job(args):
    path, win, layers = args
    ref = Pwsz(path)
    x0, y0, x1, y1 = win
    return [np.packbits(ref.layer(i)[y0:y1, x0:x1], axis=1) for i in layers]


def packed_crop(ref, win, cache, procs=8):
    """The reference's layers inside a window as bits: (layers, rows, columns / 8)."""
    if cache.exists():
        return np.load(cache)
    jobs = [(str(ref.path), win, range(a, min(a + 40, ref.n))) for a in range(0, ref.n, 40)]
    with pwsz.pool(procs) as pool:
        v = np.stack([a for r in pool.map(_pack_job, jobs) for a in r])
    np.save(cache, v)
    return v


def occupancy(v, win):
    x0, y0, x1, y1 = win

    def occ(p):
        ix = np.floor(p[:, 0] / pwsz.PX).astype(np.int64) - x0
        iy = np.floor(p[:, 1] / pwsz.PY).astype(np.int64) - y0
        iz = np.floor(p[:, 2] / pwsz.LH).astype(np.int64)
        ok = (ix >= 0) & (ix < x1 - x0) & (iy >= 0) & (iy < y1 - y0) & (iz >= 0) & (iz < v.shape[0])
        out = np.zeros(len(p), bool)
        out[ok] = (v[iz[ok], iy[ok], ix[ok] >> 3] >> (7 - (ix[ok] & 7))) & 1
        return out
    return occ


def fine_fit(v, win, mesh, r0, t0, c0, comp):
    """Refine a pose on the reference's own pixels: points just inside the model's surface must be
    material, points just outside must not. comp: the compensation scale, or None to fit it."""
    occ = occupancy(v, win)
    sp, fi = trimesh.sample.sample_surface(mesh, 60000, seed=5)
    nrm = mesh.face_normals[fi]
    s0 = np.array(comp if comp else (1.0, 1.0, 1.0))

    def parts(q):
        r = Rot.from_rotvec(q[:3]).as_matrix() @ r0
        s = s0 if comp else q[6:9]
        a = np.diag(s) @ r
        n = nrm @ np.linalg.inv(a)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        return r, s, (sp - c0) @ a.T + t0 + q[3:6], n

    def score(q, offs):
        _, _, p, n = parts(q)
        return sum((~occ(p - n * o)).mean() + 0.5 * occ(p + n * o).mean() for o in offs) / len(offs)
    q = np.zeros(6) if comp else np.r_[np.zeros(6), s0]
    for offs in ((0.4, 0.25, 0.12), (0.2, 0.1, 0.05), (0.08, 0.04, 0.02)):
        res = optimize.minimize(lambda x: score(x, offs), q, method="Powell",
                                options={"xtol": 1e-5, "ftol": 1e-7, "direc": np.eye(len(q)) * 0.002})
        q = res.x
    r, s, p, n = parts(q)
    quality = {f"{o}": [round(float(occ(p - n * o).mean()), 4), round(float(occ(p + n * o).mean()), 4)] for o in (0.02, 0.04, 0.08)}
    return {"R": r.tolist(), "S": [float(x) for x in s], "t": (t0 + q[3:6]).tolist(), "c0": list(map(float, c0)),
            "surface_points_material_at_mm_inside_outside": quality}


# ───────────────────────────────────────────────────────────── 3. what the reference has besides the model

def _scan_chunk(args):
    """Layers a..b-1 of one part: the support pixels, their connected components, their links to the
    layer below, and whole-layer islands. Works on any slice of that part in that pose."""
    path, pose, stl, win, a, b, nz, keep_voxels, region = args
    PX, PY, LH = pwsz.PX, pwsz.PY, pwsz.LH
    ref = Pwsz(path)
    mesh = placed(trimesh.load(stl), pose)
    x0, y0, x1, y1 = win
    own = None
    if region is not None:                         # pixels of the window that belong to this object, not a neighbour
        lab = np.load(region[0])
        gy, gx = pwsz.RES_Y * PY / lab.shape[0], pwsz.RES_X * PX / lab.shape[1]
        iy = np.clip(((np.arange(y0, y1) + 0.5) * PY / gy).astype(int), 0, lab.shape[0] - 1)
        ix = np.clip(((np.arange(x0, x1) + 0.5) * PX / gx).astype(int), 0, lab.shape[1] - 1)
        other = lab[np.ix_(iy, ix)]
        own = ((other == 0) | (other == region[1])).astype(np.uint8)
    lo, hi = max(a - 1, 0), min(b + 1, nz)
    secs = mesh.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=list((np.arange(lo, hi) + 0.5) * LH))
    comps, links, stats, vox, islands = [], [], [], [], []
    prev = None                                   # (labels, model grown, support, whole layer) of the layer below
    for k in range(lo, hi):
        sec = secs[k - lo]
        m = raster([] if sec is None else list(sec.polygons_full), win)
        r = ref.layer(k)[y0:y1, x0:x1] if k < ref.n else np.zeros_like(m)
        if own is not None:
            r = r & own
        md = cv2.dilate(m, MODEL_GROW)
        s = (r & (1 - md)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(s, connectivity=8)
        small = np.nonzero(st[:, cv2.CC_STAT_AREA] < MIN_PX)[0]
        small = small[small > 0]
        if len(small):
            kill = np.isin(lab, small)
            lab[kill] = 0
            s[kill] = 0
        if prev is not None and a <= k - 1 < b:    # the layer below: is the model over it?
            over = set(np.unique(prev[0][(md > 0) & (prev[2] > 0)]).tolist())
            for c in comps:
                if c[0] == k - 1 and c[1] in over:
                    c[11] = 1
        if a <= k < b:
            stats.append((k, int(m.sum()), int((m & (1 - r)).sum()), int(r.sum()), int(s.sum())))
            if keep_voxels:                        # the supports, and the reference's own rim pixels where they meet the model
                rim = r & md & (1 - m) & cv2.dilate(s, RING)
                vox.append(np.packbits(s | rim, axis=1))
            if k > 0:                              # islands: material with nothing under it
                under = cv2.dilate(prev[3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
                ni, labi, sti, ceni = cv2.connectedComponentsWithStats(r, connectivity=8)
                held = set(np.unique(labi[under > 0]).tolist())
                for i in range(1, ni):
                    if i not in held:
                        islands.append((k, (ceni[i][0] + x0) * PX, (ceni[i][1] + y0) * PY, sti[i, cv2.CC_STAT_AREA] * PX * PY))
            near = cv2.dilate(md, NEAR) & s
            down = set(np.unique(lab[(prev[1] > 0) & (s > 0)]).tolist()) if prev is not None else set()
            for i in range(1, n):
                if st[i, cv2.CC_STAT_AREA] < MIN_PX:
                    continue
                bx, by, bw, bh = st[i, :4]
                sub = (lab[by:by + bh, bx:bx + bw] == i)
                ys, xs = np.nonzero(sub)
                xm, ym = (xs + bx + x0 + 0.5) * PX, (ys + by + y0 + 0.5) * PY
                if len(xs) < 40000:
                    w, v = np.linalg.eigh(np.cov(np.stack([xm, ym])) + np.diag([PX * PX / 12, PY * PY / 12]))
                    dmin, dmaj, ang = 4 * np.sqrt(max(w[0], 0)), 4 * np.sqrt(w[1]), np.arctan2(v[1, 1], v[0, 1])
                else:
                    dmin = dmaj = ang = 0.0
                nb = near[by:by + bh, bx:bx + bw][sub] > 0
                touch = int(nb.sum())
                tx, ty = (xm[nb].mean(), ym[nb].mean()) if touch else (0.0, 0.0)
                comps.append([k, i, xm.mean(), ym.mean(), len(xs) * PX * PY, dmin, dmaj, ang, touch, tx, ty, 0, int(i in down),
                              bx + x0, by + y0, bx + bw + x0, by + bh + y0])
            if prev is not None:
                both = (lab > 0) & (prev[0] > 0)
                pair, cnt = np.unique(lab[both].astype(np.int64) * 100000 + prev[0][both], return_counts=True)
                links += [(k, int(p // 100000), int(p % 100000), int(c)) for p, c in zip(pair, cnt)]
        prev = (lab, md, s, r)
    return comps, links, stats, vox, islands


def scan_supports(path, n_layers, pose, stl, win, cache, keep_voxels=True, procs=8, region=None):
    """Component table, links, per-layer pixel counts, support bit volume and islands of one part; cached.
    region: (label image .npy, this object's label) to leave neighbours' pixels in the window out."""
    if cache.exists():
        d = np.load(cache)
        return {k: d[k] for k in d.files}
    step = -(-n_layers // (procs * 3))
    jobs = [(str(path), pose, str(stl), win, a, min(a + step, n_layers), n_layers, keep_voxels, region) for a in range(0, n_layers, step)]
    with pwsz.pool(procs) as pool:
        res = pool.map(_scan_chunk, jobs)
    out = {"comps": np.array([c for r in res for c in r[0]], float).reshape(-1, 17),
           "links": np.array([c for r in res for c in r[1]], np.int64).reshape(-1, 4),
           "stats": np.array([c for r in res for c in r[2]], np.int64),
           "islands": np.array([c for r in res for c in r[4]], float).reshape(-1, 4)}
    if keep_voxels:
        out["vox"] = np.stack([v for r in res for v in r[3]])
    np.savez_compressed(cache, **out)
    return out


# ───────────────────────────────────────────────────────────── 4. what can be recognised in the supports

def _split(z, xy, d, tol_xy=0.04, tol_d=0.05):
    """Break a chain where its centre line or its diameter stops being linear in z."""
    def rec(a, b):
        if b - a < 3:
            return []
        t = (z[a:b + 1] - z[a]) / (z[b] - z[a])
        dev = np.linalg.norm(xy[a:b + 1] - (xy[a] + t[:, None] * (xy[b] - xy[a])), axis=1) / tol_xy
        dev = np.maximum(dev, np.abs(d[a:b + 1] - (d[a] + t * (d[b] - d[a]))) / tol_d)
        i = int(dev.argmax())
        if dev[i] <= 1:
            return []
        return rec(a, a + i) + [a + i] + rec(a + i, b)
    return [0] + rec(0, len(z) - 1) + [len(z) - 1]


def graph(comps, links):
    lay = comps[:, 0].astype(int)
    key = {(int(c[0]), int(c[1])): i for i, c in enumerate(comps)}
    up, down = {}, {}
    for k, i, j, _ in links:
        a, b = key.get((int(k) - 1, int(j))), key.get((int(k), int(i)))
        if a is None or b is None:
            continue
        up.setdefault(a, []).append(b)
        down.setdefault(b, []).append(a)
    area0 = comps[lay == 0, 4].sum()
    per = np.bincount(lay, weights=comps[:, 4])
    base_n = int(np.argmax(per < 0.5 * area0)) if area0 > 0 else 0
    return lay, up, down, base_n


def unrooted(comps, links):
    """Support components (connected through the layers) that never reach layer 0: (count, mm3)."""
    lay, up, down, _ = graph(comps, links)
    parent = np.arange(len(comps))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, bs in up.items():
        for b in bs:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
    roots = np.array([find(i) for i in range(len(comps))])
    rooted = set(roots[lay == 0].tolist())
    loose = ~np.isin(roots, list(rooted))
    return len(set(roots[loose].tolist())), float(comps[loose, 4].sum() * pwsz.LH)


def build_chains(comps, links, round_min=0.985, look=10):
    """Trace the supports through the layers. Only components that are clean ellipses (one round bar
    cut by the layer) are traced; where bars merge into a blob the chains stop.

    Returns (segments [x0 y0 z0 d0 x1 y1 z1 d1], ends, base layer count); an end is
    [segment, top?, kind, chain, gap mm], kind 'foot' (on the base), 'model' (a contact: gap is how
    far it lies beyond the chain's last clean layer), 'join' or 'free'."""
    LH = pwsz.LH
    lay, up, down, base_n = graph(comps, links)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = comps[:, 4] / (np.pi / 4 * comps[:, 5] * comps[:, 6])
    clean = (lay >= base_n) & (ratio >= round_min) & (comps[:, 5] > 0)
    simple_up = {a: bs[0] for a, bs in up.items() if len(bs) == 1 and len(down[bs[0]]) == 1 and clean[a] and clean[bs[0]]}
    has_simple_down = set(simple_up.values())

    def beyond(n, nbr, back, flag):
        gap, nxt, touched = 0, nbr.get(n, []), bool(comps[n, 8])
        if comps[n, flag]:
            return "model", 0.0
        while len(nxt) == 1 and gap < look:
            m = nxt[0]
            if clean[m] or len(back.get(m, [])) > 1 or comps[m, 4] > 6:
                return "join", 0.0
            gap += 1
            touched |= bool(comps[m, 8])
            if comps[m, flag]:
                return "model", gap * LH
            nxt = nbr.get(m, [])
        if not nxt:
            return ("model", gap * LH) if touched else ("free", 0.0)
        return "join", 0.0

    segs, ends, ci = [], [], 0
    for start in np.nonzero(clean)[0]:
        if start in has_simple_down:
            continue
        run = [start]
        while run[-1] in simple_up:
            run.append(simple_up[run[-1]])
        if len(run) < 2:
            continue
        r = comps[run]
        z = (r[:, 0] + 0.5) * LH
        xy, d = r[:, 2:4], r[:, 5]
        br = _split(z, xy, d)
        first = len(segs)
        for a, b in zip(br[:-1], br[1:]):
            g = (xy[b] - xy[a]) / (z[b] - z[a])
            gd = (d[b] - d[a]) / (z[b] - z[a])
            za = z[a] - LH / 2 if a == 0 else z[a]
            zb = z[b] + LH / 2 if b == len(run) - 1 else z[b]
            segs.append([*(xy[a] + g * (za - z[a])), za, d[a] + gd * (za - z[a]), *(xy[b] + g * (zb - z[b])), zb, d[b] + gd * (zb - z[b])])
        lo, hi = run[0], run[-1]
        kb, gb = ("foot", 0.0) if lay[lo] == base_n and down.get(lo) else beyond(lo, down, up, 12)
        kt, gt = beyond(hi, up, down, 11)
        ends.append([first, 0, kb, ci, gb])
        ends.append([len(segs) - 1, 1, kt, ci, gt])
        ci += 1
    return np.array(segs).reshape(-1, 8), ends, base_n


def contacts_and_pillars(segs, ends):
    """The contacts with the model (where, which way the tip points, how thick it is there) and the
    pillars that stand on the base (their traced segments)."""
    contacts, pillars = [], []
    by_chain = {}
    for e in ends:
        by_chain.setdefault(e[3], {})[e[1]] = e
    for chain, pair in by_chain.items():
        for top, e in pair.items():
            if e[2] != "model":
                continue
            s = segs[e[0]]
            a, b = s[0:3], s[4:7]
            ln = np.linalg.norm(b - a)
            u, gd = (b - a) / ln, (s[7] - s[3]) / ln
            p0, d0 = (b, s[7]) if top else (a, s[3])
            if not top:
                u, gd = -u, -gd
            run = e[4] / max(abs(u[2]), 0.2)
            contacts.append({"at": (p0 + u * run).tolist(), "from": p0.tolist(), "dir": u.tolist(), "top": int(top),
                             "d": float(np.clip(d0 + gd * run, 0.15, 3.0)), "d_from": float(d0)})
        if pair[0][2] == "foot":
            i0, i1 = pair[0][0], pair[1][0]
            pillars.append({"segments": segs[i0:i1 + 1].tolist(), "top_kind": pair[1][2]})
    return contacts, pillars


# ───────────────────────────────────────────────────────────── 5. settings

def settings_rule(ref):
    """The per-layer table as a rule: the bottom + transition layers verbatim, then the normal layer."""
    paras = ref.controller["paras"]
    key = lambda p: (p["exposure_time"], p["zup_height"], p["zup_speed"])
    normal = key(paras[-1])
    head = []
    for p in paras:
        if key(p) == normal:
            break
        head.append(list(key(p)))
    if any(key(p) != normal for p in paras[len(head):]):
        raise SystemExit("the reference's layer table is not 'head layers, then one normal layer'")
    return {"head": head, "normal": list(normal)}


def describe(pose):
    """The pose in words: where the part's own axes point on the plate (z up)."""
    r = np.array(pose["R"])
    out = {}
    for i, name in enumerate(("x", "y", "z")):
        out[f"model_{name}_elevation_deg"] = round(float(np.degrees(np.arcsin(np.clip(r[2, i], -1, 1)))), 2)
    out["mirrored"] = bool(np.linalg.det(r) < 0)
    return out


# ───────────────────────────────────────────────────────────── main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ref", type=Path)
    ap.add_argument("--printer", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True, help="the profile's folder")
    ap.add_argument("--work", type=Path, required=True, help="cache folder")
    ap.add_argument("--part", action="append", required=True, metavar="NAME=FILE.stl")
    ap.add_argument("--compensation", help="X,Y,Z scale the reference was sliced with (else fitted)")
    ap.add_argument("--cosmetic", action="append", default=[], metavar="NAME=X,Y,Z",
                    help="a part's user-facing direction in its own axes: contacts on that outermost face are reported")
    args = ap.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    pwsz.use_printer(args.printer)
    ref = Pwsz(args.ref)
    pwsz.LH = round(ref.controller["paras"][0]["layer_thickness"], 4)
    stls = dict(p.split("=", 1) for p in args.part)
    meshes = {n: trimesh.load(f) for n, f in stls.items()}
    comp = [float(v) for v in args.compensation.split(",")] if args.compensation else None

    vol = None
    f_obj = args.work / "objects.json"
    if f_obj.exists():
        boxes = json.loads(f_obj.read_text())
    else:
        vol, vx, vy = volume(ref, args.work)
        lab, sls = objects(vol)
        boxes = []
        for i, sl in enumerate(sls):
            zs = np.nonzero((vol[:, sl[0], sl[1]] & (lab[sl] == i + 1)).any((1, 2)))[0]
            boxes.append({"bbox_mm": [sl[1].start * vx, sl[0].start * vy, sl[1].stop * vx, sl[0].stop * vy],
                          "height_mm": float((zs.max() + 1) * pwsz.LH)})
        f_obj.write_text(json.dumps(boxes, indent=1))
    f_lab = args.work / "labels.npy"
    if not f_lab.exists():
        if vol is None:
            vol, vx, vy = volume(ref, args.work)
            lab, sls = objects(vol)
        np.save(f_lab, lab.astype(np.uint8))

    parts, unidentified = {}, []
    for i, box in enumerate(boxes):
        f_c = args.work / f"coarse_{i}.json"
        if f_c.exists():
            coarse = json.loads(f_c.read_text())
        else:
            if vol is None:
                vol, vx, vy = volume(ref, args.work)
                lab, sls = objects(vol)
            sl = sls[i]
            sub = vol[:, sl[0], sl[1]] & (lab[sl] == i + 1)
            sub = sub[:int(box["height_mm"] / pwsz.LH) + 12]
            cand = {p: m for p, m in meshes.items() if m.extents.min() <= box["height_mm"] + 0.5 and m.extents.max() >= box["height_mm"] - 15}
            log(f"object {i}: {box['height_mm']:.1f} mm tall, candidates {list(cand)}")
            best = fit_object(sub, vx, vy, cand) if cand else None
            if best is None or best[0] < 0.5:
                coarse = {"part": None}
            else:
                _, part, r, t, c0 = best
                coarse = {"part": part, "R": r.tolist(), "t": (t + np.array([sl[1].start * vx, sl[0].start * vy, 0])).tolist(), "c0": c0.tolist()}
            f_c.write_text(json.dumps(coarse, indent=1))
        if coarse["part"] is None:
            unidentified.append(box)
            continue
        name = coarse["part"]
        if name in parts:
            raise SystemExit(f"two objects on the plate fit the part {name}")
        x0, y0, x1, y1 = pwsz.window(box["bbox_mm"][:2], box["bbox_mm"][2:], pad=40)
        win = [x0, y0, x0 + ((x1 - x0 + 7) // 8) * 8, y1]
        f_f = args.work / f"fine_{i}.json"
        if f_f.exists():
            pose = json.loads(f_f.read_text())
        else:
            v = packed_crop(ref, win, args.work / f"pack_{i}.npy")
            a = np.array(coarse["R"]) if "S" not in coarse else np.diag(coarse["S"]) @ np.array(coarse["R"])
            u, _, vt = np.linalg.svd(a)
            pose = fine_fit(v, win, meshes[name], u @ vt, np.array(coarse["t"]), np.array(coarse["c0"]), comp)
            f_f.write_text(json.dumps(pose, indent=1))
        scan = scan_supports(ref.path, ref.n, pose, stls[name], win, args.work / f"scan_{i}.npz", region=(str(f_lab), i + 1))
        segs, ends, base_n = build_chains(scan["comps"], scan["links"])
        contacts, pillars = contacts_and_pillars(segs, ends)
        np.savez_compressed(args.out / f"supports_{name}.npz", window=np.array(win), segments=segs, layers=len(scan["vox"]),
                            footprint=np.bitwise_or.reduce(scan["vox"], axis=0), **{f"L{k}": v for k, v in enumerate(scan["vox"])})
        shutil.copyfile(stls[name], args.out / f"reference_{name}.stl")
        st = scan["stats"]
        m = placed(meshes[name], pose)
        labels = np.load(f_lab)                  # the profile's copy: 1 this part, 2 any other object, 0 free plate
        np.save(args.out / f"region_{name}.npy", np.where(labels == i + 1, 1, np.where(labels > 0, 2, 0)).astype(np.uint8))
        parts[name] = {"pose": {k: pose[k] for k in ("R", "S", "t", "c0")}, "pose_in_words": describe(pose), "region": f"region_{name}.npy",
                       "fit": pose.get("surface_points_material_at_mm_inside_outside"),
                       "reference_stl": f"reference_{name}.stl", "supports": f"supports_{name}.npz", "window": win,
                       "placed_bounds": m.bounds.tolist(), "base_layers": base_n,
                       "first_layer_mm2": float(st[st[:, 0] == 0, 3][0] * pwsz.PX * pwsz.PY),
                       "model_pixels": int(st[:, 1].sum()), "model_pixels_outside_reference": int(st[:, 2].sum()),
                       "contacts": contacts, "pillars": pillars}
        log(f"{name}: {len(contacts)} contacts, {len(pillars)} pillars traced from the base, first layer "
            f"{parts[name]['first_layer_mm2']:.0f} mm2, {100 * (1 - st[:, 2].sum() / st[:, 1].sum()):.2f} % of model pixels inside the reference")

    tdir = args.out / "template"
    tdir.mkdir(exist_ok=True)
    for n in ("anycubic_photon_resins.pwsp", "software_info.conf", "print_info.json", "scene.slice",
              "preview_images/preview_0.png", "preview_images/preview_1.png"):
        (tdir / Path(n).name).write_bytes(ref.z.read(n))
    cosmetic = {c.split("=")[0]: [float(v) for v in c.split("=")[1].split(",")] for c in args.cosmetic}
    profile = {"reference": args.ref.name, "printer": args.printer.name, "layer_height": pwsz.LH, "layers": ref.n,
               "layer_table": settings_rule(ref), "compensation": comp or "fitted per part",
               "parts": parts, "cosmetic_faces": cosmetic, "objects_left_out": unidentified}
    (args.out / "profile.json").write_text(json.dumps(profile, indent=1))
    log(f"{args.out / 'profile.json'}: {len(parts)} parts, {len(unidentified)} objects on the plate matched no STL and are left out")


if __name__ == "__main__":
    main()
