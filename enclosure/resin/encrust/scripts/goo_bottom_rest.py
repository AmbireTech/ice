#!/usr/bin/env python3
"""Set the rest after the retract for the bottom layers of a .goo, in place:  goo_bottom_rest.py FILE.goo SECONDS [NORMAL]
Encrust 0.9.0 has one rest for all layers; the owner's Elegoo settings (print 9) rest 1.2 s on the bottom layers only.
Writes the header's field and the same field in each bottom layer's own record; with NORMAL, the other layers' rest
too (the file rests by wait times, so its light-off delay is not what the layers wait). Nothing else changes."""
import struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from goo_check import header, layers
p = Path(sys.argv[1]); s = float(sys.argv[2]); b = bytearray(p.read_bytes()); h = header(b)
if h["delay_mode"] != 1: raise SystemExit("the file rests by light-off delay, not by wait times: nothing written")
struct.pack_into(">f", b, h["_at"]["b_after_retract"], s)
normal = float(sys.argv[3]) if len(sys.argv) > 3 else None
if normal is not None: struct.pack_into(">f", b, h["_at"]["after_retract"], normal)
for i, (z, exp, o, n) in enumerate(layers(b, h)):
    if i >= h["bottom_layers"] and normal is None: break
    struct.pack_into(">f", b, o - 70 + 26, s if i < h["bottom_layers"] else normal)
p.write_bytes(b); print(f"{p.name}: {s} s rest after the retract on the first {h['bottom_layers']} layers" + (f", {normal} s on the others" if normal is not None else ""))
