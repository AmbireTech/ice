#!/usr/bin/env python3
"""From an Encrust run's contacts, the list to stand again without the ones on outward-leaning surfaces
(surface normal within 60 deg of the half's cosmetic direction), plus extra points.
  filter_contacts.py RUN_DIR PROFILE_DIR OUT.json [EXTRA.json]
OUT.json: {"shell": [[x,y,z],..], "bezel": [..], "dropped": {...}} in plate mm, for --support-at ... --support-only-at."""
import json, os, sys
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT.parent / "slicer")); import pwsz
run, prof, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
extra = json.loads(Path(sys.argv[4]).read_text()) if len(sys.argv) > 4 else {}
p = json.loads((prof / "profile.json").read_text()); res = {"dropped": {}}
for nm, pp in p["parts"].items():
    r = json.loads((run / f"{nm}.json").read_text()); pts = np.array(r.get("models", [r])[0]["supports"]["contacts_at_mm"])
    mesh = trimesh.load(prof / pp["reference_stl"]); c = np.array(p["cosmetic_faces"][nm], float)
    pm = pwsz.to_model(pp["pose"], pts); _, _, tri = trimesh.proximity.closest_point(mesh, pm)
    lean = mesh.face_normals[tri] @ c > 0.5
    floor = os.environ.get("DROP_OUTER_BELOW")          # shell only: model z of the back's inner floor; contacts deeper than it and
    if floor and nm == "shell":                         # 2.2 mm in from the rim are on the outer side of the back
        b = mesh.bounds
        lean |= (pm[:, 2] < float(floor) - 0.15) & (pm[:, 0] > b[0, 0] + 2.2) & (pm[:, 0] < b[1, 0] - 2.2) & (pm[:, 1] > b[0, 1] + 2.2) & (pm[:, 1] < b[1, 1] - 2.2)
    res[nm] = pts[~lean].round(4).tolist() + extra.get(nm, [])
    res["dropped"][nm] = [{"plate": pts[i].round(2).tolist(), "model": pm[i].round(2).tolist()} for i in np.nonzero(lean)[0]]
    print(f"{nm}: {len(pts)} contacts, {int(lean.sum())} on outward-leaning surfaces dropped, {len(extra.get(nm, []))} extra -> {len(res[nm])}")
out.write_text(json.dumps(res))
