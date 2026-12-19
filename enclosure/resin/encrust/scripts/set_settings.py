#!/usr/bin/env python3
"""set_settings.py IN.pwsz OUT.pwsz [--exposure S] [--bottom N,S] [--transition N] [--rest S] [--bottom-rest S]
                 [--lift MM,MM_PER_S] [--down MM_PER_S]: the same layers with other resin settings, written in every place the file has them.

--exposure    normal exposure; the transition layers run from the bottom exposure down to it in equal steps
--bottom      bottom layer count and exposure
--transition  how many layers the exposure takes to come down from the bottom value to the normal one (transition_layercount);
              fewer of them leave the upper layers of a slab less cured
--rest        light-off time before each normal exposure (off_time); --bottom-rest the bottom layers' (bott_off_time)
--lift        one lift stage of this height and speed for every layer (multi_state_used 0, as Anycubic's own profiles);
              the unused two-stage table is set to the same motion in two halves, so no faster stage is left in the file
--down        the speed of the way back down
--bottom-lift MM,MM_PER_S,N  a taller or slower lift for the first N layers (a slab): the bottom stages of the two-stage
              table and those layers' own rows. Which of the two the printer follows, if either, is not known; the
              layers get the normal lift otherwise
Changed: layers_controller.conf (exposure_time, zup_height, zup_speed per layer), the user resin in
anycubic_photon_resins.pwsp, and the time estimate. Every layer image stays as it is. intelli_mode is left alone."""
import io
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "slicer"))
import pwsz  # noqa: E402


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    arg = lambda n: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None  # noqa: E731
    z = zipfile.ZipFile(src)
    ctl = json.loads(z.read("layers_controller.conf")); paras = ctl["paras"]
    pwsp = z.read("anycubic_photon_resins.pwsp").decode()
    u = pwsp.index('"user_resins"'); head, user = pwsp[:u], pwsp[u:]
    get = lambda k: float(re.search(rf'"{k}": ([0-9.eE+-]+)', user).group(1))  # noqa: E731

    def put(key, value):                                     # one number under the user resin, exactly once
        nonlocal user
        user, n = re.subn(rf'("{key}": )[0-9.eE+-]+', lambda m: m.group(1) + (str(value) if isinstance(value, int) else repr(float(np.float32(value)))), user)
        if n != 1:
            raise SystemExit(f"resin file: {n} entries of {key} under user_resins, expected 1")
        said.append(f"{key} {value:g}")

    said = []
    bott, bt, exp, trans = int(get("bott_layers")), get("bott_time"), get("exposure_time"), int(get("transition_layercount"))
    if arg("--bottom"):
        b, t = arg("--bottom").split(","); bott, bt = int(b), float(t); put("bott_layers", bott); put("bott_time", bt)
    if arg("--transition"):
        trans = int(arg("--transition")); put("transition_layercount", trans)
    if arg("--exposure"):
        exp = float(arg("--exposure")); put("exposure_time", exp)
    if arg("--rest"):
        put("off_time", float(arg("--rest")))
    if arg("--bottom-rest"):
        put("bott_off_time", float(arg("--bottom-rest")))
    if arg("--down"):
        put("zdown_speed", float(arg("--down")))
    if arg("--lift"):
        h, v = map(float, arg("--lift").split(",")); put("zup_height", h); put("zup_speed", v); put("multi_state_used", 0)
        down = get("zdown_speed")                            # the two-stage table says the same motion, in case it is read
        for stage in ("bott_0", "bott_1", "normal_0", "normal_1"):
            user, n = re.subn(rf'("{stage}": \{{\s*"down_speed": )[0-9.eE+-]+(,\s*"height": )[0-9.eE+-]+(,\s*"up_speed": )[0-9.eE+-]+',
                              lambda m: f"{m.group(1)}{down!r}{m.group(2)}{h / 2!r}{m.group(3)}{v!r}", user)
            if n != 1:
                raise SystemExit(f"resin file: {n} entries of {stage} under user_resins, expected 1")
        said.append(f"two-stage table: {h / 2:g} mm + {h / 2:g} mm at {v:g} mm/s, down {down:g} mm/s")
    slab = None
    if arg("--bottom-lift"):
        bh, bv, bn = arg("--bottom-lift").split(","); slab = (float(bh), float(bv), int(bn)); down = get("zdown_speed")
        for stage in ("bott_0", "bott_1"):
            user, n = re.subn(rf'("{stage}": \{{\s*"down_speed": )[0-9.eE+-]+(,\s*"height": )[0-9.eE+-]+(,\s*"up_speed": )[0-9.eE+-]+',
                              lambda m: f"{m.group(1)}{down!r}{m.group(2)}{slab[0] / 2!r}{m.group(3)}{slab[1]!r}", user)
            if n != 1:
                raise SystemExit(f"resin file: {n} entries of {stage} under user_resins, expected 1")
        said.append(f"first {slab[2]} layers: lift {slab[0]:g} mm at {slab[1]:g} mm/s")
    for i, p in enumerate(paras):
        e = bt if i < bott else bt - (i - bott + 1) * (bt - exp) / (trans + 1) if i < bott + trans else exp
        p["exposure_time"] = float(np.float32(e))
        if arg("--lift"):
            p["zup_height"], p["zup_speed"] = h, v
        if slab and i < slab[2]:
            p["zup_height"], p["zup_speed"] = slab[0], slab[1]
    rest, brest, down = get("off_time"), get("bott_off_time"), get("zdown_speed")
    info = json.loads(z.read("print_info.json"))
    info["print_time"] = int(round(sum(p["exposure_time"] + p["zup_height"] / p["zup_speed"] + p["zup_height"] / down for p in paras)
                                   + brest * bott + rest * (len(paras) - bott)))
    out = {"layers_controller.conf": json.dumps(ctl, indent=4).encode(), "anycubic_photon_resins.pwsp": (head + user).encode(),
           "print_info.json": json.dumps(info, indent=4).encode()}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as o:
        for zi in z.infolist():                              # same entries, same order, the headers CHITUBOX writes
            pwsz.zip_put(o, zi.filename, out.get(zi.filename, z.read(zi.filename)))
        for zi in o.filelist:
            zi.external_attr = 0
    tmp = dst.with_name(dst.name + ".part"); tmp.write_bytes(buf.getvalue()); tmp.replace(dst)
    print(f"{dst.name}: {', '.join(said)}; exposures {[round(p['exposure_time'], 2) for p in paras[:bott + trans + 1]]}; "
          f"print_time field {info['print_time']} s ({info['print_time'] / 3600:.1f} h)")


if __name__ == "__main__":
    main()
