#!/usr/bin/env python3
"""set_exposure.py IN.pwsz OUT.pwsz --exposure SECONDS: the same file with another normal exposure.

The normal layers get the new time, and the transition layers run from the bottom exposure down to it in equal
steps, as CHITUBOX lays them out (bottom - (i - bottom_layers + 1) * (bottom - normal) / (transition + 1)). Changed:
exposure_time per layer in layers_controller.conf, the user resin's slicepara.exposure_time in
anycubic_photon_resins.pwsp, and the time estimate. Every layer image stays as it is."""
import io
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "slicer"))
import pwsz  # noqa: E402
import numpy as np  # noqa: E402


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    new = float(sys.argv[sys.argv.index("--exposure") + 1])
    z = zipfile.ZipFile(src)
    ctl = json.loads(z.read("layers_controller.conf")); paras = ctl["paras"]
    pwsp = z.read("anycubic_photon_resins.pwsp").decode()
    u = pwsp.index('"user_resins"'); head, user = pwsp[:u], pwsp[u:]
    bott = int(re.search(r'"bott_layers": (\d+)', user).group(1))
    trans = int(re.search(r'"transition_layercount": (\d+)', user).group(1))
    bt, old = paras[0]["exposure_time"], paras[-1]["exposure_time"]
    ramp = lambda i, e: float(np.float32(bt - (i - bott + 1) * (bt - e) / (trans + 1)))  # noqa: E731
    for i, p in enumerate(paras):                            # the file must follow the rule before it is rewritten by it
        want = bt if i < bott else ramp(i, old) if i < bott + trans else old
        if abs(p["exposure_time"] - want) > 1e-3:
            raise SystemExit(f"{src.name}: layer {i} has {p['exposure_time']} s, the rule gives {want}: not rewriting")
    before = sum(p["exposure_time"] for p in paras)
    for i, p in enumerate(paras[bott:], bott):
        p["exposure_time"] = ramp(i, new) if i < bott + trans else float(np.float32(new))
    user, n = re.subn(r'("exposure_time": )[0-9.eE+-]+', lambda m: m.group(1) + repr(float(np.float32(new))), user)
    if n != 1:
        raise SystemExit(f"resin file: {n} exposure_time entries under user_resins, expected 1")
    info = json.loads(z.read("print_info.json"))
    info["print_time"] = int(round(info["print_time"] + sum(p["exposure_time"] for p in paras) - before))
    out = {"layers_controller.conf": json.dumps(ctl, indent=4).encode(), "anycubic_photon_resins.pwsp": (head + user).encode(),
           "print_info.json": json.dumps(info, indent=4).encode()}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as o:
        for zi in z.infolist():                              # same entries, same order, the headers CHITUBOX writes
            pwsz.zip_put(o, zi.filename, out.get(zi.filename, z.read(zi.filename)))
        for zi in o.filelist:
            zi.external_attr = 0
    tmp = dst.with_name(dst.name + ".part"); tmp.write_bytes(buf.getvalue()); tmp.replace(dst)
    print(f"{dst.name}: exposure {old:g} -> {new:g} s on layers {bott + trans}-{len(paras) - 1}, transition layers {bott}-{bott + trans - 1} "
          f"{paras[bott]['exposure_time']:.2f} .. {paras[bott + trans - 1]['exposure_time']:.2f} s; print_time field {info['print_time']} s")


if __name__ == "__main__":
    main()
