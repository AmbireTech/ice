# Ambire Ice — agent notes

Read first: `README.md` (what the device is, firmware fork), `docs/design.md`
(block by block, bring-up checks), `docs/board-flow.md` (the commands, the order
set), `docs/research.md` (why this architecture).
This file holds only the rules and traps those don't.

This repo sits inside the GridCore (malaka-chrono) checkout for now, so a parent
`CLAUDE.md` may also load. Its GridCore product rules (lap timer, device, deploy,
brand name) don't apply here. Never copy GridCore internals into this repo, or
Ambire internals into GridCore's.

## State (2026-10-22)

- Board `board/wallet.kicad_pcb` is **proto 1**: 48 x 87 mm, one AAA cell in two SMT
  clips on the front face (no pouch), joystick (ALPS SKRHAAE010) on the front, centred below the
  cell (its centre press is the power key; no side power button), LTC3539 boost,
  BQ25172 NiMH-only charger, buzzer in the north-east corner, radio antenna pointing
  south. The blocks the owner hand-routed north of the slots are kept; the chin was
  re-placed and routed with humanizedKicadAutoRouter plus hand fixes (see
  `docs/power-aaa.md`, `docs/design.md`). Proto 0 (ordered 2026-10-17, LiPo pouch) is
  in git history before 2026-10-22. Every JLC order (batch, order codes, order-set commit,
  how to tell the boards apart): `production/orders.md`; add a row with each new order.
- Since 2026-10-25 the cell is on the **back** (flat front),
  and the radio module on the **front** (antenna still south): `docs/cell-placement.md`.
  The owner calls this board **v3**; routing is done (2026-10-25) and the order set recut.
  Its case and page are `docs/v3/` (published at /v3/). The case is **open over the cell by
  default**; an optional cover, printed separately, slides in from the east (owner: no
  hump built into the shell, which would need supports to print). The cell charges in the
  device, so access to it is rare: never design for frequent cell swaps.
- Pages: `docs/ambire-signer.html` (+ `docs/brand`, `docs/enclosure`) is the proto 0 team
  page; `docs/v2/` is proto 1 (cell on the front), published at /v2/. Both stay frozen.
  v3 (cell on the back) lives in `docs/v3/` (own `index.html`, `brand/`, `enclosure/`),
  published at /v3/, linked from neither, and is frozen since v4.
- v4 (2026-10-28; `docs/pack.md`): the cells leave the board for a pack high on the back,
  just below the camera (outside its view cone), open underneath (owner: as slim as
  possible); since 2026-12-18 a sliding cover closes it (owner; +1.5 mm, `docs/pack.md`). Contacts (owner: the next batch tests the production parts, every one stocked
  by a distributor; 2026-11-19: the pack side is Xinyangze's magnetic male
  YZP0048-20048-04025-03 again, C5126845, from the owner's own stock in the JLC parts
  library via Global Sourcing; its tab, a 0.9 mm flange at the pack board, keys the pack in
  the back's window). Until 2026-12-22 it landed on four bare ENIG pads and two steel spacers,
  its pins pressed 0.30 of 1.2 mm. Since then (owner: "real connectors
  on both ends") it seats on Xinyangze's SMT magnetic receptacle YZ103915020T-04025-07, J_PACK
  (C54799673), between the MCU and the TFT connector, neither moved; the case holds the pack
  (tongues and a spring lever, `LATCH_*`/`LEVER_*` in `enclosure/generate.py`), the magnets only
  seat it. Its poles against the male's are unknown until the first boards; if they repel, the latch
  still holds, and the next order turns it 180° at placement (it is symmetric). The touch connector J_CTP is the
  2.0 mm HC-FPC-1.0-6P-FH20 (the CXH25 ran out).
  `board/wallet.kicad_pcb` is v4 since 2026-10-28 (v3 is in git history before it):
  routed, DRC clean. Never place anything but low parts on the back's touch-tail lane
  (x 36.5-43.5), under the touch flex's 14.55 mm stiffened block (x 28.95-43.5, from the
  cutout north to y ~54; `newBoard.CTP_FLEX`), under the TFT flex's 39 mm root (y 62-63.4)
  or on the TFT tail's: they are cables, invisible to part checks. Since 2026-10-31 the
  display cutout is sized by the TFT flex's 39 mm root (x 4.05-43.95, y 63.41-68.01; the
  tail is centred on the panel, J_TFT at x 24.0) and the touch flex folds outside the TFT
  flex (J_CTP 5.5 mm south): `docs/design.md` "Display tails". The chin hangs on two
  4 mm bridges; the west one carries a hand-drawn bundle (USB, AIRGAP, radio). `enclosure/generate.py`
  puts the male on the board's J_PACK (the pack follows it) and takes the pack clips' models from
  `enclosure/pack_clips.kicad_pcb` (`PACK_*`/`CONN_*`).
  Everything lands on `main` (owner: no review branches). The pack board is `pack/`
  (`pack/makePack.py` builds it). Page `docs/v4/`, published at /v4/, linked from nowhere;
  `enclosure/generate.py` and `enclosure/render_hero.sh` write to it. The joystick's
  printed cap is `enclosure/joycap.py`.
- **Device visualizer: `scripts/viewer.sh`** (`docs/viewer/`, local only), always the current
  revision. Its model is what `enclosure/generate.py` writes to `docs/v4/enclosure/`, assembled by
  `device.js` there (hand-written, shared with the v4 page). After changing the board or the case,
  rerun the generator: the visualizer names the sources its model is behind. The screen is a
  firmware picture (`docs/viewer/home-screen.png`, from `firmware/tests/screens/run.sh`).
- Back silkscreen is the flame, generated by `scripts/silkFlame.py` (group FLAME): rerun it
  after moving parts, pads or labels on the back; it refuses to install if DRC gets worse.
- Order set: `production/make_order.sh` → `production/order/` with `PREFAB-CHECKS.txt`.
  At order time the owner: checks the parts listed in that file in JLC's placement
  preview, checks the OPTIGA (U16, C23363348, the owner's library entry: TMA3 reel of the TMA2) has arrived in the JLC parts library (owner's stock, bought 2026-11-01; JLC's own is out), asks for rails
  with fiducials.
- Colour (UV) back print: JLC does **not** offer its colour option for files that
  EasyEDA didn't write (blocked since Jan 2026, check changed again Aug 2026). Our
  JLC colour zip (`COLOUR=1 production/make_order.sh`, `production/colour_silk.py`)
  is kept for reference only. The colour route is **PCBWay**: `production/order/pcbway/`
  (`production/build_pcbway.py`) = fab zip with the print + positioning image,
  turnkey BOM (manufacturer + MPN), centroid, `ORDER-NOTES.txt`.
- JLC/LCSC flags the OPTIGA's part number SLS32AIA010MKUSON10XTMA2 as "no longer
  manufactured" (2026-10-17); the pre-fab checks print it as a NOTE.
- The PCBWay colour print (`art/build_uv.py`) is the same flame in Purple, on a Volt
  base by default (`--scheme`); its Gerbers leave the white flame and labels out.
- **Programming pads and holes are FROZEN** (owner, 2026-11-01): the programming jig
  (`jig/`, one board, the device face down on a printed base) was ordered from c593d1c.
  The device board's TP_3V3, TP_SWDIO, TP_SWCLK, TP_GND, TP_NRST, TP_RSWDIO, TP_RSWCLK
  and the holes H1, H2, H4 stay exactly where `jig/frozen.json` has them, on the front;
  their footprints are locked in KiCad, and the pre-fab checks fail if any moves. Never
  move one, unlock it or edit `frozen.json` without the owner deciding on a new jig.
- Firmware: `firmware/trezor-firmware/` is trezor-firmware vendored without .git
  (base commit: first line of `firmware/vendor-pins.txt`), built as T3T2 with our
  board `ambire_p0` (proto 0; proto 1 needs its own board file: cell sense, charger
  gating, joystick ladder, buzzer) via `firmware/docker-build.sh`. A weekly workflow
  (`.github/workflows/firmware-upstream-sync.yml`) pulls Trezor's new commits
  into it (one way: Trezor → us) and opens a PR here. Build, flash, sync and our
  changes: `firmware/README.md`.

## Firmware

- Touch Trezor's files as little as possible: new files over edits, `#ifdef`
  switches beside upstream code, never reformat or move it. Each sync replays our
  diff; every upstream line we change is a conflict candidate.
- Move to a newer upstream only with `firmware/sync-upstream.sh`; never copy
  upstream files over by hand or edit the first line of `vendor-pins.txt`. The
  sync replays committed files only: commit firmware changes first.
- Build with `firmware/docker-build.sh` (host has no ARM toolchain). Both it and
  the sync resolve physical paths: this checkout is reachable as
  `~/linux/ivo/storage/...` and `~/storage/...`, and git reports the latter.
- Look at every UI change before flashing: `firmware/tests/screens/run.sh` pictures all
  screens in the emulator (our board `ambire_emu`) and checks the home screen's navigation.
- One look for all screens (owner, 2026-12-22): explanations are full pages, never
  windows or dialogs; shared drawing is in `ambire_skin.rs`, colours in the theme.
- Bring-up, flashing and crash analysis over SWD: `firmware/swd.py` (info, trustzone,
  flash, state, gdb). On a bootloader red screen the error is in bootargs RAM, and
  `state` decodes it: the display need not work.
- **Before any test on the device, check which build it runs.** `trezorctl get-features`
  → `revision` is the commit of this repo the firmware was built from. If it is older than
  the last commit under `firmware/trezor-firmware/`, the device needs a flash first: say
  so before anything else (2026-11-18: a wallet was set up and the QR scan tested on a
  two-day-old build, without the new decoder). A build that was not flashed is reported
  as "built, needs a flash" in every hand-off.

## The board file belongs to the owner

- **Never write `board/wallet.kicad_pcb` while KiCad may have it open**; a reload
  drops their unsaved routing. Commit their file as-is first, work on a copy, and
  install only if the original is unchanged (md5) — or ask / wait for "closing kicad".
- `scripts/newBoard.py --force` destroys hand work. After the first hand edit, only
  `syncBoard.py` (dry run first; `--apply` writes).
- On a hand-worked board make targeted fixes only. Global re-placement or
  crossing-quench made routability worse every time it was tried.

## Owner's copper and placement rules

- No stale copper: no stubs, no plane vias that reach no pad. `cleanCopper.py BOARD --check`
  must pass before every commit.
- Power fanouts thick (up to 0.4 mm, capped at the pad's narrow side), never a thin neck
  on a plane via (`widenFanouts.py`).
- No via in the pack receptacle's pads (J_PACK): since 2026-12-22 they are soldered. Orders before
  it had vias in the bare pogo pads J_PK1-4 there, which was fine without solder.
- In1 = V3V3 plane, In2 = solid GND (parts are on B.Cu and reference In2). One via per
  3.3 V pad, short fanout; never 3.3 V trunks or daisy chains between plane vias.
- No GND pad-to-via ties — the outer pour plus stitching vias carry GND. This is routing
  tidiness (the router's lazy ties where the pour obviously reaches), **never a fab blocker**:
  a redundant tie is harmless copper; the pre-fab checks list extra ties as a NOTE. Kept ties are
  listed in `scripts/stripGndTies.py` (switching stages, exposed pads carrying heat,
  RF ground, ESD clamp, the owner's C_USBSW/R_FB2 tie). Stitching vias are "free" vias,
  or KiCad's interactive router shoves and re-nets them.
- The owner does tie a pad to a GND via on purpose where the pour would reach it only by
  fragmenting (2026-10-25: the charger's gate FET and ISET/VSET/input-cap pads, the radio
  UART translator, the SE050's ground pins). A tie DRC calls redundant is not therefore
  clutter: one removed in a quality pass came straight back. Add each new owner tie to
  `stripGndTies.py`'s KEEP, which `routeDefects.py` also skips.
- Route differential pairs and other critical nets **before** general signals
  (autorouted charger lines once took the USB pair's only corridor).
- Accept autorouted nets one at a time: near-shortest length, no detour, hairpin or
  extra via. Otherwise rip and leave them to the owner. The owner judges by look: a
  DRC-clean full autoroute was still rejected-grade.
- Placement: courtyards may touch (owner's median gap 0.01 mm); decaps hug their pins;
  rotate an IC so its pins face their partner, judged with its passives re-seated;
  pull-ups and series parts inline between source and destination. Judge routability
  with a trial route (`trialRoute.sh` / `routeGauge.py`), never with spacing or
  crossing proxies — those disagreed with the router.
- From the owner's hand pass on the chin (2026-10-23), checked by `placementScan.py`
  and `checkFpc.py` — run both after any placement:
  - A decap sits at its **chip's** rail pin, never a connector's (the USB buck's input
    cap had landed on USB-C's VBUS pin, on the other face).
  - A passive goes on the **face of the part it serves**: a net whose every other pad
    is on the other face costs a via. The joystick's ladder belongs on the front, in a
    row between the joystick and the cell, not on the back under it.
  - The front under the cell's flanks is usable for low parts: the cell's underside
    rises from 0.25 mm on its axis; `checkFpc.py` wants 0.3 mm over each part.
  - A **test pad sits beside its pin**, on the near side of any no-via zone and any
    run that could wall it off: the radio's SWD pads out over the module (no vias
    under it) were walled off by JOY_A and routed at 2–2.5×; beside the module's SWD
    pins they route in 3 mm.
  - Every drilled hole blocks both faces: the placer once put a front resistor over
    USB-C's peg (its same-side checks did not see a back part's legs; fixed).
  - **Pins face the way their route leaves.** The USB switch's MCU-side pins faced the
    TFT slot 0.45 mm away, so its diff pair could not even start; turned so they face
    west, toward the pair's bridge, with the connector-side pins facing the ESD clamp.
    And no free stitching via in a pair's exit (one blocked the switch's).
  - **A small-signal node is one cluster** (third pass): the boost's feedback divider
    and feed-forward cap within 1.3-1.9 mm of each other, the cell-sense filter cap
    beside its resistor; an output cap stays with its regulator's output on the same face
    (not across the board on the load's pin); a pull-up sits at its rail's source pin.
    `placementScan.py` lists nodes whose passives step more than 2 mm apart; spreading
    parts apart for room (`nudgeApart.py`) is what pulled the feedback node open.
  - **How the owner closed the fourth pass** (2026-10-23): the charger corner's DRC
    conflicts went by re-seating and turning its passives (the ISET/VSET/TMR resistors,
    the input cap), not by rerouting; the reverse-FET gate network stayed split and its
    V_BOOST tap (microamps) runs at 0.15-0.2 mm beside REV_G along the south edge: a
    rail's class width is for its current path, not for every tap; the air-gap switch's
    boxed-in shield tabs got a short tie to a via each (kept in `stripGndTies.py`).
  - The router's own power/ground habits were slop to the owner: 1-2 mm "slabs"
    (its `fatten` pass) and GND tracks tying pads the pour missed. Both are opt-in knobs
    now (`fatten`, `gndRepair=join`) on the router's `under-part-jumps` branch; leave
    them off.
  - **Re-placing a region** (the cell to the back, 2026-10-25): seed every displaced part
    deliberately (block by block, from pin maps), legalize with optimizePlacement's
    rules, then judge each idea by a trial route (routeGauge.py), one change at a time.
    Greedy block placement from a poor seed and KiCadRoutingTools' quench
    (`scripts/krtPlace.sh`, side-blind, wrapped per face) both scored worse than a
    deliberate seed. What paid: the USB switch and ESD clamp beside USB-C (−75 mm,
    −10 vias), the charger beside the middle bridge it feeds the cell through (−78 mm).
  - **Never rip whole nets after moving parts** (owner, 2026-10-25: "you've set me back a
    lot"): rip locally, let the router rebuild, and judge its output by look, not by
    keepQuality's default thresholds alone (they flag every long run's via pair as
    "2 new vias (needs 0)", which handed back 26 nets). Hand back only what is really
    bad, and fix placement for those first. Moved parts must not land on vias
    (optimizePlacement now refuses it; placementScan lists vias in pads).
  - A signal may **jump** under a two-pad part, straight between its pads (0.15 mm
    under an 0402 keeps 0.165 mm to each pad). The router does it too, on its
    `under-part-jumps` branch (`HUMAN_ROUTER` at a checkout of it).
- Under the screen the front (F.Cu) is bare: the panel sits on it. Assembly is double-sided
  since proto 1 (owner, 2026-10-22): in the chin the front carries the cell clips, the
  joystick, the radio's SWD pads and power parts that thin out the back (the USB buck and
  the power mux), under one pocket in the bezel's chin. The art lives on the back.

- **Routing defects: judge the copper, not its author** (owner, 2026-10-25: "whether something
  stays or not shouldn't depend on whether I did it, but on whether it's actually good").
  `scripts/routeDefects.py` lists only real defects, each tested on merit: a hop only when its
  own layer has a short way (grid search), a turn only in open copper, a GND track into the
  fill only when the pad does not need it (DRC decides), all of DRC at every severity, power
  necks, vias in pads, stubs. Calibrated on f5cf3e3 (the router's chin: finds the BAT_N neck
  and the pointless RADIO_RXD_MCU hop) and 7d25393 (the owner's: none of his deliberate hops).
  Fix what is mechanical yourself (stubs, DRC, silk), one change at a time under DRC counted
  by type, and hand the owner only what needs judgement; then give him a window to look.
  Never run the router's `gndRepair=join`.
- **Check widths, not only geometry.** The router once ran the cell's return (BAT_N)
  0.8 → 0.15 → 0.8 mm through the cell-sense resistor's pad; DRC and three review passes
  missed it (owner, 2026-10-25: "what the fuck"). `routeDefects.py` lists such "necks";
  read them after every routing pass.

## Traps

- **A footprint carries every hole of the maker's land.** Pegs, spigots and NPTHs are not land
  style: dropping one is a different part. The steel spacers' 3.0 mm NPTH was left out as "no
  screw" (2026-11-01); their spigot needs it, and the board went to production without it.
  `checkParts.py` compares hole counts against JLC's land; any deviation from a datasheet land
  is the owner's call, written in the footprint's descr.
- KiCad 10.0.4's Python `SaveBoard` writes `(layers "*.Cu")` for through-hole and NPTH pads
  the GUI writes as `"*.Cu" "*.Mask"` (in memory they still hold both masks): after a scripted
  save, put the mask back and diff every pad against the original before installing.
- KiCad `Flip(FLIP_DIRECTION_LEFT_RIGHT)` on these footprints mirrors **y**, not x.
  Bottom-side rotations are derived empirically and asserted by `checkFpc.py`.
- `src/parts/mcuAssign.json` can drift from `board/netlist.circuit.json`; `checkMcuAf.py`
  diffs them. Re-export the netlist after editing assignments.
- EasyEDA's footprint API 403s after bursts (`checkParts.py`, easyeda2kicad). Stale
  `land: null` cache entries then read "cannot verify": delete just those keys, rerun.
- pcbnew Python: one `LoadBoard` per process (a second one kills the first handle);
  the plotter ignores the hidden flag on board text (remove it in memory instead).
  After any `board.Remove()`, `GetDrawings()`/`Pads()` of other objects can come back
  broken: collect what you need first, remove last. A board saved next to a missing or
  default `.kicad_pro` gets default design rules: keep copies beside the real project. Load a
  board only as `wallet.kicad_pcb` beside its project: loading `other.kicad_pcb` (no
  project beside it) and saving it as `wallet.kicad_pcb` writes default rules over the
  real `wallet.kicad_pro` (2026-10-23: every DRC after that read 199 width/drill errors).
- `tsci export` reads every file under the entry's folder and dies on the vendored
  firmware's dangling symlinks: export with `scripts/exportNetlist.sh`.
- `SaveBoard` keeps the zone fills as they were: after adding copper by script, run
  `ZONE_FILLER(b).Fill(b.Zones())` before saving, and gate the saved file with a DRC
  *without* `--refill-zones` too (that flag refills in memory and hid a new BAT via
  sitting in a stale GND fill, which the Gerbers would have shorted; 2026-10-25).
- KiCad's DRC alone misses joins that hold only by track overlap; the router's tidy pass
  guards this, recheck after any track narrowing.
- Rotation offsets for JLC come only from JLC's placement preview, never from a guess.
- `partialRoute.py` / `routeGauge.py` drive humanizedKicadAutoRouter from
  `../../tools/humanRouter` (or `HUMAN_ROUTER=/path`). It is its own repo; commit
  router changes there. Run one board at a time (≈2 GB RAM each).

## Writing

- Name parts, not designators: "the SE050 secure element", "the 1 M airgap sense
  resistor `R_x`" — the designator after the name, when the reader must find it.
- Say "battery gauge", never "fuel gauge".
- A revision changelog is a diff of the actual schematic/BOM, not a paraphrase.
- Never call the board "fab ready"; report what the checks cover and what they don't
  (impedance, IR drop/thermal, enclosure fit, power-up behaviour are not covered).
- Commits: no GPG signing (`git commit --no-gpg-sign`); push to origin after committing.
