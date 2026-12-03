#!/usr/bin/env python3
"""Side view (projection along y through one row of feet) of the first 3 mm of a plate, true proportions.
  feet_side.py FILE.pwsz OUT.png "TITLE" x0 x1 y0 y1   (plate mm: the strip to look through)"""
import sys, numpy as np, cv2
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT.parent / "slicer")); import pwsz
pwsz.use_printer(ROOT.parent / "slicer/printers/anycubic_photon_mono_m7_pro.json", 0.1)
f = pwsz.Pwsz(sys.argv[1]); out, title = sys.argv[2], sys.argv[3]; x0, x1, y0, y1 = map(float, sys.argv[4:8]); PX, PY = pwsz.PX, pwsz.PY
nl, sc = 30, 6                                         # 0.1 mm layer = 6 px tall; 1 px across = 0.0168 mm: 59.5 px/mm both ways
rows = [f.layer(k)[int(y0 / PY):int(y1 / PY), int(x0 / PX):int(x1 / PX)].any(axis=0) for k in range(nl)]
img = np.full((nl * sc + 60, len(rows[0]), 3), 24, np.uint8)
for k, r in enumerate(rows):
    y = img.shape[0] - 30 - (k + 1) * sc
    img[y:y + sc, r] = (176, 198, 220)
cv2.line(img, (0, img.shape[0] - 30), (img.shape[1], img.shape[0] - 30), (90, 90, 90), 1)
for mm in range(0, int(x1 - x0) + 1, 5):
    x = int(mm / PX); cv2.line(img, (x, img.shape[0] - 30), (x, img.shape[0] - 22), (150, 150, 150), 1); cv2.putText(img, f"{mm}", (x + 3, img.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (170, 170, 170), 1)
cv2.putText(img, title + "  (plate at the line, ticks every 5 mm, 3 mm tall)", (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (240, 240, 240), 1)
cv2.imwrite(out, img); print(out, img.shape)
