#!/usr/bin/env python3
"""Bakes our screens' artwork (the icons of design.js) into the firmware's
res/ambire_night.bin, read by ambire_night.rs. Needs Chrome and Pillow: python3 bake.py

The file: a u16 offset per entry, then the entries.
  icon: width, height, colours; per colour RGB565 (LE) and alpha; the pixels' colour numbers, raw deflate
"""
import os, struct, subprocess, sys, tempfile, zlib
from pathlib import Path
from PIL import Image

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
    # the colour of the empty corners stands for nothing at all: rounded to a
    # little alpha it draws a faint square round the icon
    empty = q.getpixel((0, 0))
    assert pal[4 * empty + 3] < 24, "the icon has no empty corner"
    pal[4 * empty + 3] = 0
    used = sorted(set(q.tobytes()))
    renum = bytes(used.index(i) if i in used else 0 for i in range(256))
    head = bytes([w, h, len(used)])
    for i in used:
        r, g, b, a = pal[4 * i:4 * i + 4]
        head += struct.pack("<HB", (r & 0xF8) << 8 | (g & 0xFC) << 3 | b >> 3, a)
    z = zlib.compressobj(9, zlib.DEFLATED, -10)
    return head + z.compress(q.tobytes().translate(renum)) + z.flush()


def flame():
    """The hold screen's flame (ambire_ignite.rs): width, height, then alpha and the facet's light in
    4 bits each, raw deflate"""
    w, h = 78, 118
    page = f"""<!doctype html><style>body{{margin:0}}img{{display:block;width:{8 * w}px;height:{8 * h}px}}</style>
<img src="{(HERE.parent / 'ambire_symbol_white.svg').as_uri()}">"""
    with tempfile.TemporaryDirectory() as tmp:
        html = Path(tmp) / "flame.html"
        html.write_text(page)
        small = shot(html, f"{tmp}/flame.png", 8 * w, 8 * h).convert("RGBa").resize((w, h), Image.BOX).convert("RGBA")
    px = bytearray()
    for r, _, _, a in small.getdata():
        # the logo's three greys, 0xb4 to white
        px.append(round(a / 17) << 4 | max(0, min(15, round((r - 0xB4) / 5))))
    z = zlib.compressobj(9, zlib.DEFLATED, -10)
    out = OUT.with_name("ambire_ignite.bin")
    out.write_bytes(bytes([w, h]) + z.compress(bytes(px)) + z.flush())
    print("flame", out.stat().st_size, "->", out)


def main():
    flame()
    with tempfile.TemporaryDirectory() as tmp:
        sheet = shot(HERE / "icons.html", f"{tmp}/icons.png", 4032, 448)
    entries = [icon(sheet.crop((i * 448, 0, i * 448 + 448, 448))) for i in range(8)]
    entries.append(icon(sheet.crop((8 * 448, 0, 8 * 448 + 160, 160))))
    blob, at = b"", 2 * len(entries)
    for e in entries:
        blob += struct.pack("<H", at)
        at += len(e)
    OUT.write_bytes(blob + b"".join(entries))
    print("entries", [len(e) for e in entries], "total", at, "->", OUT)


sys.exit(main())
