#!/usr/bin/env python3
"""Check a sliced file against the reference it imitates, and draw it.

  python3 check.py OUT.pwsz --profile PROFILE_DIR --reference REF.pwsz --work SLICE_WORK_DIR
                   --part NAME=FILE.stl [...] [--uvtools /path/to/UVtoolsCmd] [--title TEXT]

Writes "OUT - report.txt", "OUT - report.json" and "OUT - views.png" beside OUT. Every number is
measured the same way on the reference and on OUT, by reading both files back:

  container   resolution, layer count, the per-layer exposure/lift table, the resin/machine file
  model       the model, rastered in its pose, against the file's pixels
  area        cured area per layer, per part, and the first layer's
  supports    connected groups of support pixels that do not reach the plate; islands (pixels
              with nothing under them); contacts with the model and their thickness there;
              contacts on a part's cosmetic face (the profile's cosmetic_faces)
  UVtools     its issue counts, if its command-line tool is given

None of this measures peel force, warp, surface finish or how supports come off.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive as prof  # noqa: E402
import pwsz  # noqa: E402
from pwsz import Pwsz, log  # noqa: E402

HERE = Path(__file__).resolve().parent


def measure(path, n, pose, stl, win, cache, region):
    """One part in one file: pixel counts, loose support groups, islands, contacts."""
    scan = prof.scan_supports(path, n, pose, stl, win, cache, keep_voxels=False, region=region)
    st = scan["stats"]
    segs, ends, base_n = prof.build_chains(scan["comps"], scan["links"])
    contacts, _ = prof.contacts_and_pillars(segs, ends)
    loose_n, loose_mm3 = prof.unrooted(scan["comps"], scan["links"])
    isl = scan["islands"]
    d = np.array([c["d"] for c in contacts]) if contacts else np.zeros(1)
    px = pwsz.PX * pwsz.PY
    return {"model_px": int(st[:, 1].sum()), "model_px_outside_file": int(st[:, 2].sum()),
            "model_px_inside_file_pct": round(100 * (1 - st[:, 2].sum() / max(st[:, 1].sum(), 1)), 3),
            "area_mm2": (st[:, 3] * px).tolist(), "support_mm2": (st[:, 4] * px).tolist(),
            "first_layer_mm2": round(float(st[0, 3] * px), 1), "base_layers": base_n,
            "support_groups_not_reaching_plate": loose_n, "support_groups_not_reaching_plate_mm3": round(loose_mm3, 3),
            "islands": len(isl), "islands_over_0.05mm2": int((isl[:, 3] > 0.05).sum()) if len(isl) else 0,
            "island_list": isl.tolist(),
            "contacts_detected": len(contacts), "contact_d_mm": [round(float(v), 2) for v in np.percentile(d, [10, 50, 90])],
            "contact_points": [c["at"] for c in contacts]}


def on_cosmetic_face(points, mesh, pose, direction, depth=0.3):
    """How many contact points (plate axes) sit on the part's outermost face along a model direction."""
    if direction is None or len(points) == 0:
        return None
    c = np.array(direction, float)
    c /= np.linalg.norm(c)
    pm = pwsz.to_model(pose, points)
    _, _, tri = trimesh.proximity.closest_point(mesh, pm)
    n = mesh.face_normals[tri]
    far = (mesh.vertices @ c).max()
    return int(((n @ c > 0.7) & (pm @ c > far - depth)).sum())


def uvtools(cmd, path, cache):
    if cache.exists():
        text = cache.read_text()
    else:
        res = subprocess.run([str(cmd), "print-issues", str(path), "-i", "-s", "-t", "-e", "-r"], capture_output=True, text=True)
        text = res.stdout + res.stderr
        if res.returncode != 0:
            log(f"UVtools failed on {path.name} (exit {res.returncode}): {text[-300:]}")
            return {"error": text[-300:]}
        cache.write_text(text)
    out = {"opened": "Opening file" in text and "Done" in text}
    kinds = [ln.split(",")[0].strip() for ln in text.splitlines() if "," in ln and ln.split(",")[0].strip().isalpha()]
    for k in sorted(set(kinds)):
        out[k] = kinds.count(k)
    out["total"] = len(kinds)
    return out


# ───────────────────────────────────────────────────────────── views

def _vol_job(args):
    path, layers, vox, box = args
    f = Pwsz(path)
    x0, y0, x1, y1 = box
    w, h = int((x1 - x0) * pwsz.PX / vox), int((y1 - y0) * pwsz.PY / vox)
    return [cv2.resize(f.layer(i)[y0:y1, x0:x1] * 255, (w, h), interpolation=cv2.INTER_AREA) > 100 for i in layers]


def volume(path, n, box, vox=0.2, procs=8):
    jobs = [(str(path), range(a, min(a + 30, n)), vox, box) for a in range(0, n, 30)]
    with pwsz.pool(procs) as pool:
        return np.stack([v for r in pool.map(_vol_job, jobs) for v in r])


def _shade(depth, hit):
    d = depth.astype(np.float32)
    gy, gx = np.gradient(cv2.GaussianBlur(d, (0, 0), 1.0))
    light = 1.0 / np.sqrt(1 + (gx * 0.8) ** 2 + (gy * 0.8) ** 2)
    far = (d - d[hit].min()) / max(np.ptp(d[hit]), 1) if hit.any() else d
    img = (70 + 170 * light * (1 - 0.35 * far)).clip(0, 255).astype(np.uint8)
    out = np.full(depth.shape + (3,), 24, np.uint8)
    out[hit] = np.stack([img[hit] * 0.82, img[hit] * 0.9, img[hit]], 1).astype(np.uint8)   # BGR: warm resin
    return out


def views(path, n, box, contacts, title, out_png, vox=0.2):
    """Front (from -y), behind (from +y), side (from +x) and a contact map, from the file's own pixels."""
    v = volume(path, n, box, vox)
    nz, ny, nx = v.shape
    sx, sz = vox, pwsz.LH
    zs = int(round(nz * sz / vox))

    def view(axis, flip):
        vv = v if axis == 1 else np.swapaxes(v, 1, 2)          # (z, depth, across)
        if flip:
            vv = vv[:, ::-1, :]
        hit = vv.any(1)
        depth = vv.argmax(1)
        img = _shade(depth, hit)[::-1]
        if flip:
            img = img[:, ::-1]
        return cv2.resize(img, (img.shape[1], zs), interpolation=cv2.INTER_AREA)
    front, behind, side = view(1, False), view(1, True), view(2, True)
    cmap = (front * 0.45).astype(np.uint8)
    x0, y0 = box[0] * pwsz.PX, box[1] * pwsz.PY
    for group, colour, r in (("carried", (80, 220, 255), 3), ("generated", (60, 60, 255), 4)):
        for p in contacts.get(group, []):
            cv2.circle(cmap, (int((p[0] - x0) / vox), zs - 1 - int(p[2] / vox)), r, colour, -1, cv2.LINE_AA)
    tiles = [("front (from -y)", front), ("behind (from +y)", behind), ("side (from +x)", side),
             ("contacts: carried from the reference (yellow), generated (red)", cmap)]
    hmax = max(t.shape[0] for _, t in tiles) + 40
    row = []
    for label, t in tiles:
        tile = np.full((hmax, t.shape[1] + 20, 3), 24, np.uint8)
        tile[36:36 + t.shape[0], 10:10 + t.shape[1]] = t
        cv2.putText(tile, label, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (230, 230, 230), 1, cv2.LINE_AA)
        row.append(tile)
    img = np.hstack(row)
    head = np.full((34, img.shape[1], 3), 24, np.uint8)
    cv2.putText(head, title, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(out_png), np.vstack([head, img]))


def text_report(rep, notes=()):
    """The report as plain text: every figure beside the reference's."""
    c, pl = rep["container"], rep["plate"]
    L = [f"{rep['file']}", f"checked against the reference {rep['reference']}", ""]
    L += ["CONTAINER (read back from the file)",
          f"  resolution {c['resolution'][0]} x {c['resolution'][1]}; layers {c['layers']} (reference {c['reference_layers']})",
          f"  per-layer exposure/lift table: {c['layer_table_rows_equal_to_reference']} rows equal to the reference's; "
          f"first rows {c['layer_table_head'][:1]}, normal {c['layer_table_normal']} (exposure s, layer mm, lift mm, lift mm/s)",
          f"  resin/machine file identical to the reference's: {c['resin_machine_file_identical']}; software info identical: {c['software_info_identical']}",
          f"  print time {c['print_time_s'][0]} s (reference {c['print_time_s'][1]}), volume {c['volume_ml'][0]} ml (reference {c['volume_ml'][1]}: "
          f"it has {pl['reference_objects_left_out']} more objects on its plate)", ""]
    L += ["PLATE", f"  first layer {pl['first_layer_mm2']} mm2 (reference {pl['reference_first_layer_mm2']}); "
          f"largest layer {pl['largest_layer_mm2']} mm2 (reference {pl['reference_largest_layer_mm2']})"]
    cp = rep["slice"].get("coupon")
    if isinstance(cp, dict):
        L.append(f"  coupon {cp['file']}: scale {cp['scale']}, flat on the plate, turned {cp['turned_deg']} deg, bbox corner at "
                 f"{cp['bbox_corner_mm']} mm, {cp['clearance_to_parts_mm']} mm clear of the parts; first layer {rep['slice']['first_layer_mm2']['coupon']} mm2")
    elif cp:
        L.append(f"  coupon: {cp}")
    L.append("")
    for name, p in rep["parts"].items():
        f, r, sl = p["file"], p["reference"], rep["slice"]["parts"][name]
        ac, cc = p["area_curve_vs_reference_mm2"], p["contacts_on_cosmetic_face"]
        L += [f"PART {name}",
              f"  pose: reference's rotation and compensation {sl.get('compensation', '')}; lowest point {sl['lowest_point_mm']} mm (reference {sl['reference_lowest_point_mm']}), "
              f"lifted {sl['lift_layers']} layers; registration shift {sl['registration_shift_model_mm']} mm; {100 * sl['reference_surface_unchanged']:.1f} % of the reference model's surface unchanged",
              f"  {'':34}{'file':>12}{'reference':>12}",
              f"  {'model pixels inside the file, %':34}{f['model_px_inside_file_pct']:>12}{r['model_px_inside_file_pct']:>12}",
              f"  {'first layer, mm2':34}{f['first_layer_mm2']:>12}{r['first_layer_mm2']:>12}",
              f"  {'support + base area, sum mm2':34}{p['support_area_sum_mm2'][0]:>12}{p['support_area_sum_mm2'][1]:>12}",
              f"  {'support groups not reaching plate':34}{f['support_groups_not_reaching_plate']:>12}{r['support_groups_not_reaching_plate']:>12}",
              f"  {'  their volume, mm3':34}{f['support_groups_not_reaching_plate_mm3']:>12}{r['support_groups_not_reaching_plate_mm3']:>12}",
              f"  {'islands (over 0.05 mm2)':34}{f['islands_over_0.05mm2']:>12}{r['islands_over_0.05mm2']:>12}",
              f"  {'contacts detected in the pixels':34}{f['contacts_detected']:>12}{r['contacts_detected']:>12}",
              f"  {'contact thickness p10/50/90, mm':34}{'/'.join(map(str, f['contact_d_mm'])):>16}{'/'.join(map(str, r['contact_d_mm'])):>16}",
              f"  {'contacts on the cosmetic face':34}{str((cc['file_carried'] or 0) + (cc['file_generated'] or 0)) if cc['reference'] is not None else 'n/a':>12}{str(cc['reference']):>12}",
              f"  area per layer against the reference: largest difference {ac['max_abs_diff']} mm2 (layer {ac['at_layer']}), mean {ac['mean_diff']} mm2, "
              f"{ac['layers_differing_over_1mm2']} of {ac['layers_compared']} layers differ by more than 1 mm2",
              f"  contacts by construction: {p['contacts_by_construction']['carried']} carried from the reference ({sl['contacts_adapted']}), "
              f"{p['contacts_by_construction']['generated']} generated",
              f"  islands the reference does not have (over 0.05 mm2): {p['islands_not_in_reference_count']}"
              + ("".join(f"\n    layer {i[0]} at ({i[1]}, {i[2]}) mm, {i[3]} mm2" for i in p["islands_not_in_reference_over_0.05mm2"][:12]))]
        if "starting_edge" in sl:
            e = sl["starting_edge"]
            L.append(f"  starting edge ({e['edge_length_mm']} mm long, {e['edge_height_mm'][0]}-{e['edge_height_mm'][1]} mm above the plate): "
                     f"{e['reference_tips_on_edge']} reference tips + {e['tips_added']} added; gap between tips median/max "
                     f"{e.get('reference_gap_mm', {}).get('median')}/{e.get('reference_gap_mm', {}).get('max')} -> {e.get('gap_mm', {}).get('median')}/{e.get('gap_mm', {}).get('max')} mm "
                     f"(gaps from {e['gap_split_from_mm']} mm get a tip in the middle); last tip to the edge's ends {e['reference_end_gaps_mm']} -> {e['end_gaps_mm']} mm; "
                     f"tip centres {e['tip_centre_in_from_edge_mm']} mm in from the edge; {e['braces_added']} braces between {e['columns_under_edge']} columns "
                     f"({e['neighbours_already_joined']} neighbours were already joined)")
        if sl.get("new_lowest_points"):
            L.append("  new lowest points of the changed model: " + "; ".join(f"{q['at']} {q['result']}" for q in sl["new_lowest_points"]))
        g = sl["generated"]
        L.append(f"  generated support sizes, measured on the reference: {g['sizes_measured_on_reference_mm']}")
        for nt in g["notes"]:
            L.append(f"  NOTE {nt}")
        L.append("")
    if "uvtools" in rep:
        u, v = rep["uvtools"]["file"], rep["uvtools"]["reference"]
        kinds = sorted((set(u) | set(v)) - {"opened", "error"})
        L += ["UVTOOLS print-issues (-i -s -t -e -r)", f"  opened by UVtools: {u.get('opened')}",
              "  " + "; ".join(f"{k} {u.get(k, 0)} (reference {v.get(k, 0)})" for k in kinds), ""]
    if notes:
        L += ["NOTES"] + [f"- {n}" for n in notes] + [""]
    L += ["NOT CHECKED", "Whether it prints well. No check here measures peel forces, warp, surface finish, cure, or how the supports come off."]
    return "\n".join(L) + "\n"


# ───────────────────────────────────────────────────────────── main

def run(args):
    pdir = args.profile
    profile = json.loads((pdir / "profile.json").read_text())
    pwsz.use_printer(args.printer or HERE / "printers" / profile["printer"], profile["layer_height"])
    stls = dict(p.split("=", 1) for p in args.part)
    out, ref = Pwsz(args.out), Pwsz(args.reference)
    work = args.work
    slice_rep = json.loads((work / "slice_report.json").read_text())
    rwork = args.ref_work or work.parent / "reference_check"
    rwork.mkdir(parents=True, exist_ok=True)
    rep = {"file": args.out.name, "reference": args.reference.name, "slice": slice_rep}

    # container
    first = out.layer(0)
    t_out, t_ref = out.table(), ref.table()
    same_rows = sum(a == b for a, b in zip(t_out, t_ref))
    rep["container"] = {"resolution": [int(first.shape[1]), int(first.shape[0])], "layers": out.n, "reference_layers": ref.n,
                        "layer_table_rows_equal_to_reference": f"{same_rows}/{min(out.n, ref.n)}",
                        "layer_table_head": t_out[:4], "layer_table_normal": t_out[-1],
                        "resin_machine_file_identical": out.z.read("anycubic_photon_resins.pwsp") == ref.z.read("anycubic_photon_resins.pwsp"),
                        "software_info_identical": out.z.read("software_info.conf") == ref.z.read("software_info.conf"),
                        "print_time_s": [out.info["print_time"], ref.info["print_time"]], "volume_ml": [round(out.info["volume"], 2), round(ref.info["volume"], 2)]}
    rep["parts"] = {}
    contacts_all = {"carried": [], "generated": []}
    for name, pp in profile["parts"].items():
        win = pp["window"]
        pose = json.loads((work / f"pose_{name}.json").read_text())
        region = (str(pdir / pp["region"]), 1)
        m_out = measure(args.out, out.n, pose, stls[name], win, work / f"check_{name}.npz", region)
        m_ref = measure(args.reference, ref.n, pp["pose"], pdir / pp["reference_stl"], win, rwork / f"check_{name}.npz", region)
        a, b = np.array(m_out["area_mm2"]), np.array(m_ref["area_mm2"])
        k = min(len(a), len(b))
        diff = a[:k] - b[:k]
        sa, sb = np.array(m_out["support_mm2"]), np.array(m_ref["support_mm2"])
        cs = json.loads((work / f"contacts_{name}.json").read_text())
        mesh, rmesh = trimesh.load(stls[name]), trimesh.load(pdir / pp["reference_stl"])
        cdir = profile.get("cosmetic_faces", {}).get(name)
        carried = [c["at"] for c in cs["carried"] if c["state"] != "lost"]
        gen = [c["at"] for c in cs["generated"]]
        contacts_all["carried"] += carried
        contacts_all["generated"] += gen
        # islands the file has that the reference has not (same place within 0.5 mm and 2 layers)
        ri = np.array(m_ref["island_list"]).reshape(-1, 4)
        new_isl = [i for i in m_out["island_list"] if i[3] > 0.05 and not (len(ri) and ((np.abs(ri[:, 0] - i[0]) <= 2) & (np.hypot(ri[:, 1] - i[1], ri[:, 2] - i[2]) < 0.5)).any())]
        rep["parts"][name] = {
            "file": {k2: v for k2, v in m_out.items() if k2 not in ("area_mm2", "support_mm2", "island_list", "contact_points")},
            "reference": {k2: v for k2, v in m_ref.items() if k2 not in ("area_mm2", "support_mm2", "island_list", "contact_points")},
            "area_curve_vs_reference_mm2": {"layers_compared": int(k), "max_abs_diff": round(float(np.abs(diff).max()), 2),
                                            "at_layer": int(np.abs(diff).argmax()), "mean_diff": round(float(diff.mean()), 3),
                                            "layers_differing_over_1mm2": int((np.abs(diff) > 1).sum())},
            "support_area_sum_mm2": [round(float(sa.sum()), 1), round(float(sb.sum()), 1)],
            "islands_not_in_reference_over_0.05mm2": [[int(i[0]), round(i[1], 2), round(i[2], 2), round(i[3], 3)] for i in new_isl][:40],
            "islands_not_in_reference_count": len(new_isl),
            "contacts_by_construction": {"carried": len(carried), "generated": len(gen)},
            "contacts_on_cosmetic_face": {"file_carried": on_cosmetic_face(carried, mesh, pose, cdir),
                                          "file_generated": on_cosmetic_face(gen, mesh, pose, cdir),
                                          "reference": on_cosmetic_face([c["at"] for c in cs["carried"]], rmesh, pp["pose"], cdir)}}
        log(f"{name}: {json.dumps(rep['parts'][name])[:900]}")
    # whole plate
    counts = np.load(work / "counts.npy")
    px = pwsz.PX * pwsz.PY
    ra = np.array(ref.areas())
    rep["plate"] = {"first_layer_mm2": round(float(counts[0, 0] * px), 1), "reference_first_layer_mm2": round(float(ra[0]), 1),
                    "largest_layer_mm2": round(float(counts[:, 0].max() * px), 1), "reference_largest_layer_mm2": round(float(ra.max()), 1),
                    "reference_objects_left_out": len(profile.get("objects_left_out", []))}
    if args.uvtools:
        rep["uvtools"] = {"file": uvtools(args.uvtools, args.out, work / "uvtools.txt"),
                          "reference": uvtools(args.uvtools, args.reference, rwork / "uvtools.txt")}
    stem = args.out.with_suffix("")
    Path(f"{stem} - report.json").write_text(json.dumps(rep, indent=1))
    Path(f"{stem} - report.txt").write_text(text_report(rep, args.note or []))
    box = (0, 0, pwsz.RES_X, pwsz.RES_Y)
    views(args.out, out.n, box, contacts_all, args.title or args.out.name, Path(f"{stem} - views.png"))
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--profile", type=Path, required=True)
    ap.add_argument("--reference", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True, help="the slice's work folder")
    ap.add_argument("--ref-work", type=Path, help="cache for the reference's measurements")
    ap.add_argument("--part", action="append", required=True, metavar="NAME=FILE.stl")
    ap.add_argument("--printer", type=Path)
    ap.add_argument("--uvtools", type=Path)
    ap.add_argument("--title")
    ap.add_argument("--note", action="append", help="a line for the report's NOTES (repeat)")
    rep = run(ap.parse_args())
    print(json.dumps({k: v for k, v in rep.items() if k != "slice"}, indent=1))


if __name__ == "__main__":
    main()
