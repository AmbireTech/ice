"""Builds index.html, the step-by-step assembly guide, from guide.md.

guide.md is the text: one slide per `### N. Title` step (and one per plain `## Title`), its `####` sections are the
slide's blocks. page.html is the layout. The board maps are drawn here from the files the board and the case are built
from, read only:

  board/wallet.kicad_pcb               where the connectors, pads and parts are (text parse, no KiCad needed)
  docs/v4/enclosure/enclosure.json     where the case holds the glass and the camera's head; the screws
  jig/frozen.json                      the programming pads and the three holes the jig was ordered for

The board's frame is KiCad's: x east, y south, millimetres from the outline's north-west corner, seen from the front.
A map of the back is mirrored, so it shows the board as it lies on the bench.

The numbers guide.md states are checked against those files (FACTS below): if the board or the case moves, the build
stops and names the sentence to correct.

    python3 build.py
"""
import base64
import html
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
GUIDE = HERE / "guide.md"
TEMPLATE = HERE / "page.html"
OUT = HERE / "index.html"
BOARD = REPO / "board/wallet.kicad_pcb"
ENCLOSURE = REPO / "docs/v4/enclosure/enclosure.json"
FROZEN = REPO / "jig/frozen.json"
LOGO = REPO / "firmware/branding/ambire_symbol_white.svg"   # inlined, so the page asks the network for nothing

STEP_SECTIONS = ["You need", "Do", "Right when", "Can go wrong", "Open", "Picture", "Sources"]
SECTION_CLASS = {"You need": "need", "Do": "do", "Right when": "ok", "Can go wrong": "bad", "Open": "open", "Sources": "src"}

# footprints the maps draw: reference -> the pads that are its mounting tabs (the side a flex connector opens on,
# as scripts/checkFpc.py reads it), or None
REFS = {"J_TFT": ("41", "42"), "J_CTP": ("7", "8"), "J_CAM": ("MP",), "J1": None, "SW_AIR": None, "SW_JOY": None,
        "U11": None, "U4": None, "LS1": None, "J_PK1": None, "J_PK2": None, "J_PK3": None, "J_PK4": None,
        "MH_PK1": None, "MH_PK2": None, "H1": None, "H2": None, "H4": None,
        "TP_3V3": None, "TP_SWDIO": None, "TP_SWCLK": None, "TP_GND": None, "TP_NRST": None,
        "TP_RSWDIO": None, "TP_RSWCLK": None}
MCU_PADS = ("TP_3V3", "TP_SWDIO", "TP_SWCLK", "TP_GND", "TP_NRST")

# docs/design.md, "Display tails" (scripts/newBoard.py holds the same numbers but needs KiCad's Python to import):
# x of each tail's lane on the board, the touch flex's stiffened block, where it ends on the back
TFT_TAIL_X = (13.75, 34.25)
CTP_TAIL_X = (36.5, 43.5)
CTP_BLOCK = (28.95, 43.5, 54.4)     # x0, x1, its north end (y)

# What guide.md states, each with the place that says it. check_facts() compares them with the files.
FACTS = {
    "screws": (3, 8, [3.8, 1.6]),                 # step 8 and "Parts": three M2 x 8, head 3.8 x 1.6
    "panel": [2.6, 4.5, 45.4, 64.41],             # step 3: 2.6 in from the sides, 4.5 from the north edge
    "cutout": [4.05, 63.41, 43.95, 68.01],        # steps 1, 3, 4
    "board": (48.0, 87.0),                        # step 1
    "cavity": 2.7,                                # step 4: between the board's back and the inside of the shell
    "screw_tip": 1.3,                             # step 8: the tip stops this far under the front face
    "thread": 4.0,                                # step 8: thread in the bezel
    "pads_under_glass": 4,                        # steps 2 and 3: of the main MCU's five programming pads
    "tft_run": 16, "ctp_run": 40,                 # step 4: connector's mouth, north of the cutout
    "block_end": 9,                               # step 4: the stiffened block ends this far north of the cutout
    "opens": {"J_TFT": "south", "J_CTP": "south", "J_CAM": "west"},   # steps 4 and 5
}


# ───────────────────────────────────────────────────────────────── the files


def footprints(pcb):
    """{reference: {at, back, pads: [(number, x, y)], box}} in the board's frame, for REFS"""
    out = {}
    for block in pcb.read_text().split("\n\t(footprint ")[1:]:
        ref = re.search(r'\(property "Reference" "([^"]+)"', block)
        at = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", block)
        layer = re.search(r'\n\t\t\(layer "([^"]+)"\)', block)
        if not (ref and at and layer) or ref.group(1) not in REFS:
            continue
        x, y, rot = float(at.group(1)), float(at.group(2)), math.radians(float(at.group(3) or 0))
        pads = []
        for m in re.finditer(r'\n\t\t\(pad "([^"]*)" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)', block):
            px, py = float(m.group(2)), float(m.group(3))
            pads.append((m.group(1), x + px * math.cos(rot) + py * math.sin(rot), y - px * math.sin(rot) + py * math.cos(rot)))
        xs, ys = [p[1] for p in pads] or [x], [p[2] for p in pads] or [y]
        out[ref.group(1)] = {"at": (x, y), "back": layer.group(1) == "B.Cu", "pads": pads,
                             "box": (min(xs), min(ys), max(xs), max(ys))}
    missing = sorted(set(REFS) - set(out))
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


def mouth(fp, ref):
    """y of a south-opening connector's mounting tabs: where its tail goes in"""
    return max(p[2] for p in fp[ref]["pads"] if p[0] in REFS[ref])


def check_facts(fp, enc, frozen):
    wrong = []

    def expect(ok, what):
        if not ok:
            wrong.append(what)

    near = lambda a, b, tol=0.011: all(abs(p - q) <= tol for p, q in zip(a, b)) and len(a) == len(b)
    s, z = enc["screws"], enc["z"]
    n, length, head = FACTS["screws"]
    expect(len(s["holes"]) == n and s["length"] == length and s["head"] == head,
           f"screws: the case takes {len(s['holes'])}x M2x{s['length']} (head {s['head']}); guide.md says {n}x M2x{length}")
    expect(near(enc["panel"], FACTS["panel"]), f"the glass in the case is at {enc['panel']}; guide.md step 3 gives {FACTS['panel']}")
    expect(len(enc["board"]["slots"]) == 1 and near(enc["board"]["slots"][0], FACTS["cutout"]),
           f"the display cutout is {enc['board']['slots']}; guide.md and the maps assume {FACTS['cutout']}")
    expect(near((enc["board"]["w"], enc["board"]["h"]), FACTS["board"]), f"the board is {enc['board']['w']} x {enc['board']['h']}")
    cavity = z["boardBack"] - z["floorIn"]
    expect(abs(cavity - FACTS["cavity"]) < 0.05, f"{cavity:.2f} mm behind the board; guide.md step 4 says {FACTS['cavity']}")
    tip = z["top"] - (s["seat"] + s["length"])
    expect(abs(tip - FACTS["screw_tip"]) < 0.05, f"the screw's tip stops {tip:.2f} mm under the front face; guide.md step 8 says {FACTS['screw_tip']}")
    thread = s["seat"] + s["length"] - z["split"]
    expect(abs(thread - FACTS["thread"]) < 0.1, f"{thread:.2f} mm of thread in the bezel; guide.md step 8 says about {FACTS['thread']}")
    holes = sorted(tuple(fp[h]["at"]) for h in ("H1", "H2", "H4"))
    expect(near(sum(sorted(map(tuple, s["holes"])), ()), sum(holes, ())), f"the screws' holes {s['holes']} are not the board's H1, H2, H4 {holes}")
    for name, at in {**frozen["pads"], **frozen["holes"]}.items():
        expect(near(fp[name]["at"], at), f"{name} is at {fp[name]['at']} on the board, {at} in jig/frozen.json")
    g = enc["panel"]
    under = [p for p in MCU_PADS if g[0] < fp[p]["at"][0] < g[2] and g[1] < fp[p]["at"][1] < g[3]]
    expect(len(under) == FACTS["pads_under_glass"], f"{len(under)} of the MCU's pads are under the glass ({under}); guide.md steps 2 and 3 say {FACTS['pads_under_glass']}")
    for ref, side in FACTS["opens"].items():
        expect(opening(fp, ref) == side, f"{ref} opens {opening(fp, ref)}; guide.md says {side}")
    north = FACTS["cutout"][1]
    for ref, key in (("J_TFT", "tft_run"), ("J_CTP", "ctp_run")):
        run = north - mouth(fp, ref)
        expect(abs(run - FACTS[key]) < 1.0, f"{ref}'s mouth is {run:.1f} mm north of the cutout; guide.md step 4 says about {FACTS[key]}")
    expect(abs(north - CTP_BLOCK[2] - FACTS["block_end"]) < 0.5, "the touch flex's stiffened block: step 4's distance")
    for ref, lane in (("J_TFT", TFT_TAIL_X), ("J_CTP", CTP_TAIL_X)):
        expect(abs(fp[ref]["at"][0] - sum(lane) / 2) < 0.3, f"{ref} (x {fp[ref]['at'][0]}) is not centred on its tail's lane {lane} (docs/design.md)")
    if wrong:
        raise RuntimeError("guide.md and the board or case files disagree:\n  " + "\n  ".join(wrong))
    return {"cavity": cavity, "screw_tip": tip, "thread": thread, "under_glass": under}


# ───────────────────────────────────────────────────────────────── the maps

W, H, R = 48.0, 87.0, 4.0
VIEW = (-33.0, -11.0, 114.0, 108.0)     # x, y, width, height (mm)
LEFT, RIGHT = -2.0, 50.0                # where the labels beside the board start
LINE = 2.7                              # label line pitch


class Map:
    def __init__(self, face, enc, fp):
        self.back = face == "back"
        self.fp = fp
        self.shapes, self.labels = [], []
        self.shapes.append(f'<rect class="pcb" x="0" y="0" width="{W}" height="{H}" rx="{R}"/>')
        self.rect(FACTS["cutout"], "cut")
        for h in ("H1", "H2", "H4"):
            self.circle(fp[h]["at"], 1.1, "hole")
        title = "BACK · parts side, as it lies on the bench" if self.back else "FRONT · display side"
        self.labels.append(f'<text class="ttl" x="{W / 2}" y="-6.6" text-anchor="middle">{title}</text>')
        self.labels.append(f'<text class="cmp" x="{W / 2}" y="-2.2" text-anchor="middle">NORTH · camera end</text>')
        self.labels.append(f'<text class="cmp" x="{W / 2}" y="{H + 4.4}" text-anchor="middle">SOUTH · USB-C end</text>')
        west, east = ("EAST", "WEST") if self.back else ("WEST", "EAST")
        self.labels.append(f'<text class="cmp" x="-1.5" y="-2.2" text-anchor="end">{west}</text>')
        self.labels.append(f'<text class="cmp" x="{W + 1.5}" y="-2.2">{east}</text>')

    def x(self, x):
        return W - x if self.back else x

    def rect(self, box, cls, grow=0.0):
        x0, y0, x1, y1 = box[0] - grow, box[1] - grow, box[2] + grow, box[3] + grow
        self.shapes.append(f'<rect class="{cls}" x="{min(self.x(x0), self.x(x1)):.2f}" y="{y0:.2f}" '
                           f'width="{x1 - x0:.2f}" height="{y1 - y0:.2f}"/>')

    def part(self, ref, cls, grow=0.7):
        self.rect(self.fp[ref]["box"], cls, grow)

    def circle(self, at, r, cls):
        self.shapes.append(f'<circle class="{cls}" cx="{self.x(at[0]):.2f}" cy="{at[1]:.2f}" r="{r}"/>')

    def text(self, lines, sx, sy, anchor, cls=""):
        y0 = sy - (len(lines) - 1) * LINE / 2 + 0.75
        spans = "".join(f'<tspan x="{sx:.2f}" y="{y0 + i * LINE:.2f}">{html.escape(t)}</tspan>' for i, t in enumerate(lines))
        cls_attr = f' class="{cls}"' if cls else ""
        self.labels.append(f'<text{cls_attr} text-anchor="{anchor}">{spans}</text>')

    def note(self, at, side, sy, *lines):
        """a label beside the board (side "L" or "R", at height sy on the page) with a leader to the board point `at`"""
        px, py = self.x(at[0]), at[1]
        sx = LEFT if side == "L" else RIGHT
        self.labels.append(f'<polyline class="lead" points="{px:.2f},{py:.2f} {sx + (1.0 if side == "L" else -1.0):.2f},{sy:.2f} {sx + (0.3 if side == "L" else -0.3):.2f},{sy:.2f}"/>'
                           f'<circle class="dot" cx="{px:.2f}" cy="{py:.2f}" r="0.32"/>')
        self.text(lines, sx - 0.4 if side == "L" else sx + 0.4, sy, "end" if side == "L" else "start", "lbl")

    def inside(self, at, *lines, cls=""):
        self.text(lines, self.x(at[0]), at[1], "middle", cls)

    def svg(self, alt):
        vb = " ".join(str(v) for v in VIEW)
        return (f'<svg class="map" viewBox="{vb}" role="img" aria-label="{html.escape(alt, quote=True)}">'
                + "".join(self.shapes) + "".join(self.labels) + "</svg>")


def map_bridges(enc, fp, frozen):
    m = Map("front", enc, fp)
    c = FACTS["cutout"]
    m.rect((0, c[1], c[0], c[3]), "warn")
    m.rect((c[2], c[1], W, c[3]), "warn")
    m.part("U11", "part", 0.4)
    m.part("SW_JOY", "part", 0.2)
    m.part("J1", "ghost")
    m.part("SW_AIR", "ghost")
    m.inside((W / 2, 30), "north part:", "hold the board here")
    m.note((2.0, 65.7), "L", 62.0, "bridge, about 4 mm:", "USB pair, airgap line,", "the radio's lines")
    m.note((46.0, 65.7), "R", 62.0, "bridge, about 4 mm:", "battery and boost rails")
    m.note((40.0, 73.0), "R", 72.0, "the chin: it hangs on", "the two bridges")
    m.note(fp["J1"]["at"], "R", 84.0, "USB-C socket (on the", "back): its mouth is at", "the south edge")
    m.note(fp["SW_AIR"]["at"], "L", 49.0, "airgap switch (on the", "back): its lever is at", "the west edge")
    m.note((8.0, 74.0), "L", 73.5, "radio module: its", "antenna is at the", "south edge")
    m.note((21.0, 83.6), "L", 88.5, "joystick")
    return m


def map_jig(enc, fp, frozen):
    m = Map("front", enc, fp)
    m.rect(enc["panel"], "ghost")
    for h in frozen["holes"]:
        m.circle(fp[h]["at"], 1.9, "hl")
        m.circle(fp[h]["at"], 1.1, "hole")
    for p in frozen["pads"]:
        m.circle(fp[p]["at"], 0.75, "key")
    m.inside((W / 2, 44), "the display goes here", "in step 3 and covers", "the pads under it")
    m.note(fp["H1"]["at"], "L", 3.2, "pole")
    m.note(fp["H2"]["at"], "R", 3.2, "pole")
    m.note(fp["H4"]["at"], "R", 83.8, "pole")
    m.note(fp["TP_3V3"]["at"], "R", 12.0, "3.3 V")
    m.note(fp["TP_SWDIO"]["at"], "R", 16.0, "main MCU's SWDIO")
    m.note(fp["TP_SWCLK"]["at"], "R", 20.0, "main MCU's SWCLK")
    m.note(fp["TP_GND"]["at"], "L", 20.74, "ground")
    m.note(fp["TP_NRST"]["at"], "R", 26.3, "main MCU's reset")
    m.note(fp["TP_RSWDIO"]["at"], "L", 77.0, "radio's SWDIO")
    m.note(fp["TP_RSWCLK"]["at"], "L", 83.0, "radio's SWCLK")
    return m


def map_display(enc, fp, frozen):
    m = Map("front", enc, fp)
    g = enc["panel"]
    m.rect(g, "hl")
    for h in ("H1", "H2"):
        m.circle(fp[h]["at"], 1.9, "key")
        m.circle(fp[h]["at"], 1.1, "hole")
    m.inside((W / 2, 32), "the glass", f"{g[2] - g[0]:.1f} × {g[3] - g[1]:.1f} mm", cls="lbl")
    m.note(fp["H1"]["at"], "L", 3.2, "north holes: the glass", "leaves both clear")
    m.note(fp["H2"]["at"], "R", 3.2, "a screw here passes", "0.3 mm from the glass")
    m.note((g[2], g[1]), "R", 11.0, "the glass's north edge:", f"{g[1]:.1f} mm from the", "board's north edge")
    m.note((g[0], 30.0), "L", 30.0, f"{g[0]:.1f} mm in from", "each side edge")
    m.note((g[0], g[3]), "L", 60.5, "the glass's south edge:", f"{g[3] - FACTS['cutout'][1]:.1f} mm over the cutout")
    m.note((40.0, 67.0), "R", 67.0, "the cutout: both flexes", "go down through it")
    return m


def map_tails(enc, fp, frozen):
    m = Map("back", enc, fp)
    north = FACTS["cutout"][1]
    m.part("U4", "part", 0.3)
    m.rect((TFT_TAIL_X[0], mouth(fp, "J_TFT"), TFT_TAIL_X[1], north), "lane")
    m.rect((CTP_TAIL_X[0], mouth(fp, "J_CTP"), CTP_TAIL_X[1], north), "lane")
    m.rect((CTP_BLOCK[0], CTP_BLOCK[2], CTP_BLOCK[1], north), "warn")
    m.part("J_TFT", "hl")
    m.part("J_CTP", "hl")
    for p in ("J_PK1", "J_PK2", "J_PK3", "J_PK4"):
        m.circle(fp[p]["at"], 1.12, "key")
    for p in ("MH_PK1", "MH_PK2"):
        m.circle(fp[p]["at"], 2.2, "key")
    m.inside(fp["U4"]["at"], "main MCU")
    m.note((42.0, fp["J_CTP"]["at"][1]), "L", 20.0, "touch connector J_CTP:", "6 contacts, flip-top,", "opens south")
    m.note((40.0, 38.0), "L", 38.0, "the touch tail's lane,", "along the east edge")
    m.note((40.0, 59.0), "L", 57.0, "the touch flex's", "stiffened block:", "no fold here")
    m.note((fp["MH_PK1"]["at"][0], 40.93), "R", 36.5, "the pack's four gold pads", "and two steel spacers:", "leave them uncovered")
    m.note((14.0, fp["J_TFT"]["at"][1]), "R", 47.0, "TFT connector J_TFT:", "40 contacts, opens south")
    m.note((16.0, 56.0), "R", 56.5, "the TFT tail's lane: fold", "between the cutout and", "the connector")
    m.note((7.0, 66.0), "R", 67.0, "the cutout: the flexes", "come through here")
    return m


def map_camera(enc, fp, frozen):
    m = Map("back", enc, fp)
    m.part("U4", "part", 0.3)
    m.part("LS1", "part", 0.3)
    m.rect(enc["camera"], "key")
    m.part("J_CAM", "hl")
    m.circle(fp["H1"]["at"], 1.9, "hl")
    m.circle(fp["H1"]["at"], 1.1, "hole")
    m.inside(fp["U4"]["at"], "main MCU")
    cam = enc["camera"]
    m.note((22.0, 12.0), "L", 14.0, "camera connector J_CAM:", "24 contacts, flip lock,", "opens west (toward", "the camera's head)")
    m.note(fp["LS1"]["at"], "L", 4.0, "buzzer")
    m.note(fp["H1"]["at"], "R", 2.0, "north-west hole:", "leave it free")
    m.note((cam[0] + 1.0, (cam[1] + cam[3]) / 2 + 1.5), "R", 12.5, "the camera's head, lens", "up: where the shell's", "window seats it")
    return m


def map_screws(enc, fp, frozen):
    m = Map("back", enc, fp)
    m.rect(enc["camera"], "part")
    m.part("J1", "part")
    m.part("SW_AIR", "part")
    for hx, hy in enc["screws"]["holes"]:
        m.circle((hx, hy), 1.9, "key")
        m.circle((hx, hy), 1.1, "hole")
    m.note(fp["H1"]["at"], "R", 2.0, "screw: north-west,", "beside the camera")
    m.note(fp["H2"]["at"], "L", 3.2, "screw: north-east")
    m.note(fp["H4"]["at"], "L", 83.8, "screw: south-east")
    m.note((enc["camera"][0] + 1.0, 10.5), "R", 12.0, "the camera's head")
    m.note(fp["SW_AIR"]["at"], "R", 51.0, "airgap switch")
    m.note(fp["J1"]["at"], "L", 76.0, "USB-C")
    return m


MAPS = {"bridges": map_bridges, "jig": map_jig, "display": map_display, "tails": map_tails,
        "camera": map_camera, "screws": map_screws}


# ───────────────────────────────────────────────────────────────── guide.md


def inline(text):
    """`code` and **bold**, everything else escaped"""
    parts = text.split("`")
    if len(parts) % 2 == 0:
        raise RuntimeError(f"guide.md: unpaired backtick in: {text!r}")
    out = []
    for i, p in enumerate(parts):
        p = html.escape(p, quote=False)
        out.append(f"<code>{p}</code>" if i % 2 else re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", p))
    return "".join(out)


def blocks(lines, where):
    """[("p", text) | ("ul", [items]) | ("ol", [items])] from a section's lines"""
    out = []
    for raw in lines:
        line = raw.rstrip()
        bullet = re.match(r"^(-|\d+\.) +(.*)$", line)
        if not line.strip():
            out.append(None)                      # a blank line ends a paragraph
        elif bullet:
            kind = "ul" if bullet.group(1) == "-" else "ol"
            if not out or out[-1] is None or out[-1][0] != kind:
                out.append((kind, []))
            out[-1][1].append(bullet.group(2))
        elif line.startswith(" ") and out and out[-1] and out[-1][0] in ("ul", "ol"):
            out[-1][1][-1] += " " + line.strip()
        elif not line.startswith(" "):
            if out and out[-1] and out[-1][0] == "p":
                out[-1] = ("p", out[-1][1] + " " + line.strip())
            else:
                out.append(("p", line.strip()))
        else:
            raise RuntimeError(f"guide.md, {where}: cannot place the line {raw!r}")
    return [b for b in out if b]


def parse(text):
    """[{key, num, chapter, title, lede: [lines], sections: [(name, [lines])]}] and the chapter names, in order"""
    slides, chapters, chapter, cur, sec = [], [], None, None, None
    for line in text.splitlines():
        if line.startswith("# "):
            continue
        m = re.match(r"^## Chapter: (.+)$", line)
        if m:
            chapter, cur, sec = m.group(1).strip(), None, None
            chapters.append(chapter)
            continue
        step = re.match(r"^### (\d+)\. (.+)$", line)
        plain = re.match(r"^## (.+)$", line)
        if step or plain:
            if step and chapter is None:
                raise RuntimeError(f"guide.md: step {step.group(1)} is not under a '## Chapter:' heading")
            if plain:
                chapter = plain.group(1).strip()
                chapters.append(chapter)
            cur = {"num": int(step.group(1)) if step else None, "chapter": chapter,
                   "title": (step.group(2) if step else plain.group(1)).strip(), "lede": [], "sections": []}
            slides.append(cur)
            sec = None
            if plain:
                chapter = None                    # a step must not follow a plain slide without a new chapter
            continue
        m = re.match(r"^#### (.+)$", line)
        if m:
            if cur is None:
                raise RuntimeError(f"guide.md: '{line}' is not inside a slide")
            sec = (m.group(1).strip(), [])
            cur["sections"].append(sec)
            continue
        if line.startswith("#"):
            raise RuntimeError(f"guide.md: unknown heading {line!r}")
        if cur is None:
            continue                              # the file's own preface
        (sec[1] if sec else cur["lede"]).append(line)
    nums = [s["num"] for s in slides if s["num"] is not None]
    if nums != list(range(1, len(nums) + 1)):
        raise RuntimeError(f"guide.md: the steps are numbered {nums}; they must run 1, 2, 3, ...")
    plains = [s for s in slides if s["num"] is None]
    for s in slides:
        if s["num"] is not None:
            s["key"] = str(s["num"])
            names = [n for n, _ in s["sections"]]
            if names != STEP_SECTIONS:
                raise RuntimeError(f"guide.md, step {s['num']}: its sections are {names}; every step has {STEP_SECTIONS}")
        else:
            s["key"] = "start" if s is plains[0] else "after" if s is plains[-1] and len(plains) > 1 else re.sub(r"\W+", "-", s["title"].lower())
    return slides, chapters


def figures(lines, where, maps):
    out = []
    for kind, items in blocks(lines, where):
        if kind != "ul":
            raise RuntimeError(f"guide.md, {where}: the Picture section is a list of 'map:', 'photo:' and 'image:' lines")
        for item in items:
            what, _, rest = item.partition(":")
            rest, _, caption = (p.strip() for p in rest.partition("|"))
            cap = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
            if what == "map":
                if rest not in maps:
                    raise RuntimeError(f"guide.md, {where}: no map '{rest}' (build.py draws {sorted(maps)})")
                if not caption:
                    raise RuntimeError(f"guide.md, {where}: the map '{rest}' needs a caption after '|'")
                out.append(f'<figure class="map">{maps[rest].svg(caption)}{cap}</figure>')
            elif what == "photo":
                out.append(f'<figure class="need"><div class="ph"><b>PHOTO NEEDED</b><span>{inline(rest)}</span></div></figure>')
            elif what == "image":
                path = (HERE / rest).resolve()
                if REPO not in path.parents or not path.is_file():
                    raise RuntimeError(f"guide.md, {where}: no image at {rest} (paths are relative to assembly-guide/, inside this repo)")
                if not caption:
                    raise RuntimeError(f"guide.md, {where}: the image {rest} needs a caption after '|'")
                out.append(f'<figure class="img"><img src="{html.escape(rest, quote=True)}" alt="{html.escape(caption, quote=True)}">{cap}</figure>')
            else:
                raise RuntimeError(f"guide.md, {where}: unknown picture kind '{what}'")
    return out


def check_sources(lines, where):
    """every repo path a Sources line names must exist"""
    for path in re.findall(r"`([^`]+)`", "\n".join(lines)):
        if ("/" in path or re.search(r"\.(md|py|json|tsx|txt|sh)$", path)) and not (REPO / path).exists():
            raise RuntimeError(f"guide.md, {where}: Sources names {path}, which is not in the repo")


def render_section(name, lines, where):
    cls = SECTION_CLASS.get(name, "info")
    body = []
    for kind, content in blocks(lines, where):
        if kind == "p":
            body.append(f"<p>{inline(content)}</p>")
            continue
        items = []
        for item in content:
            is_open = item.startswith("OPEN:")
            if name == "Open" and not is_open:
                raise RuntimeError(f"guide.md, {where}: every line of an Open section starts with 'OPEN:' ({item[:50]!r})")
            if is_open:
                item = item[len("OPEN:"):].strip()
            items.append(f'<li>{"<span class=tag>OPEN</span>" if is_open else ""}{inline(item)}</li>')
        body.append(f"<{kind}>{''.join(items)}</{kind}>")
    return f'<section class="sec {cls}"><h2>{html.escape(name)}</h2>{"".join(body)}</section>'


def render(slides, chapters, maps):
    arts, opens = [], {}
    numbered = [c for c in chapters if any(s["chapter"] == c and s["num"] is not None for s in slides)]
    for s in slides:
        where = f"step {s['num']}" if s["num"] is not None else f"'{s['title']}'"
        ch = chapters.index(s["chapter"])
        figs, copy, n_open = [], [], 0
        for name, lines in s["sections"]:
            if name == "Picture":
                figs = figures(lines, where, maps)
            else:
                if name == "Sources":
                    check_sources(lines, where)
                n_open += sum(1 for ln in lines if re.match(r"^- OPEN:", ln))
                copy.append(render_section(name, lines, where))
        opens[s["key"]] = n_open
        if s["num"] is not None:
            chap = f"Chapter {numbered.index(s['chapter']) + 1} · {html.escape(s['chapter'])}"
            num = f"Step {s['num']:02d}"
        else:
            chap, num = html.escape(s["chapter"]), ""
        badge = f'<span class="opens">{n_open} open</span>' if n_open else ""
        lede = "".join(f'<p class="lede">{inline(c)}</p>' for k, c in blocks(s["lede"], where) if k == "p")
        arts.append(
            f'<article class="step" id="s-{s["key"]}" data-key="{s["key"]}" data-ch="{ch}" data-title="{html.escape(s["title"], quote=True)}">'
            f'<div class="copy"><div class="chap">{chap}</div><div class="num"><span>{num}</span>{badge}</div>'
            f'<h1>{inline(s["title"])}</h1>{lede}{"".join(copy)}</div>'
            f'<div class="figs">{"".join(figs)}</div></article>')
    tabs = []
    for i, c in enumerate(chapters):
        label = f"{numbered.index(c) + 1} · {c}" if c in numbered else c
        tabs.append(f'<button type="button" data-ch="{i}">{html.escape(label)}</button>')
    return "\n".join(arts), "".join(tabs), opens


def main():
    enc = json.loads(ENCLOSURE.read_text())
    frozen = json.loads(FROZEN.read_text())
    fp = footprints(BOARD)
    got = check_facts(fp, enc, frozen)
    maps = {name: draw(enc, fp, frozen) for name, draw in MAPS.items()}
    slides, chapters = parse(GUIDE.read_text())
    steps_html, tabs_html, opens = render(slides, chapters, maps)

    page = TEMPLATE.read_text()
    logo = base64.b64encode(LOGO.read_bytes()).decode()
    for token, value, times in (("__LOGO__", logo, 2), ("__CHAPTERS__", tabs_html, 1), ("__STEPS__", steps_html, 1)):
        if page.count(token) != times:
            raise RuntimeError(f"page.html must hold {token} {times} time(s)")
        page = page.replace(token, value)
    OUT.write_text(page)
    steps = [s for s in slides if s["num"] is not None]
    print(f"wrote {OUT.relative_to(REPO)}: {len(page) / 1e3:.0f} kB, {len(steps)} steps on {len(slides)} slides, "
          f"{sum(opens.values())} OPEN notes ({', '.join(f'{k}: {v}' for k, v in opens.items() if v)})")
    print(f"checked against the board and the case: {got['cavity']:.2f} mm behind the board, the screw's tip "
          f"{got['screw_tip']:.2f} mm under the front face, {got['thread']:.2f} mm of thread, "
          f"{len(got['under_glass'])} MCU pads under the glass")


if __name__ == "__main__":
    main()
