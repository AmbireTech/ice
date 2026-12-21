#!/usr/bin/env python3
"""Bakes the home screen's artwork (icons from design.js, text from Selawik) into the firmware's
res/ambire_night.bin, read by ambire_night.rs. Needs Chrome and Pillow: python3 bake.py

The file: a u16 offset per entry, then the entries.
  icon: width, height, colours; per colour RGB565 (LE) and alpha; the pixels' colour numbers, raw deflate
  font: first character, count; per glyph width, height, left, top above the baseline, advance in 1/8 px,
        u16 offset; then the glyphs, 4 bits a pixel, rows padded to whole bytes
"""
import os, struct, subprocess, sys, tempfile, zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "trezor-firmware/core/embed/rust/src/ui/layout_delizia/res/ambire_night.bin"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
COLOURS = 200


def shot(page, png, w, h):
    with tempfile.TemporaryDirectory() as profile:
        run = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                              f"--user-data-dir={profile}", "--force-device-scale-factor=1", "--default-background-color=00000000",
                              "--virtual-time-budget=3000", f"--window-size={w},{h}", f"--screenshot={png}", page.as_uri()],
                             capture_output=True, text=True, timeout=120)
        if run.returncode:
            sys.exit(f"Chrome failed ({run.returncode}) on {page.name}:\n{run.stderr}")
    img = Image.open(png).convert("RGBA")
    assert img.size == (w, h), f"{png}: {img.size}, expected {(w, h)}"
    return img


def icon(img):
    # premultiplied average, so edges do not pick up the transparent black round them
    w, h = img.width // 8, img.height // 8
    small = img.convert("RGBa").resize((w, h), Image.BOX).convert("RGBA")
    q = small.quantize(COLOURS, method=Image.Quantize.FASTOCTREE, kmeans=8, dither=Image.Dither.NONE)
    pal = q.getpalette("RGBA")
    used = sorted(set(q.tobytes()))
    renum = bytes(used.index(i) if i in used else 0 for i in range(256))
    head = bytes([w, h, len(used)])
    for i in used:
        r, g, b, a = pal[4 * i:4 * i + 4]
        head += struct.pack("<HB", (r & 0xF8) << 8 | (g & 0xFC) << 3 | b >> 3, a)
    z = zlib.compressobj(9, zlib.DEFLATED, -10)
    return head + z.compress(q.tobytes().translate(renum)) + z.flush()


def font(ttf, size, chars=None):
    f = ImageFont.truetype(str(HERE / "font" / ttf), size, layout_engine=ImageFont.Layout.BASIC)
    table, data = b"", b""
    for c in range(32, 127):
        ch = chr(c)
        if chars is not None and ch not in chars:
            table += struct.pack("<BBbbBH", 0, 0, 0, 0, 0, 0)
            continue
        im = Image.new("L", (48, 48))
        ImageDraw.Draw(im).text((12, 32), ch, font=f, fill=255, anchor="ls")
        x0, y0, x1, y1 = im.getbbox() or (12, 32, 12, 32)
        table += struct.pack("<BBbbBH", x1 - x0, y1 - y0, x0 - 12, 32 - y0, round(f.getlength(ch) * 8), len(data))
        for y in range(y0, y1):
            # a little gamma: light text on black looks thinner than it is
            row = [round((im.getpixel((x, y)) / 255) ** 0.8 * 15) for x in range(x0, x1)]
            row += [0] * (len(row) % 2)
            data += bytes(a << 4 | b for a, b in zip(row[::2], row[1::2]))
    return bytes([32, 95]) + table + data


def main():
    with tempfile.TemporaryDirectory() as tmp:
        sheet = shot(HERE / "icons.html", f"{tmp}/icons.png", 4032, 448)
    entries = [icon(sheet.crop((i * 448, 0, i * 448 + 448, 448))) for i in range(8)]
    entries.append(icon(sheet.crop((8 * 448, 0, 8 * 448 + 160, 160))))
    # the big font only spells the names in ambire_home.rs, which its test checks
    names = "Wallet Bluetooth Air-gap Games Settings Switch Maze Snake Back Lock Scramble"
    entries += [font("selawkb.ttf", 20, set(names)), font("selawkb.ttf", 12.5), font("selawk.ttf", 12)]
    blob, at = b"", 2 * len(entries)
    for e in entries:
        blob += struct.pack("<H", at)
        at += len(e)
    OUT.write_bytes(blob + b"".join(entries))
    print("entries", [len(e) for e in entries], "total", at, "->", OUT)


sys.exit(main())
