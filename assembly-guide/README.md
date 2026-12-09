# Assembly guide (v4)

`index.html` is a step-by-step guide to putting an Ambire Ice together, one step per slide: a
title, a sentence or two and a short checklist on the left, the step itself animated in 3D on
the right, with the device's own models. Eight steps in three chapters (the board, display and
camera, the case), an opening slide with every part and a closing one (battery pack and
joystick cap). Open it in a browser: double-click works; it needs the network once, for the 3D
library and the fonts. Arrow keys or Back/Next step through it, drag turns the model, scroll
zooms. `index.html#3` opens step 3, `#start` and `#after` the two slides without a number.

Nobody has built a unit from it yet. The long written version, with reasons, what can go wrong
and what is still open, is [`guide.md`](guide.md).

## Files

| File | What it is |
|---|---|
| `page.html` | the page: layout, each step's text (`STEPS`) and animation (`SCENES`), the script that plays them |
| `build.py` | reads the board and case files, checks the numbers, writes the two files below |
| `index.html` | the built page (small: the page plus the positions it draws from) |
| `models.js` | the 3D parts, loaded by `index.html`; rewritten only when a model changed. Keep it beside `index.html` |
| `guide.md` | the long written reference; not read by the build |

## Rebuild

```bash
python3 build.py
```

Plain Python 3, no packages, no KiCad. Rebuild after editing `page.html`, and after the board,
the case or the jig changes; rebuild the case's page data first (`enclosure/generate.py`) if
the case changed.

A step is one entry in `STEPS` (title, text, at most three checks, one note) and one in
`SCENES` under the same id: where the device lies (face up or back up), the camera, and for
each part a pose or keys of poses over the step's time. A part a scene does not name is not
shown. `index.html?at=1` freezes every step at the end of its animation (`?at=0.5` halfway,
for screenshots); `?view=az,el,dist` overrides the camera while tuning one.

## Where the picture comes from

All read only:

- `docs/v4/enclosure/`: the bezel, the shell, the joystick's cap, the pack's tray, the populated
  board and the pack (KiCad's 3D export), and `enclosure.json`: the z stack, where the case
  holds the glass and the camera's head, the cutout, the screws.
- `board/wallet.kicad_pcb`: the TFT, touch and camera connectors, the pack's pads, the holes
  (parsed as text).
- `jig/out/base.stl`, `jig/out/lid.stl`, `jig/geometry.py`, `jig/jig.kicad_pcb`: the programming
  jig.
- `scripts/newBoard.py`: the flexes' lengths and widths (Newhaven's drawing). `build.py` holds
  the same numbers and stops if that file's text no longer has them.

The numbers the text states (three M2 × 8 screws, four of the MCU's five programming pads under
the glass, 0.3 mm of foam tape, which way each connector opens, what `guide.md` gives) are
listed in `FACTS` in `build.py` and compared with those files on every build: when the board or
the case moves, the build stops and names what to correct. It also stops if a flex no longer
fits: through the cutout, over the parts under it, under the shell's floor, into its connector.

## Not modelled, drawn as simple shapes

- The panel rails: on the two long edges, about 10 mm wide (the owner's word). How they are
  joined is not recorded: drawn across a 2.5 mm slot (the airgap switch's lever stands 2.15 mm
  past the west edge) on three tabs each.
- The display: a box where the case holds the glass. Its two flexes: strips of hinged
  segments, lengths and widths from Newhaven's drawing.
- The foam tape between the display and the board: one sheet, 2 mm inside the glass's outline.
- The touch connector (the board's 3D export has no model of it): a box on its land.
- The camera module: a head the size the case's window is cut for, where the window seats it,
  and its flex.
- The jig's board, its seven spring pins, its switches, the weight and the USB cable. The base
  and the lid are the printed parts' own models.
- The three screws.

## Chosen, because no file settles it

`CHOICES` in `build.py`. Correct them there.

- **Where the display's flexes turn down:** 0.8 mm off the glass's south edge (`TAIL_BEND` in
  `newBoard.py`), the touch flex 0.4 mm outside the TFT flex. That leaves about 5.5 mm of slack
  in the TFT flex and 3.8 mm in the touch flex, lying over the parts under them.
- **Where each Z-fold is:** in the TFT flex's narrow tail just south of its connector; in the
  touch flex's 7 mm tail about halfway up its lane. Its layers are drawn 0.25 mm apart, the
  top one first.
- **The camera's flex:** 12.25 mm (a stock module, `CAM_TAIL`), longer than its 6.4 mm run. Its
  slack is drawn as a loop standing between the head and the connector, 0.35 mm under the
  shell's floor. Nothing holds the head but the shell's window.
- **Step 6:** the display is glued to the board only after it has settled in the bezel (the
  owner's word). Drawn: the display, latched but loose, hangs 3 mm off the board on its tails'
  slack and goes into the pocket first; the tape appears on its back; the board is pressed on.
- **Step 7:** the shell hinges on its north edge (the north hook) and its south end swings down.
- **The weight** on the jig's lid: a 40 × 60 × 16 mm block for "about 300 g".
