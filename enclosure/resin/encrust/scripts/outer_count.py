#!/usr/bin/env python3
"""Count contacts on outward-leaning surfaces of each half (surface normal within 60 deg of the cosmetic
direction), and those in the screw counterbores / holes open to the outer face, for Encrust runs and the reference.
  outer_count.py PROFILE_DIR RUN_DIR [RUN_DIR ...]   (RUN_DIR 'reference' = the print 11 profile's contacts)"""
import json, sys
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT.parent / "slicer")); import pwsz
prof = Path(sys.argv[1]); p = json.loads((prof / "profile.json").read_text())
ref = json.loads((ROOT / "profiles/print11/profile.json").read_text())
for run in sys.argv[2:]:
    for nm, pp in p["parts"].items():
        if run == "reference":
            pts = np.array([c["at"] for c in ref["parts"][nm]["contacts"]]); pose = ref["parts"][nm]["pose"]; mesh = trimesh.load(ROOT / "profiles/print11" / ref["parts"][nm]["reference_stl"])
        else:
            r = json.loads((Path(run) / f"{nm}.json").read_text()); pts = np.array(r.get("models", [r])[0]["supports"]["contacts_at_mm"]); pose = pp["pose"]; mesh = trimesh.load(prof / pp["reference_stl"])
        c = np.array(p["cosmetic_faces"][nm], float); pm = pwsz.to_model(pose, pts)
        far = (mesh.vertices @ c).max(); d = far - pm @ c
        _, dist, tri = trimesh.proximity.closest_point(mesh, pm); out = mesh.face_normals[tri] @ c
        lean = out > 0.5
        print(f"{Path(run).name:10s} {nm}: {len(pts)} contacts; on surfaces leaning outward (normal within 60 deg of the cosmetic direction): {int(lean.sum())}; of those within 0.3 mm of the outer plane: {int((lean & (d < 0.3)).sum())}")
        for i in np.nonzero(lean)[0]:
            print(f"      model x {pm[i,0]:.1f} y {pm[i,1]:.1f}, {d[i]:.2f} mm below the outer plane, normal.outward {out[i]:.2f}")
