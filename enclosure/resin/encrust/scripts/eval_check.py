#!/usr/bin/env python3
"""Run enclosure/slicer/check.py on a candidate's .pwsz with the contacts it detects marked as the
tool's own ("generated"), so the cosmetic-face count and the contact map are filled, and draw a
close view of each part.

  eval_check.py OUT.pwsz --work DIR --profile EVAL_PROFILE [--title T] [--note N ...]
"""
import argparse, json, sys
from pathlib import Path
import cv2, numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parent / "slicer"))
import check, pwsz

REF = Path.home() / "ResinPrints/more tilt, 1.8 expo, more size comp case.3mf_1_0.1_1.8_2026_12_01_16_48_00.pwsz"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path); ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--profile", type=Path, required=True)
    ap.add_argument("--title"); ap.add_argument("--note", action="append")
    ap.add_argument("--no-uvtools", action="store_true")
    a = ap.parse_args()
    prof = json.loads((a.profile / "profile.json").read_text())
    pwsz.use_printer(ROOT.parent / "slicer/printers" / prof["printer"], prof["layer_height"])
    n = pwsz.Pwsz(a.out).n
    parts = []
    for nm, pp in prof["parts"].items():
        pose = json.loads((a.work / f"pose_{nm}.json").read_text())
        m = check.measure(a.out, n, pose, a.profile / pp["reference_stl"], pp["window"], a.work / f"check_{nm}.npz", (str(a.profile / pp["region"]), 1))
        (a.work / f"contacts_{nm}.json").write_text(json.dumps({"carried": [], "generated": [{"at": p} for p in m["contact_points"]]}))
        parts.append(f"{nm}={a.profile / pp['reference_stl']}")
    ns = argparse.Namespace(out=a.out, profile=a.profile, reference=REF, work=a.work, ref_work=a.profile / "reference_check", part=parts,
                            printer=None, uvtools=None if a.no_uvtools else Path("/Applications/UVtools.app/Contents/MacOS/UVtoolsCmd"),
                            title=a.title, note=a.note)
    rep = check.run(ns)
    stem = a.out.with_suffix("")
    for nm, pp in prof["parts"].items():           # a close view of each part, 0.1 mm voxels
        cs = json.loads((a.work / f"contacts_{nm}.json").read_text())
        check.views(a.out, n, tuple(pp["window"]), {"generated": [c["at"] for c in cs["generated"]]}, f"{a.title or a.out.name}: {nm}",
                    Path(f"{stem} - views {nm}.png"), vox=0.1)
    print(Path(f"{stem} - report.txt").read_text())

if __name__ == "__main__":
    main()
