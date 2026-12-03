#!/usr/bin/env python3
"""Support points for a plate held only at its bottom end: a stage's standing points below KEEP_BELOW mm, plus a
grid on the downward-looking, non-cosmetic surface below DENSE_BELOW mm wherever no point is within SPACING mm.
  bottom_points.py STAGE_DIR INPUTS_DIR PROFILE_DIR OUT.json [--keep-below 40] [--dense-below 25] [--spacing 2.5]
                   [--mid-below 60 --mid-spacing 6]   (a sparser grid from DENSE_BELOW up to MID_BELOW)
Heights are plate mm (the part's lowest point is at about 5). OUT.json: {"shell": [[x,y,z],..], "bezel": [..]}."""
import json, sys
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT.parent / "slicer")); import pwsz


def arg(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def main():
    stage, inputs, prof, out = (Path(a) for a in sys.argv[1:5])
    keep, dense, gap = arg("--keep-below", 40.0), arg("--dense-below", 25.0), arg("--spacing", 2.5)
    bands = [(0.0, dense, gap)]
    if "--mid-below" in sys.argv:                                       # a sparser grid above the bottom band
        bands.append((dense, arg("--mid-below", 60.0), arg("--mid-spacing", 6.0)))
    p = json.loads((prof / "profile.json").read_text()); res = {}
    for nm, pp in p["parts"].items():
        sp = stage / f"{nm}.points.json"                                # STAGE_DIR "-": no earlier points
        old = np.array(json.loads(sp.read_text())["points"]) if sp.exists() else np.zeros((0, 3))
        kept = old[old[:, 2] < keep]
        mesh = trimesh.load(inputs / f"{nm}_placed.stl")
        ref = trimesh.load(prof / pp["reference_stl"]); c = np.array(p["cosmetic_faces"][nm], float)
        np.random.seed(1); s0, f = trimesh.sample.sample_surface(mesh, 600000)
        s0 = s0[mesh.face_normals[f][:, 2] < -0.2]                      # looks down
        _, _, tri = trimesh.proximity.closest_point(ref, pwsz.to_model(pp["pose"], s0))
        s0 = s0[ref.face_normals[tri] @ c <= 0.5]                       # not on the cosmetic side
        s0 = s0[np.argsort(s0[:, 2])]                                   # lowest first
        pts = list(kept); added = []
        for lo, hi, gap in bands:
            cell = {}
            for q in pts:
                cell.setdefault(tuple((np.asarray(q) // gap).astype(int)), []).append(np.asarray(q))
            n0 = len(pts)
            for q in s0[(s0[:, 2] >= lo) & (s0[:, 2] < hi)]:
                k = tuple((q // gap).astype(int))
                if not any(np.linalg.norm(q - r) < gap for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                           for r in cell.get((k[0] + dx, k[1] + dy, k[2] + dz), ())):
                    cell.setdefault(k, []).append(q); pts.append(q)
            added.append(f"{len(pts) - n0} added {lo:g}-{hi:g} mm at {gap:g} mm spacing")
        res[nm] = np.array(pts).round(4).tolist()
        print(f"{nm}: {len(old)} points before; {len(kept)} kept below {keep:g} mm, {len(old) - len(kept)} above it dropped; "
              f"{'; '.join(added)} -> {len(pts)}")
    out.write_text(json.dumps(res))


if __name__ == "__main__":
    main()
