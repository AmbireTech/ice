#!/usr/bin/env python3
"""add_slab.py IN.pwsz OUT.pwsz [--layers 10] [--margin 1.0] [--layer-height 0.1] [--skip X0,Y0,X1,Y1 ...]: one solid base slab per piece on the plate.

--skip: a piece whose shadow's middle lies in this box (plate mm, the frame of the placed STLs) gets no slab:
a part that lies on the plate itself (a slab under its outline would fill its openings).

Each piece's slab is the convex hull of that piece's whole shadow on the plate (every layer overlaid) plus
MARGIN mm, drawn into the first LAYERS layers on top of what is there, bevelled like the feet (one layer
height narrower per layer toward the plate). So the plate holds each piece under its full outline, not only under
its supports: with no supports at the far end the peel on the upper layers levers on the foot's edge.
Prints, per piece, the foot area and the worst foot-edge load before and after (see load())."""
import json
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "slicer"))
import pwsz  # noqa: E402

Q = 4                                                   # work at 1/4 of the pixel grid


def load(foot, rows, px, py):
    """Worst pull at the foot's edge per unit of peel pressure: for a layer of area A whose centre is (dx, dy)
    off the foot's centre, A/Af + A*|dy|*cy/Iy + A*|dx|*cx/Ix (the foot as a rigid bonded section)."""
    ys, xs = np.nonzero(foot)
    af = len(ys) * px * py; fy, fx = ys.mean() * py, xs.mean() * px
    iy, ix = ((ys * py - fy) ** 2).sum() * px * py, ((xs * px - fx) ** 2).sum() * px * py
    cy, cx = max(ys.max() * py - fy, fy - ys.min() * py), max(xs.max() * px - fx, fx - xs.min() * px)
    worst = max((a / af + a * abs(y - fy) * cy / iy + a * abs(x - fx) * cx / ix, k) for k, a, x, y in rows)
    return af, worst


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    arg = lambda n, d: float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d  # noqa: E731
    nl, margin, lh = int(arg("--layers", 10)), arg("--margin", 1.0), arg("--layer-height", 0.1)
    skips = [tuple(map(float, sys.argv[i + 1].split(","))) for i, a in enumerate(sys.argv) if a == "--skip"]
    skipped = []
    pwsz.use_printer(HERE.parents[2] / "slicer/printers/anycubic_photon_mono_m7_pro.json", lh)
    px, py = pwsz.PX * Q, pwsz.PY * Q
    z = zipfile.ZipFile(src); names = pwsz.layer_names(z)
    template = {n: z.read(n) for n in z.namelist() if not n.startswith("layer_images/")}
    small = lambda f: cv2.resize(f, (pwsz.RES_X // Q, pwsz.RES_Y // Q), interpolation=cv2.INTER_AREA) > 0  # noqa: E731
    stack = {k: small(pwsz.unrle(z.read(names[k]))) for k in list(range(0, nl)) + list(range(nl, len(names), 5))}
    shadow = np.any([stack[k] for k in stack], 0)
    n, lab = cv2.connectedComponents(shadow.astype(np.uint8), 8)
    slabs = []
    for c in range(1, n):
        piece = lab == c
        if piece.sum() * px * py < 50:
            continue
        my, mx = (v.mean() for v in np.nonzero(piece))
        if any(x0 <= mx * px <= x1 and y0 <= my * py <= y1 for x0, y0, x1, y1 in skips):
            skipped.append((mx * px, my * py, piece.sum() * px * py))
            continue
        hull = cv2.convexHull(np.argwhere(piece)[:, ::-1].astype(np.int32))
        m = np.zeros(shadow.shape, np.uint8); cv2.fillConvexPoly(m, hull, 1)
        r = margin
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(round(r / px)) + 1, 2 * int(round(r / py)) + 1)))
        ys, xs = np.nonzero(piece)
        rows = [(k, s.sum() * px * py, np.nonzero(s)[1].mean() * px, np.nonzero(s)[0].mean() * py)
                for k in sorted(stack) if k >= nl for s in [stack[k] & piece] if s.any()]
        af0, w0 = load(stack[0] & piece, rows, px, py)
        slabs.append((m, piece, rows, af0, w0, xs.mean() * px, ys.mean() * py))
    blobs, areas = [], []
    for k, name in enumerate(names):
        raw = z.read(name); f = pwsz.unrle(raw)
        if k < nl:
            for m, *_ in slabs:
                inset = (nl - 1 - k) * lh                                  # the bevel: narrower toward the plate
                e = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(round(inset / px)) + 1, 2 * int(round(inset / py)) + 1))) if inset >= px else m
                f |= cv2.resize(e, (pwsz.RES_X, pwsz.RES_Y), interpolation=cv2.INTER_NEAREST)
            raw = pwsz.rle(f)
            if k == 0:
                first = small(f)
        blobs.append(raw); areas.append(float(np.float32(int(f.sum()) * pwsz.PX * pwsz.PY)))
    info = pwsz.write_pwsz(dst, template, blobs, areas, json.loads(template["layers_controller.conf"]))
    print(f"{dst.name}: slab in layers 0-{nl - 1}; first layer {areas[0]:.0f} mm2, largest of the slab's layers {max(areas[:nl]):.0f} mm2, {info['volume']:.1f} ml")
    for sx, sy, sa in skipped:
        print(f"  piece at x {sx:.0f}, y {sy:.0f} mm ({sa:.0f} mm2 of shadow): on the plate itself, no slab")
    if len(skipped) < len(skips):
        raise SystemExit(f"{len(skips)} --skip boxes, {len(skipped)} pieces found in them")
    for m, piece, rows, af0, w0, cx, cy in slabs:
        af1, w1 = load(first & (m > 0), rows, px, py)
        print(f"  piece at x {cx * 1:.0f}, y {cy:.0f} mm: foot {af0:.0f} -> {af1:.0f} mm2; worst foot-edge load {w0[0]:.2f} (layer {w0[1]}) -> {w1[0]:.2f} (layer {w1[1]}) x peel pressure")


if __name__ == "__main__":
    main()
