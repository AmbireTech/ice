# The battery pack's board (v4)

Ambire Ice v4 runs from two AAA cells in a pack that snaps onto its back (why and how:
[../docs/pack.md](../docs/pack.md)). This is the pack's own board: the cells' clips on
one face; on the other, the face toward the device, Xinyangze's 4-pin magnetic pogo male, which carries the
current, and two block magnets, which hold the pack.

47.8 × 25.0 mm, 2 layers, 0.8 mm thick, ENIG, routed.

<img src="render-outer.jpg" width="430" alt="The board's outer face: the magnetic male along the south part, its tab north, and a block magnet at each short edge, marked UP or DN">
<img src="render-cells.jpg" width="430" alt="The board's inner face: four AAA clips holding two cells in series, the male's four joints in a row under the south cell, the fuse, resistor and thermistor in the strip south of it">

*Rendered by KiCad: the outer face (toward the device), and the inner face seen from
behind, mirrored.*

## What is on it

| Part | Face | JLC / LCSC |
|---|---|---|
| Xinyangze YZP0048-20048-04025-03, 4-pin magnetic pogo male, through-hole (from the owner's own stock in the JLC parts library) | outer | C5126845 |
| Block magnet 10 × 5 × 1.9 mm (Standex-Meder NDFEB 10X5X1.9MM) ×2, glued on after reflow | outer | no number until bought: JLC Global Sourcing |
| MYOUNG MY-AAA-19-J, AAA clip (−, spring) ×2 | inner | C6937104 |
| MYOUNG MY-AAA-20-J, AAA clip (+) ×2 | inner | C6937107 |
| BHFUSE BSMD1206-075-30V, resettable fuse, 0.75 A hold | inner | C976305 |
| Murata NCP18XH103F03RB, 10 k thermistor (B 3380 K), 0603 | inner | C13564 |
| 1 k resistor, 0402 | inner | C11702 |

The two cells are in series: the south cell's plus goes through the fuse to the BAT+
pin; its minus meets the north cell's plus at the west clips (the mid-point, MID),
which reaches its pin through the 1 k resistor; the north cell's minus is BAT−. The
thermistor sits between the NTC pin and BAT−, for the charger's temperature input. A
coin across the pins never shorts a cell hard: plus to minus runs through the fuse, any
short to MID through the 1 k resistor.

**The magnets** (`MAG_W`, `MAG_E`) have no pads: a silk outline each, which the magnet must cover, and UP or DN for the face
marked red (its north pole). No copper lies under them: their plating would short it through a scratch. Why
they sit there: [../docs/pack.md](../docs/pack.md).

The outer face carries the male, the magnets, the mid-point's run under the male's body and a BAT− pour.
The pin order lives in one place, `PIN_NETS` in `makePack.py`.

**Where the contacts go.** Over the device's receptacle, which lies east-west south of
the device's MCU (x 22.27, y 40.49 in device board coordinates): along the south cell, the
male's tab north, its four pins in a row under the cell's south flank, plus at the east
end. The clips hold only the cells' ends, so the joints are well clear of any of their
steel, and the cells lie side by side, 12.8 mm apart: 1.8 mm between neighbouring clips'
arms, twice the ~0.9 mm each arm swings out as a cell goes in (on the east side those arms
are the pack's minus and the south cell's plus, ahead of the fuse). `makePack.py` reads the
male's place and the clips' steel from the case (`enclosure.json`) and refuses a joint
within 0.3 mm of the steel.

**The small parts** sit in the strip south of the south cell's can, where nothing stands
over them, each straddling its pin's line: the thermistor between BAT− and NTC, the 1 k
resistor at MID, the fuse east of BAT+. The mid-point reaches the resistor from the
south-west clip on the outer face, under the male's body.

**The male's land** is ours, from Xinyangze's drawing (2022-03-24): four 0.80 mm holes at
2.50 mm, in 1.50 mm pads (the drawing recommends 2.20; smaller so the inner face clears the
AAA clips' steel). EasyEDA's land for C5126845 stacks a 2.2 mm SMD pad on a 0.85 mm
through-hole pad with a 0.05 mm ring, not used. Its 3D model (`3d/`, by `connModel.py`) is
drawn from the same drawing.

## Files

- `pack.kicad_pcb`, `pack.kicad_pro`: the board and its rules (Power class 0.8 mm for the
  cells, the fuse and the pins; 0.25 mm for the sense lines).
- `makePack.py`: builds the board from scratch from `docs/v4/enclosure/enclosure.json`
  (outline, cells, the male's place, the clips' steel) and its own constants (the parts, the copper). After a
  hand edit, edit the board instead.
- `order-notes/`: what goes to JLC with the order: the remark, and the work instruction for the magnets (`makeInstruction.py` draws it
  from the model).
- `../production/boardOrder.py`: writes `../production/pack-order/` (Gerbers and drill zip,
  JLC BOM and CPL, `stock.txt` with JLC's live stock, and the order notes).

```sh
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$KICAD_PY pack/makePack.py                                  # the board (overwrites it)
kicad-cli pcb drc --severity-all pack/pack.kicad_pcb        # as saved, and again with --refill-zones
python3 pack/order-notes/makeInstruction.py                 # the magnets' work instruction (PDF)
$KICAD_PY production/boardOrder.py pack/pack.kicad_pcb production/pack-order pack 200   # the order files
```

## Ordering at JLC

- **The order is the question** (owner, 2027-01-01: JLC is automated, no questions up front): a small first order with the remark shows
  whether they glue the magnets. Not ordered yet.
- **Buy the magnets** (NDFEB 10X5X1.9MM) through JLC Global Sourcing, 2 per board and spares, and wait until they are in the parts library. Put the C number
  they get there into `MAG_PART` in `makePack.py`, rebuild, and rerun `boardOrder.py`.
- **Assembly:** both sides. The clips, the fuse, the thermistor and the resistor on the inner face; the male on the outer face, from the
  owner's own stock in the JLC parts library, through the oven like the rest (JLC lists it as SMT). Then the magnets, by hand.
- **Remark:** paste `ORDER-REMARK.txt`, attach `WORK-INSTRUCTION.pdf`.
- **If JLC will not glue them:** order without the magnets (untick the two) and without the remark, and glue them here by the same
  instruction. The boards are the same.
- **When the boards arrive:** hold the reference magnet, red face down, over each magnet: UP pushes, DN pulls. Then tests 2 and 4 of `docs/pack.md`.
- **Rotations:** check every part in JLC's placement preview before paying. On all four
  clips the upright contact (the − clips' spring, the + clips' wall) stands at the board
  edge. The + clip is turned 180° in the CPL to match JLC's library (`JLC_TURN` in
  `boardOrder.py`): with KiCad's own angle JLC's preview showed its wall on the cell side on
  both orders so far (JLC corrected the first, asked by mail on the second). Check the
  male's tab points north. The other rotations are KiCad's, not confirmed by JLC.
- **The order form starts at 1.6 mm, OSP and green.** Pick 0.8 mm, ENIG and purple. Packs a, b and c
  came out at 1.0 mm.
- **The male (J_PACK) comes up unticked** when JLC's own stock is short: open its part search, My
  Inventory, and select ours. Unticked, JLC builds the pack without a connector.
- Turn on "Confirm Parts Placement" and leave "Do not confirm automatically" unticked (owner,
  2026-12-26): JLC then builds after 72 hours even if nobody confirmed.
- **Order Y109** (pack d, the design before this one) carries an older remark, "do not reflow J_PACK". It stays as sent.

What the checks cover: DRC at every severity (none found, with and without a zone
refill), full connectivity, no stale copper. What they do not: the magnets' real pull, the male's fit and contact
on the device's receptacle, the clips holding cells on a 0.8 mm board, the fuse's heating at full
load, the fit in the tray.
