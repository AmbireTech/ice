#!/usr/bin/env python3
"""roll_inputs.py SRC_INPUTS OUTDIR --roll DEG: the inputs of place_inputs.py with each half rolled DEG about
its face's normal, so a corner is lowest and the opposite corner highest (the end wall and one side wall then
overhang at a self-supporting slope instead of the end wall lying near flat at the top).

The lean of the face, the compensation and the lowest point's height stay as in SRC_INPUTS; the halves are
re-centred side by side on the plate (bezel left, shell right). Writes OUTDIR/{shell,bezel}_placed.stl and
OUTDIR/profile/ (new poses and windows; its reference_check starts empty, so the checker's "reference" column
is print 11's file measured under the new pose and means nothing)."""
import json, os, sys
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]          # enclosure/resin
sys.path.insert(0, str(ROOT.parent / "slicer"))
import pwsz


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2]); roll = np.radians(float(sys.argv[sys.argv.index("--roll") + 1]))
    sp = src / "profile"; p = json.loads((sp / "profile.json").read_text())
    pwsz.use_printer(ROOT.parent / "slicer/printers" / p["printer"], p["layer_height"])
    pd = out / "profile"; (pd / "reference_check").mkdir(parents=True, exist_ok=True)
    rz = np.array([[np.cos(roll), -np.sin(roll), 0], [np.sin(roll), np.cos(roll), 0], [0, 0, 1]])
    plate_x, plate_y = pwsz.RES_X * pwsz.PX, pwsz.RES_Y * pwsz.PY; mid = plate_x / 2
    for nm, pp in p["parts"].items():
        ref = trimesh.load(sp / pp["reference_stl"]); pose = json.loads(json.dumps(pp["pose"]))
        low = pwsz.placed(ref, pose).bounds[0][2]
        pose["R"] = (np.array(pose["R"]) @ rz).tolist()
        lo, hi = pwsz.placed(ref, pose).bounds
        cx = mid * (1.5 if nm == "shell" else 0.5)
        pose["t"] = (np.array(pose["t"]) + [cx - (lo[0] + hi[0]) / 2, plate_y / 2 - (lo[1] + hi[1]) / 2, low - lo[2]]).tolist()
        m = pwsz.placed(ref, pose); m.export(out / f"{nm}_placed.stl"); ref.export(pd / pp["reference_stl"])
        lo, hi = m.bounds; pad = 14.0
        x0, x1 = (max(lo[0] - pad, mid), hi[0] + pad) if nm == "shell" else (lo[0] - pad, min(hi[0] + pad, mid))
        pp.update(pose=pose, region="region_all.npy", placed_bounds=m.bounds.tolist(),
                  window=[max(int(x0 / pwsz.PX), 0), max(int((lo[1] - pad) / pwsz.PY), 0), min(int(x1 / pwsz.PX), pwsz.RES_X), min(int((hi[1] + pad) / pwsz.PY), pwsz.RES_Y)])
        print(f"{nm}: placed bounds {m.bounds.round(2).tolist()}, lowest point {lo[2]:.3f} mm")
    (pd / "profile.json").write_text(json.dumps(p))
    np.save(pd / "region_all.npy", np.zeros((1264, 2236), np.uint8))
    if not (pd / "template").exists():
        os.symlink((sp / "template").resolve(), pd / "template")


if __name__ == "__main__":
    main()
