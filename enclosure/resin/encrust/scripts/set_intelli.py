#!/usr/bin/env python3
"""set_intelli.py IN.pwsz OUT.pwsz --mode 0|1: the same file with the user resin's intelli_mode flag set.

The owner's CHITUBOX reference has intelli_mode 1, and every file made from it carried that. What the flag does on
the M7 Pro is not documented (UVtools clears it whenever the exposure time is edited); the printer also has its own
"Intelligent release" switch per print. Only that one number in anycubic_photon_resins.pwsp changes."""
import io
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "slicer"))
import pwsz  # noqa: E402


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    mode = int(sys.argv[sys.argv.index("--mode") + 1])
    z = zipfile.ZipFile(src)
    pwsp = z.read("anycubic_photon_resins.pwsp").decode()
    u = pwsp.index('"user_resins"'); head, user = pwsp[:u], pwsp[u:]
    old = re.findall(r'"intelli_mode": (\d+)', user)
    user, n = re.subn(r'("intelli_mode": )\d+', lambda m: m.group(1) + str(mode), user)
    if n != 1:
        raise SystemExit(f"resin file: {n} intelli_mode entries under user_resins, expected 1")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as o:
        for zi in z.infolist():                              # same entries, same order, the headers CHITUBOX writes
            pwsz.zip_put(o, zi.filename, (head + user).encode() if zi.filename == "anycubic_photon_resins.pwsp" else z.read(zi.filename))
        for zi in o.filelist:
            zi.external_attr = 0
    tmp = dst.with_name(dst.name + ".part"); tmp.write_bytes(buf.getvalue()); tmp.replace(dst)
    print(f"{dst.name}: intelli_mode {old[0]} -> {mode}")


if __name__ == "__main__":
    main()
