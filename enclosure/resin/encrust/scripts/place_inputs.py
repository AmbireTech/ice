#!/usr/bin/env python3
"""Inputs for an Encrust plate: both halves in print 11's pose (plate mm, compensation baked in), the coupon in
its place, and the profile folder the checks read.

  place_inputs.py OUTDIR [shell=SHELL.stl bezel=BEZEL.stl] [--coupon COUPON.stl]

Without STLs: print 11's own model (enclosure/resin/profiles/print11/reference_*.stl). With them (a newer
enclosure/out/shell.stl, bezel.stl): the same rotation, scale and place; a half whose lowest point moved is
shifted in z back to the reference's lowest point, and the shift is printed.
Writes OUTDIR/{shell,bezel,coupon}_placed.stl and OUTDIR/profile/ (print 11's profile with these models and
poses, part windows widened for supports that are not the reference's, no region mask)."""
import json, os, shutil, sys
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]          # enclosure/resin
sys.path.insert(0, str(ROOT.parent / "slicer"))
import pwsz

def main():
    a = sys.argv[1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True)
    stls = dict(x.split("=", 1) for x in a[1:] if "=" in x and not x.startswith("--"))
    coupon = Path(a[a.index("--coupon") + 1]) if "--coupon" in a else ROOT.parent / "out/resin_calib.stl"
    prof = ROOT / "profiles/print11"; p = json.loads((prof / "profile.json").read_text())
    pwsz.use_printer(ROOT.parent / "slicer/printers" / p["printer"], p["layer_height"])
    pd = out / "profile"; pd.mkdir(exist_ok=True)
    mid = (p["parts"]["bezel"]["placed_bounds"][1][0] + p["parts"]["shell"]["placed_bounds"][0][0]) / 2
    for nm, pp in p["parts"].items():
        ref = trimesh.load(prof / pp["reference_stl"]); mesh = trimesh.load(stls[nm]) if nm in stls else ref
        pose = json.loads(json.dumps(pp["pose"]))
        dz = pwsz.placed(ref, pose).bounds[0][2] - pwsz.placed(mesh, pose).bounds[0][2]
        pose["t"][2] += dz
        m = pwsz.placed(mesh, pose); m.export(out / f"{nm}_placed.stl"); mesh.export(pd / f"reference_{nm}.stl")
        print(f"{nm}: placed bounds {m.bounds.round(3).tolist()}, lowest point {m.bounds[0][2]:.3f} mm (shifted {dz:+.3f} mm in z to keep the reference's)")
        lo, hi = m.bounds; pad = 14.0
        x0, x1 = (max(lo[0] - pad, mid), hi[0] + pad) if nm == "shell" else (lo[0] - pad, min(hi[0] + pad, mid))
        pp.update(pose=pose, region="region_all.npy",
                  window=[max(int(x0 / pwsz.PX), 0), max(int((lo[1] - pad) / pwsz.PY), 0), min(int(x1 / pwsz.PX), pwsz.RES_X), min(int((hi[1] + pad) / pwsz.PY), pwsz.RES_Y)])
    (pd / "profile.json").write_text(json.dumps(p))
    np.save(pd / "region_all.npy", np.zeros((1264, 2236), np.uint8))
    if not (pd / "template").exists(): os.symlink(prof / "template", pd / "template")
    c = trimesh.load(coupon)                               # turned 180 deg, bounding box corner 1 mm in from the plate's corner
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1]))
    c.apply_translation([1.0 - c.bounds[0][0], 1.0 - c.bounds[0][1], -c.bounds[0][2]])
    c.export(out / "coupon_placed.stl")
    print(f"coupon: bounds {c.bounds.round(3).tolist()}")

if __name__ == "__main__":
    main()
