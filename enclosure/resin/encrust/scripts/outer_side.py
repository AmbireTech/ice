#!/usr/bin/env python3
"""Shell contacts on the outer side of the back (model z below the inner floor -3.69, 2.2 mm in from the rim).
  outer_side.py LABEL=RUN_DIR:PROFILE_DIR:STAGE ...   (RUN_DIR 'reference' uses print 11's contacts)"""
import json, sys
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT.parent / "slicer")); import pwsz
ref = json.loads((ROOT / "profiles/print11/profile.json").read_text())
for a in sys.argv[1:]:
    label, rest = a.split("=", 1); run, prof, stage = (rest.split(":") + ["", ""])[:3]
    if run == "reference":
        pts = np.array([c["at"] for c in ref["parts"]["shell"]["contacts"]]); pose = ref["parts"]["shell"]["pose"]; mesh = trimesh.load(ROOT / "profiles/print11/reference_shell.stl")
    else:
        p = json.loads((Path(prof) / "profile.json").read_text())["parts"]["shell"]; pose = p["pose"]; mesh = trimesh.load(Path(prof) / "reference_shell.stl")
        pts = np.array(json.loads((Path(run) / stage / "shell.json").read_text())["models"][0]["supports"]["contacts_at_mm"])
    pm = pwsz.to_model(pose, pts); b = mesh.bounds; pl = pwsz.placed(mesh, pose)
    _, _, tri = trimesh.proximity.closest_point(mesh, pm); n = mesh.face_normals[tri]; nz = pl.face_normals[tri][:, 2]
    sel = (pm[:, 2] < -3.69 - 0.15) & (pm[:, 0] > b[0, 0] + 2.2) & (pm[:, 0] < b[1, 0] - 2.2) & (pm[:, 1] > b[0, 1] + 2.2) & (pm[:, 1] < b[1, 1] - 2.2)
    print(f"{label}: {int(sel.sum())} of {len(pts)} shell contacts on the outer side of the back")
    for i in np.nonzero(sel)[0]:
        print(f"    model x {pm[i,0]:.2f} y {pm[i,1]:.2f} z {pm[i,2]:.2f} ({pm[i,2] - b[0,2]:.2f} mm under the outer plane), wall normal {n[i].round(2).tolist()}, facing {'down' if nz[i] < 0 else 'up'} {np.degrees(np.arcsin(abs(nz[i]))):.0f} deg from vertical in the print pose")
