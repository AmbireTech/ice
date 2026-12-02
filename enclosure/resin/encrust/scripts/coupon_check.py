#!/usr/bin/env python3
"""Measure the calibration coupon's two bars in a plate's layers (reference-container file, our frame).
  coupon_check.py FILE.pwsz   -> bar sizes in mm at three layers, the coupon's top layer"""
import sys, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT.parent / "slicer")); import pwsz
pwsz.use_printer(ROOT.parent / "slicer/printers/anycubic_photon_mono_m7_pro.json", 0.1)
f = pwsz.Pwsz(sys.argv[1]); PX, PY = pwsz.PX, pwsz.PY
boxes = {"bar along y (nominal 14 x 100 mm at x 1-15, y 25-125)": (0.0, 20.0, 18.0, 126.4), "bar along x (nominal 100 x 14 mm at x 25-125, y 1-15)": (20.0, 0.0, 128.0, 18.0)}
for k in (0, 30, 69, 70):
    g = f.layer(k)
    for nm, (x0, y0, x1, y1) in boxes.items():
        sub = g[int(y0 / PY):int(y1 / PY), int(x0 / PX):int(x1 / PX)]; ys, xs = np.nonzero(sub)
        if len(xs) == 0: print(f"layer {k}: {nm}: empty"); continue
        w, h = (xs.max() - xs.min() + 1) * PX, (ys.max() - ys.min() + 1) * PY
        print(f"layer {k}: {nm}: {w:.3f} x {h:.3f} mm, area {sub.sum() * PX * PY:.1f} mm2, corner at {x0 + xs.min() * PX:.3f}, {y0 + ys.min() * PY:.3f}")
