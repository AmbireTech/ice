#!/usr/bin/env python3
"""corner_inputs.py SRC_INPUTS OUTDIR --bezel ROLL,LEAN --shell ROLL,LEAN [--low 5.0] [--gap 14]

Each half standing on one corner: rolled ROLL deg in the plane of its face (about the model's z), then its long
axis raised LEAN deg off the plate (about the plate's x; 90 = the face vertical, under 90 the model's +z side
looks up, over 90 it looks down). Lowest point at LOW mm, compensation as in SRC_INPUTS, bezel left, shell right.
Writes OUTDIR/{shell,bezel}_placed.stl and OUTDIR/profile/ like roll_inputs.py."""
import json, os, sys
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]          # enclosure/resin
sys.path.insert(0, str(ROOT.parent / "slicer"))
import pwsz


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    arg = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d  # noqa: E731
    low, gap = float(arg("--low", 5.0)), float(arg("--gap", 14.0))
    sp = src / "profile"; p = json.loads((sp / "profile.json").read_text())
    pwsz.use_printer(ROOT.parent / "slicer/printers" / p["printer"], p["layer_height"])
    pd = out / "profile"; (pd / "reference_check").mkdir(parents=True, exist_ok=True)
    plate_x, plate_y = pwsz.RES_X * pwsz.PX, pwsz.RES_Y * pwsz.PY
    side = {"bezel": -1, "shell": 1}
    for nm, pp in p["parts"].items():
        roll, lean = (np.radians(float(v)) for v in arg(f"--{nm}", "45,85").split(","))
        rz = np.array([[np.cos(roll), -np.sin(roll), 0], [np.sin(roll), np.cos(roll), 0], [0, 0, 1]])
        rx = np.array([[1, 0, 0], [0, np.cos(lean), -np.sin(lean)], [0, np.sin(lean), np.cos(lean)]])
        ref = trimesh.load(sp / pp["reference_stl"]); pose = json.loads(json.dumps(pp["pose"]))
        pose["R"] = (rx @ rz).tolist(); pose["t"] = [0.0, 0.0, 0.0]
        lo, hi = pwsz.placed(ref, pose).bounds; w = hi[0] - lo[0]
        cx = plate_x / 2 + side[nm] * (gap / 2 + w / 2)
        pose["t"] = [cx - (lo[0] + hi[0]) / 2, plate_y / 2 - (lo[1] + hi[1]) / 2, low - lo[2]]
        m = pwsz.placed(ref, pose); m.export(out / f"{nm}_placed.stl"); ref.export(pd / pp["reference_stl"])
        lo, hi = m.bounds; pad = gap / 2 - 0.5
        pp.update(pose=pose, region="region_all.npy", placed_bounds=m.bounds.tolist(),
                  window=[max(int((lo[0] - pad) / pwsz.PX), 0), max(int((lo[1] - 30) / pwsz.PY), 0), min(int((hi[0] + pad) / pwsz.PX), pwsz.RES_X), min(int((hi[1] + 30) / pwsz.PY), pwsz.RES_Y)])
        print(f"{nm}: roll {np.degrees(roll):g}, lean {np.degrees(lean):g}: placed bounds {m.bounds.round(2).tolist()}")
    (pd / "profile.json").write_text(json.dumps(p))
    np.save(pd / "region_all.npy", np.zeros((1264, 2236), np.uint8))
    if not (pd / "template").exists():
        os.symlink((sp / "template").resolve(), pd / "template")


if __name__ == "__main__":
    main()
