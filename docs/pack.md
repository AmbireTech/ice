# The battery pack (v4)

Every place on the device we found for the AAA cell was ugly: a bare cell on the front,
a hump on the back, or a cover over it ([cell-placement.md](cell-placement.md)). v4 takes
the cells off the device. **Two AAA cells ride in a separate pack that snaps onto the
back, high up, just below the camera.** Xinyangze's 4-pin magnetic pogo male on the pack
seats on their magnetic receptacle on the device board's back and carries the current. A pair of
magnets at each side edge, separate from the connector, holds the pack. The device itself gets thinner, with a flat front and back.

**Status (2026-12-31):** the hold is redesigned; not printed, not measured, not ordered. The latch it
replaces (tongues and a spring lever) was never printed. The device board does not change: any board with the receptacle
(order set `2e7f127` on) takes it. New: the back, the tray, the pack board, and four magnets a unit
(the first version of this hold, the same day, took twelve).

## What it comes to

All numbers come from the generated model (`enclosure/generate.py`, 2026-12-31).

| | v3 (one cell on the board) | v4 |
|---|---|---|
| Device thickness | 11.5 mm | 11.52 mm (10.2 until the back became 2.5 mm thick) |
| At the cell | 17.1 mm open, 17.7 mm under its cover | **24.48 mm** with the pack and its cover on |
| Cells | one AAA | two AAA in series: twice the energy |
| Back face | the cell stands out | flat; a window for the pack's connector; the camera head stands 0.7 mm out |
| Without the cells | — | runs from USB |

The pack is 52.3 × 29.2 × 15.05 mm with its cover. It spans the back from 17.5 to 46.7 mm below the
board's top edge (the device is 92.8 mm tall), just south of the camera. Its two cells lie side by
side, 12.8 mm apart axis to axis, which leaves 1.8 mm between the arms of neighbouring
clips. A cell goes in through its arms' tips (6.9 mm apart in the clip's model), so each
arm swings out about 0.9 mm at its widest as it does; on the east side the neighbouring
arms are the pack's minus and the south cell's plus, ahead of the fuse, and must not touch. The contacts lie
east-west along the south cell, the four pins in a row under the cell's south flank,
clear of the clips, which hold only the cells' ends. The male's through-hole joints on
the pack board's inner face stay clear of the clips' steel and 0.39 mm under the south cell. The fuse, the resistor and the
thermistor sit in the strip south of the south cell's can.

- **The camera sees past it.** The pack sits where the receptacle puts it, 0.44 mm further
  north than before, and 1.3 mm further out. It leaves the camera a 58° cone from the lens's
  rim. The lens is about 66° on the diagonal, 55° along the picture's long side.
- **A door closes it underneath** (owner, 2026-12-18; it was open before, the cells in their
  clips with nothing below them). A 1.2 mm cover slides into dovetail rails in the tray's long
  walls from the east and snaps behind the east wall; it adds 1.5 mm.

**What sets the depth of the back.** USB-C (3.4 mm tall) may stand into the floor: a
pocket over it leaves 0.7 mm of floor, and the plug's opening cuts through the back edge.
The touch connector is now a 2.0 mm part (it was 2.6 mm), so the display and camera
connectors (2.09 mm) set the depth, with the buzzer at 2.0 mm.

**The camera head.** The heads we have found are 5.4–5.9 mm tall. On the thinner back,
the head stands 0.7 mm out. It is the only thing standing out of the
back; a flat back needs a lower camera module.

## What holds it

Four magnets: one pair at each side edge of the back.

| | Magnet | Where it sits |
|---|---|---|
| Pack | 2 blocks, 10 × 5 × 1.9 mm, Standex-Meder NDFEB 10X5X1.9MM (remanence 1.18 T at least, 1.24 typical; good to 160 °C) | glued on the pack board's outer face, standing in an opening in the tray's roof |
| Device | 2 blocks, 10 × 4 × 1.5 mm, N50 | in shallow pockets inside the back, on 0.8 mm of plastic |

```
 device board        ════════════════════════════════
                       0.75 mm free: it cannot leave its pocket (rib 1.1)
 back, inside        ┌──┤ block 10x4x1.5 ├──┐
 back, 0.8 mm        ▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔   groove in the back's outer face
 tray's ridge          ▌┌────────────────┐▐     the ridge carries the pack; the magnet ends 0.05 mm below its top
                       ▌│ block 10x5x1.9 │▐
 pack board          ════════ epoxy ═════════════════
                         ( AAA )
```

- **Four instead of twelve, because only one wall is left between them.** The pack's magnet comes through the tray's roof and
  lies bare in its ridge, flush with it. With a second 0.8 mm wall over it the worst case
  would let go at 1.7 g instead of 5.5, and four magnets would not do (`packHold.py --self-test` holds that case).
- **In the device the pull goes into plastic.** The block is drawn down onto the back. With its glue gone it stays in its pocket (the
  board stops it 0.3 mm before it clears the rib) and still holds.
- **In the pack the pull goes into glue.** This is the one thing the twelve did better. At most 490 gf pulls on a magnet of 50 mm²: 0.1 N/mm² on
  average, about 0.2 at the most loaded edge with the sideways pull counted. A two-part epoxy holds 10 N/mm² and more. It is
  also bonded round its foot to the tray when the board goes in (below). The magnets' own pull is the most the joint ever sees: past
  it the pack comes off.
- **If that glue does fail:** the magnet stays stuck to the device's back, in its groove, in plain sight. That side of the pack no longer
  holds and the pack comes off. Nothing shorts (the magnet is outside, away from the cells), nothing breaks; glue it back. Every
  joint is pulled to about 1 kg before it is used, over twice its load (`pack/order-notes/`).
- **The ridges take the sideways load.** They stand 0.69 mm into the grooves; the connector carries none.
- **It goes on one way only.** The male hits the back when the pack is turned, and the magnets push a turned pack off
  (157 and 116 gf): the west pair and the east pair have opposite poles.
- **The connector's magnets do not count.** The hold below assumes them dead. If they are healthy and repel,
  554 gf are left.
- **In a drop the pack comes off.** That is meant: it takes the energy, and nothing has to bend or break.

**How hard it holds** (`enclosure/packHold.py`; calculated, not measured). The generator runs it on the
dimensions it has just built and stops if a target is missed; `--self-test` feeds it eleven bad designs, which it must refuse.

| | As drawn | Every tolerance at its worst at once | Target (drawn / worst) |
|---|---|---|---|
| Between the magnets | 0.90 mm | 1.65 mm | |
| Magnets, less the four pins | 814 − 120 = **694 gf** | 415 − 144 = **271 gf** | 400 / – |
| Lets go at (43 g pack, NiMH), the weakest of a straight pull and tipping about each edge | **13.4 g** | **5.5 g** | 10 / 5 |
| A sideways push on the pack's outer edge tips it off at | **477 gf** | **198 gf** | – / 150 |

The worst case is the back's wall and the tray's ridges both 0.2 mm too thick (JLC3DP's stated tolerance), 0.15 mm between the seats, the device's
magnet 0.10 mm off its seat, all magnets 0.10 mm thinner and of their lowest strength, the pairs 0.3 mm off each other, pins 20 %
stiffer. Ridges printed too low are the easier case: the pack then stands on its magnets and lets go at 7.3 g. 5 g is above what walking, running
and a hard shake give. A 3D model of one pair gives 3 to 5 % more, and 18 to 22 % more with the steel of the clips and cells behind it;
neither is counted.

**What it takes off:** push the pack's edge with a thumb, about 480 gf, and lift.

**Side effects, by calculation:** 0.2 mT at the boost inductor, 0.1 at the radio, 0.6 at the motion sensor, 0.8 at the buzzer,
0.3 at the camera connector: nothing. The two secure elements and the backlight driver sit at 16-44 mT; none has a coil.

**How it looks.** On the pack's face two grey metal rectangles, one each side of the connector, each framed by its ridge. Inside the clear back
one magnet at each side edge. For black ones, wipe the pack's two with a black paint marker before the tray goes on; a sticker is too thick.

## How it goes together

```
 device board (back)  ══o═══════ solder ═══════o══   the receptacle's magnets sink into two 3.3 mm holes
                        [ magnet  o o o o  magnet ]  receptacle, its face 2.1 mm off the board
                          0.2 mm   ▲ ▲ ▲ ▲           pins at 3.20 mm (3.10 is their working height)
 device back      ───┐  [ magnet  male 2.8  magnet ] ┌───  window
 pack board 0.8 mm     ═════════════════════════════       glued up under the tray's roof
 tray                 ║    ( AAA )      ( AAA )     ║
```

- **The device's half: Xinyangze YZ103915020T-04025-07** (`J_PACK`, LCSC C54799673; drawing
  2024-04-03), SMT, on the board's back south of the MCU, at (22.27, 40.49), east-west. A
  22.3 × 7.7 mm stadium, 2.0 mm tall, white PA46; four gold contacts at 2.54 mm, dished
  0.2 mm; two samarium-cobalt magnets 14.60 mm apart. Withstands 280 °C, works −40 to +85 °C.
  - **The magnets stand 0.2 mm below the housing**, lower than the contacts. The maker's land
    shows only the four pads; ours adds a 3.3 mm unplated hole under each magnet, so the
    contacts reach the paste.
  - The two notches in its underside are recesses. The old footprint of its black sibling
    (-02) cut slots in the board for them as if they were bosses, which is why it seemed to
    need the display connector moved.
- **The pack's half: Xinyangze's magnetic male**, YZP0048-20048-04025-03 (LCSC C5126845;
  drawing 2022-03-24), through-hole on the pack board's outer face, tab north. Body
  21.2 × 6.86 mm, 2.8 mm thick, with a 5.03 × 2.31 mm tab; four pins at 2.5 mm standing
  4.1 mm free, 3.1 mm working, 2.9 mm pressed (30 g ± 20 % each, 1 A, 50 mΩ, 10,000
  matings); two NdFeB magnets, 15.41 mm apart, whose N and S the drawing marks faintly on the hidden side. Its tab is a 0.9 mm flange at the pack board,
  clear of the MCU (1.58 mm tall).
- **The ridges set the height**: the pack seats on them, right at the magnets, and that keeps the two connector faces
  0.2 mm apart, which puts the pins at 3.20 mm: 0.1 mm longer than their working height, 0.9 of their 1.2 mm of travel used. The tray's rim stands 0.1 mm off the back.
- **The male goes through the oven like any part.** Its magnets came back nearly dead on two orders; why is not proven
  (heat, or weak from the start: no unsoldered one has been measured). Nothing depends on them now.

**The pack:** JLC solders the pack board and glues the two magnets on it after reflow (below). We put a two-part epoxy (UHU Plus Endfest or 3M
DP420) on the inside of the tray's roof and a bead round each magnet's foot, push the board up against the roof from below, wipe the
magnets' faces clean and clamp it lightly until it has cured.

**The back:** its two blocks go in with a finished pack as the tool, so no pole is ever looked up. Put the pack on the outside of the back. Put
a dab of glue in each pocket and drop the blocks in with plastic tweezers: each turns itself the right way and snaps down. Take the pack off
when the glue has set. The pack used must have passed the pole check (`pack/order-notes/`).

- **Four contacts:** the pack's plus, its minus, the point between the two cells, and the
  pack's thermistor. They run in a row, plus at the east end and minus at the west.
- **The pack charges in the device**, over USB, as the single cell did.

**Where it lands on the board.** The receptacle fills the channel between the MCU and the
display connector: 0.17 mm from either one's pads, inside their courtyards by 0.09 mm (a
rule in `board/wallet.kicad_dru` says so). Neither moved. Five small parts did: two MCU
decaps, the airgap sense resistor and the two ESD diodes. West of the MCU sit the secure elements and
the backlight pump. East of it lies the touch panel's tail, flat along the back (x
36.5–43.5) up to its connector, which rules the east out (an earlier layout put the
contacts there, on top of the tail). South of the MCU, between it and the display
connector, the board had a 4.6 mm routing channel. The display connector moved 5.5 mm
south and its tail's slot 2.5 mm, which keeps the tail within its slack (3.0 mm, the
most `checkFpc.py` allows) and the slot clear of the radio module's pads. The contacts
fill the channel. The MCU's south-side signals now pass them on the front copper.

## Why these parts

- **The receptacle is the maker's own magnetic shape for this male**, but no drawing says
  they are a pair. Pitch 2.54 against 2.50 mm puts the outer pins 0.06 mm off centre;
  magnets 14.60 against 15.41 mm apart are 0.4 mm off at each end.
- **Rejected:** Hong Cheng's HC-CX-PH254/FH254 pair (3 A, both in stock): 4.2 mm thicker, and
  its tails poke through under the display. Xinyangze YZT0675: hits the MCU and the display
  connector.

## Test plan

Pull with a luggage or fish scale, straight off the back, five times; take the lowest. Calculated values are in brackets.

| # | Test | Pass | Fail means |
|---|---|---|---|
| 1 | **As soon as the magnets are here, no print needed.** Two pack magnets on an old pack board (tape over its copper first, epoxy, a day to cure), long side along the short edges, centres 2.7 mm from the short edges and 10.3 mm from the south edge, one red up, one red down. Lay it on the outside of an old back (1.0 mm thick there), drop the device's magnets in from inside, pull | ≥ 750 gf (875; up to 1,050 with the clips' steel) | weak magnets: do not order more of them |
| 2 | The glue, on every pack board: a second pack magnet snapped onto each glued one with a layer of tape between, pulled straight off | it lets go at about 1 kg, the glued one does not move | wrong glue, or a dirty face |
| 3 | First print of the new back and tray, no device board: the pack drops in, does not rock, and pulls | ≥ 650 gf (814) | the wall is thick, or the ridges do not seat |
| 4 | On a complete device | ≥ 500 gf (694; 554 if the connectors repel) | |
| 5 | Push on the pack's outer edge, toward each side | ≥ 350 gf (477) | |
| 6 | Turned half round | it is pushed off, no contact | a pole is wrong |
| 7 | Ten hard shakes each way, running from the cells, then a day in a pocket | stays on, no restart | |
| 8 | Drop from 1 m on wood, six ways | the pack may come off; nothing cracked, tests 2 and 4 pass again | |
| 9 | 500 times on and off | tests 2 and 4 pass again, no crack in the 0.8 mm wall, contact resistance under 100 mΩ | |
| 10 | 60 °C for 4 hours, pack on, cooled down | tests 2 and 4 pass again | the glue or the device's magnets do not stand a hot car |
| 11 | One back with no glue on its two magnets | test 4 passes; nothing falls out in 20 cycles | the plastic does not carry the pull |

Contacts, on the first boards: the faces meet flat, all four pins land in their dishes, and the resistance per contact holds with the pack
rocked. Tests 1 and 3 come before any order of backs.

## What JLC builds

| Part | Where | JLC / LCSC | Stock |
|---|---|---|---|
| Magnetic pogo receptacle, Xinyangze YZ103915020T-04025-07 | device board, back | C54799673 | 358 at JLC and LCSC (2026-12-22); same shape in black, NdFeB: -02, C6276862, 53 |
| Magnetic pogo male, Xinyangze YZP0048-20048-04025-03 (through-hole) | pack board, outer face | C5126845 | 14 at JLC (2026-12-31); the owner's own stock in the JLC parts library is used |
| Block magnet 10 × 5 × 1.9 mm, Standex-Meder NDFEB 10X5X1.9MM, ×2 | pack board, outer face, glued after reflow | JLC Global Sourcing | 14,229 at DigiKey, $1.11 (8-18 business days); 3,746 at Mouser, $1.16 (2026-12-31) |
| AAA clip MYOUNG MY-AAA-19-J (−) ×2 | pack board, inner face | C6937104 | 11,590 (2026-12-31) |
| AAA clip MYOUNG MY-AAA-20-J (+) ×2 | pack board, inner face | C6937107 | 5,229 (2026-12-31) |
| Thermistor Murata NCP18XH103F03RB (10 k, B 3380 K, 0603) | pack board | C13564 | 191,798 |
| Resettable fuse BHFUSE BSMD1206-075-30V (0.75 A hold, 1.5 A trip) | pack board, in the plus | C976305 | 52,970 |
| 1 k resistor, 0402 | pack board, in the mid-point line | C11702 | basic |

- **JLC glues the pack's two magnets, if they agree** (asked for in the order's remark, not confirmed): after all soldering, by hand, on the
  white outlines, with a named epoxy, red face up or down as printed beside each. `pack/order-notes/` has the remark and a one-page work
  instruction in English and Chinese. A small first order with the remark shows whether they do it. If they refuse, or the magnets reach their library too late, we glue the
  same magnets on the same outlines.
- **By us:** the two blocks in the back (JLC3DP's page offers threaded inserts, no magnets), the pack board into the
  tray, the cap, the camera.
- **The pack board** is SMT on its inner face, the male through the outer face, then the two magnets.
- **The case, the tray and the joystick's cap** print at home or at JLC's 3D-printing
  service (JLC3DP: SLA resin including a transparent one, ±0.2 mm within 100 mm by its
  capabilities page; MJF nylon).

**Magnets and glue from shops** (read live 2026-12-31):

| What | Shop | Stock and price |
|---|---|---|
| Block 10 × 4 × 1.5 mm, N50, gold plated (device) | [supermagnete Q-10-04-1.5-G](https://www.supermagnete.de/eng/block-magnets-neodymium/block-magnet-10mm-4mm-1.5mm_Q-10-04-1.5-G) | 26,140; €0.32 from 60, €0.26 from 360. The nickel one (-N, €0.28) is out until about 2027-02-25 |
| Block 10 × 5 × 1.9 mm (pack), for test 1 before JLC's arrive | [DigiKey 374-1106-ND](https://www.digikey.de/en/products/detail/standex-meder-electronics/NDFEB-10X5X1-9MM/2171083) | 14,229; €0.79, €0.66 from 10; ex VAT |
| Epoxy UHU Plus Endfest, 25 g syringe | [architekturbedarf.de 127-45585](https://www.architekturbedarf.de/brands/uhu/uhu-plus-endfest-syringe-25g) | €11.99; 3-5 working days |
| Magnet glue UHU Max Repair, 20 g (the device's) | [supermagnete WS-ADH-01](https://www.supermagnete.de/eng/workshop-accessories/uhu-max-repair_WS-ADH-01) | 3,782; €7.95 |

The device's magnets are rated to 80 °C at most, the pack's to 160. 3M's transfer tape did not hold magnets well (owner): not used.

**Order flow, end to end:**

1. Device board at JLC, as today.
2. Pack board at JLC: 2 layers, 0.8 mm, ENIG; SMT on the inner face, the male from the owner's own stock in the JLC parts library, the
   two magnets glued last.
3. Case, tray and the joystick cap: printed at home or at JLC3DP. The device's two magnets go into the back.
4. Cells: the user's own (the device ships without cells).

## The pack's board

47.8 × 25.0 mm, 0.8 mm thick. No copper on the outer face under the magnets.

- The south cell's plus goes through the fuse to the plus pin.
- The south cell's minus joins the north cell's plus at the west end: the mid-point. It
  reaches its pin through the 1 k resistor.
- The north cell's minus goes to the minus pin.
- The thermistor sits between the thermistor pin and the minus.

**A coin across the pins cannot short a cell hard.** Plus to minus goes through the fuse.
Any short to the mid-point goes through the 1 k resistor. The thermistor pin is 10 k from
the minus.

The board goes into the tray from below, through the cover's opening, and is glued up against the roof. The cells press into
the clips from underneath; the cover then slides in from the east until it snaps.

**Older parts.** The backs ordered on 2026-12-29 have no grooves or pockets and do not take this tray; their fronts take the new back.
Pack boards a to d are 48.0 × 26.4 mm: filed down 0.7 mm on the long edges and 0.1 mm on the short ones, with the magnets glued
on by hand over a coat of varnish (there is copper under them), d serves for tests.

## What changes on the device's board

- **Out: the two cell clips. In: the pack's receptacle**,
  south of the MCU, an ESD diode on the minus, mid-point and thermistor lines. The display connector and its tail's slot move south for it; a
  few small parts move with them (the radio's power switch and its timing cap, the
  charger's switch and its two resistors, the display's two decaps, the airgap's series
  resistor).
- **Charger (the BQ25172): set for two cells.** That means 36 kΩ on VSET, where the
  datasheet's table says 2-cell. Its over-voltage stop is 1.65–1.75 V per cell, so
  3.3–3.5 V for the pack.
- **Feed the charger from USB's 5 V, not the 3.3 V rail.** A full two-cell NiMH pack sits
  at about 2.9–3.0 V. That leaves 0.3–0.4 V of headroom from 3.3 V. The charger's own
  charge path drops more than that at 250 mA: its switch is 0.845 Ω typical and up to
  1.45 Ω, so 0.21–0.36 V. It also needs 95–175 mV above the pack to leave sleep.
  From 5 V, it burns about (5 − 2.4 V) × 0.25 A ≈ 0.65 W at the start of a charge. The
  charger regulates its own temperature at 125 °C; 200 mA is the fallback if it runs hot.
  The pull-up that holds charging off stays on the USB 3.3 V rail: it also sits on an MCU
  pin, which with the MCU unpowered is rated only to 4 V. So from plug-in until the USB
  buck's output rises (milliseconds), charging is not held off; at most the charger's
  83 mA base current flows that long.
- **Thermistor input (TS):** the thermistor moves into the pack, and the board's own goes.
  With the pack off, TS floats to its 2.3–2.9 V clamp, which the charger reads as too cold:
  no charging, by construction.
- **The cells' voltage:** the board reads the pack's plus and minus as before, and the
  mid-point through one more 1 M / 1 M divider into an ADC pin. Two lithium cells (3.6 V)
  read 1.8 V.
- **Boost (the LTC3539-2):** its input becomes 1.8–3.6 V instead of 0.9–1.8 V. It keeps
  regulating when its input is above 3.3 V (two lithium cells), which is why it was
  chosen. At twice the voltage it draws half the current from the cells.
- **Reverse-cell FET:** stays. The cells can still go into the pack's clips backwards.
- **Power key** (the joystick's centre press, through a PNP): the PNP is fed from the cells
  or 3.3 V, whichever is higher, through a BAT54C (`D_PWRJ`, 2026-11-25). With the pack off,
  the device runs from USB only: the centre press still selects, but a hold does not switch
  it off while plugged in (unplug to turn it off). Boards ordered before 2026-11-25 lack
  `D_PWRJ`: on them the press does nothing with the pack off.

**Firmware:** read each cell on its own: plus minus mid-point, and mid-point minus minus.
Refuse to charge unless both cells look NiMH and match each other, so a pack with one
alkaline beside one NiMH is never charged. Taking the pack off resets the verdict; an
open thermistor line shows that the pack is off.

## Open: bench checks before anything is ordered

- **The magnets' hold**, and fit and contact of the two connectors: the test plan above.
- **Whether JLC glues the pack's magnets**: the first small order, with the remark, shows it.
- **The cover's snap and grip** (changed 2026-12-26, unprinted). The printed covers slide nicely on their
  rails (0.15 mm a side) but did not click home, and their three grooves gave too little grip. The
  bump is now 0.7 mm with 0.55 mm of hold and passes the wall by 0.25 mm with the cover home; five
  longer grooves. Without the cover the device rests on the cells when it lies on its back.
- **Fuse resistance.** The fuse is 90 mΩ fresh and up to 0.5 Ω after it has tripped.
  At full use from a nearly empty pack (~0.4 A) that is a 40–200 mV drop on 1.8 V.
- **The thermistor** is B 3380 K; TI recommends a 103AT type (B 3435 K) on TS. Check
  that the charger's 0 °C and 45 °C points move only slightly with it.
- **The camera head** stands 0.7 mm out of the back.

## Sources

- TI, BQ25172 datasheet (SLUSDY5, June 2022): VSET table, electrical characteristics
  (VOUT_OVP per cell, RON, VSLEEP, TS clamp).
- Xinyangze drawings (via LCSC): YZP0058-20048-02 (2015-05-14), YZP0048-20048-04025-02
  (2020-10-27), YZ103915020T-04025-02 (2015-07-08), YZ103915020T-04025-07 (2024-04-03),
  YZP0048-20048-04025-03 and YZR0158-20050-04025-01 (2022-03-24), YZT0675-20048-04025-01.
- BAT WIRELESS, BWCD-L4.0W2.0H1.0 datasheet (Aug 2025), and YIYUAN YTC1P series drawing, via LCSC.
- JLC's parts library and LCSC's product API (stock and part numbers, 2026-10-28).
- JLC3DP, [3D printing capabilities](https://jlc3dp.com/capabilities/3d-printing-service).
