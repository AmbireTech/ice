# Programming jig

A fixture that programs a bare, assembled device board over SWD, before the screen and
the case go on. One board, one USB-C cable to a computer; no separate debug probe.

The jig sits on a printed base, parts facing up, on four poles through its holes. The
device board goes on **face down**: three of the poles go through its corner holes and
carry it 5 mm above the jig, and seven spring pins press up into its programming pads (3.3 V, ground, SWDIO, SWCLK and reset for the MCU; SWDIO and
SWCLK for the radio). The jig is a USB debug probe: an RP2040 running Raspberry Pi's open
debugprobe firmware, which speaks CMSIS-DAP. It also powers the board while it is
programmed. The USB-C, the two switches and the two lights sit on a strip beside the
board, where they stay in reach and in sight.

The repo's SWD tool works with it as it is: `firmware/swd.py …`.

**Ordered on 2026-11-01** (the Gerbers of c593d1c). From then on the device board's
programming pads and its holes H1, H2, H4 are **frozen** where `jig/frozen.json` has them:
their footprints are locked in KiCad, and the device board's pre-fab checks fail if any of
them moves. Moving one means a new jig.

## What it is made of

| Part | How many | Where from |
|---|---|---|
| Jig board, 62 × 93 mm, 4 layers, 1.6 mm, parts on one face | 1 | JLC: `production/jig-order/` |
| Base: a plate with four poles | 1 | printed: `jig/out/base.stl` |
| Lid: rests on the board's three hole rings | 1 | printed: `jig/out/lid.stl` |
| A weight of about 300 g (a phone, a small bag of coins) | 1 | to hand |

Every electronic part is JLC stock. The seven spring pins (Xinyangze YZP0063-20068-01)
work at 5.0 mm, 25 g each.

## Putting it together

Print the base and the lid, ideally in resin (JLC3DP's SLA, or any resin printer): the
poles end in 2 mm pins. An FDM print works too, poles standing up, but the pins are
fragile. Drop the jig onto the base's four poles, parts face up: it rests on the poles'
wide feet. Nothing else holds it.

The weight is needed, not optional: the seven spring pins push up with about 175 g, and a
board weighs about 15 g. Without it the board floats on the pins, a millimetre above the
poles, touching its pads with almost no force.

## First use: load the probe's firmware

1. Download `debugprobe_on_pico.uf2` from Raspberry Pi's debugprobe releases
   (github.com/raspberrypi/debugprobe). The jig is wired exactly as that build expects.
2. Plug the jig into a computer. A new jig has an empty flash and shows up as a USB drive
   called RPI-RP2. Copy the file onto it. The drive disappears and the green USB light
   comes on: the probe is ready.
3. To load firmware again later, bridge the two BOOT pads (tweezers) while plugging in.
   Do it with no board on the jig: the pads are under it.

## Programming a board

Start `firmware/swd.py` once and leave it running: it does every board the same way and
says when to touch a switch.

1. Lay the board **face down** on the jig, its three corner holes over the three poles'
   pins. Put the lid on (its three holes over the same pins) and the weight on the lid.
2. **TARGET 3V3** ON, selector on **MCU**. The airgap switch can be either way.
   The script sets TrustZone on a blank chip, flashes the MCU, then holds the radio's
   power on itself (without the display the firmware never starts to do it).
3. If it says "Flip the airgap switch", flip it (it reads the switch, so you need not know
   which side is which). At "Selector to RADIO", move the selector. It flashes the radio
   once it answers steadily, and starts over if the write breaks off.
4. At "done", TARGET 3V3 OFF, next board, back to step 1.

Flipping the airgap switch can restart the MCU, which lets go of the radio's power; the
script notices and switches the radio on again.
**"nothing answers" with the radio light on** is the contact: press the board down flat, lid
and weight on. **An airgap switch broken on AIR:** join its two contacts that sit 1.5 mm
apart (the middle one and the ground one); while they are joined the board cannot be
air-gapped. Lifting the board drops the radio's power: selector back to MCU, and the script
switches it on again.
A locked radio is erased and unlocked on the way. The single steps are still there
(`info`, `trustzone`, `flash`, `radio-power`, `radio-info`, `radio-flash`).

Keep TARGET 3V3 **off** whenever the board runs from its own battery pack or its own USB.

## Check once, on the first jig

- **Switch directions.** The labels assume a slide switch connects the side its knob is
  on. With the jig unplugged, check with a meter: selector at MCU, the SWDIO spring pin
  connects to the selector's middle pin; TARGET 3V3 at ON, the 3.3 V spring pin reads 3.3 V
  with USB in.
- **Registration.** Each spring pin's tip should land in the middle of its pad: look at
  the marks they leave on a first board. The poles locate both boards, so a print that is
  a little off moves them together; a pin that is loose in a hole is the thing to watch.
- **SWD speed.** `swd.py` defaults to 1 MHz for flying leads; on the jig a faster clock
  (`--khz 4000`) should work, untried.

## Making the board

```sh
KICAD_PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$KICAD_PY jig/makeJig.py --check                           # do the device board's pads and holes still match?
$KICAD_PY jig/makeJig.py                                   # placed, planes drawn, not routed
$KICAD_PY ../../tools/humanRouter/run.py jig/jig.kicad_pcb --out /tmp/jigroute     # route it
$KICAD_PY scripts/tidyDefects.py /tmp/jigroute/jig.kicad_pcb jig/jig.kicad_pcb     # stubs out
kicad-cli pcb drc --severity-all jig/jig.kicad_pcb         # as saved, and again with --refill-zones
$KICAD_PY production/boardOrder.py jig/jig.kicad_pcb production/jig-order jig 5
../../.venv-enclosure/bin/python jig/makeFixture.py --check   # base and lid; overlaps with both boards
```

`makeJig.py` holds the jig's board: the probe's parts and nets and the pins over the
device's pads; `makeFixture.py` the printed base and lid; `geometry.py` the numbers both
share (the holes, the heights, the pole sizes). It overwrites the board. It first reads the
device board and refuses to build when a programming pad or one of the three holes has
moved, or when two pads sit closer than 2.5 mm (the pins' flanges): change the jig's
numbers to the board's, rebuild, route, and recut its order files.

## Ordering at JLC

- 4 layers, 1.6 mm, any colour; assembly on **one** face: every part is on the bottom
  layer (the parts face).
- Check every part's rotation in JLC's placement preview before paying: the RP2040's pin 1,
  the crystal, the two regulators, the USB-C, the ESD clamp, the two LEDs' polarity and
  both switches.
- The spring pins: JLC had 401 on 2026-11-01; one jig takes seven.
