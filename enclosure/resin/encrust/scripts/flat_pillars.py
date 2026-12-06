#!/usr/bin/env python3
"""flat_pillars.py IN.pwsz OUT.pwsz [--spacing 3.0] [--radius 0.4] [--tip 0.2] [--layer-height 0.1]

For a part lying on the build plate: straight pillars from the plate under every roof that begins in mid-air
(a layer's lit area more than 0.3 mm from anything lit in the layer below), on a SPACING mm grid, plus one under
the middle of each such area the grid misses. A pillar is RADIUS thick and narrows to TIP over its last three
layers. It stands only where every layer below it is empty; roofs that no pillar can reach are listed."""
import json, sys, zipfile
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "slicer"))
import pwsz  # noqa: E402
Q = 4


def add_pillars(full, PX, PY, gap, rad, tip, lh, val=1):
    """Draws the pillars into FULL (a list of layer images, pixel size PX x PY mm) with value VAL.
    Returns the pillars (layer, x, y on the 1/Q grid) and the roofs none could reach."""
    px, py = PX * Q, PY * Q; H, W = full[0].shape
    small = [cv2.resize((f > 0).astype(np.uint8), (W // Q, H // Q), interpolation=cv2.INTER_AREA) > 0 for f in full]
    el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(round(r / px)) + 1, 2 * int(round(r / py)) + 1))  # noqa: E731
    below = small[0].copy()                                  # anything lit in any layer so far
    pillars, missed = [], []
    gx, gy = int(round(gap / px)), int(round(gap / py))
    for k in range(1, len(small)):
        new = small[k] & ~cv2.dilate(small[k - 1].astype(np.uint8), el(0.3)).astype(bool)
        if k >= 4 and new.any():
            clear = ~cv2.dilate(below.astype(np.uint8), el(rad + 0.3)).astype(bool)      # a pillar fits down to the plate
            n, lab = cv2.connectedComponents(new.astype(np.uint8), 8)
            dist = cv2.distanceTransform(new.astype(np.uint8), cv2.DIST_L2, 3) * px       # px is the finer of the two here
            for c in range(1, n):
                m = lab == c
                if dist[m].max() < 0.5:                      # a step narrower than about 1.3 mm carries itself
                    continue
                ys, xs = np.nonzero(m & clear & (dist >= min(0.5, rad)))
                pts = [(x, y) for x, y in zip(xs, ys) if x % gx == 0 and y % gy == 0]
                if not pts and len(xs):
                    i = int(dist[ys, xs].argmax()); pts = [(xs[i], ys[i])]
                a = m.sum() * px * py; cy, cx = np.argwhere(m).mean(0)
                if pts:
                    pillars += [(k, x, y) for x, y in pts]
                    print(f"  roof starting at layer {k} ({k * lh:.1f} mm), {a:.0f} mm2 at x {cx * px:.1f}, y {cy * py:.1f} mm: {len(pts)} pillars")
                else:
                    missed.append((k, a, cx * px, cy * py))
            for kk, x, y in pillars:                         # the new pillars are lit below from now on
                if kk == k:
                    cv2.circle(below.view(np.uint8), (int(x), int(y)), 0, 1, -1)
        below |= small[k]
    for k, x, y in pillars:
        for j in range(k):
            r = tip + (rad - tip) * min(k - 1 - j, 3) / 3
            cv2.ellipse(full[j], (int(x * Q + Q // 2), int(y * Q + Q // 2)), (max(int(round(r / PX)), 1), max(int(round(r / PY)), 1)), 0, 0, 360, val, -1)
    return pillars, missed


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    arg = lambda n, d: float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d  # noqa: E731
    gap, rad, tip, lh = arg("--spacing", 3.0), arg("--radius", 0.4), arg("--tip", 0.2), arg("--layer-height", 0.1)
    pwsz.use_printer(HERE.parents[2] / "slicer/printers/anycubic_photon_mono_m7_pro.json", lh)
    z = zipfile.ZipFile(src); names = pwsz.layer_names(z)
    template = {n: z.read(n) for n in z.namelist() if not n.startswith("layer_images/")}
    full = [pwsz.unrle(z.read(n)) for n in names]
    pillars, missed = add_pillars(full, pwsz.PX, pwsz.PY, gap, rad, tip, lh)
    blobs = [pwsz.rle(f) for f in full]
    areas = [float(np.float32(int(f.sum()) * pwsz.PX * pwsz.PY)) for f in full]
    info = pwsz.write_pwsz(dst, template, blobs, areas, json.loads(template["layers_controller.conf"]))
    print(f"{dst.name}: {len(pillars)} pillars; first layer {areas[0]:.0f} mm2, {info['volume']:.1f} ml")
    for k, a, x, y in missed:
        print(f"  NOT HELD: roof starting at layer {k} ({k * lh:.1f} mm), {a:.1f} mm2 at x {x:.1f}, y {y:.1f} mm (no clear way down to the plate)")


if __name__ == "__main__":
    main()
