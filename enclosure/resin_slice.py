#!/usr/bin/env python3
"""Slice the case's two halves for the Anycubic Photon Mono M7 Pro, imitating print #11.

A thin, case-specific front for the generic slicer in enclosure/slicer/ (see its README.md): it
names the parts, the profile derived from print #11's CHITUBOX file (enclosure/resin/profiles/print11,
built with slicer/derive.py) and the reference file the result is checked against.

  python3 enclosure/resin_slice.py --shell SHELL.stl --bezel BEZEL.stl --variant A|B --out FILE.pwsz
                                   [--coupon COUPON.stl | --no-coupon] [--no-check] [--note TEXT ...]

  variant A   as print #11: same pose, place, settings and supports (the reference's own support
              pixels, carried over); the model rastered here
  variant B   A plus supports along each half's starting edge (slicer/edge.py)

The calibration coupon (enclosure/out/resin_calib.stl at git HEAD unless --coupon) goes flat on the
plate at scale 1. Beside FILE.pwsz it writes "FILE - report.txt", "- report.json", "- views.png".
Scratch and caches: enclosure/resin/work/.
"""
import argparse
import importlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "slicer"))

PROFILE = HERE / "resin/profiles/print11"
REFERENCE = Path.home() / "ResinPrints/more tilt, 1.8 expo, more size comp case.3mf_1_0.1_1.8_2026_12_01_16_48_00.pwsz"
UVTOOLS = Path("/Applications/UVtools.app/Contents/MacOS/UVtoolsCmd")
WORK = HERE / "resin/work"

NOTES = [
    "Left out: the reference's plate also carries a battery tray on supports and four joystick caps (5 objects); "
    "they were not given and are not in this file. Plate totals (area per layer, volume, time) differ for that reason.",
    "Added: the calibration coupon, which the reference does not have. It adds its area to layers 0-69.",
    "Supports and base are the reference's own pixels, carried over, not regenerated: where the part's support numbers "
    "equal the reference's, that is by construction. Only tips marked generated or extended were drawn by this slicer.",
    "The model is rastered by this slicer (a pixel is on when its centre is inside); it differs from CHITUBOX's at the "
    "model's edge by the pixels counted above.",
    "Each half's pose is fitted from the reference's layers (the surface agrees to about 0.03 mm), not read from a CHITUBOX "
    "project; compensation X 100.9 %, Y 100.9 %, Z 100.5 % as CHITUBOX's saved settings state, confirmed by the fit.",
    "Print time, volume and cost in the file are this slicer's estimates; the two preview images are the reference's own "
    "(they show the reference's plate). File order and compression inside the .pwsz differ from CHITUBOX's.",
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shell", type=Path, required=True)
    ap.add_argument("--bezel", type=Path, required=True)
    ap.add_argument("--variant", choices="AB", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--coupon", type=Path)
    ap.add_argument("--no-coupon", action="store_true")
    ap.add_argument("--no-check", action="store_true")
    ap.add_argument("--profile", type=Path, default=PROFILE)
    ap.add_argument("--reference", type=Path, default=REFERENCE)
    ap.add_argument("--note", action="append", default=[])
    ap.add_argument("--procs", type=int, default=8)
    args = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    work = WORK / (args.out.stem + ".work")
    coupon = args.coupon
    if coupon is None and not args.no_coupon:
        coupon = WORK / "resin_calib_HEAD.stl"
        coupon.write_bytes(subprocess.run(["git", "-C", str(HERE), "show", "HEAD:enclosure/out/resin_calib.stl"],
                                          check=True, capture_output=True).stdout)
    parts = [f"shell={args.shell}", f"bezel={args.bezel}"]
    slicer = importlib.import_module("slice")
    slicer.run(argparse.Namespace(profile=args.profile, printer=None, part=parts, variant=args.variant, coupon=coupon,
                                  out=args.out, work=work, procs=args.procs))
    if args.no_check:
        return
    if not args.reference.exists():
        raise SystemExit(f"the reference {args.reference} is missing: sliced, not checked")
    check = importlib.import_module("check")
    check.run(argparse.Namespace(out=args.out, profile=args.profile, reference=args.reference, work=work, ref_work=WORK / "reference_check",
                                 part=parts, printer=None, uvtools=UVTOOLS if UVTOOLS.exists() else None, title=args.out.stem,
                                 note=args.note + NOTES))
    print(Path(f"{args.out.with_suffix('')} - report.txt").read_text())


if __name__ == "__main__":
    main()
