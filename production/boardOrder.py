#!/usr/bin/env python3
"""JLC order files for a small scripted board: the pack, the programming jig.

    KICAD_PY production/boardOrder.py BOARD OUTDIR NAME RUN
        (from hardware/ambire-hw; refill zones and save first: it plots as saved)
    KICAD_PY production/boardOrder.py pack/pack.kicad_pcb production/pack-order pack 200
    KICAD_PY production/boardOrder.py jig/jig.kicad_pcb production/jig-order jig 5

  NAME_gerbers.zip          Gerbers (every copper layer, mask, paste, silk, Edge.Cuts) + Excellon drill
  NAME_bom-jlc.csv          Comment, Designator, Footprint, LCSC Part #
  NAME_positions-jlc.csv    Designator, Mid X, Mid Y, Layer, Rotation
  *.txt, *.pdf              copied from order-notes/ beside the board, if it has one: JLC's remark (500 characters
                            at most), a work instruction to attach, questions
  stock.txt                 JLC's own stock for each part, read live; RUN is the boards in a run
                            (a part whose stock covers fewer is SHORT)

Refuses (writes nothing) when a polarized part's silk shows no readable pin-1 mark
(scripts/checkPin1Silk.py): JLC holds the order and asks by mail for those.

The origin of the plots and the positions is the outline's bottom-left corner (as the
device board's export_fab.py does). Rotation: KiCad's angle, bottom parts as 180 - angle,
plus JLC_TURN for parts JLC's library holds turned against our footprint (the + AAA clip).
JLC's own reference differs part by part, so check every part in JLC's placement preview
before paying (README: order-time checks).
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import zipfile

import pcbnew

if len(sys.argv) != 5:
    sys.exit(__doc__)
BOARD, OUT, NAME, RUN = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
BOARD, OUT = os.path.abspath(BOARD), os.path.abspath(OUT)   # KiCad's plotter resolves a relative folder against the board's
API = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
LAYERS = [(pcbnew.F_Cu, "F_Cu"), (pcbnew.B_Cu, "B_Cu"), (pcbnew.F_Mask, "F_Mask"), (pcbnew.B_Mask, "B_Mask"),
          (pcbnew.F_Paste, "F_Paste"), (pcbnew.B_Paste, "B_Paste"), (pcbnew.F_SilkS, "F_Silkscreen"),
          (pcbnew.B_SilkS, "B_Silkscreen"), (pcbnew.Edge_Cuts, "Edge_Cuts")]


def jlc_stock(code):
    # curl, not urllib: KiCad's bundled Python ships with no CA bundle
    out = subprocess.run(["curl", "-s", "--max-time", "25", API, "-H", "content-type: application/json",
                          "-H", "user-agent: Mozilla/5.0", "--data",
                          json.dumps({"keyword": code, "currentPage": 1, "pageSize": 5})],
                         capture_output=True, text=True, check=True).stdout
    for c in ((json.loads(out).get("data") or {}).get("componentPageInfo") or {}).get("list") or []:
        if c.get("componentCode") == code:
            return c.get("stockCount") or 0, c.get("componentLibraryType"), c.get("componentModelEn")
    return None, None, None


def main():
    # JLC holds the order and asks by mail for any polarized part whose silk does not show
    # its orientation (scripts/checkPin1Silk.py); a subprocess: one LoadBoard per process
    pin1 = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                        "scripts/checkPin1Silk.py"), BOARD], capture_output=True, text=True)
    if pin1.returncode != 0:
        sys.exit("refusing to write the order set:\n" + "\n".join(
            l for l in pin1.stdout.splitlines() if l.startswith(("ERROR", "pin-1"))))
    shutil.rmtree(OUT, ignore_errors=True)
    gerb = os.path.join(OUT, "gerbers")
    os.makedirs(gerb)
    board = pcbnew.LoadBoard(BOARD)
    xs, ys = [], []
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            bb = d.GetBoundingBox()
            w = d.GetWidth() / 2e6        # the outline itself, not its stroke-widened box
            xs += [bb.GetLeft() / 1e6 + w, bb.GetRight() / 1e6 - w]
            ys += [bb.GetTop() / 1e6 + w, bb.GetBottom() / 1e6 - w]
    ox, oy = round(min(xs), 3), round(max(ys), 3)
    origin = pcbnew.VECTOR2I(pcbnew.FromMM(ox), pcbnew.FromMM(oy))
    board.GetDesignSettings().SetAuxOrigin(origin)   # in memory only: the board file is not saved

    ctl = pcbnew.PLOT_CONTROLLER(board)
    po = ctl.GetPlotOptions()
    po.SetOutputDirectory(gerb)
    po.SetUseAuxOrigin(True)
    po.SetPlotFrameRef(False)
    po.SetUseGerberProtelExtensions(True)
    po.SetSubtractMaskFromSilk(True)
    po.SetUseGerberX2format(True)
    po.SetDrillMarksType(pcbnew.DRILL_MARKS_NO_DRILL_SHAPE)
    inner = [(pcbnew.In1_Cu, "In1_Cu"), (pcbnew.In2_Cu, "In2_Cu")] if board.GetCopperLayerCount() == 4 else []
    for lid, name in LAYERS[:2] + inner + LAYERS[2:]:
        ctl.SetLayer(lid)
        ctl.OpenPlotfile(name, pcbnew.PLOT_FORMAT_GERBER, name)
        ctl.PlotLayer()
    ctl.ClosePlot()
    dw = pcbnew.EXCELLON_WRITER(board)
    dw.SetOptions(False, False, origin, False)
    dw.SetFormat(True)
    dw.CreateDrillandMapFilesSet(gerb, True, False)
    files = sorted(f for f in os.listdir(gerb) if not f.endswith(".gbrjob"))
    with zipfile.ZipFile(os.path.join(OUT, f"{NAME}_gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(os.path.join(gerb, f), f)

    # JLC's library holds these parts turned against our footprint. Each entry is read off an
    # order's placement preview: the + AAA clip came up 180 deg out on both pack orders
    # (SMT026110264254: JLC corrected it; SMT026112061272: JLC asked), the - clip came up right.
    JLC_TURN = {"C6937107": 180.0}
    bom, cpl, to_buy = {}, [], set()        # to_buy: Global Sourcing parts; JLC gives them a C number once bought
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.GetReference()
        if fp.IsExcludedFromBOM() and fp.IsExcludedFromPosFiles():
            continue                         # not assembled by JLC (the printed frame's peg holes)
        lcsc = fp.GetFieldText("LCSC Part #") if fp.HasField("LCSC Part #") else ""
        mpn = fp.GetFieldText("MPN") if fp.HasField("MPN") else ""
        if not lcsc and not mpn:
            raise SystemExit(f"{ref} has neither an LCSC part number nor a maker's")
        bottom = fp.GetLayer() == pcbnew.B_Cu
        rot = fp.GetOrientationDegrees() + JLC_TURN.get(lcsc, 0)
        x, y = fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6
        cpl.append({"Designator": ref, "Mid X": f"{x - ox:.4f}", "Mid Y": f"{oy - y:.4f}",
                    "Layer": "Bottom" if bottom else "Top", "Rotation": f"{((180.0 - rot) if bottom else rot) % 360:.1f}"})
        key = (fp.GetValue(), str(fp.GetFPID().GetLibItemName()), lcsc or mpn)
        if not lcsc:
            to_buy.add(mpn)
        bom.setdefault(key, []).append(ref)
    with open(os.path.join(OUT, f"{NAME}_bom-jlc.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (value, footprint, lcsc), refs in bom.items():
            w.writerow([value, ",".join(refs), footprint, "" if lcsc in to_buy else lcsc])
    with open(os.path.join(OUT, f"{NAME}_positions-jlc.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cpl[0]))
        w.writeheader()
        w.writerows(cpl)

    # parts the owner has bought into the JLC parts library (the BOM's LCSC number matches
    # the library entry): assembled from it, whatever JLC's public stock says
    own_stock = {"C5126845": "the magnetic male"}
    lines = []
    for (value, footprint, lcsc), refs in bom.items():
        if lcsc in to_buy:
            lines.append(f"{lcsc:9} {value[:28]:28} x{len(refs)}  BUY FIRST through JLC Global Sourcing ({len(refs) * RUN} for {RUN} boards), "
                         f"then put its C number in the board  ({','.join(refs)})")
            continue
        stock, kind, model = jlc_stock(lcsc)
        need = len(refs)
        packs = None if stock is None else stock // need
        flag = (f"own stock: {own_stock[lcsc]}, from the owner's JLC parts library" if lcsc in own_stock
                else "MISSING at JLC" if stock is None
                else f"SHORT: covers {packs} boards; pre-order it at JLC, or JLC Global Sourcing" if packs < RUN
                else f"ok: covers {packs} boards")
        lines.append(f"{lcsc:9} {model or '?':28} x{need}  JLC stock {stock}  {kind or ''}  {flag}  ({','.join(refs)})")
    open(os.path.join(OUT, "stock.txt"), "w").write("\n".join(lines) + "\n")
    notes = os.path.join(os.path.dirname(BOARD), "order-notes")
    if os.path.isdir(notes):
        for f in sorted(os.listdir(notes)):
            if f.endswith((".txt", ".pdf")):
                shutil.copy(os.path.join(notes, f), OUT)
        remark = open(os.path.join(notes, "ORDER-REMARK.txt"), encoding="utf-8").read().strip()
        if len(remark) > 500:
            raise SystemExit(f"the order's remark is {len(remark)} characters: JLC's box takes 500")
    print(f"origin ({ox}, {oy}); {len(files)} plot files; {len(cpl)} placements on "
          f"{sorted({r['Layer'] for r in cpl})}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
