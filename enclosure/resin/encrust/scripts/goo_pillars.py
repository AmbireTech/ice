#!/usr/bin/env python3
"""goo_pillars.py IN.goo OUT.goo [--spacing 3.0] [--radius 0.4] [--tip 0.2]: flat_pillars.py for a .goo.
Only the layers a pillar passes through are rewritten; the header (volume, time) and every layer's record stay."""
import struct, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from goo_check import header, layers, decode
from goo_slab import encode
from flat_pillars import add_pillars


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    arg = lambda n, d: float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d  # noqa: E731
    b = src.read_bytes(); h = header(b); W, H = h["xres"], h["yres"]; L = list(layers(b, h))
    full = [decode(b, o, n, W, H) for _, _, o, n in L]; orig = [f.copy() for f in full]
    if any(((f > 0) & (f < 255)).any() for f in full):
        raise SystemExit("grey pixels: this writer is black and white only")
    pillars, missed = add_pillars(full, h["xmm"] / W, h["ymm"] / H, arg("--spacing", 3.0), arg("--radius", 0.4), arg("--tip", 0.2), h["layer"], val=255)
    out = bytearray(b[:h["layer_start"]]); a = (h["xmm"] / W) * (h["ymm"] / H); changed = 0
    for (z, exp, o, n), f, f0 in zip(L, full, orig):
        data = b[o:o + n]
        if (f != f0).any():
            data = encode(f); changed += 1
            assert (decode(data, 0, len(data), W, H) == f).all(), "the rewritten layer does not read back"
        out += b[o - 70:o - 4] + struct.pack(">I", len(data)) + data + b[o + n:o + n + 2]
    out += b[L[-1][2] + L[-1][3] + 2:]
    dst.write_bytes(out)
    print(f"{dst.name}: {len(pillars)} pillars in {changed} layers; first layer {(full[0] > 0).sum() * a:.0f} mm2 (was {(orig[0] > 0).sum() * a:.0f})")
    for k, ar, x, y in missed:
        print(f"  NOT HELD: roof starting at layer {k}, {ar:.1f} mm2 at x {x:.1f}, y {y:.1f} mm (no clear way down to the plate)")
    print("  not updated: the header's volume, weight and print time")


if __name__ == "__main__":
    main()
