# Ambire Ice v4 assembly guide

First version. Eight steps, in the owner's order, for a person with the parts on the bench.
Every fact comes from a file in this repo, named under each step. A line that starts with
`OPEN:` is something those files do not settle: ask, or find out on the first unit, and
write the answer here.

This is the long written reference. The page (`index.html`) shows each step animated, with
a few lines of text of its own: the `STEPS` list in `page.html`. Where the two disagree,
say so and fix both.

## Before you start

Nobody has built a unit from this text yet. Treat it as a checklist to correct, not as a
tested procedure.

#### Words used here

- **Front** is the display side. **Back** is the side with the parts, the camera and the
  battery pack.
- **North** is the camera end, **south** the USB-C end. **West** is the edge with the
  airgap switch, **east** the opposite edge. Seen from the back, west is on your right.
- The **bezel** is the front half of the case, with the display window. The **shell** is
  the back half, with the camera window.
- The **chin** is the part of the board south of the display cutout: joystick, radio
  module, USB-C.

#### Parts

- The device board, v4: 48 × 87 mm, assembled by the board maker, still in its panel rails.
- The display: Newhaven NHD-2.4-240320AF-CSXP-CTP, 2.4 inch, with capacitive touch. It has
  two flex tails: the TFT flex and the touch flex.
- Foam tape, 0.3 mm thick: it glues the display to the board in step 6.
- The QR camera module: a 24-pin DVP module (GC2145; an OV5640 or OV2640 module fits the
  same connector).
- The case: the bezel and the shell, printed, washed, cured, supports off.
- Four M2 × 8 pan-head screws.
- The joystick's printed cap.
- The battery pack with two AAA cells. It is built on its own (`pack/README.md`) and is
  not part of these steps.

#### Tools

- The programming jig on its printed base, its lid, and a weight of about 300 g.
- A USB-C cable and a computer set up for `firmware/swd.py` (OpenOCD and
  arm-none-eabi-gdb).
- OPEN: the screwdriver for the M2 screws (the files give the head, 3.8 mm pan, not the
  drive), and the tools for the rails.

#### Picture

- image: ../docs/v4/brand/signer.webp | Render of the 3D model, seen from the front: the airgap switch on the west edge, the joystick and USB-C in the chin. Illustrative, not a photo.

#### Sources

- `README.md`
- `docs/design.md`
- `production/build_jlc_files.py`
- `enclosure/generate.py`
- `jig/README.md`

## Chapter: The board

### 1. Break the rails off the board

#### You need

- The board as it came from the board maker, in its panel rails: one along each long edge
  (east and west), about 10 mm wide (owner, 2026-12-09). The order asks for rails with
  fiducials.

#### Do

1. Find what reaches past the board's edge: the USB-C socket's mouth at the south edge and
   the airgap switch's lever at the west edge. The radio's antenna is at the south edge in
   the south-west corner. Keep tools and bending force away from all three.
2. Hold the board by its large north part, never by the chin. Support it close to the
   joint you are breaking.
3. Break each rail off along its joint.
4. Take off what the joints leave on the edge, until the edge is smooth.

#### Right when

- No rail is left. The outline is 48 × 87 mm with rounded corners.
- Nothing stands out from the edge. The case leaves 0.3 mm between the board's edge and
  its wall.
- The chin is still in one plane with the rest of the board, and neither bridge beside the
  display cutout is cracked.

#### Can go wrong

- The chin hangs on two bridges, each about 4 mm wide, one either side of the display
  cutout. The west one carries the USB pair, the airgap line and the radio's lines; the
  east one the battery and boost rails. A bend or a twist across the cutout can crack them.
- Levering against the USB-C socket or the airgap switch's lever.
- A burr left on the edge keeps the board out of the shell.

#### Open

- OPEN: how the rails are joined to the board (V-cut or mouse bites). The order files only
  say "rails with fiducials"; the board maker adds them. The airgap switch's lever stands
  2.15 mm past the west edge, where the west rail is.
- OPEN: which tool to break them with, and how to clean the edge.
- OPEN: `docs/design.md` says to keep the rails on and to fit the case before relying on
  the bridges. This step takes the rails off before everything else. How much handling
  the bare bridges take is not recorded.

#### Picture

- map: bridges | Front face. The two bridges and the chin they carry, and the parts at the edges.
- photo: The board in its rails as delivered, both faces, with the joints visible.
- photo: A rail being broken off, showing where to hold the board.

#### Sources

- `docs/board-flow.md` (the order asks for rails with fiducials)
- `docs/design.md` (the two bridges and what they carry; the parts at the edges)
- `enclosure/generate.py` (`GAP`, the board's edge to the wall)

### 2. Flash the board

#### You need

- The programming jig on its base, the lid, a weight of about 300 g, a USB-C cable.
- A computer with OpenOCD and arm-none-eabi-gdb (`brew install open-ocd arm-none-eabi-gdb`).
- The main MCU's image for this board, `firmware/out/ambire_v4/combined-firmware.bin`,
  built with `BOARD=ambire_v4 firmware/docker-build.sh`.
- The radio's image, `firmware/radio/out/ambire_p0/zephyr.hex`, built with
  `firmware/radio/build.sh`.
- A jig that already runs its probe firmware (`jig/README.md`, "First use").
- UV-cure solder mask and a UV lamp.

#### Do

1. Lay the board **face down** on the jig, its three corner holes over the three poles'
   pins. Put the lid on the same pins and the weight on the lid.
2. Slide **TARGET 3V3** to ON. The red light shows the board has power.
3. Selector to **MCU**. Read the chip:
   `firmware/swd.py --probe cmsis-dap --board ambire_v4 info`
4. On a blank chip, once: `firmware/swd.py --probe cmsis-dap --board ambire_v4 trustzone`
5. Flash the main MCU: `firmware/swd.py --probe cmsis-dap --board ambire_v4 flash`
6. Now the radio, always after the main MCU. The airgap switch must be off AIR. Check that
   the board's RADIO light is on: it is on the back, at the west edge of the chin.
7. Selector to **RADIO**. Read it: `firmware/swd.py --probe cmsis-dap radio-info`
8. Flash it:
   `firmware/swd.py --probe cmsis-dap radio-flash firmware/radio/out/ambire_p0/zephyr.hex`
9. TARGET 3V3 to OFF. Weight and lid off, board out.
10. Seal the four programming pads the display will cover (owner, 2026-12-10): 3.3 V,
    SWDIO and SWCLK in a column at the west edge, and the reset pad alone further east.
    Put UV-cure solder mask on each, wipe it thin and flat, and cure it under the lamp.
    Only once both flashes have verified: the jig cannot reach a sealed pad. Leave the
    ground pad beside the column and the radio's two pads on the chin bare.

#### Right when

- `info` reads DEV_ID 0x482, RDP level 0 and 2048 KB of flash.
- `flash` ends with "written and verified".
- `radio-info` says debug access is open and names an nRF52840; `radio-flash` ends with
  "radio flashed and verified".
- The four pads are covered, the mask is hard and flat: nothing stands up from the board.

#### Can go wrong

- No weight: the seven spring pins push the board up off the poles and barely touch the
  pads.
- `--board` left out: `swd.py` then takes the proto 0 image. A proto 0 build on a v4 board
  never sees the airgap switch.
- `flash` stops and asks for `trustzone`: the chip is blank, run step 4 first.
- RADIO light off: the radio has no power, so it cannot be read or flashed. The airgap
  switch is on AIR, or the main MCU's firmware has not switched the radio on.
- `radio-info` says locked: `radio-recover` erases and unlocks the radio.
- TARGET 3V3 left on while the board runs from USB or from its pack. Keep it off then.
- A pad left bare. The display's back lies over these four and over two ground pads at
  its north edge: touching 3.3 V and ground it shorts the rail, touching reset and ground
  or reset and SWCLK it holds the device in reset.
- A blob of mask. The display sits off the board by the tape's thickness only, 0.3 mm at
  most: it would rock on anything taller.
- A board that has to go back on the jig later: scrape the mask off the pads first.

#### Open

- OPEN: whether the main MCU's firmware gets as far as switching the radio on while no
  display is fitted. The files do not say. If the RADIO light stays off at step 6, the
  radio cannot be flashed at this point.
- OPEN: the only radio build in the repo is named `ambire_p0`, and its README is titled
  proto 0. Confirm it is the image for v4.
- OPEN: a board that arrives with the display already fitted (see step 3) cannot go on the
  jig as described: four of the main MCU's five programming pads are under the glass.
- OPEN: SWD speed on the jig. `--khz 4000` "should work, untried" (`jig/README.md`).

#### Picture

- map: jig | Front face: the seven programming pads the jig's spring pins land on, and the three holes its poles go through. The dashed outline is where the display goes later.
- photo: The board face down on the jig, lid and weight on, the two switches and the lights visible.

#### Sources

- `jig/README.md` (the jig, the order of the steps, the switches and lights)
- `firmware/README.md` (build, the two boards), `firmware/docs/swd.md` (`info`, `trustzone`, `flash`)
- `firmware/swd.py` (`--board`, `--probe`, the radio commands and their messages)
- `firmware/radio/README.md` (the radio's image)
- `jig/frozen.json` (the pads and holes)

## Chapter: Display and camera

### 3. Mount the display, if it is not already mounted; thread its flexes through the cutout

The display is **not** glued in this step. It is glued to the board in step 6, once it has
settled in the bezel (owner, 2026-12-09).

#### You need

- The flashed board.
- The display. Two flexes leave its south edge: the TFT flex, 39 mm wide where it leaves
  the glass and narrowing to a 20.5 mm tail with 40 contacts; and the touch flex, which
  leaves above the TFT flex, starts as a 14.55 mm stiffened block and ends in a 7 mm tail
  with 6 contacts.

#### Do

1. If the display is already on the board with both flexes through the cutout, go to
   step 4.
2. Hold the display glass up, its flexes at the south edge, over the cutout.
3. Feed both flexes down through the cutout. The TFT flex folds in the cutout; the touch
   flex folds round the outside of it, further south. Twist neither: on the back, the
   contacts of both must face the board.
4. Lay the display on the board's front, loose. Do not stick it down: the bezel sets the
   glass's place in step 6.

#### Right when

- Both flexes come out on the back untwisted, the TFT flex nearer the glass and the touch
  flex outside it.
- The touch flex's stiffened block is through the cutout and can lie flat on the back.
- The display is loose on the board: nothing holds it but its flexes.
- The four programming pads under it were sealed in step 2.

#### Can go wrong

- A twisted flex: its contacts face away from the board, or its pin order is reversed.
- The stiffened block caught in the cutout. Do not crease it: it carries the touch
  controller.
- The display left hanging on its flexes while the board is handled.
- After this step the jig cannot reach the main MCU's programming pads: they are under the
  glass.

#### Open

- OPEN: does the display come mounted? The order set carries a line for it (`LCD1`, fitted
  by hand after reflow, flexes into their connectors, latches closed), placed where the
  board was laid out for it: 3.5 mm north of where the case holds it. Whether the boards
  on the bench came with it, whether it is stuck down on them, and where it sits, is not
  recorded. A display that came stuck down cannot be placed by the bezel in step 6.
- OPEN: steps 4 and 5 are done with the display loose. How to hold the board and the
  display together meanwhile is not written down.

#### Picture

- map: display | Front face: where the case will hold the glass (step 6), the cutout both flexes go through, and the two north holes the glass must leave clear.
- photo: The display going on, flexes entering the cutout, seen from the south end.

#### Sources

- `docs/design.md` ("Display tails"; "Enclosure": the screen 3.5 mm south; bring-up check 20)
- `docs/v4/enclosure/enclosure.json` (`panel`: where the case holds the glass)
- `production/build_jlc_files.py` and `production/order/ORDER-REMARK.txt` (the display on the order)
- `scripts/newBoard.py` (the flexes' widths; the silkscreen guide moved 2026-12-01)
- `enclosure/generate.py` (`PANEL_SOUTH`, `SCREW_GLASS`, `SCREEN_CLR`)

### 4. Z-fold the display tails to take up the slack

#### You need

- The board with the display on it (loose, not glued), lying glass down on something soft
  and clean.

#### Do

1. Find the two connectors on the back. The TFT connector `J_TFT` (40 contacts) is in the
   middle, about 16 mm north of the cutout. The touch connector `J_CTP` (6 contacts) is
   near the east edge, about 40 mm north of the cutout. Both open south, toward the cutout.
2. Lay each tail flat toward its connector. Each is longer than its run: the TFT tail by
   about 6 mm, the touch tail by about 5 mm.
3. Take that length up with a Z-fold: fold the tail back on itself and forward again, so
   it lies flat in three layers for a short stretch. On the TFT flex, fold in the narrow
   20.5 mm tail, between the cutout and `J_TFT`. On the touch flex, fold in the 7 mm tail,
   north of the stiffened block, which ends about 9 mm north of the cutout.
4. Open each connector's latch, slide the tail's end in with its contacts toward the
   board, and close the latch. `J_CTP` is a flip-top connector.

#### Right when

- Both tails lie flat on the back. Nothing bows or stands up: there is 2.7 mm between the
  board's back and the inside of the shell.
- Each tail's end is square in its connector, fully in, latch closed.
- The touch tail runs in its own lane along the east edge. The TFT tail stays between the
  cutout and `J_TFT`.
- The pack's connector (the white bar just north of `J_TFT`) is uncovered: the battery pack
  lands on it.

#### Can go wrong

- Slack left in the tails pushes the shell's back out. It did on a printed case.
- A fold on a stiffened part: the touch flex's block, or either tail's end.
- A tail in at an angle, or a latch left open: no picture, or no touch.
- Contacts facing away from the board. Both connectors are bottom-contact.
- A fold outside the tails' lanes. Round the pack connector's window the inside of the
  shell steps up toward the board. It stays clear in the touch tail's lane and from
  `J_TFT` south: keep the folds there.

#### Open

- OPEN: the Z-fold is the owner's term, and the files do not describe it: where each
  crease goes, how sharp it is, whether tape holds it, and whether it is made before or
  after the tail is latched. They give only the slack (TFT about 6 mm, touch about 5 mm).
- OPEN: whether three layers of flex fit the 2.7 mm behind the board over the parts that
  sit under the tails. Not checked.
- OPEN: how the latch of `J_TFT` (Molex 54132-4062) opens. The files do not say.
- OPEN: a check with power on (the picture, touch) before the case goes on. USB powers the
  board; what the screen shows on a board without its camera and pack is not written down.

#### Picture

- map: tails | Back face, as you see it with the glass down: west is on the right. The two connectors, the lane each tail runs in, the touch flex's stiffened block, and the pack's pads.
- photo: Both tails Z-folded and latched, seen from the back.
- photo: Close-up of one Z-fold from the side, showing the three layers.

#### Sources

- `docs/design.md` ("Display tails": lengths, widths, the stiffened block; "Enclosure": the slack, 2.7 mm behind the board)
- `enclosure/resin/prints.md` (print 11: slack tails push the back out)
- `enclosure/generate.py` (`FLOOR`, the plate round the pack connector's window and what it leaves free)
- `src/blocks/Display.tsx` (the two connectors; `J_CTP` flip-top, bottom contact)
- `scripts/checkFpc.py` (both connectors open south)
- `board/wallet.kicad_pcb` (where the connectors and the pack's pads are)

### 5. Mount the QR camera on the board

#### You need

- The QR camera module: a square head with the lens, on a flex with 24 contacts.

#### Do

1. Find the camera connector `J_CAM` on the back, near the north edge: 24 contacts, a flip
   lock. It opens west, toward the north-west corner, where the camera's head goes.
2. Flip the lock open.
3. Hold the module with its lens facing away from the board and slide the flex in flat,
   contacts toward the board.
4. Close the lock.
5. Lay the head in the north-west corner, beside the corner hole, lens up.

#### Right when

- The lens faces away from the board.
- The flex is square in the connector and the lock is closed.
- The head leaves the north-west hole free. In the case, the screw's head passes 0.6 mm
  from the camera's.
- With firmware running: the camera test, the third entry of the airgap menu, shows the
  camera's live picture.

#### Can go wrong

- The flex is longer than its run and bows up. A module with a 20.5 to 21 mm flex bows
  about 4.5 mm here. The head must still reach its window in the shell.
- The head over the north-west hole: the screw will not go in.
- Contacts on the wrong face of the flex. The connector is bottom-contact.

#### Open

- OPEN: which camera module this batch gets, and its flex length.
- OPEN: which face of that module's flex carries the contacts, and which end is pin 1.
  `docs/design.md` lists both as checks to make on a sample before fitting a batch.
- OPEN: what holds the head. A comment in `scripts/newBoard.py` says "glued"; no adhesive
  or place is given. The shell's window seats the head 1.35 mm east of the place the board
  marks for it.

#### Picture

- map: camera | Back face: the camera connector, which opens west, and where the shell's window seats the camera's head, beside the north-west hole.
- photo: The camera's flex in the connector, lock closed, head in the corner.

#### Sources

- `docs/design.md` (the camera row of the parts table; bring-up checks 2 and 3; "Enclosure": the head and the north-west screw)
- `src/blocks/Camera.tsx` (lens away from the board, flex flat into a bottom-contact connector)
- `production/build_jlc_files.py` (`HAND_FIT`: flip lock, bottom contact)
- `scripts/checkFpc.py` (`J_CAM` opens west)
- `firmware/docs/camera.md`
- `docs/v4/enclosure/enclosure.json` (`camera`: where the shell seats the head)

## Chapter: The case

### 6. Put it in the enclosure, starting with the display

#### You need

- The board with the display on it, loose: both tails folded and latched, the camera
  fitted.
- Foam tape, 0.3 mm thick (the 3M tape).
- The bezel and the shell, with no cured resin left in the four screw holes.

#### Do

1. Lay the bezel face down on something soft.
2. Lower the display into it first: the glass into the bezel's pocket. Let it settle
   against the bezel's lip. The board stays off it, on the tails' slack.
3. Now glue the display to the board (owner, 2026-12-09: only after it has settled in the
   bezel): the foam tape between the display's back and the board's front. The
   programming pads under the display were sealed in step 2; the tape over them is the
   second barrier (owner, 2026-12-10), so it covers all four. Three are in a column at
   the west edge (3.3 V, SWDIO, SWCLK), their outer edges 0.9 mm inside the glass's west
   edge; the reset pad is alone further east. So the tape goes to within 0.5 mm of the
   glass's west edge.
4. Lower the board onto the display's back, the chin toward the bezel's chin. Let the
   joystick's stem find its hole in the bezel's chin. The radio module and the other parts
   on the chin's front go into the pocket in the bezel's chin.
5. Press the board down onto the tape.

#### Right when

- The glass is in its pocket all round, flat against the lip.
- The board is stuck to the display's back, level.
- The tape covers the four programming pads under the display.
- The glass is 2.6 mm in from the board's west and east edges, its north edge 4.5 mm from
  the board's north edge, its south edge 1.0 mm over the cutout. Both north holes are clear
  of the glass: a screw there passes 0.3 mm from the glass's north edge.
- The joystick's stem is in the middle of its hole and moves freely.
- The board's four holes sit over the bezel's four screw holes.

#### Can go wrong

- A pocket that is too tight. A print broke while the display was pressed into it. If the
  glass does not go in with light pressure, stop.
- The board pressed on before the glass has settled, or off centre: the holes then do not
  line up. The board was laid out for a display 3.5 mm further north; the case holds it
  here. Further north, the two north screws meet the glass.
- Tape over the cutout or over a hole.
- Tape that stops short of the west edge: the three programming pads there then have
  only their solder mask between them and the display's back.
- A tail or the camera's flex trapped between the board and the bezel.

#### Open

- OPEN: the files give another order for this step. `docs/design.md` and
  `enclosure/generate.py` stick the screen to the board first, lay the board in the shell
  on its standoffs, and then bring the bezel to it. This guide follows the owner: the
  display into the bezel first, glued to the board there, then the shell.
- OPEN: which 3M tape (part number), where the strips go, and whether it goes onto the display's back
  or onto the board's front first (and when its liner comes off).
- OPEN: the front silkscreen's guide for the glass is at the case's place only on boards
  made from the board file of 2026-12-01 or later; on earlier boards it is 3.5 mm further
  north. Which boards are on the bench is not recorded.

#### Picture

- photo: The bezel face down, the display settled in its pocket, the board still off it on its tails.
- photo: The board pressed onto the display in the bezel, seen from the back: joystick's stem in its hole.

#### Sources

- `enclosure/generate.py` (the bezel: the fills that locate the screen, the chin's pocket, the joystick's hole, the bosses; `CASE_README`, the order the files give)
- `docs/design.md` ("Enclosure": Assembly)
- `enclosure/resin/prints.md` (print 10.2: the print broke as the display was pressed in; print 3: cured resin in a screw hole)
- `scripts/newBoard.py` (the panel is located by the bezel)
- `jig/frozen.json` and `board/wallet.kicad_pcb` (where the programming pads are, 1 mm round)

### 7. Close the enclosure

#### You need

- The board seated in the bezel.
- The shell, its six block magnets (5 × 4 × 1.5 mm) glued into the pockets inside. To glue them: lay a finished, checked battery
  pack on the shell's outside, put a dab of magnet glue in each pocket, and drop the blocks in one at a time with plastic
  tweezers. Each turns itself the right way and snaps down. Take the pack off when the glue has set.

#### Do

1. Hold the shell over the back. Line up its camera window with the camera's head, its
   west opening with the airgap switch's lever, and its south opening with USB-C.
2. Lower the shell straight down onto the bezel, guiding the camera's head into its window.
   Nothing snaps. The ribs on the shell's rim may rub: light finger pressure is right.
3. Line up the outer edges with your fingers, all round. The halves can move a little against
   each other until the screws are in.
4. Hold it closed until the first two screws are in (step 8).

#### Right when

- The seam is closed all round and the two halves meet flush.
- The back is flat, not pushed out.
- The camera's head stands through its window, about 1.7 mm proud of the back.
- The airgap switch's lever moves in its opening, and a USB-C plug goes in.
- The board's four holes show at the bottom of the shell's four screw holes.

#### Can go wrong

- A block magnet stands proud of its pocket, or one was put in without the pack behind it: it may be the wrong way round. Hold the
  pack against the outside: all six must pull.
- It does not close with light finger pressure: something is trapped. Lift the shell off and look; never force it.
- It is tight all along one edge: file down the small ribs on the outside of the shell's rim there. The
  screws hold the case without them.
- The back pushed out: the display's tails are slack. Open it and redo step 4.
- Pressing on the back round the pack connector's window. The back is thin there,
  and two prints split there.
- The camera's head beside its window instead of in it.
- A flex trapped in the seam.

#### Open

- OPEN: this joint (2026-12-29) has not been printed yet.

#### Picture

- photo: The shell over the bezel, about to go straight down.
- photo: The closed case from the back: camera's head through its window, seam closed.

#### Sources

- `enclosure/generate.py` (the rim and skirt, `RIM_*`, the openings)
- `docs/design.md` ("Enclosure": Fastening, the camera's head 1.7 mm proud, the airgap switch's window)
- `enclosure/resin/prints.md` (prints 1 and 20: the back split round the pack connector's window)

### 8. Screw the enclosure shut (4 screws)

#### You need

- Four M2 × 8 pan-head screws (head 3.8 mm across, 1.6 mm high).

#### Do

1. Turn the case back up.
2. Put one screw into each of the four holes in the back: north-west (beside the
   camera), north-east, south-east, and in the middle above the
   joystick.
3. Start all four loosely, line up the case's edges, then drive each one in. It passes through the shell and the board and cuts its own thread
   in the bezel.
4. Stop when the head sits in its counterbore, flush with the back or just under it.

#### Right when

- All four heads are flush with the back or just under it.
- The seam is still closed all round.
- No crack at any screw hole, on the back or on the front.
- The glass has not lifted or cracked at its north edge.

#### Can go wrong

- A longer screw. The M2 × 8's tip already stops 1.3 mm under the front face, in a blind
  hole.
- Overtightening. The thread is cut in printed resin, about 4 mm of it.
- Cured resin in a screw hole: the screw binds or splits the boss.
- The north screws against the glass: the display sits too far north (step 3).
- The north-west screw's head on the camera's head: the camera is out of its window.

#### Open

- OPEN: the torque.
- OPEN: the screw's exact kind (drive, and a machine thread or a thread for plastic). The
  files say M2 pan head, cutting its own thread in a 1.7 mm hole.
- OPEN: how many times a screw can go back into the same hole.

#### Picture

- map: screws | Back face: the four screws, and the camera's head beside the north-west one.
- photo: The back with the four screws in, heads flush.

#### Sources

- `docs/v4/enclosure/enclosure.json` (`screws`: four holes, M2 × 8, the head, the seat)
- `enclosure/generate.py` (pan head, own thread in a 1.7 mm pilot, counterbore, the blind pilot)
- `docs/design.md` ("Enclosure": Fastening)
- `enclosure/resin/prints.md` (prints 1 and 3: the screw boss)

## Afterwards

Not in the eight steps, but the device is not complete without them.

#### The joystick's cap

- Press the printed cap straight onto the joystick's stem, from the front, after the case
  is closed. Its pad is 8 mm across and the bezel's hole 6.4 mm, so it cannot go on
  earlier.
- A drop of glue if it comes loose.

#### The battery pack

- Lay the pack on the back just below the camera: its two ridges drop into the two grooves and the magnets pull it home. Its connector drops
  through the window in the shell onto its partner on the board. It goes on only one way round; turned, it is pushed off.
- To take it off, push its edge with a thumb and lift.
- Building the pack: `pack/README.md` and `docs/pack.md`.

#### Later firmware updates

- Over USB, without the jig: airgap switch off AIR, device in the bootloader ("Waiting for
  host..."), then
  `firmware/.venv/bin/trezorctl firmware update -f firmware/out/ambire_v4/firmware.bin`
- Before any test on a device, check which build it runs: `trezorctl get-features`,
  `revision`.

#### Open

- OPEN: a test of the finished unit (display, touch, joystick, camera, airgap switch,
  radio, charging). `docs/design.md` lists bring-up checks for the
  design; no per-unit test is written.

#### Picture

- photo: The finished unit from the front and from the back, cap on, pack on.

#### Sources

- `enclosure/joycap.py` and `enclosure/generate.py` (`CASE_README`: the cap)
- `docs/pack.md` and `pack/README.md`
- `firmware/README.md` ("Update over USB")
- `CLAUDE.md` (check the build before a test)
