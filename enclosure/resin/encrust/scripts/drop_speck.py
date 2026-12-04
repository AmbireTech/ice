#!/usr/bin/env python3
"""drop_speck.py IN.pwsz OUT.pwsz LAYER X_MM Y_MM [--layer-height 0.1]: blank a stray speck (lit pixels with
nothing under them that never join the print) within 0.5 mm of X, Y, from LAYER up for as long as it is there.
Refuses if what it would blank is over 0.05 mm2 in any layer."""
import json, sys, zipfile
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "slicer")); import pwsz


def main():
    src, dst, k0, x, y = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    lh = float(sys.argv[sys.argv.index("--layer-height") + 1]) if "--layer-height" in sys.argv else 0.1
    pwsz.use_printer(HERE.parents[2] / "slicer/printers/anycubic_photon_mono_m7_pro.json", lh)
    z = zipfile.ZipFile(src); names = pwsz.layer_names(z)
    template = {n: z.read(n) for n in z.namelist() if not n.startswith("layer_images/")}
    blobs = [z.read(n) for n in names]
    x0, x1, y0, y1 = int((x - 0.5) / pwsz.PX), int((x + 0.5) / pwsz.PX), int((y - 0.5) / pwsz.PY), int((y + 0.5) / pwsz.PY)
    cleared = []
    for k in range(k0, len(names)):
        f = pwsz.unrle(blobs[k]); n = int(f[y0:y1, x0:x1].sum())
        if not n:
            break
        if n * pwsz.PX * pwsz.PY > 0.05:
            raise SystemExit(f"layer {k}: {n * pwsz.PX * pwsz.PY:.3f} mm2 lit there, not a speck: nothing written")
        f[y0:y1, x0:x1] = 0; blobs[k] = pwsz.rle(f); cleared.append((k, n))
    areas = [float(np.float32(int(pwsz.unrle(b).sum()) * pwsz.PX * pwsz.PY)) for b in blobs]
    pwsz.write_pwsz(dst, template, blobs, areas, json.loads(template["layers_controller.conf"]))
    print(f"{dst.name}: blanked {[(k, f'{n} px') for k, n in cleared]}")


if __name__ == "__main__":
    main()
