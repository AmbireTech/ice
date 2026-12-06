#!/usr/bin/env python3
"""flat_inputs.py SRC_INPUTS OUTDIR [--gap 12] [--turn]: each half lying flat with its outside face on the build
plate (lowest point at 0, no supports under it), long axis along the plate's y, bezel left and shell right.
With --turn the long axis lies along the plate's x and the halves sit one above the other in y (bezel at low y).

The bezel is turned over (180 deg about its long axis); the shell lies as modelled. The compensation of
SRC_INPUTS stays. Writes OUTDIR/{shell,bezel}_placed.stl and OUTDIR/profile/ like roll_inputs.py."""
import json, os, sys
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]          # enclosure/resin
sys.path.insert(0, str(ROOT.parent / "slicer"))
import pwsz


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    gap = float(sys.argv[sys.argv.index("--gap") + 1]) if "--gap" in sys.argv else 12.0
    sp = src / "profile"; p = json.loads((sp / "profile.json").read_text())
    pwsz.use_printer(ROOT.parent / "slicer/printers" / p["printer"], p["layer_height"])
    pd = out / "profile"; (pd / "reference_check").mkdir(parents=True, exist_ok=True)
    plate_x, plate_y = pwsz.RES_X * pwsz.PX, pwsz.RES_Y * pwsz.PY
    R = {"bezel": np.diag([-1.0, 1.0, -1.0]), "shell": np.eye(3)}       # the outside face down
    side = {"bezel": -1, "shell": 1}
    turn = "--turn" in sys.argv; ax = 1 if turn else 0                  # the axis the two halves are spread along
    if turn:
        R = {k: np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]) @ v for k, v in R.items()}
    for nm, pp in p["parts"].items():
        ref = trimesh.load(sp / pp["reference_stl"]); pose = json.loads(json.dumps(pp["pose"]))
        pose["R"] = R[nm].tolist(); pose["t"] = [0.0, 0.0, 0.0]
        lo, hi = pwsz.placed(ref, pose).bounds
        c = [plate_x / 2, plate_y / 2]; c[ax] += side[nm] * (gap / 2 + (hi[ax] - lo[ax]) / 2)
        pose["t"] = [c[0] - (lo[0] + hi[0]) / 2, c[1] - (lo[1] + hi[1]) / 2, -lo[2]]
        m = pwsz.placed(ref, pose); m.export(out / f"{nm}_placed.stl"); ref.export(pd / pp["reference_stl"])
        lo, hi = m.bounds; pad = gap / 2 - 0.5
        pp.update(pose=pose, region="region_all.npy", placed_bounds=m.bounds.tolist(),
                  window=[int((lo[0] - pad) / pwsz.PX), int((lo[1] - pad) / pwsz.PY), int((hi[0] + pad) / pwsz.PX), int((hi[1] + pad) / pwsz.PY)])
        print(f"{nm}: placed bounds {m.bounds.round(2).tolist()}")
    (pd / "profile.json").write_text(json.dumps(p))
    np.save(pd / "region_all.npy", np.zeros((1264, 2236), np.uint8))
    if not (pd / "template").exists():
        os.symlink((sp / "template").resolve(), pd / "template")


if __name__ == "__main__":
    main()
