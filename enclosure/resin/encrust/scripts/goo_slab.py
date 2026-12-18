#!/usr/bin/env python3
"""goo_slab.py IN.goo OUT.goo [--layers 20] [--margin 1.0] [--skip X0,Y0,X1,Y1 ...]: add_slab.py for a .goo. One solid slab per piece on
the plate: the convex hull of the piece's whole shadow plus MARGIN mm, drawn into the first LAYERS layers,
one layer height narrower per layer toward the plate. Only those layers' images are rewritten; every header
field, every layer's own record and all later layers are copied as they are.
--skip: a piece whose shadow's middle lies in this box (mm in the file's own image, as the list this prints) gets
no slab: a part that lies on the plate itself."""
import struct, sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from goo_check import header, layers, decode

Q = 4


def encode(img):
    """Black and white only: runs of 0 (chunk type 0) and 255 (type 3), the run's low 4 bits in the chunk byte
    and up to three more bytes, high first; then the checksum the reader checks."""
    f = (img.ravel() > 0).astype(np.int8)
    edge = np.flatnonzero(np.diff(f)) + 1
    starts = np.concatenate(([0], edge)); runs = np.diff(np.concatenate((starts, [f.size]))); vals = f[starts]
    d = bytearray()
    for v, r in zip(vals.tolist(), runs.tolist()):
        while r:
            n = min(r, (1 << 28) - 1); r -= n
            m = 0 if n < 16 else 1 if n < 1 << 12 else 2 if n < 1 << 20 else 3
            d.append((3 if v else 0) << 6 | m << 4 | n & 15)
            d += (n >> 4).to_bytes(m, "big")
    return b"\x55" + bytes(d) + bytes([(~sum(d)) & 0xFF])


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    arg = lambda n, d: float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d  # noqa: E731
    nl, margin = int(arg("--layers", 20)), arg("--margin", 1.0)
    skips = [tuple(map(float, sys.argv[i + 1].split(","))) for i, a in enumerate(sys.argv) if a == "--skip"]
    found = 0
    b = src.read_bytes(); h = header(b); W, H = h["xres"], h["yres"]; lh = h["layer"]
    px, py = h["xmm"] / W * Q, h["ymm"] / H * Q
    L = list(layers(b, h))
    small = lambda a: cv2.resize((a > 0).astype(np.uint8), (W // Q, H // Q), interpolation=cv2.INTER_AREA) > 0  # noqa: E731
    shadow = np.zeros((H // Q, W // Q), bool)
    for k in list(range(nl)) + list(range(nl, len(L), 10)):
        shadow |= small(decode(b, L[k][2], L[k][3], W, H))
    n, lab = cv2.connectedComponents(shadow.astype(np.uint8), 8); slabs = []
    for c in range(1, n):
        piece = lab == c
        if piece.sum() * px * py < 50:
            continue
        my, mx = (v.mean() * q for v, q in zip(np.nonzero(piece), (py, px)))
        skip = any(x0 <= mx <= x1 and y0 <= my <= y1 for x0, y0, x1, y1 in skips); found += skip
        print(f"  piece at x {mx:.0f}, y {my:.0f} mm, {piece.sum() * px * py:.0f} mm2 of shadow" + (": on the plate itself, no slab" if skip else ""))
        if skip:
            continue
        m = np.zeros(shadow.shape, np.uint8); cv2.fillConvexPoly(m, cv2.convexHull(np.argwhere(piece)[:, ::-1].astype(np.int32)), 1)
        slabs.append(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(round(margin / px)) + 1, 2 * int(round(margin / py)) + 1))))
    if found != len(skips):
        raise SystemExit(f"{len(skips)} --skip boxes, {found} pieces found in them")
    out = bytearray(b[:h["layer_start"]]); areas = []
    for k, (z, exp, o, n) in enumerate(L):
        rec = b[o - 70:o - 4]                                           # the layer's own record, before its data size
        if k < nl:
            f = decode(b, o, n, W, H)
            before = int((f > 0).sum())
            for m in slabs:
                inset = (nl - 1 - k) * lh
                e = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(round(inset / px)) + 1, 2 * int(round(inset / py)) + 1))) if inset >= px else m
                f[cv2.resize(e, (W, H), interpolation=cv2.INTER_NEAREST) > 0] = 255
            if ((f > 0) & (f < 255)).any():
                raise SystemExit(f"layer {k} has grey pixels: this writer is black and white only")
            data = encode(f); areas.append((before, int((f > 0).sum())))
            assert (decode(data, 0, len(data), W, H) == f).all(), "the rewritten layer does not read back"
        else:
            data = b[o:o + n]
        out += rec + struct.pack(">I", len(data)) + data + b[o + n:o + n + 2]
    out += b[L[-1][2] + L[-1][3] + 2:]
    dst.write_bytes(out)
    a = W * H and (h["xmm"] / W) * (h["ymm"] / H)
    print(f"{dst.name}: {len(slabs)} slabs in layers 0-{nl - 1}; first layer {areas[0][0] * a:.0f} -> {areas[0][1] * a:.0f} mm2, largest of the slab's layers {max(x[1] for x in areas) * a:.0f} mm2")
    print("  not updated: the header's volume, weight and print time (they still describe the file without the slab)")


if __name__ == "__main__":
    main()
