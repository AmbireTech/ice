# The battery pack (v4)

Every place on the device we found for the AAA cell was ugly: a bare cell on the front,
a hump on the back, or a cover over it ([cell-placement.md](cell-placement.md)). v4 takes
the cells off the device. **Two AAA cells ride in a separate pack that snaps onto the
back, high up, just below the camera.** Xinyangze's 4-pin magnetic pogo male on the pack
seats on their magnetic receptacle on the device board's back. The case holds the pack: two
tongues and a spring latch. The device itself gets thinner, with a flat front and back.

**Status (2026-12-22), not ordered, not printed:** the
device board gets a real connector (Xinyangze's YZ103915020T-04025-07) in place of the bare
pads and steel spacers, and the case gets a latch. The pack board does not change: packs
already made fit, in a new tray. The last order that arrived (`11a892e`) and the one after it
(`43f5a84`) have the pads and steel, where the male's pins press only 0.30 of their 1.2 mm.
The /v4/ page's 3D preview (`docs/v4/`, from `enclosure/generate.py`) is built from this board.
The two connectors match by their drawings; the order set is cut for this board (owner,
2026-12-22: no sample step).

## What it comes to

All numbers come from the generated model (`enclosure/generate.py`, 2026-12-22).

| | v3 (one cell on the board) | v4 |
|---|---|---|
| Device thickness | 11.5 mm | 11.52 mm (10.2 until the back became 2.5 mm thick) |
| At the cell | 17.1 mm open, 17.7 mm under its cover | **24.38 mm** with the pack and its cover on (1.2 mm more than on the pads and steel) |
| Cells | one AAA | two AAA in series: twice the energy |
| Back face | the cell stands out | flat; a window for the pack's connector; the camera head stands 0.7 mm out |
| Without the cells | — | runs from USB |

The pack is 52.3 × 29.2 × 14.36 mm with its cover. It spans the back from 17.5 to 46.7 mm below the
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
  north than before, and 1.2 mm further out. It leaves the camera a 58° cone from the lens's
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

## How it goes together

```
 device board (back)  ══o═══════ solder ═══════o══   the receptacle's magnets sink into two 3.3 mm holes
                        [ magnet  o o o o  magnet ]  receptacle, its face 2.1 mm off the board
                          0.1 mm   ▲ ▲ ▲ ▲           pins at 3.10 mm, their working height
 device back      ───┐  [ magnet  male 2.8  magnet ] ┌───  window
 pack board 0.8 mm   │ ═════════════════════════════ │     1.3 mm below the tray's rim
 tray            ⟩hook║    ( AAA )      ( AAA )     ║ ║hook⟨  tongues north, the lever south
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
  matings); two NdFeB magnets, 15.41 mm apart. Its tab is a 0.9 mm flange at the pack board,
  clear of the MCU (1.58 mm tall).
- **The case holds the pack, the magnets only seat it.** They pull about as hard as the four
  pins push (an estimate), so they cannot be the only hold. Two 8 mm tongues on the tray's
  north edge hook 0.5 mm under the back; a 14 mm spring lever on its south edge snaps 0.45 mm
  under it. On: hook the tongues in just below the camera, press the other end until it
  snaps. Off: press the lever toward the pack (about 4 N by calculation) and lift.
  The lever's root is rounded 0.5 mm inside (since 2026-12-25), where a sharp corner would crack first.
- **The tray's rim sets the height**: it seats on the back and keeps the two connector faces
  0.1 mm apart, which puts the pins at their 3.10 mm working height.
- **The pack goes on only one way round.** The tongues, the lever and the male's tab all stop
  a pack turned 180°, which would put the plus on the minus.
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

**On the first boards** (owner, 2026-12-22: ordered on the drawings, no samples first):

1. **Poles.** The receptacle's drawing marks one magnet N and the other S; the male's marks
   nothing. If they repel, the pack still connects: the latch, not the magnets, holds it. The
   next order then places the receptacle turned 180° (it is symmetric, nothing else changes).
2. **Fit.** The faces meet flat and all four pins land in their dishes.
3. **Contact.** Resistance per contact, at 0.1 mm between the faces and with the pack rocked.

And from the first print of the case: the latch's fit (0.1 mm), its press, and a drop from
hand height.

## What JLC builds

| Part | Where | JLC / LCSC | Stock |
|---|---|---|---|
| Magnetic pogo receptacle, Xinyangze YZ103915020T-04025-07 | device board, back | C54799673 | 358 at JLC and LCSC (2026-12-22); same shape in black, NdFeB: -02, C6276862, 53 |
| Magnetic pogo male, Xinyangze YZP0048-20048-04025-03 (through-hole) | pack board, outer face | C5126845 | 14 at JLC, 1 at LCSC (2026-11-19); the owner's own stock in the JLC parts library |
| AAA clip MYOUNG MY-AAA-19-J (−) ×2 | pack board, inner face | C6937104 | 5,721 |
| AAA clip MYOUNG MY-AAA-20-J (+) ×2 | pack board, inner face | C6937107 | **12 at JLC, 10 at LCSC (2026-11-19): 6 packs. Short** |
| Thermistor Murata NCP18XH103F03RB (10 k, B 3380 K, 0603) | pack board | C13564 | 191,798 |
| Resettable fuse BHFUSE BSMD1206-075-30V (0.75 A hold, 1.5 A trip) | pack board, in the plus | C976305 | 52,970 |
| 1 k resistor, 0402 | pack board, in the mid-point line | C11702 | basic |

- **By hand:** the printed parts and the cells.
- **The pack board is SMT on its inner face plus one through-hole part:** the male on the
  outer face (JLC's through-hole assembly), the clips and small parts on the inner face.
- **The case, the tray and the joystick's cap** print at home or at JLC's 3D-printing
  service (JLC3DP: SLA resin including a transparent one, ±0.2 mm within 100 mm by its
  capabilities page; MJF nylon).

**Order flow, end to end:**

1. Device board at JLC, as today.
2. Pack board at JLC: 2 layers, 0.8 mm, ENIG; SMT on the inner face, the male through-hole,
   from the owner's own stock in the JLC parts library.
3. Case, tray and the joystick cap: printed at home or at JLC3DP.
4. Cells: the user's own (the device ships without cells).

## The pack's board

48.0 × 26.4 mm, the same width as the device’s board, 0.8 mm thick.

- The south cell's plus goes through the fuse to the plus pin.
- The south cell's minus joins the north cell's plus at the west end: the mid-point. It
  reaches its pin through the 1 k resistor.
- The north cell's minus goes to the minus pin.
- The thermistor sits between the thermistor pin and the minus.

**A coin across the pins cannot short a cell hard.** Plus to minus goes through the fuse.
Any short to the mid-point goes through the 1 k resistor. The thermistor pin is 10 k from
the minus.

The board is glued into the tray's top, on its north and south walls. The cells press into
the clips from underneath; the cover then slides in from the east until it snaps.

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

- **Poles, fit and contact** of the two connectors, and the latch (above).
- **Stock:** the + clip MY-AAA-20-J has 12 at JLC (6 packs); source it (maker direct or
  Global Sourcing, consigned to JLC) or pick a stocked clip pair. The male is the owner's
  own stock.
- **The cover has printed once that we know of** (Saturn, 2026-12-22: the cover and its tray "ok"; no
  word on the rails' fit, 0.15 mm a side, or the force of its snap, a 0.45 mm bump with 0.30 mm of
  hold). To pull it out it has three grooves across its outer face at the head's end (2026-12-22,
  unprinted; the nail notch in its end before them was no grip). Without it the device rests on
  the cells when it lies on its back.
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
