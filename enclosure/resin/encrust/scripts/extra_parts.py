#!/usr/bin/env python3
"""extra_parts.py SPEC.json OUTDIR: the small parts that share a plate with the two halves (the pack's tray, its
cover, the joystick's caps), placed in the halves' frame (plate mm, as corner_inputs.py writes them) with the
same compensation, and the support points of those that stand on a corner.

SPEC.json: {"compensation": [sx, sy, sz], "parts": {name: {"stl": path, "at": [x, y], ...}}}; "at" is where
the middle of the part's shadow goes. Per part, one of:
  "flat": "down" | "up"     lying on the plate, no supports: the model's -z face ("down") or its +z face ("up",
                            turned over about x) on the plate
  "corner": [roll, lean]    as corner_inputs.py: rolled about the model's z, its long axis raised lean deg off
                            the plate (under 90 the +z side looks up, over 90 down), lowest point at "low" (5.0)
A corner part's support points are corner_points.py's three kinds (start, stub, brace), with the part's own
rules: "keep_off": [[x0, y0, z0, x1, y1, z1], ...] model boxes no stub or brace point may touch (fits),
"brace_z": [z0, z1] the band of model z braces go in, "brace" their spacing, "no_start": boxes whose mid-air
starts are left without a support (a feature that joins the body within a few layers), "extra": model points
to stand a support on as well (braces on a face the rules above do not reach), "stub": the cluster's reach.
Writes OUTDIR/NAME_placed.stl, OUTDIR/poses.json, OUTDIR/points.json."""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import ConvexHull

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parent / "slicer"))
import pwsz  # noqa: E402


def spaced(pts, gap, have=()):
    out = list(have)
    for q in pts:
        if all(np.linalg.norm(q - r) >= gap for r in out):
            out.append(q)
    return out[len(have):]


def inside(boxes, pts):
    pts = np.atleast_2d(pts)
    hit = np.zeros(len(pts), bool)
    for b in boxes:
        lo, hi = np.minimum(b[:3], b[3:]), np.maximum(b[:3], b[3:])
        hit |= np.all((pts >= lo) & (pts <= hi), axis=1)
    return hit


def main():
    spec, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    comp = spec["compensation"]
    poses, points = {}, {}
    for nm, p in spec["parts"].items():
        ref = trimesh.load(p["stl"])
        if "flat" in p:
            r = np.eye(3) if p["flat"] == "down" else np.diag([1.0, -1.0, -1.0])
            low = 0.0
        else:
            roll, lean = np.radians(p["corner"])
            rz = np.array([[np.cos(roll), -np.sin(roll), 0], [np.sin(roll), np.cos(roll), 0], [0, 0, 1]])
            rx = np.array([[1, 0, 0], [0, np.cos(lean), -np.sin(lean)], [0, np.sin(lean), np.cos(lean)]])
            r, low = rx @ rz, float(p.get("low", 5.0))
        pose = {"R": r.tolist(), "S": comp, "t": [0.0, 0.0, 0.0], "c0": ref.bounds.mean(0).tolist()}
        lo, hi = pwsz.placed(ref, pose).bounds
        pose["t"] = [p["at"][0] - (lo[0] + hi[0]) / 2, p["at"][1] - (lo[1] + hi[1]) / 2, low - lo[2]]
        m = pwsz.placed(ref, pose)
        m.export(out / f"{nm}_placed.stl")
        poses[nm] = dict(pose, placed_bounds=m.bounds.tolist())
        print(f"{nm}: {'flat ' + p['flat'] if 'flat' in p else 'corner %g, %g' % tuple(p['corner'])}: placed bounds {m.bounds.round(2).tolist()}")
        if "flat" in p:
            continue
        m.merge_vertices()
        V, nb = m.vertices, m.vertex_neighbors
        mins = [V[i] for i in sorted(range(len(V)), key=lambda i: V[i][2]) if all(V[j][2] > V[i][2] + 1e-6 for j in nb[i])]
        # a lowest vertex with the part itself just under it is the bottom of a pit that looks up, not a start
        mins = [q for q, pit in zip(mins, m.contains(np.array(mins) - [0, 0, 0.03])) if not pit]
        starts = spaced(mins, 1.5)
        skip = inside(p.get("no_start", []), pwsz.to_model(pose, np.array(starts)))
        left = [q for q, s in zip(starts, skip) if s]
        starts = [q for q, s in zip(starts, skip) if not s]
        np.random.seed(1)
        s, f = trimesh.sample.sample_surface(m, 200000)
        n = m.face_normals[f]
        sm = pwsz.to_model(pose, s)
        hull = ConvexHull(ref.vertices[:, :2])
        edge = (hull.equations[:, :2] @ sm[:, :2].T + hull.equations[:, 2:3]).max(0) > -0.6      # on the outer outline
        ok = (n[:, 2] < -0.35) & ~inside(p.get("keep_off", []), sm)
        lowest = V[:, 2].min()
        stub = float(p.get("stub", 4.0))
        near = ok & (np.linalg.norm(s - mins[0], axis=1) < stub)
        st = spaced(s[near][np.argsort(s[near][:, 2])], 1.2, starts)
        bz = p.get("brace_z")
        br = []
        if bz:
            wall = ok & edge & (sm[:, 2] > bz[0]) & (sm[:, 2] < bz[1]) & (s[:, 2] > lowest + stub)
            br = spaced(s[wall][np.argsort(s[wall][:, 2])], float(p.get("brace", 9.0)), starts + st)
        extra = [q for q in pwsz.to_plate(pose, np.array(p["extra"]))] if p.get("extra") else []
        points[nm] = np.array(starts + st + br + extra).round(4).tolist()
        print(f"  {len(starts)} starts (at " + ", ".join(f"{q[2] - lowest:.0f}" for q in starts) + f" mm up), {len(st)} stub, {len(br)} brace, {len(extra)} given -> {len(points[nm])}"
              + (f"; {len(left)} start(s) left without a support, at model " + ", ".join(str(pwsz.to_model(pose, q)[0].round(1).tolist()) for q in left) if left else ""))
    (out / "poses.json").write_text(json.dumps(poses, indent=1))
    (out / "points.json").write_text(json.dumps(points))


if __name__ == "__main__":
    pwsz.use_printer(ROOT.parent / "slicer/printers/anycubic_photon_mono_m7_pro.json", 0.1)
    main()
