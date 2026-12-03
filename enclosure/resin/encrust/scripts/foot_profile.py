#!/usr/bin/env python3
"""How a plate's feet change over the first layers: total cured area per layer of a half-plate window, and the
outline (x by y, mm) of the most isolated foot traced upward.
  foot_profile.py FILE.pwsz [x0 y0 x1 y1 mm window, default whole plate] [--layers 14]"""
import sys, numpy as np, cv2
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT.parent / "slicer")); import pwsz
pwsz.use_printer(ROOT.parent / "slicer/printers/anycubic_photon_mono_m7_pro.json", 0.1)
a = sys.argv[1:]; f = pwsz.Pwsz(a[0]); PX, PY = pwsz.PX, pwsz.PY; px = PX * PY
nl = int(a[a.index("--layers") + 1]) if "--layers" in a else 14
w = [float(v) for v in a[1:5]] if len(a) >= 5 and not a[1].startswith("--") else [0, 0, pwsz.RES_X * PX, pwsz.RES_Y * PY]
X0, Y0, X1, Y1 = int(w[0] / PX), int(w[1] / PY), int(w[2] / PX), int(w[3] / PY)
L = [f.layer(k)[Y0:Y1, X0:X1] for k in range(nl)]
print("area mm2 by layer:", [int(round(g.sum() * px)) for g in L])
# the union of the first layers splits into separate feet; take the smallest separate one (a single foot)
u = np.zeros_like(L[0])
for g in L[:11]: u |= g
n, lab, st, cen = cv2.connectedComponentsWithStats(u, connectivity=8)
c = [i for i in range(1, n) if st[i, 4] * px > 8]
if not c: raise SystemExit("no separate foot")
i = min(c, key=lambda i: st[i, 4]); bx, by, bw, bh = st[i, :4]
print(f"single foot (union of layers 0-10: {bw * PX:.2f} x {bh * PY:.2f} mm) by layer: width x depth mm, area mm2")
for k, g in enumerate(L):
    s = g[by:by + bh, bx:bx + bw] & (lab[by:by + bh, bx:bx + bw] == i)
    if not s.any(): print(f"  layer {k}: empty"); continue
    ys, xs = np.nonzero(s); print(f"  layer {k:2d}: {(xs.max() - xs.min() + 1) * PX:.2f} x {(ys.max() - ys.min() + 1) * PY:.2f}, {s.sum() * px:.1f}")
