"""Builds the animated assembly guide: models.js (the 3D parts) and index.html (the page).

page.html is the page: its layout, the STEPS list (each step's text, camera and animation) and the
script that plays them. This script gives it what it draws, all read only:

  docs/v4/enclosure/*.json             the case halves, the joystick's cap, the pack's tray (GLB), the
                                       populated board and the pack (KiCad's 3D export), the z stack,
                                       where the case holds the glass and the camera's head, the screws
  board/wallet.kicad_pcb               where the connectors and the pack's pads are (text parse, no KiCad)
  jig/out/base.stl, lid.stl            the programming jig's printed base and lid
  jig/geometry.py, jig/jig.kicad_pcb   the jig's heights, its spring pins and the parts on its strip
  scripts/newBoard.py                  the display's and the camera's flex dimensions (compared as text)
  jig/frozen.json                      the programming pads and the three holes

models.js holds the meshes and is rewritten only when one of them changed; index.html holds the
numbers (GEO) and stays small. The numbers are in the board's coordinates: x east, y south (KiCad's;
the page negates y), z from the board's front face toward the screen, millimetres. The meshes are in
the case's frame, as docs/v4 ships them: the same, with y north.

What the page and guide.md state as numbers is listed in FACTS and compared with those files: when
the board or the case moves, the build stops and names the sentence to correct.

    python3 build.py
"""
import array
import base64
import json
import math
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
TEMPLATE = HERE / "page.html"
OUT = HERE / "index.html"
MODELS = HERE / "models.js"
BOARD = REPO / "board/wallet.kicad_pcb"
ENC_DIR = REPO / "docs/v4/enclosure"
ENCLOSURE = ENC_DIR / "enclosure.json"
FROZEN = REPO / "jig/frozen.json"
JIG_PCB = REPO / "jig/jig.kicad_pcb"
JIG_STL = {"jigBase": REPO / "jig/out/base.stl", "jigLid": REPO / "jig/out/lid.stl"}
NEWBOARD = REPO / "scripts/newBoard.py"
LOGO = REPO / "firmware/branding/ambire_symbol_white.svg"   # inlined: the page loads no local file but models.js

sys.dont_write_bytecode = True          # this build writes models.js and index.html, nothing else
sys.path.insert(0, str(REPO / "jig"))
import geometry as JIG  # noqa: E402  (plain numbers, no imports of its own)

# footprints the page places things on: reference -> the pads that are its mounting tabs (the side a flex
# connector opens on, as scripts/checkFpc.py reads it), or None
REFS = {"J_TFT": ("41", "42"), "J_CTP": ("7", "8"), "J_CAM": ("MP",), "J1": None, "SW_AIR": None, "SW_JOY": None,
        "U11": None, "U4": None, "J_PK1": None, "J_PK2": None, "J_PK3": None, "J_PK4": None,
        "MH_PK1": None, "MH_PK2": None, "H1": None, "H2": None, "H4": None,
        "TP_3V3": None, "TP_SWDIO": None, "TP_SWCLK": None, "TP_GND": None, "TP_NRST": None,
        "TP_RSWDIO": None, "TP_RSWCLK": None}
MCU_PADS = ("TP_3V3", "TP_SWDIO", "TP_SWCLK", "TP_GND", "TP_NRST")
JIG_REFS = ("J_USB", "SW_PWR", "SW_SEL", "D_USB", "D_TGT", "U1")

# What guide.md and the page's STEPS state, each with the place that says it. check_facts() compares them
# with the files.
FACTS = {
    "screws": (3, 8, [3.8, 1.6]),                 # step 8, the opening slide: three M2 x 8, head 3.8 x 1.6
    "panel": [2.6, 4.5, 45.4, 64.41],             # guide.md step 3: 2.6 in from the sides, 4.5 from the north edge
    "cutout": [4.05, 63.41, 43.95, 68.01],        # guide.md steps 1, 3, 4
    "board": (48.0, 87.0),                        # guide.md step 1
    "cavity": 2.7,                                # guide.md step 4: between the board's back and the inside of the shell
    "screw_tip": 1.3,                             # guide.md step 8: the tip stops this far under the front face
    "thread": 4.0,                                # guide.md step 8: thread in the bezel
    "pads_under_glass": 4,                        # step 2's note: of the main MCU's five programming pads
    "spring_pins": 7,                             # the jig's spring pins (guide.md step 2)
    "foam": 0.3,                                  # step 6: the foam tape between the display and the board
    "tft_run": 16, "ctp_run": 40,                 # guide.md step 4: connector's tabs, north of the cutout
    "opens": {"J_TFT": "south", "J_CTP": "south", "J_CAM": "west"},   # steps 4 and 5
    "contacts": {"J_TFT": 40, "J_CTP": 6, "J_CAM": 24},               # steps 4 and 5
}

# The display's and the camera's flexes, from scripts/newBoard.py (which needs KiCad's Python to import): each
# number here must still stand in that file's text, or the build stops.
FLEX = {
    "TFT_LEN": 30.00, "CTP_LEN": 55.85,           # below the panel's outline
    "TFT_EXIT": 1.26, "CTP_EXIT": 3.22,           # where each flex leaves, above the module's back
    "TFT_ROOT_IN": 1.90, "TFT_ROOT_W": 39.00, "TFT_ROOT_END": 13.2,
    "TFT_TAIL_IN": 11.15, "TFT_TAIL_W": 20.50,
    "CTP_TAIL_IN": 1.90, "CTP_TAIL_W": 7.00, "CTP_FLEX_W": 14.55, "CTP_FLEX_LEN": 23.6,
    "FOLD_GAP": 0.4,                              # the touch flex folds this far outside the TFT flex
    "TAIL_BEND": 0.8,                             # a flex turns down this far off the glass's edge
    "CAM_TAIL": (12.0, 12.5), "CAM_END_DX": 0.65, "CAM_HEAD_H": 5.9,
}
FLEX_SOURCE = {
    "TFT_LEN": r"TFT_LEN, CTP_LEN = 30\.00, 55\.85", "CTP_LEN": r"TFT_LEN, CTP_LEN = 30\.00, 55\.85",
    "TFT_EXIT": r"TFT_DROP = ADHESIVE_T \+ 1\.26 \+ BOARD_T", "CTP_EXIT": r"CTP_DROP = ADHESIVE_T \+ 3\.22 \+ BOARD_T",
    "TFT_ROOT_IN": r"TFT_ROOT = \(PANEL\[0\] \+ 1\.90, 39\.00\)", "TFT_ROOT_W": r"TFT_ROOT = \(PANEL\[0\] \+ 1\.90, 39\.00\)",
    "TFT_ROOT_END": r"TFT_ROOT_END = 13\.2\b",
    "TFT_TAIL_IN": r"TFT_TAIL = \(PANEL\[0\] \+ 11\.15, 20\.50\)", "TFT_TAIL_W": r"TFT_TAIL = \(PANEL\[0\] \+ 11\.15, 20\.50\)",
    "CTP_TAIL_IN": r"CTP_TAIL = \(PANEL\[0\] \+ PANEL\[2\] - 1\.90 - 7\.00, 7\.00\)",
    "CTP_TAIL_W": r"CTP_TAIL = \(PANEL\[0\] \+ PANEL\[2\] - 1\.90 - 7\.00, 7\.00\)",
    "CTP_FLEX_W": r"CTP_FLEX = \(CTP_TAIL\[0\] \+ CTP_TAIL\[1\] - 14\.55, 14\.55\)", "CTP_FLEX_LEN": r"CTP_FLEX_LEN = 23\.6\b",
    "FOLD_GAP": r"FOLD_GAP = 0\.4\b", "TAIL_BEND": r"TAIL_BEND, TAIL_CLR = 0\.8, 0\.2",
    "CAM_TAIL": r"CAM_TAIL = \(12\.0, 12\.5\)", "CAM_END_DX": r"CAM_END_DX = 0\.65\b",
    "CAM_HEAD_H": None,                           # enclosure/generate.py, checked below
}

# What the owner said and no file records (2026-12-09): the panel rails are on the board's two long edges, east and
# west, about 10 mm wide each; the display is glued to the board only once it has settled in the bezel (step 6).
OWNER = {"rail_edges": "east-west", "rail_width": 10.0}

# What neither the files nor the owner settle, chosen here (README.md lists them; the page draws them as simple shapes).
CHOICES = {
    # How the rails are joined is not recorded. Drawn: a routed slot wide enough for the airgap switch's lever, which
    # stands past the west edge (checked below), and three tabs per rail, clear of the lever and of the two bridges
    # beside the display cutout.
    "rails": {"slot": 2.5, "tabs": [12.0, 36.0, 78.0], "tab_w": 3.0},
    "display_gap": 3.0,          # step 6: the display hangs this far off the board on its tails before the board is pressed on
    "flex_layer": 0.25,          # a folded flex's layers are drawn this far apart
    "flex_clear": 0.08,          # a flex lies this far over the tallest part under it
    "tft_fold_at": 12.9,         # the TFT tail's Z-fold: its first crease, mm from where the flex turns north
    "ctp_fold_at": 28.0,         # the touch tail's
    "cam_neck_w": 7.0, "cam_end_w": 12.5, "cam_end_len": 4.0,   # the camera flex: a neck, then the 24-contact end
    "tape_inset": 0.5,           # the foam tape, one sheet this far inside the glass's outline: it insulates the programming pads under the glass, the nearest 0.9 mm in
    "weight": [40.0, 60.0, 16.0],   # "about 300 g" as a steel block
}


# ───────────────────────────────────────────────────────────────── the board file


def footprints(pcb, refs):
    """{reference: {at, rot, back, pads: [(number, x, y)], box, fab}} in the board's frame"""
    out = {}
    for block in pcb.read_text().split("\n\t(footprint ")[1:]:
        ref = re.search(r'\(property "Reference" "([^"]+)"', block)
        at = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", block)
        layer = re.search(r'\n\t\t\(layer "([^"]+)"\)', block)
        if not (ref and at and layer) or ref.group(1) not in refs:
            continue
        x, y, rot = float(at.group(1)), float(at.group(2)), math.radians(float(at.group(3) or 0))
        place = lambda px, py: (x + px * math.cos(rot) + py * math.sin(rot), y - px * math.sin(rot) + py * math.cos(rot))
        pads = [(m.group(1), *place(float(m.group(2)), float(m.group(3))))
                for m in re.finditer(r'\n\t\t\(pad "([^"]*)" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)', block)]
        xs, ys = [p[1] for p in pads] or [x], [p[2] for p in pads] or [y]
        fab = [place(float(px), float(py))
               for m in re.finditer(r'\(fp_(?:line|rect)\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(fp_)[\s\S])*?\(layer "[FB]\.Fab"\)', block)
               for px, py in ((m.group(1), m.group(2)), (m.group(3), m.group(4)))]
        out[ref.group(1)] = {
            "at": (x, y), "back": layer.group(1) == "B.Cu", "pads": pads, "box": (min(xs), min(ys), max(xs), max(ys)),
            "fab": (min(p[0] for p in fab), min(p[1] for p in fab), max(p[0] for p in fab), max(p[1] for p in fab)) if fab else None,
        }
    missing = sorted(set(refs) - set(out))
    if missing:
        raise RuntimeError(f"{pcb}: footprints not found: {missing}")
    return out


def opening(fp, ref):
    """the side a flex connector opens on: from its contact row toward its mounting tabs (scripts/checkFpc.py's rule)"""
    tabs = [p for p in fp[ref]["pads"] if p[0] in REFS[ref]]
    row = [p for p in fp[ref]["pads"] if p[0] not in REFS[ref]]
    dx = sum(p[1] for p in tabs) / len(tabs) - sum(p[1] for p in row) / len(row)
    dy = sum(p[2] for p in tabs) / len(tabs) - sum(p[2] for p in row) / len(row)
    if abs(dx) > abs(dy):
        return "east" if dx > 0 else "west"
    return "south" if dy > 0 else "north"


def contact_row(fp, ref):
    """the contact pads of a flex connector: [(x, y)]"""
    return [(p[1], p[2]) for p in fp[ref]["pads"] if p[0] not in REFS[ref]]


def check_facts(fp, enc, frozen):
    wrong = []

    def expect(ok, what):
        if not ok:
            wrong.append(what)

    near = lambda a, b, tol=0.011: len(a) == len(b) and all(abs(p - q) <= tol for p, q in zip(a, b))
    s, z = enc["screws"], enc["z"]
    n, length, head = FACTS["screws"]
    expect(len(s["holes"]) == n and s["length"] == length and s["head"] == head,
           f"screws: the case takes {len(s['holes'])}x M2x{s['length']} (head {s['head']}); the text says {n}x M2x{length}")
    expect(near(enc["panel"], FACTS["panel"]), f"the glass in the case is at {enc['panel']}; guide.md step 3 gives {FACTS['panel']}")
    expect(len(enc["board"]["slots"]) == 1 and near(enc["board"]["slots"][0], FACTS["cutout"]),
           f"the display cutout is {enc['board']['slots']}; guide.md and the page assume {FACTS['cutout']}")
    expect(near((enc["board"]["w"], enc["board"]["h"]), FACTS["board"]), f"the board is {enc['board']['w']} x {enc['board']['h']}")
    cavity = z["boardBack"] - z["floorIn"]
    expect(abs(z["panel"][0] - FACTS["foam"]) < 0.011, f"the case leaves {z['panel'][0]} mm under the display; step 6 says {FACTS['foam']} mm of foam tape")
    expect(abs(cavity - FACTS["cavity"]) < 0.05, f"{cavity:.2f} mm behind the board; guide.md step 4 says {FACTS['cavity']}")
    tip = z["top"] - (s["seat"] + s["length"])
    expect(abs(tip - FACTS["screw_tip"]) < 0.05, f"the screw's tip stops {tip:.2f} mm under the front face; guide.md step 8 says {FACTS['screw_tip']}")
    thread = s["seat"] + s["length"] - z["split"]
    expect(abs(thread - FACTS["thread"]) < 0.1, f"{thread:.2f} mm of thread in the bezel; guide.md step 8 says about {FACTS['thread']}")
    holes = sorted(tuple(fp[h]["at"]) for h in ("H1", "H2", "H4"))
    expect(near(sum(sorted(map(tuple, s["holes"])), ()), sum(holes, ())), f"the screws' holes {s['holes']} are not the board's H1, H2, H4 {holes}")
    for name, at in {**frozen["pads"], **frozen["holes"]}.items():
        expect(near(fp[name]["at"], at), f"{name} is at {fp[name]['at']} on the board, {at} in jig/frozen.json")
    for name, at in {**JIG.PADS, **JIG.HOLES}.items():
        expect(near(fp[name]["at"], at), f"{name} is at {fp[name]['at']} on the board, {at} in jig/geometry.py")
    expect(len(JIG.PADS) == FACTS["spring_pins"], f"the jig has {len(JIG.PADS)} spring pins; step 2 says {FACTS['spring_pins']}")
    g = enc["panel"]
    under = [p for p in MCU_PADS if g[0] < fp[p]["at"][0] < g[2] and g[1] < fp[p]["at"][1] < g[3]]
    expect(len(under) == FACTS["pads_under_glass"], f"{len(under)} of the MCU's pads are under the glass ({under}); step 2 says {FACTS['pads_under_glass']}")
    for ref, side in FACTS["opens"].items():
        expect(opening(fp, ref) == side, f"{ref} opens {opening(fp, ref)}; the text says {side}")
    for ref, count in FACTS["contacts"].items():
        expect(len(contact_row(fp, ref)) == count, f"{ref} has {len(contact_row(fp, ref))} contacts; the text says {count}")
    north = FACTS["cutout"][1]
    for ref, key in (("J_TFT", "tft_run"), ("J_CTP", "ctp_run")):
        run = north - max(p[2] for p in fp[ref]["pads"] if p[0] in REFS[ref])
        expect(abs(run - FACTS[key]) < 1.0, f"{ref}'s tabs are {run:.1f} mm north of the cutout; guide.md step 4 says about {FACTS[key]}")
    text = NEWBOARD.read_text()
    for key, pattern in FLEX_SOURCE.items():
        if pattern:
            expect(re.search(pattern, text), f"FLEX[{key!r}] = {FLEX[key]} is no longer what scripts/newBoard.py says (/{pattern}/)")
    expect(re.search(r"^CAM_HEAD_H = 5\.9\b", (REPO / "enclosure/generate.py").read_text(), re.M),
           f"FLEX['CAM_HEAD_H'] = {FLEX['CAM_HEAD_H']} is no longer enclosure/generate.py's")
    expect(abs((g[2] - g[0]) - 42.80) < 0.011, f"the glass is {g[2] - g[0]:.2f} wide; the flexes' places assume Newhaven's 42.80")
    if wrong:
        raise RuntimeError("the text and the board or case files disagree:\n  " + "\n  ".join(wrong))
    return {"cavity": cavity, "screw_tip": tip, "thread": thread, "under_glass": under}


# ───────────────────────────────────────────────────────────────── the 3D export of the board


class Mesh:
    """The populated board's fitted parts (docs/v4/enclosure/board.json), as triangle boxes: enough to ask how tall
    the parts are under a place, and where a part's body ends."""

    def __init__(self, data):
        raw = base64.b64decode(data["bin"])
        lo, sc = data["lo"], data["scale"]
        self.tris = []                       # (x0, x1, y0, y1, z0, z1), y south
        for c in data["chunks"]:
            if c["role"] != "part":
                continue
            v = array.array("H")
            v.frombytes(raw[c["vo"]:c["vo"] + c["vc"] * 6])
            i = array.array("H")
            i.frombytes(raw[c["io"]:c["io"] + c["ic"] * 2])
            if sys.byteorder != "little":
                v.byteswap()
                i.byteswap()
            xs = [lo[0] + sc[0] * q for q in v[0::3]]
            ys = [-(lo[1] + sc[1] * q) for q in v[1::3]]
            zs = [lo[2] + sc[2] * q for q in v[2::3]]
            for a, b, d in zip(i[0::3], i[1::3], i[2::3]):
                self.tris.append((min(xs[a], xs[b], xs[d]), max(xs[a], xs[b], xs[d]), min(ys[a], ys[b], ys[d]),
                                  max(ys[a], ys[b], ys[d]), min(zs[a], zs[b], zs[d]), max(zs[a], zs[b], zs[d])))

    def back_top(self, x0, y0, x1, y1):
        """z of the tallest part on the back in a rectangle (the lowest z of any triangle reaching into it), or None"""
        zs = [t[4] for t in self.tris if t[0] < x1 and t[1] > x0 and t[2] < y1 and t[3] > y0 and t[4] < -1.02]
        return min(zs) if zs else None

    def body(self, x0, y0, x1, y1, taller_than):
        """(x0, y0, x1, y1, top z) of what stands more than `taller_than` off the back in a rectangle"""
        hit = [t for t in self.tris if t[0] >= x0 and t[1] <= x1 and t[2] >= y0 and t[3] <= y1 and t[4] < -1.0 - taller_than]
        if not hit:
            raise RuntimeError(f"no part taller than {taller_than} mm on the back in x {x0}-{x1}, y {y0}-{y1}")
        return (min(t[0] for t in hit), min(t[2] for t in hit), max(t[1] for t in hit), max(t[3] for t in hit), min(t[4] for t in hit))


def flexes(fp, enc, mesh):
    """Each flex as the page draws it: where it leaves, where it turns, how high it lies, where its end goes, and the
    length left over that its fold takes up. y is KiCad's (south positive)."""
    z, g = enc["z"], enc["panel"]
    cut = enc["board"]["slots"][0]
    k, clr = CHOICES["flex_layer"], CHOICES["flex_clear"]
    back, floor = z["boardBack"], z["floorIn"]
    glass_s = g[3]
    out = {}

    # the TFT flex: a 39 mm root off the glass's south edge, then the 20.5 mm tail, into the TFT connector
    root_x = (g[0] + FLEX["TFT_ROOT_IN"], g[0] + FLEX["TFT_ROOT_IN"] + FLEX["TFT_ROOT_W"])
    tail_x = (g[0] + FLEX["TFT_TAIL_IN"], g[0] + FLEX["TFT_TAIL_IN"] + FLEX["TFT_TAIL_W"])
    conn = mesh.body(fp["J_TFT"]["box"][0] - 2.5, fp["J_TFT"]["box"][1] - 1.5, fp["J_TFT"]["box"][2] + 2.5, fp["J_TFT"]["box"][3] + 5.5, 1.2)
    tft = fold_plan(mesh, "the TFT flex", back, floor, k, clr, length=FLEX["TFT_LEN"], exit_z=z["panel"][0] + FLEX["TFT_EXIT"],
                    glass_s=glass_s, fold_y=glass_s + FLEX["TAIL_BEND"], tip_y=max(contact_row(fp, "J_TFT")[0][1], conn[1] + 0.3),
                    mouth_y=conn[3], a=CHOICES["tft_fold_at"], wide=root_x, wide_len=FLEX["TFT_ROOT_END"], narrow=tail_x, cut_n=cut[1])
    tft.update(conn=[round(v, 3) for v in conn])
    out["tft"] = tft

    # the touch flex: 14.55 mm wide (its root and the stiffened block), then the 7 mm tail; outside the TFT flex
    ctp_tail_x = (g[2] - FLEX["CTP_TAIL_IN"] - FLEX["CTP_TAIL_W"], g[2] - FLEX["CTP_TAIL_IN"])
    block_x = (ctp_tail_x[1] - FLEX["CTP_FLEX_W"], ctp_tail_x[1])
    fab = fp["J_CTP"]["fab"]
    if not fab:
        raise RuntimeError("J_CTP has no Fab outline to draw it from")
    if mesh.back_top(*fab) is not None:
        raise RuntimeError("the board's 3D export now has a part at the touch connector: draw that instead of the box (page.html, 'ctpConn')")
    ctp = fold_plan(mesh, "the touch flex", back, floor, k, clr, length=FLEX["CTP_LEN"], exit_z=z["panel"][0] + FLEX["CTP_EXIT"],
                    glass_s=glass_s, fold_y=glass_s + FLEX["TAIL_BEND"] + FLEX["FOLD_GAP"],
                    tip_y=max(contact_row(fp, "J_CTP")[0][1], fab[1] + 0.3), mouth_y=fab[3], a=CHOICES["ctp_fold_at"],
                    wide=block_x, wide_len=FLEX["CTP_FLEX_LEN"], narrow=ctp_tail_x, cut_n=cut[1],
                    top_under=tft["zc"] - 2 * k - 0.3)          # its top layer clear of the TFT flex's, which it lies over
    ctp.update(conn=[*(round(v, 3) for v in fab), back - 2.0])
    out["ctp"] = ctp
    for name, f in out.items():
        if not (cut[1] < f["foldY"] < cut[3] and cut[0] < f["x"][0][1] and f["x"][0][2] < cut[2]):
            raise RuntimeError(f"{name}: it does not go through the cutout {cut}")
        if f["zc"] < f["conn"][4] + 0.05:
            raise RuntimeError(f"{name}: it meets its connector above the connector's top")

    # The camera: its head where the shell's window seats it, its flex east into the camera connector. The flex is
    # longer than its run, and the head stands closer to the connector than a flat fold needs: the rest stands as a
    # loop between them (up the head's side, over, back down, into the connector), as high as its length makes it.
    cam = enc["camera"]
    conn = mesh.body(fp["J_CAM"]["box"][0] - 3.5, fp["J_CAM"]["box"][1] - 1.5, fp["J_CAM"]["box"][2] + 1.5, fp["J_CAM"]["box"][3] + 1.5, 0.8)
    if mesh.back_top(cam[0], cam[1], cam[2], cam[3]) is not None:
        raise RuntimeError("a part stands under the camera's head")
    row = contact_row(fp, "J_CAM")
    yc = (min(p[1] for p in row) + max(p[1] for p in row)) / 2
    length = sum(FLEX["CAM_TAIL"]) / 2
    tip_x, mouth_x = fp["J_CAM"]["at"][0] + FLEX["CAM_END_DX"], conn[0]
    half = CHOICES["cam_end_w"] / 2
    under = mesh.back_top(cam[2], yc - half, mouth_x - 0.05, yc + half)
    z_root = back - 0.3                                        # the flex leaves the head at its foot
    z_tip = min(under if under is not None else back, back - 0.4) - clr
    stub, x2 = 0.1, cam[2] + 0.75                              # x2: the crease before the connector
    c = tip_x - x2
    t0 = z_root - z_tip                                        # the tip's layer, from the root's, away from the board
    top_max = floor + 0.35                                     # the loop stands no nearer the shell's floor than this
    # the plain loop: up r, east to just short of the connector, straight back down to the crease
    x1 = mouth_x - 0.15
    need = lambda r: stub + r + (x1 - cam[2] - stub) + math.hypot(x1 - x2, r - t0) + c
    lo_r, hi_r = t0, 20.0
    if need(lo_r) > length:
        raise RuntimeError(f"the camera flex ({length} mm) is too short for the loop the page draws; lay it flat instead")
    for _ in range(60):
        mid = (lo_r + hi_r) / 2
        lo_r, hi_r = (mid, hi_r) if need(mid) < length else (lo_r, mid)
    r = lo_r
    if z_root - r >= top_max:
        seg = [stub, r, x1 - cam[2] - stub, 0.0, 0.0, math.hypot(x1 - x2, r - t0), c]
        beta = math.degrees(math.atan2(r - t0, x1 - x2))
    else:
        # too tall: the loop's top runs on over the connector's edge and doubles back there, one layer under itself
        r = z_root - top_max
        z_b = conn[4] - clr                                    # the doubled-back layer, on the connector's top
        link, xb = z_b - top_max, mouth_x - 0.1
        diag = math.hypot(xb - x2, z_tip - z_b)
        x1 = (length - stub - r - link - diag - c + cam[2] + stub + xb) / 2
        if link < 0.1 or x1 - xb < 0 or x1 > conn[2] - 0.5:
            raise RuntimeError(f"the camera flex's loop does not fit between the head, the connector's top and the shell's floor "
                               f"(layers {link:.2f} apart, over the connector to x {x1:.2f})")
        seg = [stub, r, x1 - cam[2] - stub, link, x1 - xb, diag, c]
        beta = math.degrees(math.atan2(z_tip - z_b, xb - x2))
    out["cam"] = {"len": length, "run": round(tip_x - cam[2], 3), "root": [cam[2], round(yc, 3), round(z_root, 3)],
                  "seg": [round(v, 3) for v in seg], "ang": [90, -90, -90, -90, round(beta, 2), round(180 - beta, 2)],
                  "tip": [round(tip_x, 3), round(z_tip, 3)], "mouthX": round(mouth_x, 3), "top": round(z_root - r, 3),
                  "w": [[0, -CHOICES["cam_neck_w"] / 2, CHOICES["cam_neck_w"] / 2],
                        [round(length - CHOICES["cam_end_len"], 3), -half, half]],
                  "headH": FLEX["CAM_HEAD_H"]}
    return out


def fold_plan(mesh, name, back, floor, k, clr, *, length, exit_z, glass_s, fold_y, tip_y, mouth_y, a, wide, wide_len, narrow,
              cut_n, top_under=None):
    """A display flex on the back. It leaves the glass at exit_z, runs south to fold_y and turns down through the
    cutout, then north on its top layer, steps down twice in a Z `over` long, and ends at tip_y on its low layer, zc.
    Each layer lies `clr` over the tallest part under it; `a` is the first crease, from the turn."""
    s0, run = fold_y - glass_s, fold_y - tip_y
    zc = back - clr
    for _ in range(6):                           # the layers' places depend on how high the flex lies
        drop = exit_z - (zc - 2 * k)
        over = (length - s0 - drop - 2 * k - run) / 2
        wide_end = fold_y - (wide_len - s0 - drop)                # on the back: the wide part's north end
        c1, c2 = fold_y - a, fold_y - a + over                    # the Z: its north crease, its south crease
        over_part = lambda *rects: min([t for t in (mesh.back_top(*r) for r in rects if r[1] < r[3]) if t is not None] + [back]) - clr
        top = over_part((wide[0], wide_end, wide[1], cut_n), (narrow[0], c1, narrow[1], wide_end))
        if top_under is not None:
            top = min(top, top_under)
        zc = min(over_part((narrow[0], mouth_y + 0.2, narrow[1], c2)), over_part((narrow[0], c1, narrow[1], c2)) + k, top + 2 * k)
    if over < 0.3:
        raise RuntimeError(f"{name}: {2 * over + 2 * k:.2f} mm of slack, nothing to fold")
    c = run - a + over
    if c1 < mouth_y + 0.3:
        raise RuntimeError(f"{name}: its Z-fold's north crease (y {c1:.2f}) is in the connector (mouth y {mouth_y:.2f}): lower CHOICES' fold_at")
    if c2 > wide_end - 0.2:
        raise RuntimeError(f"{name}: its Z-fold reaches y {c2:.2f}, into the wide part (ends y {wide_end:.2f}): raise CHOICES' fold_at")
    if zc - 2 * k < floor + 0.2:
        raise RuntimeError(f"{name}: its top layer at z {zc - 2 * k:.2f} does not fit under the shell's floor ({floor:.2f})")
    return {"len": length, "s0": round(s0, 3), "drop": round(drop, 3), "a": a, "over": round(over, 3), "c": round(c, 3),
            "exitZ": round(exit_z, 3), "zc": round(zc, 3), "y0": glass_s, "foldY": round(fold_y, 3), "tipY": round(tip_y, 3),
            "mouthY": round(mouth_y, 3), "slack": round(2 * over + 2 * k, 2), "wideEnd": round(wide_end, 3),
            "creases": [round(c1, 3), round(c2, 3)], "x": [[0, *wide], [wide_len, *narrow]]}


# ───────────────────────────────────────────────────────────────── the jig


def stl_triangles(path, to_case):
    """a binary STL's triangles, each point through to_case(x, y, z), as base64 float32 (9 per triangle)"""
    raw = path.read_bytes()
    n = struct.unpack_from("<I", raw, 80)[0]
    if len(raw) != 84 + 50 * n:
        raise RuntimeError(f"{path}: not a binary STL")
    out = array.array("f")
    for i in range(n):
        v = struct.unpack_from("<9f", raw, 84 + 50 * i + 12)
        for j in (0, 3, 6):
            out.extend(to_case(v[j], v[j + 1], v[j + 2]))
    if sys.byteorder != "little":
        out.byteswap()
    return base64.b64encode(out.tobytes()).decode(), n


def jig():
    """The jig in the page's frame (x east, y north, z from the device's front toward the screen), the device face
    down on it: the bench is at +z. jig/makeFixture.py's model has a board point (x, y south) at (-x, -y), z up
    from the base's top face; both maps below are turns, not mirrors."""
    dev_front = JIG.FOOT_H + JIG.JIG_T + JIG.GAP
    lid_top = dev_front + JIG.DEVICE_T + JIG.BOSS_H + JIG.LID_T
    base, n_base = stl_triangles(JIG_STL["jigBase"], lambda x, y, z: (-x, y, dev_front - z))
    # the lid's STL lies plate down for printing: turned over about X, its top face at z 0
    lid, n_lid = stl_triangles(JIG_STL["jigLid"], lambda x, y, z: (-x, -y, dev_front - (lid_top - z)))
    parts = footprints(JIG_PCB, JIG_REFS)
    geo = {
        "outline": list(JIG.JIG_OUTLINE), "z": [JIG.GAP, JIG.GAP + JIG.JIG_T], "baseZ": [dev_front, dev_front + JIG.BASE_T],
        "lidZ": [-JIG.DEVICE_T - JIG.BOSS_H - JIG.LID_T, -JIG.DEVICE_T - JIG.BOSS_H],
        "pins": [list(v) for v in JIG.PADS.values()], "poles": [list(v) for v in JIG.HOLES.values()],
        "parts": {r: [round(v, 3) for v in parts[r]["at"]] for r in JIG_REFS},
    }
    return geo, {"jigBase": base, "jigLid": lid}, (n_base, n_lid)


# ───────────────────────────────────────────────────────────────── the files


def main():
    enc = json.loads(ENCLOSURE.read_text())
    frozen = json.loads(FROZEN.read_text())
    fp = footprints(BOARD, REFS)
    got = check_facts(fp, enc, frozen)
    board3d = json.loads((ENC_DIR / "board.json").read_text())
    flex = flexes(fp, enc, Mesh(board3d))
    jig_geo, jig_meshes, jig_tris = jig()

    rails = {**CHOICES["rails"], "edges": OWNER["rail_edges"], "width": OWNER["rail_width"]}
    lever = fp["SW_AIR"]["box"]
    reach = -board3d["lo"][0]                      # how far the tallest thing on the west edge stands past it
    if reach > rails["slot"] - 0.2:
        raise RuntimeError(f"a part stands {reach:.2f} mm past the west edge: the rails' slot ({rails['slot']} mm) is too narrow")
    cut = enc["board"]["slots"][0]
    for t in rails["tabs"]:
        if lever[1] - 2 < t < lever[3] + 2 or cut[1] - 2 < t < cut[3] + 2:
            raise RuntimeError(f"a rail tab at y {t} is at the airgap switch's lever or at a bridge beside the cutout")
    over_min = min(flex["tft"]["over"], flex["ctp"]["over"])
    gap = min(CHOICES["display_gap"], 2 * over_min - 0.2)   # the tails' folds give this much
    geo = {
        "generatedFrom": enc["generated_from"],
        "fp": {r: {"at": [round(v, 3) for v in fp[r]["at"]], "box": [round(v, 3) for v in fp[r]["box"]]} for r in REFS},
        "flex": flex, "jig": jig_geo, "rails": rails,
        "layer": CHOICES["flex_layer"], "tapeInset": CHOICES["tape_inset"], "weight": CHOICES["weight"],
        "displayGap": round(gap, 2),
    }

    # models.js: the meshes, as the case's page ships them (text), plus the jig's two prints
    models = {"enclosure": {k: enc[k] for k in ("board", "z", "panel", "viewingArea", "pack", "camera", "screws", "maskBack", "flame")},
              "scheme": next(s for s in enc["schemes"] if s["id"] == "black"),
              "board": board3d, "pack": json.loads((ENC_DIR / "pack.json").read_text()), **jig_meshes}
    for part in ("bezel", "shell", "joycap", "tray"):
        models[part] = json.loads((REPO / "docs/v4" / enc["parts"][part]).read_text())["glb"]
    text = "// Written by build.py from docs/v4/enclosure/ and jig/out/: do not edit.\nwindow.AMBIRE_ICE_MODELS = " + \
        json.dumps(models, separators=(",", ":")) + ";\n"
    if not MODELS.exists() or MODELS.read_text() != text:
        MODELS.write_text(text)
        print(f"wrote {MODELS.relative_to(REPO)}: {len(text) / 1e6:.1f} MB (jig base {jig_tris[0]} triangles, lid {jig_tris[1]})")
    else:
        print(f"{MODELS.relative_to(REPO)}: unchanged")

    page = TEMPLATE.read_text()
    logo = base64.b64encode(LOGO.read_bytes()).decode()
    for token, value, times in (("__LOGO__", logo, 2), ("__GEO__", json.dumps(geo, separators=(",", ":")), 1)):
        if page.count(token) != times:
            raise RuntimeError(f"page.html must hold {token} {times} time(s)")
        page = page.replace(token, value)
    OUT.write_text(page)
    print(f"wrote {OUT.relative_to(REPO)}: {len(page) / 1e3:.0f} kB")
    print(f"checked against the board and the case: {got['cavity']:.2f} mm behind the board, the screw's tip "
          f"{got['screw_tip']:.2f} mm under the front face, {got['thread']:.2f} mm of thread, "
          f"{len(got['under_glass'])} MCU pads under the glass")
    for name, what in (("tft", "the TFT flex"), ("ctp", "the touch flex")):
        f = flex[name]
        print(f"{what}: turns down at y {f['foldY']}, low layer z {f['zc']}, top layer z {f['zc'] - 2 * CHOICES['flex_layer']:.2f}; "
              f"{f['slack']} mm of slack -> a Z {f['over']} mm long at y {f['creases'][0]}-{f['creases'][1]}; its wide part ends "
              f"y {f['wideEnd']}, its end at y {f['tipY']} (connector's mouth y {f['mouthY']})")
    c = flex["cam"]
    print(f"the camera flex: {c['len']} mm over a {c['run']} mm run -> a loop to z {c['top']} between the head and the "
          f"connector's mouth (x {c['mouthX']}), end at x {c['tip'][0]}, z {c['tip'][1]}")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        sys.exit(f"build.py: {error}")
