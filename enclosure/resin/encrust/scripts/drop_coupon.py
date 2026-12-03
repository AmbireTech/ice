#!/usr/bin/env python3
"""drop_coupon.py IN.pwsz OUT.pwsz: the same plate without the calibration coupon.

The coupon is the two flat bars along the plate's west and south edges; every other pixel is kept
as it is. Areas, volumes and the print info are recomputed; the file is written by partslice's
writer (CHITUBOX's member order, key order and zip headers).
"""
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "slicer"))
import pwsz  # noqa: E402

BARS_MM = ((24.0, 0.0, 126.0, 16.0), (0.0, 24.0, 16.0, 126.48))      # x0, y0, x1, y1 on the plate


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    pwsz.use_printer(HERE.parents[2] / "slicer/printers/anycubic_photon_mono_m7_pro.json", 0.1)
    z = zipfile.ZipFile(src)
    names = pwsz.layer_names(z)
    template = {n: z.read(n) for n in z.namelist() if not n.startswith("layer_images/")}
    boxes = [(int(x0 / pwsz.PX), int(y0 / pwsz.PY), int(np.ceil(x1 / pwsz.PX)), int(np.ceil(y1 / pwsz.PY)))
             for x0, y0, x1, y1 in BARS_MM]
    blobs, areas, removed, last = [], [], 0, -1
    for k, n in enumerate(names):
        raw = z.read(n)
        f = pwsz.unrle(raw)
        cut = 0
        for x0, y0, x1, y1 in boxes:
            cut += int(f[y0:y1, x0:x1].sum())
            f[y0:y1, x0:x1] = 0
        if cut:
            removed, last, raw = removed + cut, k, pwsz.rle(f)
        blobs.append(raw)
        areas.append(float(np.float32(int(f.sum()) * pwsz.PX * pwsz.PY)))
    if removed == 0:
        raise SystemExit(f"{src.name}: nothing found where the coupon should be")
    ctl = json.loads(template["layers_controller.conf"])
    info = pwsz.write_pwsz(dst, template, blobs, areas, ctl)
    print(f"{dst.name}: coupon removed from layers 0-{last} ({removed * pwsz.PX * pwsz.PY * 0.1 / 1000:.2f} ml); "
          f"first layer {areas[0]:.1f} mm2, {len(names)} layers, {info['volume']:.2f} ml")


if __name__ == "__main__":
    main()
