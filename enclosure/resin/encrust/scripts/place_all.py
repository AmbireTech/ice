#!/usr/bin/env python3
"""Stand exactly a list of points on one half with Encrust (--support-only-at) and nudge the ones it reports as
head-blocked along x until they stand (or give up after the offsets below). 'no-ground' points are dropped and listed.
  place_all.py PART.stl SUPPORTS.toml POINTS.json PARTNAME OUT.encrust  -> OUT.encrust, OUT.json (Encrust's report), OUT.points.json"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]                       # enclosure/resin
ENCRUST = os.environ.get("ENCRUST", str(Path.home() / "src/slicer-eval/Encrust/target/release/encrust"))
PRINTER = os.environ.get("ENCRUST_PRINTER", "anycubic-photon-mono-m7-pro")
MATERIAL = os.environ.get("ENCRUST_MATERIAL", str(R / "encrust/resin_print11.toml"))
ENCRUST_HOME = os.environ.get("ENCRUST_HOME", str(Path.home() / "src/slicer-eval/encrust-home"))
stl, sup, pj, name, out = sys.argv[1:6]; out = Path(out)
pts = [list(map(float, p)) for p in json.loads(Path(pj).read_text())[name]]
env = dict(os.environ, HOME=ENCRUST_HOME)
def run(points):
    cmd = [ENCRUST, "estimate", stl, "--printer", PRINTER, "--material", MATERIAL,
           "--no-progress", "--json", "--support-profile", sup, *[f"--support-at={p[0]:.4f},{p[1]:.4f},{p[2]:.4f}" for p in points], "--support-only-at", "--project-out", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if r.returncode: raise SystemExit(r.stderr[-600:])
    return cmd, json.loads(r.stdout)
log = {"dropped_no_ground": [], "nudged": [], "left_blocked": []}
offsets = [0.3, -0.3, 0.6, -0.6, 0.9, -0.9]
cmd, rep = run(pts)
for attempt in range(len(offsets) + 2):
    s = rep["models"][0]["supports"]; why = s["no_room_why"]; at = np.array(s["no_room_at_mm"]).reshape(-1, 3)
    if not len(why): break
    P = np.array(pts); changed = False
    for w, a in zip(why, at):
        i = int(np.linalg.norm(P - a, axis=1).argmin())
        if w == "no-ground":
            log["dropped_no_ground"].append([round(v, 2) for v in pts[i]]); pts[i] = None; changed = True
        else:
            tried = next((n for n in log["nudged"] if n["now_index"] == i), None)
            if tried is None: tried = {"from": [round(v, 2) for v in pts[i]], "now_index": i, "k": 0, "orig": list(pts[i])}; log["nudged"].append(tried)
            if tried["k"] >= len(offsets):
                log["left_blocked"].append(tried["from"]); pts[i] = None; changed = True
            else:
                pts[i] = [tried["orig"][0] + offsets[tried["k"]], tried["orig"][1], tried["orig"][2]]; tried["k"] += 1; changed = True
        P = np.array([q if q is not None else [1e9, 1e9, 1e9] for q in pts])
    keep = [q for q in pts if q is not None]
    for n in log["nudged"]:                                    # indices shift when points are dropped
        n["now_index"] = next((j for j, q in enumerate(keep) if pts[n["now_index"]] is not None and q == pts[n["now_index"]]), -1) if n["now_index"] < len(pts) else -1
    pts = keep
    if not changed: break
    cmd, rep = run(pts)
s = rep["models"][0]["supports"]
for n in log["nudged"]:
    n.pop("orig", None); n["dx_mm"] = offsets[n.pop("k") - 1]; n.pop("now_index", None)
Path(str(out).replace(".encrust", ".json")).write_text(json.dumps(rep)); Path(str(out).replace(".encrust", ".points.json")).write_text(json.dumps({"points": pts, **log}))
Path(str(out).replace(".encrust", ".command.txt")).write_text(" ".join(cmd) + "\n")
print(f"{name}: asked {len(json.loads(Path(pj).read_text())[name])}, standing list {len(pts)}; contacts {s['contacts']}, unplaced now {s['no_room_why']}; dropped (no ground) {log['dropped_no_ground']}; nudged {[(n['from'], n['dx_mm']) for n in log['nudged']]}; left blocked {log['left_blocked']}")
