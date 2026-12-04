#!/usr/bin/env python3
"""A candidate slicer's layer images (an .sl1 zip or a folder of PNGs, already at the printer's
resolution) -> a .pwsz with print 11's container and layer table, plus the work folder check.py reads.

  stack_to_pwsz.py STACK OUT.pwsz --work DIR [--tool NAME] [--stl name=placed.stl ...]

The model's place in the stack is found, not assumed: every flip and a range of layer offsets are
tried against our own raster of the placed model, and the best is reported with its match.
"""
import argparse, json, re, sys, zipfile
from pathlib import Path
import cv2, numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]          # enclosure/resin
sys.path.insert(0, str(ROOT.parent / "slicer"))
import pwsz

def stack(src):
    src = Path(src)
    if src.is_dir():
        files = sorted(src.glob("*.png"), key=lambda p: int(re.findall(r"\d+", p.stem)[-1]))
        return len(files), lambda k: cv2.imread(str(files[k]), cv2.IMREAD_GRAYSCALE)
    z = zipfile.ZipFile(src)
    pw0 = pwsz.layer_names(z)
    if pw0:                                  # another tool's .pwsz: its pw0Img bitmaps, any grey counted as lit
        return len(pw0), lambda k: pwsz.unrle(z.read(pw0[k])) * 255
    names = sorted((n for n in z.namelist() if n.lower().endswith(".png") and re.search(r"\d{3,}\.png$", n) and "thumb" not in n.lower()),
                   key=lambda n: int(re.findall(r"\d+", n)[-1]))
    return len(names), lambda k: cv2.imdecode(np.frombuffer(z.read(names[k]), np.uint8), cv2.IMREAD_GRAYSCALE)

FLIPS = {"none": lambda a: a, "x": lambda a: a[:, ::-1], "y": lambda a: a[::-1], "xy": lambda a: a[::-1, ::-1]}

_GET = {}
def _pack(args):
    src, k, thr, fn, printer = args
    if src not in _GET:
        pwsz.use_printer(printer)
        _GET[src] = stack(src)[1]
    img = np.ascontiguousarray(FLIPS[fn]((_GET[src](k) > thr).astype(np.uint8)))
    return pwsz.rle(img), int(img.sum())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stack"); ap.add_argument("out", type=Path)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--profile", type=Path, default=ROOT / "profiles/print11")
    ap.add_argument("--tool", default="?")
    ap.add_argument("--threshold", type=int, default=127)
    a = ap.parse_args()
    prof = json.loads((a.profile / "profile.json").read_text())
    pwsz.use_printer(ROOT.parent / "slicer/printers" / prof["printer"], prof["layer_height"])
    n, get = stack(a.stack)
    im0 = get(0)
    if im0.shape != (pwsz.RES_Y, pwsz.RES_X):
        raise SystemExit(f"stack is {im0.shape[1]} x {im0.shape[0]}, the printer is {pwsz.RES_X} x {pwsz.RES_Y}: resample first")
    a.work.mkdir(parents=True, exist_ok=True)
    # where is the model in the stack?
    meshes = {nm: pwsz.placed(trimesh.load(a.profile / pp["reference_stl"]), pp["pose"]) for nm, pp in prof["parts"].items()}
    k0 = min(300, n // 2)                    # a stack shorter than 300 layers (a half lying flat) is matched at its middle
    best = None
    rast = {}
    for nm, m in meshes.items():
        win = pwsz.window(m.bounds[0], m.bounds[1])
        polys = pwsz.cuts(m, k0 + 1)[k0]
        rast[nm] = (win, pwsz.raster(polys, win))
    for dz in range(-5, 30):
        if not 0 <= k0 + dz < n:
            continue
        img = (get(k0 + dz) > a.threshold).astype(np.uint8)
        for fn, f in FLIPS.items():
            g = f(img)
            tot = ins = 0
            for nm, (win, r) in rast.items():
                x0, y0, x1, y1 = win
                tot += int(r.sum()); ins += int((r & g[y0:y1, x0:x1]).sum())
            if best is None or ins / tot > best[0]:
                best = (ins / tot, dz, fn)
    frac, dz, fn = best
    print(f"model found in the stack: flip {fn}, {dz:+d} layers, {100 * frac:.3f} % of our model raster inside it at layer {k0}")
    if frac < 0.97:
        raise SystemExit("the model does not line up with the stack")
    f = FLIPS[fn]
    px = pwsz.PX * pwsz.PY
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(8) as pool:
        res = pool.map(_pack, [(str(a.stack), k, a.threshold, fn, str(ROOT.parent / "slicer/printers" / prof["printer"])) for k in range(n)], chunksize=8)
    blobs, counts = [r[0] for r in res], [[r[1], 0, 0, 0] for r in res]
    areas = [c[0] * px for c in counts]
    tdir = a.profile / "template"
    template = {k: (tdir / Path(k).name).read_bytes() for k in ("print_info.json", "scene.slice", "software_info.conf", "anycubic_photon_resins.pwsp",
                                                               "preview_images/preview_0.png", "preview_images/preview_1.png")}
    info = pwsz.write_pwsz(a.out, template, blobs, areas, pwsz.controller_for(n, prof["layer_table"]))
    np.save(a.work / "counts.npy", np.array(counts))
    rep = {"out": a.out.name, "tool": a.tool, "stack": str(a.stack), "flip": fn, "layer_offset": dz, "model_match_at_layer_300": frac, "parts": {}}
    for nm, pp in prof["parts"].items():
        pose = json.loads(json.dumps(pp["pose"])); pose["t"][2] += dz * pwsz.LH
        (a.work / f"pose_{nm}.json").write_text(json.dumps(pose, indent=1))
        if not (a.work / f"contacts_{nm}.json").exists():
            (a.work / f"contacts_{nm}.json").write_text(json.dumps({"carried": [], "generated": []}))
        low = float(meshes[nm].bounds[0][2] + dz * pwsz.LH)
        rep["parts"][nm] = {"compensation": pp["pose"]["S"], "registration_shift_model_mm": [0, 0, 0], "reference_surface_unchanged": 1.0,
                            "lift_layers": dz, "lowest_point_mm": round(low, 3), "reference_lowest_point_mm": round(float(meshes[nm].bounds[0][2]), 3),
                            "contacts_adapted": "none: supports are the tool's own",
                            "generated": {"sizes_measured_on_reference_mm": "n/a (supports generated by " + a.tool + ")", "notes": []}}
    rep["volume_ml"], rep["print_time_s"] = round(info["volume"], 2), info["print_time"]
    (a.work / "slice_report.json").write_text(json.dumps(rep, indent=1))
    print(f"{a.out}: {n} layers, {info['volume']:.1f} ml, first layer {areas[0]:.0f} mm2")

if __name__ == "__main__":
    main()
