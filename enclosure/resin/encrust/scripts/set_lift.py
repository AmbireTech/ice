#!/usr/bin/env python3
"""set_lift.py IN.pwsz OUT.pwsz --speed MM_PER_S: the same file with a slower (or faster) first lift stage.

Every layer above the bottom layers gets the new lift speed, in the three places the file holds it: each layer's
zup_speed in layers_controller.conf, and the user resin's slicepara.zup_speed and multi_state_paras.normal_0.up_speed
in anycubic_photon_resins.pwsp. Lift heights, the bottom layers, the second stage, the way down and every layer
image stay as they are. Whether the printer follows these numbers (the file has intelli_mode 1) is not known."""
import io
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "slicer"))
import pwsz  # noqa: E402


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    speed = float(sys.argv[sys.argv.index("--speed") + 1])
    z = zipfile.ZipFile(src)
    ctl = json.loads(z.read("layers_controller.conf"))
    pwsp = z.read("anycubic_photon_resins.pwsp").decode()
    u = pwsp.index('"user_resins"'); head, user = pwsp[:u], pwsp[u:]
    bott = int(re.search(r'"bott_layers": (\d+)', user).group(1))
    old = {p["zup_speed"] for p in ctl["paras"][bott:]}
    if len(old) != 1:
        raise SystemExit(f"{src.name}: the layers above the bottom have {len(old)} lift speeds, expected one")
    old = old.pop()
    for p in ctl["paras"][bott:]:
        p["zup_speed"] = speed
    user, n1 = re.subn(r'("normal_0": \{\s*"down_speed": [0-9.eE+-]+,\s*"height": [0-9.eE+-]+,\s*"up_speed": )[0-9.eE+-]+', lambda m: m.group(1) + repr(speed), user)
    user, n2 = re.subn(r'("zup_speed": )[0-9.eE+-]+', lambda m: m.group(1) + repr(speed), user)
    if (n1, n2) != (1, 1):
        raise SystemExit(f"resin file: {n1} normal_0 and {n2} zup_speed entries under user_resins, expected 1 and 1")
    info = json.loads(z.read("print_info.json"))
    info["print_time"] = int(round(info["print_time"] + sum(2 * p["zup_height"] * (1 / speed - 1 / old) for p in ctl["paras"][bott:])))   # as pwsz.write_pwsz counts it
    new = {"layers_controller.conf": json.dumps(ctl, indent=4).encode(), "anycubic_photon_resins.pwsp": (head + user).encode(),
           "print_info.json": json.dumps(info, indent=4).encode()}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as o:
        for zi in z.infolist():                              # same entries, same order, the headers CHITUBOX writes
            pwsz.zip_put(o, zi.filename, new.get(zi.filename, z.read(zi.filename)))
        for zi in o.filelist:
            zi.external_attr = 0
    tmp = dst.with_name(dst.name + ".part"); tmp.write_bytes(buf.getvalue()); tmp.replace(dst)
    print(f"{dst.name}: lift speed {old:g} -> {speed:g} mm/s on layers {bott}-{len(ctl['paras']) - 1}; print_time field {info['print_time']} s")


if __name__ == "__main__":
    main()
