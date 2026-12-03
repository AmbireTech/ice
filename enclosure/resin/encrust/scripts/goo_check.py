#!/usr/bin/env python3
"""A .goo read with a reader of our own (Elegoo's published layout, not Encrust's code) and held against the .pwsz
of the same plate:  goo_check.py PLATE.goo PLATE.pwsz DX DY  (DX, DY: how far the goo's plate was moved, mm)
Prints the header, the lit box against the panel, grey pixels, and per sampled height the lit area in both files
and how well the goo's image overlaps the pwsz's, turned 180 degrees (same handedness) and flipped (mirror image)."""
import glob, os, struct, sys, zipfile
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "slicer")); import pwsz

def header(b):
    o = 4 + 8 + 32 + 24 + 24 + 32 + 32 + 32; h = {}
    h["aa"], h["grey"], h["blur"] = struct.unpack_from(">HHH", b, o); o += 6 + 116 * 116 * 2 + 2 + 290 * 290 * 2 + 2
    names = "layers:I xres:H yres:H xmirror:? ymirror:? xmm:f ymm:f zmm:f layer:f exposure:f delay_mode:B off_time:f b_before_lift:f b_after_lift:f b_after_retract:f before_lift:f after_lift:f after_retract:f bottom_exposure:f bottom_layers:I b_lift:f b_lift_speed:f lift:f lift_speed:f b_retract:f b_retract_speed:f retract:f retract_speed:f b_lift2:f b_lift2_speed:f lift2:f lift2_speed:f b_retract2:f b_retract2_speed:f retract2:f retract2_speed:f b_pwm:H pwm:H per_layer:? time:I volume:f grams:f price:f unit:8s layer_start:I grey_level:B transition:H"
    for n in names.split():
        k, f = n.split(":"); h[k], = struct.unpack_from(">" + f, b, o); h.setdefault("_at", {})[k] = o; o += struct.calcsize(">" + f)
    return h

def layers(b, h):
    o = h["layer_start"]
    for _ in range(h["layers"]):
        z, exp = struct.unpack_from(">ff", b, o + 6); n, = struct.unpack_from(">I", b, o + 66)
        assert b[o + 64:o + 66] == b"\r\n", "layer definition's delimiter"
        yield z, exp, o + 70, n
        o += 70 + n + 2

def decode(b, o, n, w, hh):
    assert b[o] == 0x55, "layer's magic"
    d = b[o + 1:o + n - 1]; out = np.zeros(w * hh, np.uint8); p = i = 0; cur = 0
    assert (~sum(d)) & 0xFF == b[o + n - 1], "layer's checksum"
    while i < len(d):
        c = d[i]; t = c >> 6; m = (c >> 4) & 3; i += 1
        if t == 2:
            diff = c & 15; run = 1
            if m & 1: run = d[i]; i += 1
            cur = (cur + diff if m < 2 else cur - diff) & 0xFF
        else:
            if t == 1: cur = d[i]; i += 1
            elif t == 0: cur = 0
            else: cur = 255
            run = c & 15
            for k in range(m): run += d[i] << (4 + 8 * (m - 1 - k)); i += 1
        if cur: out[p:p + run] = cur
        p += run
    assert p == w * hh, f"layer decodes to {p} pixels of {w * hh}"
    return out.reshape(hh, w)

def main():
    g, pw, dx, dy = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    b = Path(g).read_bytes(); h = header(b)
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in h.items() if k != "_at"})
    W, H = h["xres"], h["yres"]; px, py = h["xmm"] / W, h["ymm"] / H
    L = list(layers(b, h)); print(f"rest after retract, s, in the first 7 layers' own records: {[round(struct.unpack_from('>f', b, l[2] - 70 + 26)[0], 2) for l in L[:7]]}"); print(f"{len(L)} layers, z {L[0][0]:.3f} .. {L[-1][0]:.3f}; exposure {[round(l[1], 2) for l in L[:17]]} .. {L[-1][1]:.2f}")
    pwsz.use_printer(Path(__file__).resolve().parents[3] / "slicer/printers/anycubic_photon_mono_m7_pro.json", 0.1)
    zf = zipfile.ZipFile(pw); box = [W, H, 0, 0]; greys = 0
    for j in (0, 1, 4, 9, 30, 60, 100, 200, 400, 600, 800, 900):
        k = 2 * j + 1; z, exp, o, n = L[k]; a = decode(b, o, n, W, H)
        greys += int(((a > 0) & (a < 255)).sum()); ys, xs = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]
        box = [min(box[0], xs[0]), min(box[1], ys[0]), max(box[2], xs[-1]), max(box[3], ys[-1])]
        r = np.asarray(pwsz.unrle(zf.read(f"layer_images/layer_{j}.pw0Img"))).reshape(pwsz.RES_Y, pwsz.RES_X) > 0
        ag, ar = (a > 0).sum() * px * py, r.sum() * pwsz.PX * pwsz.PY
        # both onto a 0.05 mm grid in the Anycubic plate's mm; the goo tried as each of the four mirrorings
        gw, gh = int(pwsz.RES_X * pwsz.PX / 0.05), int(pwsz.RES_Y * pwsz.PY / 0.05)
        rr = cv2.resize(r.astype(np.uint8), (gw, gh), interpolation=cv2.INTER_AREA) > 0
        res = {}
        for nm, fx, fy in (("as is", 0, 0), ("x flipped", 1, 0), ("y flipped", 0, 1), ("turned 180", 1, 1)):
            t = a[::-1] if fy else a; t = t[:, ::-1] if fx else t
            s = cv2.resize((t > 0).astype(np.uint8), (int(h["xmm"] / 0.05), int(h["ymm"] / 0.05)), interpolation=cv2.INTER_AREA)
            canvas = np.zeros((gh, gw), np.uint8)
            # the goo's plate mm -> the Anycubic's: undo the move; a flipped axis is measured from the other edge
            best = 0
            for ox in ((-dx,) if not fx else (-dx, -dx + (pwsz.RES_X * pwsz.PX - h["xmm"]))):
                for oy in ((-dy,) if not fy else (-dy, -dy + (pwsz.RES_Y * pwsz.PY - h["ymm"]))):
                    M = np.float32([[1, 0, ox / 0.05], [0, 1, oy / 0.05]]); c = cv2.warpAffine(s, M, (gw, gh)) > 0
                    best = max(best, (c & rr).sum() / max((c | rr).sum(), 1))
            res[nm] = round(float(best), 3)
        print(f"z {z:6.2f} exp {exp:5.2f}s: goo {ag:8.1f} mm2, pwsz layer {j} {ar:8.1f} mm2 ({100 * (ag / ar - 1):+.1f} %); overlap {res}")
    print(f"lit box in the sampled layers: x {box[0] * px:.2f}-{(box[2] + 1) * px:.2f} of {h['xmm']:.2f} mm, y {box[1] * py:.2f}-{(box[3] + 1) * py:.2f} of {h['ymm']:.2f} mm; grey pixels {greys}")

if __name__ == "__main__":
    main()
