#!/usr/bin/env python3
"""corner_block.py IN.pwsz PROFILE_DIR OUT.pwsz [--height 3.0] [--layer-height 0.1]: a solid pedestal under each half's start.

Each half's lowest HEIGHT mm (its start, the low corner in the corner poses) gets a solid block under it, from the
plate up to the half's own underside: every pixel under that part of the half is lit in every layer below the
half's first layer there. The block is fused to the half and has to be cut off. It replaces nothing: the supports
that stand there stay, inside the block. The half's own layers come from PROFILE_DIR (placed model, as in
stack_to_pwsz.py), and are checked to lie inside IN's layers before anything is written."""
import json
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np
import trimesh
from scipy import ndimage

NONE = 10 ** 6
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "slicer"))
import pwsz  # noqa: E402


def main():
    src, prof_dir, dst = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    arg = lambda n, d: float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d  # noqa: E731
    height, lh = arg("--height", 3.0), arg("--layer-height", 0.1)
    pwsz.use_printer(HERE.parents[2] / "slicer/printers/anycubic_photon_mono_m7_pro.json", lh)
    prof = json.loads((prof_dir / "profile.json").read_text())
    z = zipfile.ZipFile(src); names = pwsz.layer_names(z)
    template = {n: z.read(n) for n in z.namelist() if not n.startswith("layer_images/")}
    blocks = []                                             # (window, first-layer map, name)
    for nm, pp in prof["parts"].items():
        mesh = pwsz.placed(trimesh.load(prof_dir / pp["reference_stl"]), pp["pose"])
        k0 = int(mesh.bounds[0][2] / lh); n = int(round(height / lh)); top = k0 + n; deep = top + int(round(10 / lh))
        win = pwsz.window(mesh.bounds[0], mesh.bounds[1])
        cuts = pwsz.cuts(mesh, deep + 1)
        first = np.full((win[3] - win[1], win[2] - win[0]), NONE, np.int32)      # the half's first layer at each pixel
        inside = total = 0
        for k in range(deep, k0 - 1, -1):
            r = pwsz.raster(cuts[k], win) > 0
            first[r] = k
            if r.any() and k <= top and (k - k0) % 10 == 5:   # the half's own layer must be in the file's layer
                f = pwsz.unrle(z.read(names[k]))[win[1]:win[3], win[0]:win[2]] > 0
                inside += int((r & f).sum()); total += int(r.sum())
        if total == 0 or inside / total < 0.98:
            raise SystemExit(f"{nm}: only {inside} of {total} of the model's pixels are in {src.name}'s layers: wrong profile for this file")
        band = first <= top
        foot = ndimage.binary_fill_holes(cv2.morphologyEx(band.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (2 * int(round(0.5 / pwsz.PX)) + 1, 2 * int(round(0.5 / pwsz.PY)) + 1))) > 0)
        wells = foot & ~band                                # enclosed by the block: filled up to the half's underside, so
        first[wells & (first == NONE)] = top                # no pocket of liquid resin is shut in (nothing above: to the band's top)
        first[~foot] = NONE
        print(f"{nm}: wells inside the block's outline, filled: {wells.sum() * pwsz.PX * pwsz.PY:.1f} mm2, up to layer {int(first[wells].max()) if wells.any() else top}")
        ys, xs = np.nonzero(foot)
        blocks.append((win, first, nm))
        print(f"{nm}: starts at layer {k0} ({k0 * lh:.1f} mm); block under its lowest {height:g} mm: footprint {foot.sum() * pwsz.PX * pwsz.PY:.0f} mm2 "
              f"({(xs.max() - xs.min()) * pwsz.PX:.1f} x {(ys.max() - ys.min()) * pwsz.PY:.1f} mm) at x {(win[0] + xs.mean()) * pwsz.PX:.0f}, y {(win[1] + ys.mean()) * pwsz.PY:.0f} mm, "
              f"up to layer {top}; model pixels inside the file's layers {100 * inside / total:.2f} %")
    last = max(int(f[f < NONE].max()) for _, f, _ in blocks)
    blobs, areas, added = [], [], 0.0
    for k, name in enumerate(names):
        raw = z.read(name)
        if k <= last:
            f = pwsz.unrle(raw); before = int((f > 0).sum())
            for win, first, _ in blocks:
                v = f[win[1]:win[3], win[0]:win[2]]
                v[(first < NONE) & (first > k)] = v.max() if v.max() else 1
            raw = pwsz.rle(f); added += (int((f > 0).sum()) - before) * pwsz.PX * pwsz.PY * lh
            areas.append(float(np.float32(int((f > 0).sum()) * pwsz.PX * pwsz.PY)))
        else:
            areas.append(float(np.float32(int((pwsz.unrle(raw) > 0).sum()) * pwsz.PX * pwsz.PY)))
        blobs.append(raw)
    info = pwsz.write_pwsz(dst, template, blobs, areas, json.loads(template["layers_controller.conf"]))
    print(f"{dst.name}: blocks add {added / 1000:.2f} ml in layers 0-{last}; {info['volume']:.1f} ml in all")


if __name__ == "__main__":
    main()
