#!/usr/bin/env python3
"""Ambire Ice enclosure (v4): a two-part see-through case generated from the board,
and the battery pack that holds onto its back by magnets.

Every feature that has to line up with the board is read from the board, not typed in:

  board/wallet.kicad_pcb    outline, slots, thickness, mounting holes, the camera
                            keep-out, the AAA clips (their shape, for the pack), the
                            joystick, USB-C (the pack stops short of it)
  kicad-cli pcb export glb  every modelled part on the back face, as real geometry:
                            the deepest part sets the back cavity (USB-C excepted: it
                            may stand into the floor), and whatever pokes past the board
                            edge (USB-C mouth, airgap lever) gets a wall opening sized from it

The rest are datasheet constants, each with its source below.

v4 takes the cell off the board (docs/pack.md): two AAA cells in series ride in a pack
high on the device's back, just below the camera. A magnetic pogo pair connects it:
Xinyangze's magnetic male on the pack's own board seats on their magnetic receptacle on the
device board's back (J_PACK); its tab keys the pack in the back's window. Two rows of three
magnets hold it: discs on the pack's board under the tray's roof, blocks inside the back, each
behind 0.8 mm of plastic that takes the pull (enclosure/packHold.py works out how hard, and
stops the build when it is not enough). The pack clips' models come from enclosure/pack_clips.kicad_pcb.

Parts (Z = 0 is the board's front face, +Z toward the screen; X east, Y north):

  shell   back + walls up to the board's front face; a standoff under each board
          hole: a clearance hole and a counterbore (the screw head sits flush) where the
          front half is solid, a locating pin where a screw cannot go;
          USB-C opening, the airgap switch's opening, an open window the camera head stands
          through, a hole over the buzzer; a low loose rim along its long walls; a window in
          the back the pack's connector drops through, a channel over
          the pack's board
  bezel   front plate with the display window (open south of the viewing area, over the
          glass's bottom border) and walls down to the parting line;
          its skirt laps loosely over the shell's rim. Inside: solid fills that locate the
          screen, a chin with windows for the display ribbons, one pocket over all the
          front parts (the radio module, the power parts, the joystick's housing) with a
          hole for the joystick, and a threaded boss at each screw hole
  tray    the pack's frame, closed on the device's side: the pack's board goes in from below and is glued
          up against its roof, its connector standing out through a window; a ridge over each row of
          magnets fits a groove in the back
  cover   the pack's door under the cells: slides into the tray's rails from the east and snaps
  joycap  the joystick's printed cap (enclosure/joycap.py)

Assembly: screen onto the
board's front face on foam tape (ribbons through the slots into their connectors), board onto the shell's pins and standoffs, bezel straight
down onto it, the M2 screws from the back through shell and board into the
bezel's bosses. The back's six magnets go into their pockets first, a finished pack on the
outside turning each the right way round. The pack: its board glued up under the tray's roof,
the cells pressed into their clips from underneath.

Outputs:
  enclosure/out/{shell,bezel,tray,cover,joycap}.{step,stl}   for CAD / quote
  enclosure/out/{case,battery-tray}.{3mf,stl}        laid out for printing: the device's three parts,
                                                      and the pack's tray with its cover
  docs/v4/enclosure/                                  the /v4/ concept page's 3D preview and configurator:
    enclosure.json    the numbers the preview draws from, the flame, the print schemes, the pack
    board.json        the populated board, from KiCad's own 3D export (without the clips)
    pack.json         the pack's board, its connector, clips and cells, packed the same way
    {shell,bezel,tray,cover,joycap}.json  the case parts (GLB as base64: the artifact host serves no .glb)
    files/            the DIY set: the device board's order files (JLCPCB, PCBWay), the pack
                      board's (JLCPCB), the case and the pack

Run from hardware/ambire-wallet:
  ../../.venv-enclosure/bin/python enclosure/generate.py
"""

from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import shapely.geometry as sg
from build123d import (
    Align,
    Axis,
    Box,
    Circle,
    Cone,
    GeomType,
    Kind,
    Part,
    Polyline,
    Rectangle,
    Cylinder,
    Pos,
    RectangleRounded,
    Rot,
    export_gltf,
    make_face,
    export_step,
    export_stl,
    extrude,
    Mesher,
    Plane,
    Polygon,
    Vector,
    fillet,
    make_hull,
    offset,
)

HERE = Path(__file__).resolve().parent.parent
BOARD = Path(os.environ.get("ENCLOSURE_BOARD", HERE / "board/wallet.kicad_pcb"))   # a copy for trials
OUT = HERE / "enclosure/out"
# A print variant, not the model: the back's outer wall this much further out at its north and
# south ends (draft kept), nothing else changed. On the Anycubic the front prints stretched
# lengthwise (print #24, owner's calipers 2026-12-11: 0.6 mm longer than the back at the seam,
# its window 1.3 mm long) and its display pocket is already tight, so the back meets it instead.
# The Saturn prints the front to size: its plates keep 0. Written to ENCLOSURE_OUT, never out/.
# One number for both ends, or "north,south": print #25 (0.3 at both) came out with the top edge
# perfect and the back slightly proud at the bottom.
BACK_ENDS_OUT = tuple(float(v) for v in os.environ.get("BACK_ENDS_OUT", "0").split(","))
BACK_ENDS_OUT = BACK_ENDS_OUT * 2 if len(BACK_ENDS_OUT) == 1 else BACK_ENDS_OUT
# FRONT_SOUTH_OUT=0.15: a print variant like the one above. The bezel's south wall (its outer face and the
# skirt's inner face behind it) this far further south: the slot round the tongue that much longer. Plate AB on
# the Anycubic (2026-12-19, owner): the front has to be stretched over the back to snap, most easily toward the
# bottom. With the wall moved the front's south face ends up where the stretched one sits now.
FRONT_SOUTH_OUT = float(os.environ.get("FRONT_SOUTH_OUT", "0"))
# BACK_STRETCH=0.3: a print variant for JLC: the back's STL (only that file) this much longer over its length, everything in it
# in proportion, because JLC printed December's backs 0.3-0.5 mm short. Not BACK_ENDS_OUT: that leaves the cavity as
# drawn, and a short print would leave the board 0.1 mm in it. The ribs at the ends stand out half of it less.
BACK_STRETCH = float(os.environ.get("BACK_STRETCH", "0"))
# SKIP_SCREWS=H4 (or H4,H5): a variant without the screws at these board holes: no standoff, no hole in the back, no boss in the front.
SKIP_SCREWS = [h for h in os.environ.get("SKIP_SCREWS", "").split(",") if h]
ORDER = HERE / "production/order"            # the device board's order set (production/make_order.sh)
PACK_ORDER = HERE / "production/pack-order"  # the pack board's (production/boardOrder.py)
# what the model is made from: scripts/viewer.sh compares their hashes and says when the model is behind
MODEL_INPUTS = {"board/wallet.kicad_pcb": BOARD, **{p: HERE / p for p in (
    "enclosure/pack_clips.kicad_pcb", "enclosure/generate.py", "enclosure/packHold.py", "enclosure/joycap.py", "art/flame.py")}}
WEB = HERE / "docs/v4/enclosure"   # v4 (the battery pack): the /v4/ page; docs/enclosure (proto 0), docs/v2 (proto 1, front cell) and docs/v3 (cell on the back) are frozen
if (any(BACK_ENDS_OUT) or FRONT_SOUTH_OUT or BACK_STRETCH or SKIP_SCREWS) and not os.environ.get("ENCLOSURE_OUT"):
    raise SystemExit("BACK_ENDS_OUT, FRONT_SOUTH_OUT, BACK_STRETCH and SKIP_SCREWS are print variants: give ENCLOSURE_OUT, they never write out/ or the page")
if os.environ.get("ENCLOSURE_OUT"):     # a trial or a print variant: everything goes there, the page too
    OUT = Path(os.environ["ENCLOSURE_OUT"]).resolve()
    WEB = OUT / "web"
sys.path.insert(0, str(HERE / "art"))
import flame as flame_art  # noqa: E402  (art/flame.py, shared with scripts/silkFlame.py)
sys.path.insert(0, str(HERE / "enclosure"))
import packHold  # noqa: E402  (enclosure/packHold.py: how hard the magnets hold the pack)
import joycap  # noqa: E402  (enclosure/joycap.py: the joystick's printed cap)
KICAD_3D = os.environ.get("KICAD_3DMODEL_DIR", "/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels")

# ── Stack in front of the board ─────────────────────────────────────────────
FOAM_T = 0.3          # foam tape under the screen, on the board (newBoard.py budgets the tails with it)
# The joystick (ALPS SKRHAAE010, 7.5 x 7.5 mm housing 2.23 mm tall, its stem to 5.0 mm:
# ALPS's drawing and 3d/SW_ALPS_SKRHAAE010.step agree; EasyEDA's model said 5.08) on the front, below the cell: a pocket over its housing in
# the bezel's solid chin, and a hole wide enough for the stem to rock. The stem stops
# just under the front face: a printed cap goes on it.
JOY_REF, JOY_BODY, JOY_HOUSING_H, JOY_H, JOY_HOLE_D = "SW_JOY", 7.5, 2.23, 5.0, 6.4
JOY_CLR = 0.3        # around the housing, and over it
# Other parts on the front (proto 1 put power parts there, in the chin): one pocket in
# the bezel's chin covers them all, as deep as the tallest plus FRONT_CLR; FRONT_SKIN is
# the least bezel left over it. Each part's fab outline plus FRONT_CLR stays clear of
# the screw boss.
FRONT_CLR, FRONT_SKIN = 0.3, 0.8
# Screws holding the front half: every board hole that
# clears the screen and whose screw head clears the parts on the back (the camera head,
# moved CAM_EAST for it, clears the north-west one). The west hole H3 is out (owner, 2026-10-22).
MIN_SCREWS = 2
# Newhaven NHD-2.4-240320AF-CSXP-CTP mechanical drawing (12/15/2023): outline
# 42.80 x 59.91, overall 4.13 +/-0.30; viewing area 37.72 x 49.96, 2.54 in from
# each side and 2.52 down from the top edge.
PANEL_T = 4.13
PANEL_VA = (2.54, 2.52, 37.72, 49.96)  # x, y offset from the outline's top-left, w, h
PANEL_GAP = 0.1       # under the lip; the foam takes the panel's +/-0.3 tolerance
# The screen sits PANEL_SOUTH south of where scripts/newBoard.py laid the board out for it
# (owner, 2026-11-26: the display pushed down, as little as will do, so that the top holes
# take screws; the boss need not be a whole circle). A top hole is 2.2 mm south of the
# glass's top edge as the board has it: 3.2 mm puts an M2's thread on the glass, 3.5 leaves
# SCREW_GLASS between them. The board is not changed: both display tails get PANEL_SOUTH more
# slack on the back (the slot they fold through stays where it is), and the glass's south
# edge comes TAIL_FOLD_MIN or more short of the slot's south edge, the room their folds need.
PANEL_SOUTH = 3.5
SCREW_GLASS = 0.3     # an M2's thread to the glass's edge, at least
TAIL_FOLD_MIN = 3.0
# Where a pilot comes closer than BOSS_MIN_WALL to the screen's pocket the wall between them
# would be a sliver that breaks into the pocket: the boss is opened to the pocket there
# instead, a slot BOSS_SLOT wide (under the screw's diameter, so the screw cannot leave it;
# the thread keeps ~280 deg of plastic).
BOSS_MIN_WALL, BOSS_SLOT = 0.5, 1.1

# ── Back face ───────────────────────────────────────────────────────────────
# Not modelled in KiCad: the OV2640 camera head ("5.4-5.9 mm tall on every
# drawing found", design.md) is fitted by hand and stands through an open window in
# the back, so it does not set the cavity; the others are packages whose library
# models are missing from this KiCad install. Each gets a height bound here, so a
# newly unmodelled part stops the build instead of passing unseen.
CAM_HEAD_H = 5.9
# The head sits CAM_EAST east of the board's place for it (owner, 2026-11-30: a screw at the
# north-west hole, diagonal to the south-east one; the flex bends). There a pan head (1.9 mm
# radius) would overlap the head's corner, 1.53 mm from the hole's centre; 1.35 mm east the
# head clears the screw wherever it lies in its window. The counterbore opens into the window.
CAM_EAST = 1.35
CAM_CLR = 0.4         # window around the camera head's keep-out
UNMODELLED_MAX_H = {"U1": 0.8, "U2": 0.8, "U5": 0.6, "U6": 0.6, "U10": 0.6, "U13": 1.0, "U16": 1.0,
                    "LS1": 2.0, "L_BOOST": 2.0, "L_BUCK": 1.0,
                    "J_CTP": 2.0}   # the touch connector, Hong Cheng FH20: 2.00 +-0.15 tall
BACK_CLEAR = 0.6      # between the deepest part and the inside of the back
# Parts that do not set the back's depth (owner, 2026-10-28: USB-C may stand into the
# floor or out of it): the floor gets a pocket over them, PROTRUDE_CLR clear, and opens
# through where that would leave less than MIN_SKIN.
PROTRUDE = ("J1",)
PROTRUDE_CLR, MIN_SKIN = 0.3, 0.5
# Over USB-C's metal shell the back stays closed with what floor is left (owner, 2026-11-30: "thin
# plastic if it's not too thin"): PROTRUDE_TOP_CLR over the shell instead of PROTRUDE_CLR, and
# the plug's opening starts PLUG_STOP short of the shell's mouth instead of running on inside.
PROTRUDE_TOP_CLR, PLUG_STOP = 0.2, 0.5

# ── Case ────────────────────────────────────────────────────────────────────
# Resin (SLA) printers want walls of 0.8 mm at least (1.5 ideal): the joint's thin walls are
# checked against PRINT_MIN_WALL below.
# Walls 2.6 and the back 1.5 since 2026-11-26 (owner: thicker walls all round; they were 2.3
# and 1.2, the skirt 1.0 and the tongue 1.15. 3.0 was tried first: it put the airgap lever
# 0.96 mm inside the wall, and the side walls had been strong enough; 2.6 is the middle).
PRINT_MIN_WALL = 0.8
WALL = 2.6
# The back is 2.5 mm since 2026-12-02 (was 1.5; owner: a stronger back, at most 1 mm thicker): the
# display tails, slack on the back since the screen moved south, pushed it out. A plate's
# stiffness goes with its thickness cubed: 4.6x. Under the pack a channel across the back leaves
# FLOOR_PACK, about what the pack board's bay left there before (0.9 mm).
FLOOR = 2.5
FLOOR_PACK = 1.0
PACK_SEAT_CLR = 0.2   # the tray in its channel, north and south
LIP = 0.8             # bezel over the glass
GAP = 0.3             # board edge to wall
# The joint of the two halves (owner, 2026-12-29: a complete reset; no snap, supported on the outside
# only, and it has to go together whatever the printer does; the halves align and hold themselves). The back
# carries a rim, closed round the corners so it is stiff; the front's skirt passes RIM_CLR outside it; nothing stands
# close inside it. Small ribs on the rim's outside take up most of that room: what the printer adds makes their tips touch, and
# only they do; one too tight is filed or cut off. The screws
# hold the halves shut. No wall may touch another: two JLC batches could not be closed at 0.1-0.2 mm. Owner's calipers on the second: the rim
# 0.4 mm wider over its outside than drawn and 0.1-0.2 thicker, the groove 0.15-0.25 narrower (its
# outside 0.6, a reading he does not trust), the back 0.4 shorter than the front. Home prints grow
# about 0.1 mm an edge.
RIM_T, RIM_H = 1.3, 1.8   # the rim stands on the wall's inner face, as thick and high as in the backs already printed
RIM_CLR = 0.5         # the rim to the skirt: 0.2 the rim grew at JLC, 0.3 the slot may have shrunk
SLOT_OUT, SLOT_H = RIM_T + RIM_CLR, 2.4   # the skirt's inner face, out from the wall's inner face, and the slot's depth: what leaves the skirt PRINT_MIN_WALL
FILL_IN = 0.7         # the bezel's fill, in from the wall's inner face: nothing touches a rim from the inside
# The backs already printed stay usable (owner, 2026-12-29: the old backs rather than the old fronts): the same rim without
# the ribs, its top edge chamfered less and square along the north. The front must
# take it, grown by OLD_GROWN on every face and OLD_OFF off centre in any direction (checked; the new rim is inside that form).
OLD_CHAMFER, OLD_SQUARE = 0.37, 31.3
OLD_GROWN, OLD_OFF = 0.2, 0.2
RIM_LEAD = 0.5        # the rim's outer top edge, chamfered
# Corner bind: plastic is stiffest at its corners, so the rim's are rounder than the skirt's round them (Rotheiser p.34).
CORNER_EASE = 0.5
# The ribs: how far out they stand, width at the root, straight up to, tapered away at; where, by wall (x or y of the board).
RIB_OUT, RIB_W, RIB_Z = 0.3, 1.0, (0.9, 1.6)
RIBS = {"W": (18.0, 70.0), "E": (18.0, 70.0), "N": (12.0, 36.0), "S": (10.0, 41.3)}
CLOSE_OFF = 0.15      # the front must drop straight on, this far off centre in any direction, ribs included (checked)
# The bezel's skirt (its outer wall round the rim) is 0.8-1.0 mm thick: the first resin print
# (2026-11-14) tore it off at its root. A 45 deg fillet that deep where it meets the slot's ceiling.
SKIRT_ROOT = 0.5
# No vents (owner, 2026-11-20): they were for printing face down, where the bezel's inside
# cupped against the film; it prints upright and tilted now, which cups nothing.
# The chin pocket's ceiling meets the walls in a chamfer, cut back clear of the parts under it.
POCKET_CHAMFER = 0.5
# The front fillet no deeper than the face over the screen.
BACK_FILLET, FRONT_FILLET = 1.5, LIP
# Outer walls lean in toward the back and toward the front, widest at the parting
# line, so the two halves meet flush: the back and front faces are DRAFT_MM narrower
# (in total, both sides together) than the parting line. That softens the box and
# lets a moulded part release; both halves still print flat face down without
# supports (the walls overhang ~3 deg, far inside the ~45 deg a printer manages).
DRAFT_MM = 1.0
# The back leans in twice as much since 2026-12-02 (owner: more draft with the thicker back).
# The wall is WALL - DRAFT_BACK_MM / 2 at the back face.
DRAFT_BACK_MM = 2.0
MAX_UNSUPPORTED = 45.0
MIN_WALL = 1.2        # thinnest the drafted wall may get, at the back and front faces
WINDOW_MARGIN = 0.3   # display window beyond the viewing area, each side
# The seam is the bezel's only hard stop (2026-12-25): its fill and bosses end this far over the
# board, so a board or a standoff a little tall does not hold the seam open (Rotheiser p.266: closing
# on the bosses first leaves a gap round the perimeter). The screws take the gap up at the bosses.
BOARD_CLR = 0.15
# Screws: M2 pan head, self-tapping into the bezel's bosses, from the back.
WEB_MAX = 2.0        # a standoff this close to a wall is joined to it
STANDOFF_R = 2.5     # shell standoff under each board hole (the board keeps parts 2.6 mm off the hole centre)
CLEAR_R = 1.2        # M2 clearance through the shell
CB_R, CB_DEPTH = 2.05, 2.2   # counterbore for the 3.8 x 1.6 mm head, flush with the back face
BOSS_R, PILOT_R = 2.2, 0.85  # bezel boss, 1.7 mm pilot for an M2 cutting its own thread (1.6 was too tight for one, owner 2026-11-25)
# The pilot is blind again since 2026-12-02 (owner: no hole in the face). A blind one held the
# wash's resin, which cured in it (2026-11-26): a hole deeper than 4 diameters does not wash out
# by immersion (Jacobs 1992, p.245). So every pilot is open along its side instead, a slot
# BOSS_SLOT wide into the nearest pocket (the screen's, or the chin's), over the pocket's whole
# height: the wash flows through it. The pilot ends PILOT_PAST_TIP over the screw's tip, with
# FRONT_SKIN or more of bezel left over it.
# The head seats on a flat (2026-12-25). It sat on the 45 deg roof the counterbore had for printing
# on its back: a cone under a head wedges the plastic apart, and it stopped the head 0.15 mm early,
# half the room before the tip. The halves print standing now, where a flat roof needs no support.
PILOT_PAST_TIP = 0.4
# Its mouth flares at 45 deg, PILOT_LEAD each way (owner, 2026-12-30): the screw finds the hole, and its first turn
# does not wedge a square edge open, where a brittle resin starts to crack.
PILOT_LEAD = 0.4
SEAT_T = 0.8         # of plastic over the seat, where a part notches the standoff over it
PIN_R = 1.0          # locating pin in a 2.2 mm board hole
# Stops behind the joystick (owner, 2026-12-29: a hard press bends the boards made without the chin's middle
# screw): plain posts from the back's floor to STOP_GAP short of the board, so they never lift it off the
# standoffs. Free of parts on every v4 board made so far (the same places on all four), and on the centre line
# with the middle screw: they show through the clear back. A plate model gives 1.5 mm at 20 N on an old board
# without them, 0.17 with them, pushed to the side too.
STOPS = ((24.0, 76.4), (24.0, 85.0))
STOP_R, STOP_GAP, STOP_CLR = 1.5, 0.15, 0.5
SOUND_R = 1.0        # hole in the back over the buzzer's top port (MLT-5020: 0.8 mm port)
SCREW_LENGTHS = (6, 8, 10, 12)
MIN_ENGAGE = 2.5     # mm of thread in the boss
BOSS_PART_CLR = 0.2
SCREW_HEAD_R = 1.9   # M2 pan head, 3.8 mm
M2_SHANK_R = 1.0
MIN_SHANK_CLR = 0.3  # screw shank to the nearest part; a standoff notched for a part may open on that side
SCREEN_CLR = 0.3    # bezel fills to the screen's glass edge (0.15 was hard to snap the screen into, 2026-11-17)
# 0.3 since 2026-12-02 (was 0.25): print #10.2 broke as the display was pressed in (yellow resin; the same
# 0.25 took the display easily in print #3, blue). The owner also raised the shrinkage compensation.
RIBBON_CLR = 0.3     # around the display ribbons' slots
# South of the glass the front is LIP thick over the ribbons' window, a free strip that bends from the square step
# to the thicker chin: a 45 deg chamfer fills that corner (owner, 2026-12-30), its foot at least this far from the glass
# (the ribbons turn down 0.8 and 1.2 mm off the glass, and lower than it).
STRIP_CHAMFER_GLASS = 2.0
USB_PLUG = (12.6, 6.8, 2.2)  # opening for a USB-C plug overmold (w, h, corner r); common overmolds are <= 12.35 x 6.5
LEVER_TRAVEL = 1.6   # MSK12C02G25-B slide travel (the maker's drawing: 1.6 +-0.1 between the handle's ends)
# The airgap switch is worked with a fingertip (owner, 2026-11-24: a slot round the lever and a
# shallow scoop were "ridiculously small"): a window through the west wall AIR_WIN_L long,
# centred on the lever's travel, open through the back (owner, 2026-11-25: a notch in the
# back's edge lets a finger reach the lever from behind) up across the parting line to
# AIR_WIN_TOP into the bezel (as the USB-C opening crosses it), corners AIR_R. In the back it
# is the wall's width only: the floor under the board stays whole.
AIR_WIN_L, AIR_WIN_TOP, AIR_R = 11.0, 3.2, 2.0
AIR_NOTCH_X = 0.3    # the notch's inner face in the back, east of the board's west edge
AIR_NOTCH_R = 0.4    # its inside corners in plan (they start where the wall's own cut ends, 0.2 mm inside the wall's face)
# Its mouth flares at 45 deg, AIR_FLARE each way on the outer face, so a fingertip gets in.
AIR_FLARE = 1.0     # (a wider flare does not round: OCC fails the rim's fillet from 1.2 up)
# Openings' rims (camera window, USB-C, the airgap switch's) rounded on the outside, and the
# camera window's corners rounded: CAM_R leaves the head's square corners CAM_CORNER_MIN clear.
RIM_R, CAM_R, CAM_CORNER_MIN = 0.5, 0.8, 0.2
# No sharp 90 deg edge where a hand, or a crack, can find one (owner, 2026-12-18: every one rounded
# off like the USB-C opening's; the prints pull and split where the shell starts or stops abruptly):
#   SEAM_R    both halves' outer edge at the parting line. The halves print a few tenths apart
#             in places; two rounded edges make a fine groove of the seam instead of a step
#             a nail catches on.
#   FLOOR_R   inside, where the back meets its walls (a sharp root is where a wall bends from).
#   HOLE_R    the mouths of the holes in the back (the screws' counterbores, the buzzer's port),
#             the rim of the male's window in the channel, the display window's rim in the front.
#   WEB_R     the standoffs' webs, in plan.
# The display window's four corners are WIN_R in plan (the south two were square).
# Left square on purpose, because they are fits: the rim and its slot; the
# standoffs' tops (the board's seat); the screen's pocket; the pack's channel and its grooves (the
# tray's seats); the joystick's well (joycap.py's tilt stop is laid out on it).
SEAM_R, FLOOR_R, HOLE_R, WEB_R, WIN_R = 0.3, 1.0, 0.3, 1.0, 0.8


# ── The battery pack (docs/pack.md) ─────────────────────────────────────────
# Two AAA cells in series, lying east-west across the back side by side, in the same
# MYOUNG clips the board carries today (MY-AAA-19-J / -20-J, LCSC C6937104 / C6937107),
# on the pack's own board. The pack sits high on the back, just south of the camera
# and outside its view; its bottom is open (owner, 2026-10-28: as slim as possible): the
# clips hold the cells, as v3's cell was held.
BOARD_CELL_CLIPS = ("BT_N", "BT_P")   # proto 1's clips, as that board placed them: the pack's take their models
PACK_CLIPS = HERE / "enclosure/pack_clips.kicad_pcb"   # (the device board no longer carries them)
PACK_PARTS_G, CELL_G = 6.0, 13.0        # the clips, the male and the small parts (estimated); an AAA NiMH cell
CELL_D, CELL_L, CELL_BASE = 10.5, 44.5, 0.25   # AAA (Energizer E92/L92, eneloop BK-4MCCE), on the clips' 0.25 mm steel base
# The clips' steel that lies on the pack board,
# taken from their models: each foot is a cross, a body 5 mm across the cell (its 9 x 5 mm
# pad) the clip's length, and a tab 7 mm across but only 4 mm along it, from which the arms
# rise; nothing else of the clip comes near the board.
LOW_STEEL = 0.5       # clip steel this close to the pack board counts as lying on it
CLIP_BODY_HALF = 2.6  # the foot's body: model vertices this close to the cell's axis; the tab beyond
# A cell goes into its clips through the arms' tips, which the model has 6.9 mm apart: each
# arm swings out ~1.7 mm at its tip and ~0.9 mm at its widest (hinging at its root). The
# arms of the two cells' clips face each other, and on the east side they are the pack's
# minus and the south cell's plus, ahead of the fuse: touching while a cell goes in is a
# dead short. So the arms keep twice that swing apart at rest.
ARM_SWING = 0.9
ARM_GAP = 2 * ARM_SWING
SMALL_CLR = 0.3       # the pack board's small parts under the cells' cans
PACK_PCB_T = 0.8      # the pack's board
PACK_WALL = 2.4       # the tray's long walls at its foot, which carry the cover's rails
PACK_BAY = 0.4        # above the rails they are this much thinner: the pack's board goes in from below, through the door's opening
PACK_PCB_CLR = 0.1    # the pack board to the tray's walls
PACK_CLR = 0.3        # the clips to the tray's walls
# The male's centre from the west and north faces of the tray's opening (the first pack boards, 48.0 x 26.4 mm,
# ran 1 mm further north and south: they lay on ledges there and do not go into this tray).
PACK_MALE_AT = (22.0, 20.563)
# ── What holds the pack (2026-12-31; it was a latch in the case, never printed, that the owner turned down). ──
# Two rows of three magnets, one down each side edge, the only strips of the device board's back with room behind
# them: west of the secure elements' packages, and east of the touch tail's lane. On the pack, discs
# on the board's outer face; in the device, blocks behind the back. Neither hangs on glue: a disc pulls up
# against the tray's roof, a block down onto the back, MAG_SKIN of plastic each. The poles alternate along a row
# (more pull, less stray field) and both rows run alike, so a pack turned half round, which lands
# one magnet further along, is pushed off. No magnet goes through an oven.
MAG_DISC = {"d": 6.0, "t": 1.0, "grade": "N45"}                  # on the pack: supermagnete S-06-01-N, or Eclipse N838
MAG_BLOCK = {"w": 4.0, "l": 5.0, "t": 1.5, "grade": "N48"}       # in the device: supermagnete Q-05-04-1.5-N, its 4 mm across the row
MAG_POLES = (1, -1, 1)         # north to south, both rows: 1 = the marked face toward the screen
MAG_PITCH = 6.15               # the discs, along the row
MAG_EDGE = 0.1                 # the discs in from the pack board's edges: ends and south
MAG_BLOCK_IN = 1.18            # the blocks' row further out than the discs' (mirrored): what the touch tail leaves
MAG_BLOCK_S = 0.3              # the southmost block this much further south: clear of the backlight's input capacitor
MAG_GLUE, MAG_LIFT = 0.05, 0.05       # the glue under a disc; a disc's top to its ceiling
MAG_SKIN = 0.8                 # the tray's roof over a disc, and the back under a block (PRINT_MIN_WALL)
MAG_HOLE = 0.1                 # round a block in its pocket
MAG_DISC_HOLE = 0.3            # round a disc: it is glued to the board by hand, up to 0.2 mm off its circle
MAG_RIM_T, MAG_RIM_H = 0.65, 1.1      # the blocks' pockets: a low rib round them, higher than an unglued block can rise (the board stops it)
MAG_PART_CLR = 0.15            # a block's top to the tallest part it lies under
RIDGE_CLR, RIDGE_R, RIDGE_LEAD = 0.15, 1.0, 0.3   # a ridge in its groove, each side; its corners; its top edge
RIDGE_END = 0.35               # past the row's ends, and past the discs' outer side
RIDGE_BARE = 1.8               # how much of every disc the ridge leaves bare on its inner side: the touch tail's lane
RIM_DROP = 0.1                 # the tray's rim stands this far off the back: the pack seats on its ridges, straight under the magnets
TAIL_STEP = 0.5                # the most the back may rise into the touch tail's lane (an 0402 there is taller)
# The shell prints upright, north up. Supports in the male's window
# broke the back there, which was 0.9 mm thin (owner, 2026-11-26). So the window is one convex outline, the body's stadium under a 45 deg roof
# that takes in the tab, its peak rounded WIN_PEAK_R; and inside, a plate over it (below).
WIN_PEAK_R = 1.0
# A plate over the male's window, on the inside: the back FRAME_T thick there instead of FLOOR_PACK (owner,
# 2026-11-26: thicker, on the inside). One plain rectangle centred on the window, its sides at 45 deg, no legs or steps
# (owner, 2026-12-29: it shows through the clear back; the frame in four steps, then a U with a corner cut, looked
# wrong). FRAME_T is what the MCU leaves, FRAME_CLR clear of it; it runs from the channel's north edge to the battery
# receptacle, and as wide each way as the touch connector leaves on the east. Per newton at the window a plate model
# gives 0.021 mm and 0.53 MPa (the U 0.017 and 0.39, nothing 0.040 and 0.73).
FRAME_T, FRAME_CLR = 1.8, 0.3
FRAME_R = 2.0     # its corners' radius at the foot: it shrinks by the plate's height on the way up
TFT_BODY_N = 3.0      # J_TFT's body and the tail's mouth, north of the connector's centre: no frame from there south
PACK_R, PACK_FILLET = 4.0, 1.0     # (the fillet was 1.5 until the cover: its rails need the wall's foot)
# The pack's cover (owner, 2026-12-18: a rear cover that slides and snaps into place). A flat door
# under the cells, COVER_CELL_CLR off their lowest line, flush with the tray's bottom: the tray's
# walls run that much further down. Its north and south edges are dovetails (a COVER_LAND upright
# foot, then 45 deg: wider toward the cells) in matching rails in the tray's long walls, so it
# cannot drop out and both parts print without supports. It slides in from the east, under the
# east wall, until its west edge meets the west wall; its east end is a head as wide as the tray
# that closes the east wall's foot. A bump on its inner face, between the cells, snaps up behind
# the east wall's inner face: the door bows COVER_SNAP[0] - COVER_FIT to let it pass. To pull it out,
# its outer face has a grip at the head's end: grooves across the slide, each with a steep wall a
# fingernail or fingertip pushes against and a ramp behind it (owner, 2026-12-22: the nail notch in
# the head's top edge, 0.7 mm at 45 deg, was no grip at all on the print; 2026-12-26: three grooves, 14 mm
# long and 0.5 deep, were not grippy enough).
COVER_T, COVER_CELL_CLR, COVER_FIT = 1.2, 0.3, 0.15
COVER_EDGE, COVER_LAND = 0.3, 0.4    # the door's foot past the cavity each side; the rail's lip is COVER_LAND thick at its tip
# The first lids slid home without a click (owner, 2026-12-26): the holding face passed the wall by 0.08 mm, less than
# a print grows. It now passes by 0.25 mm (COVER_FIT / tan(holding face) less the foot) and stands 0.55 mm behind the wall, was 0.30.
COVER_SNAP = (0.7, 6.0, 25.0, 45.0, -0.1)   # the bump: height, width, entry ramp (deg), holding face (deg), its foot east of the wall's inner face
COVER_GRIP = (5, 2.2, 20.0, 0.6, 1.7, 3.0)   # the grip's grooves: how many, pitch, length across the slide, depth, width, the first one's steep wall west of the head's end
COVER_FOOT = 0.25                    # the door's outer edges chamfered: the plate's first layers print wide
# The camera must see past the pack: how wide a cone from the lens's rim the pack leaves is
# reported; the lens is about 66 deg on the diagonal, so 55 deg along the picture's long side.
LENS_R, CAM_CONE = 2.6, 55.0
# The contacts: a magnetic pogo pair (2026-12-22; before it, the male on bare pads and steel
# spacers, its pins pressed 0.30 of 1.20 mm). On the device board's back, Xinyangze's SMT
# receptacle YZ103915020T-04025-07 (C54799673; drawing 2024-04-03, STEP of the -02): a 22.30 x
# 7.70 mm stadium, contacts at 2.54 mm dished 0.2 mm into its face, a SmCo magnet in each end
# 14.60 mm apart. Its face is 2.0 mm over its underside, which stands 0.1 mm off the board on its contacts.
CONN_DEV = {"ref": "J_PACK", "part": "YZ103915020T-04025-07", "lcsc": "C54799673",
            "len": 22.3, "wid": 7.7, "face": 2.1, "dish": 0.2}
FACE_GAP = 0.1        # the two faces, held apart by the tray's ridges on the back, so the pins stand at their working height
# On the pack board's outer face, Xinyangze's 4-pin magnetic male YZP0048-20048-04025-03 (LCSC
# C5126845, through-hole; drawing 2022-03-24): body 21.20 x 6.86 mm with a 5.03 x 2.31 mm tab,
# 2.80 thick, pins at 2.50 mm, 4.10 free, 3.10 working, 2.90 pressed; 30 +-20 % g each; NdFeB
# magnets 3.0 x 2.0 mm flush with its face, 15.41 mm apart, which nothing relies on. Its tab is a flange 0.9 mm thick
# at the pack board, not the full body (Xinyangze's STEP, pack/3d/), over the MCU (1.58 mm).
CONN_PACK = {"part": "YZP0048-20048-04025-03", "lcsc": "C5126845", "len": 21.2, "wid": 6.86, "tab": (5.03, 2.31),
             "tab_t": 0.9, "body_t": 2.8, "free": 4.1, "work": 3.1, "pressed": 2.9, "pitch": 2.5,
             "plunger_d": 0.9, "barrel_d": 1.5, "magnet_d": 3.0, "magnet_pitch": 15.41,
             "pad_d": 1.5}   # pack board land: 1.5 mm rings on 0.8 mm holes (pack/makePack.py)
# Mated, its pins stand this far off its seating face, in the receptacle's dished contacts
PIN_MATED = CONN_PACK["body_t"] + FACE_GAP + CONN_DEV["dish"]
PIN_STAND = (0.1, 0.4)  # they must stay this far short of fully pressed, and at most this far out of their working height
CONN_JOINT_CLR = 0.3  # the male's through-hole joints (inner face) to the clips' steel
CONN_NETS = ("BAT+", "MID", "NTC", "BAT-")   # east to west: J_PACK 1-4 (BAT, CELL_MID, CHG_TS, BAT_N)
# Where the pair goes: wherever the device board places the receptacle, long axis
# east-west, south of the MCU over the display connector (v4, 2026-10-28: the back's east
# side is the touch tail's lane). The male lies along the south cell, its pins in a row
# under the cell's south flank, clear of the clips (they hold the cells' ends); the cells
# stand side by side, as close as the clips' arms let them.
CONN_CLR = 0.2        # the male's body in its window, and to the nearest part under it
# The pack board's other parts on its inner face (x, y off the pins' centre; w, h, height;
# label), where pack/pack.kicad_pcb has them: in the strip south of the south cell's can,
# beside the pins' row: a resettable fuse in BAT+, the mid-point sense line's series
# resistor, the thermistor (TS).
PACK_SMALL = [(8.5, 2.5, 3.2, 1.6, 0.85, "PTC 1206"), (5.3, 2.5, 1.0, 0.5, 0.35, "R 0402"),
              (-6.2, 2.5, 1.6, 0.8, 0.8, "NTC 0603")]

# ── Back print ──────────────────────────────────────────────────────────────
# The flame itself (facets, size, placement, gap) is art/flame.py, shared with the
# board's silkscreen (scripts/silkFlame.py).
# Ink on mask. Brand colours: Purple #6000FF, Black #181A1F, Volt #D7FF00 (the
# brand's neon green). JLC's standard silkscreen is white or black only, so a
# purple flame or a Volt board is a full-colour print (PCBWay); white on black and
# black on white are an ordinary mask + silkscreen order anywhere.
PRINT_SCHEMES = [
    # offered: False keeps a scheme out of the configurator (neon is off for proto 1)
    {"id": "neon", "label": "Purple on neon", "ink": "#6000FF", "mask": "#D7FF00", "colour": True, "offered": False},
    {"id": "black", "label": "Purple on black", "ink": "#6000FF", "mask": "#181A1F", "colour": True},
    {"id": "white-black", "label": "White on black", "ink": "#F2F3F5", "mask": "#181A1F", "colour": False},
    {"id": "black-white", "label": "Black on white", "ink": "#181A1F", "mask": "#EEEEEA", "colour": False},
    {"id": "purple-white", "label": "Purple on white", "ink": "#6000FF", "mask": "#EEEEEA", "colour": True},
    {"id": "incognito", "label": "Incognito", "ink": None, "mask": "#181A1F", "colour": False},   # plain black, no print
]

PRINT_NOTE = """Units are millimetres. Print in clear resin on a resin (MSLA) printer. The fits are set for
resin at calibrated exposure (0.1 mm between parts that slide or snap); a filament
printer needs 0.2 mm. These files have not been printed yet.
"""

CASE_README = """Ambire Ice v4 case

case.3mf     the three parts laid out for printing (PrusaSlicer, Lychee, CHITUBOX):
             the shell on its back, the bezel face down, the joystick's cap on its pad.
             The shell and the bezel need no supports.
case.stl     the same layout for any other slicer (split it into parts to place them yourself)
halves.stl   the shell and the bezel alone, laid out the same way (halves.pwsz: sliced for the
             Anycubic Photon Mono M7 Pro)

The parts:
  shell      back shell (standoffs, the screw holes, the camera window, the
             window the pack's connector drops through)
  bezel      front bezel (the screen sits in it; the screws thread into it)
  joycap     the joystick's cap: print it upside down, its flat pad on the plate; press it straight
             onto the stem (a drop of glue if it comes loose)

The airgap switch is worked through the opening in the left wall, open at the back edge,
with a fingertip, a fingernail or a pen tip.

Assembly: stick the screen to the board's front face with 0.3 mm foam tape, its
ribbons through the board's slots into their connectors. Lay the board in the shell, on its
standoffs. Lower the bezel straight down over the screen (it does not snap), line up the
outer edges, then put the M2 pan-head screws in from the back, all of them loose first.

""" + PRINT_NOTE

TRAY_README = """Ambire Ice v4 battery pack tray

battery-tray.3mf  the pack's tray, roof down, and its cover on its outer face. The cover needs no
                  supports; the tray does: two ridges stand 0.7 mm out of its roof, and those
                  have to come out flat. Print it tilted.
battery-tray.stl  the same layout for any other slicer

The parts:
  tray       the battery pack's tray: the pack's board sits under its roof
  cover      the door under the cells: it slides into the tray's rails from the side and snaps;
             pull it out by the grooves in its outer face

The pack board carries six 6 x 1 mm magnets on its outer face. Put epoxy on the roof's inside, clear of
the connector's window, and push the board up against it from below, the magnets into their round
pockets and the connector through the window. Two AAA cells press into the clips from
underneath, as marked on the board; then slide the cover in. The pack goes on by itself: hold it to the
back just below the camera and the magnets take it. To take it off, pull its south end away. The
cells charge over USB in the device.

""" + PRINT_NOTE

MESH_TOL = 0.03


# ─────────────────────────────────────────────────────────────────── board file


def sexp(text: str):
    stack: list[list] = [[]]
    for t in re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+', text):
        if t == "(":
            stack.append([])
        elif t == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    return stack[0][0]


def kids(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def kid(node, key):
    found = kids(node, key)
    return found[0] if found else None


def xy(node):
    return float(node[1]), float(node[2])


def read_board(path: Path) -> dict:
    root = sexp(path.read_text(encoding="utf-8"))
    thickness = float(kid(kid(root, "general"), "thickness")[1])

    edges = []
    for item in kids(root, "gr_line") + kids(root, "gr_arc"):
        if kid(item, "layer")[1] != "Edge.Cuts":
            continue
        pts = [xy(kid(item, k)) for k in ("start", "mid", "end") if kid(item, k)]
        edges.append(pts)
    allp = np.array([p for e in edges for p in e])
    x0, y0 = allp.min(0)
    x1, y1 = allp.max(0)
    if abs(x0) > 0.01 or abs(y0) > 0.01:
        raise SystemExit(f"board outline does not start at the origin: {x0:.3f}, {y0:.3f}")

    def on_outer(pts):
        return any(min(abs(px - x0), abs(px - x1), abs(py - y0), abs(py - y1)) < 0.01 for px, py in pts)

    corner = [e for e in edges if len(e) == 3 and on_outer(e)]
    radius = round(abs(corner[0][0][0] - corner[0][2][0]), 3)

    # Inner loops (the tail slots): union edges that share an endpoint.
    inner = [e for e in edges if not on_outer(e)]
    parent = list(range(len(inner)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    key = lambda p: (round(p[0], 2), round(p[1], 2))
    owner = {}
    for i, e in enumerate(inner):
        for p in (e[0], e[-1]):
            j = owner.setdefault(key(p), i)
            parent[find(i)] = find(j)
    loops: dict[int, list] = {}
    for i, e in enumerate(inner):
        loops.setdefault(find(i), []).extend(e)
    slots = []
    for pts in loops.values():
        a = np.array(pts)
        slots.append([round(v, 3) for v in (*a.min(0), *a.max(0))])
    slots.sort()

    fps = {}
    for fp in kids(root, "footprint"):
        ref = next((p[2] for p in kids(fp, "property") if p[1] == "Reference"), None)
        at = kid(fp, "at")
        attr = kid(fp, "attr") or []
        fps[ref] = {
            "lib": fp[1], "x": float(at[1]), "y": float(at[2]),
            "rot": float(at[3]) if len(at) > 3 else 0.0, "layer": kid(fp, "layer")[1], "node": fp,
            "dnp": "dnp" in attr,
        }
    holes = []
    for ref, f in sorted(fps.items()):
        if f["lib"].startswith("MountingHole:") and ref not in SKIP_SCREWS:
            drill = float(kid(kid(f["node"], "pad"), "drill")[1])
            holes.append([f["x"], f["y"], drill])

    zones = {}
    for z in kids(root, "zone"):
        name = kid(z, "name")
        if not name:
            continue
        pts = np.array([xy(p) for p in kid(kid(z, "polygon"), "pts") if p[0] == "xy"])
        zones[name[1]] = [round(v, 3) for v in (*pts.min(0), *pts.max(0))]

    return {"w": x1 - x0, "h": y1 - y0, "r": radius, "t": thickness, "slots": slots,
            "holes": holes, "zones": zones, "fps": fps}


def panel_outline():
    """The panel outline newBoard.py lays the display tails from (x, y, w, h)."""
    src = (HERE / "scripts/newBoard.py").read_text(encoding="utf-8")
    m = re.search(r"^PANEL = \(([^)]*)\)", src, re.M)
    if not m:
        raise SystemExit("PANEL not found in scripts/newBoard.py")
    return tuple(float(v) for v in m.group(1).split(","))


def touch_tail():
    """(x of its west edge, width) of the touch tail on the board's back: newBoard.py's CTP_TAIL."""
    src = (HERE / "scripts/newBoard.py").read_text(encoding="utf-8")
    m = re.search(r"^CTP_TAIL = (\([^\n#]*\))", src, re.M)
    if not m:
        raise SystemExit("CTP_TAIL not found in scripts/newBoard.py")
    return eval(m.group(1), {"PANEL": panel_outline()})


def tft_tail():
    """(x of its west edge, width) of the TFT tail on the board's back: newBoard.py's TFT_TAIL."""
    src = (HERE / "scripts/newBoard.py").read_text(encoding="utf-8")
    m = re.search(r"^TFT_TAIL = (\([^\n#]*\))", src, re.M)
    if not m:
        raise SystemExit("TFT_TAIL not found in scripts/newBoard.py")
    return eval(m.group(1), {"PANEL": panel_outline()})


def fab_world(fp: dict) -> np.ndarray:
    """Fab-layer line endpoints of a footprint in board coordinates. KiCad stores a
    back-side footprint's graphics already mirrored; world = at + R(-rot) local."""
    th = math.radians(fp["rot"])
    c, s = math.cos(th), math.sin(th)
    local = []
    for ln in kids(fp["node"], "fp_line"):
        if kid(ln, "layer")[1].endswith(".Fab"):
            local += [xy(kid(ln, k)) for k in ("start", "end")]
    for rc in kids(fp["node"], "fp_rect"):     # newer libraries draw the body as a rectangle
        if kid(rc, "layer")[1].endswith(".Fab"):
            (x0, y0), (x1, y1) = xy(kid(rc, "start")), xy(kid(rc, "end"))
            local += [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for pg in kids(fp["node"], "fp_poly"):
        if kid(pg, "layer")[1].endswith(".Fab"):
            local += [xy(p) for p in kids(kid(pg, "pts"), "xy")]
    for ci in kids(fp["node"], "fp_circle"):      # round bodies (spacers): their bounding square
        if kid(ci, "layer")[1].endswith(".Fab"):
            (cx, cy), (ex, ey) = xy(kid(ci, "center")), xy(kid(ci, "end"))
            r = math.hypot(ex - cx, ey - cy)
            local += [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)]
    return np.array([(fp["x"] + lx * c + ly * s, fp["y"] - lx * s + ly * c) for lx, ly in local])


# ───────────────────────────────────────────────────────────── parts geometry


def kicad_glb(board_path: Path, tmp: Path, *flags: str, drop: tuple[str, ...] = ()) -> list[tuple]:
    """Export the board with kicad-cli and flatten it: one (ref, material, vertices,
    triangles) per primitive, vertices in board mm as x, y (south +), h (height off the
    back face; parts on the back are negative). ref is the footprint reference, or None
    for the board's own layers (body, mask, pads). drop: references left off the board."""
    if not shutil.which("kicad-cli"):
        raise SystemExit("kicad-cli not on PATH (KiCad 8+)")
    text = board_path.read_text(encoding="utf-8")
    text = text.replace("${KIPRJMOD}", str(board_path.parent)).replace("${KICAD10_3DMODEL_DIR}", KICAD_3D)
    text = model_fallbacks(text, board_path.parent)
    text = without_footprints(text, drop)
    copy = tmp / "board.kicad_pcb"
    copy.write_text(text, encoding="utf-8")
    glb = tmp / "export.glb"
    run = subprocess.run(["kicad-cli", "pcb", "export", "glb", *flags, "-f", "-o", str(glb), str(copy)],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode != 0 or not glb.exists():
        raise SystemExit(f"kicad-cli glb export failed:\n{run.stdout}\n{run.stderr}")
    data = glb.read_bytes()
    jl = struct.unpack("<I", data[12:16])[0]
    g = json.loads(data[20:20 + jl])
    bin_ = data[20 + jl + 8:]

    def matrix(n):
        if "matrix" in n:
            return np.array(n["matrix"]).reshape(4, 4).T
        x, y, z, w = n.get("rotation", [0, 0, 0, 1])
        m = np.eye(4)
        m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        m[:3, :3] *= np.array(n.get("scale", [1, 1, 1]))
        m[:3, 3] = n.get("translation", [0, 0, 0])
        return m

    def accessor(i, width, dtype):
        a = g["accessors"][i]
        bv = g["bufferViews"][a["bufferView"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        size = np.dtype(dtype).itemsize * width
        stride = bv.get("byteStride", size)
        raw = np.frombuffer(bin_, dtype=np.uint8, count=stride * (a["count"] - 1) + size, offset=off)
        rows = np.lib.stride_tricks.as_strided(raw, shape=(a["count"], size), strides=(stride, 1))
        return np.ascontiguousarray(rows).view(dtype).reshape(a["count"], width)

    index_types = {5121: "<u1", 5123: "<u2", 5125: "<u4"}
    out = []

    def walk(i, parent_m, ref):
        n = g["nodes"][i]
        m = parent_m @ matrix(n)
        if "mesh" in n:
            for p in g["meshes"][n["mesh"]]["primitives"]:
                v = accessor(p["attributes"]["POSITION"], 3, "<f4").astype(np.float64)
                v = (np.c_[v, np.ones(len(v))] @ m.T)[:, :3] * 1000.0
                if "indices" in p:
                    a = g["accessors"][p["indices"]]
                    tri = accessor(p["indices"], 1, index_types[a["componentType"]]).reshape(-1, 3).astype(np.int64)
                else:
                    tri = np.arange(len(v)).reshape(-1, 3)
                mi = p.get("material")
                out.append((ref, None if mi is None else g["materials"][mi], v[:, [0, 2, 1]], tri))  # glTF x, y-up, z -> board x, y, h
        for c in n.get("children", []):
            walk(c, m, ref)

    for r in g["scenes"][0]["nodes"]:
        root = g["nodes"][r]
        for c in root.get("children", []):
            name = g["nodes"][c].get("name") or ""
            walk(c, matrix(root), None if name.startswith("=>") else name)
    return out


def model_fallbacks(text: str, board_dir: Path) -> str:
    """Where a footprint's model file does not exist (KiCad names library models it does
    not ship), use board/models.json's model for that footprint, as applyModels.py would
    (the repo's, whichever board this is: a trial copy, the pack's clips)."""
    table = {k: v for k, v in json.loads((HERE / "board/models.json").read_text(encoding="utf-8")).items()
             if not k.startswith("_")}
    starts = [m.start() for m in re.finditer(r"\n\t\(footprint \"", text)] + [len(text)]
    out, done = [text[:starts[0]]], []
    for a, b in zip(starts, starts[1:]):
        block = text[a:b]
        lib = re.match(r'\n\t\(footprint "([^"]+)"', block).group(1)
        model = re.search(r'\(model "([^"]+)"', block)
        spec = table.get(lib)
        if model and spec and not Path(model.group(1)).exists():
            if any(spec["offset"]) or any(spec["rotate"]):
                raise SystemExit(f"{lib}: models.json has an offset/rotation; apply it with scripts/applyModels.py")
            path = spec["path"].replace("${KIPRJMOD}", str(board_dir))
            block = block.replace(model.group(0), f'(model "{path}"', 1)
            done.append(lib.split(":")[-1])
        out.append(block)
    if done:
        print(f"  models.json stands in for missing models: {', '.join(sorted(set(done)))}")
    return "".join(out)


def without_footprints(text: str, refs: tuple[str, ...]) -> str:
    """The board's text with the footprints whose reference is in refs taken out."""
    if not refs:
        return text
    out, last, gone = [], 0, []
    for m in re.finditer(r"\n\t\(footprint \"", text):
        a = m.start()
        b_ = text.find("\n\t(", a + 1)   # the next top-level item ends the footprint
        b_ = b_ if b_ != -1 else text.rindex("\n)")
        ref = re.search(r'\(property "Reference" "([^"]+)"', text[a:b_])
        if ref and ref.group(1) in refs:
            out.append(text[last:a])
            last = b_
            gone.append(ref.group(1))
    if sorted(gone) != sorted(refs):
        raise SystemExit(f"footprints to leave off not on the board: {sorted(set(refs) - set(gone))}")
    return "".join(out) + text[last:]


def board_model(board_path: Path, tmp: Path, b: dict, drop: tuple[str, ...] = ()) -> tuple[dict, bytes]:
    """The populated board for the preview: KiCad's own export (body, soldermask, pads,
    every part model), no silkscreen (the print is drawn by the page, per scheme). A part
    whose model is missing is drawn as its fab outline, UNMODELLED_MAX_H tall."""
    groups: dict[tuple, list] = {}
    thickness, drawn = b["t"], set(drop)
    for ref, mat, v, tri in kicad_glb(board_path, tmp, "--include-soldermask", "--include-pads", "--no-dnp", drop=drop):
        pb = (mat or {}).get("pbrMetallicRoughness", {})
        r, g_, b_, a = pb.get("baseColorFactor", [0.55, 0.55, 0.55, 1.0])
        if ref is None:
            # KiCad gives only the board layers explicit metal/roughness
            role = "pads" if pb.get("metallicFactor", 0) > 0.5 else "mask" if a < 1 else "body"
        else:
            role = "part"
            drawn.add(ref)
        key = (role, round(r, 3), round(g_, 3), round(b_, 3))
        model = np.c_[v[:, 0], -v[:, 1], v[:, 2] - thickness]
        groups.setdefault(key, []).append((model, tri))
    bare = sorted(ref for ref, f in b["fps"].items() if ref not in drawn and not f["dnp"]
                  and not f["lib"].startswith(("TestPoint", "MountingHole")))
    unknown = [r for r in bare if r not in UNMODELLED_MAX_H]
    if unknown:
        raise SystemExit(f"parts with no 3D model and no height: {unknown}")
    for ref in bare:
        (x0, y0), (x1, y1) = fab_world(b["fps"][ref]).min(0), fab_world(b["fps"][ref]).max(0)
        h = UNMODELLED_MAX_H[ref]
        z = (0, h) if b["fps"][ref]["layer"] == "F.Cu" else (-thickness - h, -thickness)
        colour = (0.75, 0.72, 0.64) if ref.startswith("J") else (0.3, 0.3, 0.32) if ref.startswith("L_") else (0.1, 0.1, 0.11)
        groups.setdefault(("part", *colour), []).append(tessellated(box(x0, y0, x1, y1, *z)))
    print(f"  drawn from their outlines (no 3D model): {', '.join(f'{r} {np.ptp(fab_world(b['fps'][r])[:, 0]):.1f}x{np.ptp(fab_world(b['fps'][r])[:, 1]):.1f}' for r in bare)}")
    header, blob = pack_mesh(groups)
    header["maskBack"] = float(min(P[:, 2].min() for (role, *_), lst in groups.items() if role == "mask" for P, _ in lst))
    return header, blob


def pack_mesh(groups: dict[tuple, list]) -> tuple[dict, bytes]:
    """Meshes grouped by (role, r, g, b), packed for the page: uint16 positions quantised
    over their box, uint16 indices, in model space (X east, Y north, Z = 0 at the board's
    front face)."""
    allp = np.vstack([P for lst in groups.values() for P, _ in lst])
    lo, hi = allp.min(0), allp.max(0)
    scale = (hi - lo) / 65535.0
    chunks, blobs, offset = [], [], 0
    for (role, r, g_, b_), lst in groups.items():
        pending: list = []

        def flush():
            nonlocal offset, pending
            if not pending:
                return
            P = np.vstack([q for q, _ in pending])
            base, idx = 0, []
            for q, t in pending:
                idx.append(t + base)
                base += len(q)
            I = np.vstack(idx).astype("<u2")
            pq = np.round((P - lo) / scale).astype("<u2").tobytes()
            ib = I.tobytes()
            pad = (-len(pq)) % 4
            chunks.append({"role": role, "color": [r, g_, b_], "vo": offset, "vc": len(P),
                           "io": offset + len(pq) + pad, "ic": int(I.size)})
            blobs.extend([pq, b"\0" * pad, ib, b"\0" * ((-len(ib)) % 4)])
            offset += len(pq) + pad + len(ib) + (-len(ib)) % 4
            pending = []

        count = 0
        for P, T in lst:
            if len(P) > 65535:
                raise SystemExit(f"a {role} primitive has {len(P)} vertices; split it before packing")
            if count + len(P) > 65535:
                flush()
                count = 0
            pending.append((P, T))
            count += len(P)
        flush()
    return {"lo": lo.tolist(), "scale": scale.tolist(), "chunks": chunks}, b"".join(blobs)


# ───────────────────────────────────────────────────────────── print artwork


# ──────────────────────────────────────────────────────────────── solids


def rr_prism(x0, y0, x1, y1, r, z0, z1):
    """Rounded-rectangle prism from board coordinates (y south) to model space (Y north)."""
    sk = RectangleRounded(x1 - x0, y1 - y0, min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3))
    return Pos((x0 + x1) / 2, -(y0 + y1) / 2, z0) * extrude(sk, amount=z1 - z0)


def rr_prism_drafted(x0, y0, x1, y1, r, z_wide, z_narrow, draft):
    """Rounded-rectangle prism whose sides lean in by `draft` degrees from z_wide to z_narrow."""
    sk = RectangleRounded(x1 - x0, y1 - y0, min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3))
    part = extrude(sk, amount=abs(z_narrow - z_wide), taper=draft)   # narrows toward +Z
    if z_narrow < z_wide:
        part = Rot(180, 0, 0) * part   # the outline is symmetric, so flipping keeps it in place
    return Pos((x0 + x1) / 2, -(y0 + y1) / 2, z_wide) * part


def box(x0, y0, x1, y1, z0, z1):
    return Pos((x0 + x1) / 2, -(y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def frustum(x0, y0, x1, y1, z0, z1, grow):
    """A box (board coordinates) whose sides lean at 45 deg: the outline (x0, y0, x1, y1) at z0,
    grown (grow 1) or shrunk (grow -1) by z1 - z0 each side at z1."""
    sk = Rectangle(x1 - x0, y1 - y0)
    return Pos((x0 + x1) / 2, -(y0 + y1) / 2, z0) * extrude(sk, amount=z1 - z0, taper=-45.0 * grow)


def slivers(outer, holes, least):
    """The parts of a rounded rectangle less some boxes (board coordinates) narrower than
    `least`, as a 2D face in model XY: what an opening (shrink by least/2, grow back) drops."""
    k = least / 2
    rr2 = lambda x0, y0, x1, y1, r: Pos((x0 + x1) / 2, -(y0 + y1) / 2) * (
        RectangleRounded(x1 - x0, y1 - y0, r) if r > 0 else Rectangle(x1 - x0, y1 - y0))
    region = rr2(*outer)
    shrunk = rr2(outer[0] + k, outer[1] + k, outer[2] - k, outer[3] - k, outer[4] - k)
    for h in holes:
        region -= rr2(*h, 0)
        shrunk -= rr2(h[0] - k, h[1] - k, h[2] + k, h[3] + k, k)
    kept = None
    for f in shrunk.faces():
        grown = offset(f, k, kind=Kind.ARC)
        kept = grown if kept is None else kept + grown
    return region - kept if kept is not None else region


SKIN_EPS = 0.01


def skin_round(core, grown_cuts, r, what):
    """The outside of a half with every opening's rim rounded to r, as one solid to intersect the
    half with. `core` is the half's outer form r in from its surface (and run on past the parting
    line), `grown_cuts` its openings grown by r: what is left of the core, offset outward by r
    with rounded joins, is the outer form again with each opening's rim rolled over, whatever the
    rim crosses (the back's rounded edge, the draft, another opening). Edge-by-edge fillets could
    not close those corners. Offset SKIN_EPS further, so its surface nowhere coincides with the
    half's own."""
    for c_ in grown_cuts:
        core -= c_
    try:
        skin = offset(core, r + SKIN_EPS, kind=Kind.ARC)
    except Exception as error:
        raise SystemExit(f"{what}: the skin's offset failed: {error!r}") from error
    solids = skin.solids()
    if len(solids) != 1 or not skin.is_valid:
        raise SystemExit(f"{what}: the skin's offset gave {len(solids)} solids (valid: {skin.is_valid})")
    return solids[0]


def soften(part, pick, r, what, report):
    """`part` with the edges `pick(edge)` accepts rounded to r, in one fillet. An edge OCC cannot
    round stays sharp and is named in the report; none found is an error (the model moved)."""
    edges = [e for e in part.edges() if pick(e)]
    if not edges:
        raise SystemExit(f"{what}: no edge found to round")
    try:
        done = fillet(edges, r)
        if done.is_valid and done.volume > 0:
            report.append(f"{what}: {len(edges)} edge(s) rounded {r} mm")
            return done
    except Exception as error:   # OCC raises bare StdFail/ValueError; the edges are tried one by one below
        print(f"{what}: rounding {len(edges)} edges together failed ({error!r}); trying each alone")
    keep = []
    for e in edges:
        try:
            one = fillet([e], r)
            if one.is_valid and one.volume > 0:
                keep.append(e)
                continue
        except Exception as error:   # reported below as left sharp
            print(f"{what}: edge at {tuple(round(v, 2) for v in e.position_at(0.5))} cannot be rounded ({error!r})")
    if keep:
        try:
            done = fillet(keep, r)
            if done.is_valid and done.volume > 0:
                report.append(f"{what}: {len(keep)} of {len(edges)} edge(s) rounded {r} mm, the rest left sharp")
                return done
        except Exception as error:
            print(f"{what}: rounding the {len(keep)} edges that round alone failed together ({error!r})")
    report.append(f"{what}: left sharp (OCC cannot round it at {r} mm)")
    return part


def level(e, z, tol=2e-3):
    """Does this edge lie in the horizontal plane at z?"""
    return all(abs(e.position_at(t).Z - z) < tol for t in (0.0, 0.5, 1.0))


def on_circle(e, x, y, z, radius, tol=2e-3):
    """Is this edge (part of) the horizontal circle of that radius round board point (x, y) at height z?"""
    if e.geom_type != GeomType.CIRCLE or abs(e.radius - radius) > tol:
        return False
    c = e.arc_center
    return abs(c.X - x) < tol and abs(c.Y + y) < tol and abs(c.Z - z) < tol


def outline(b, grow):
    return (-grow, -grow, b["w"] + grow, b["h"] + grow, b["r"] + grow)


def wall_cut(side, b, along, z, size_along, size_z, r):
    """Rounded opening through one wall. along: centre along the wall (x for N/S, y for E/W)."""
    depth = 2 * (GAP + WALL) + 2
    sk = RectangleRounded(size_along, size_z, min(r, size_along / 2 - 1e-3, size_z / 2 - 1e-3))
    if side in ("S", "N"):
        y = b["h"] + GAP + WALL / 2 if side == "S" else -(GAP + WALL / 2)
        return Pos(along, -y, z) * Rot(90, 0, 0) * extrude(sk, amount=depth / 2, both=True)
    x = -(GAP + WALL / 2) if side == "W" else b["w"] + GAP + WALL / 2
    return Pos(x, -along, z) * Rot(0, 90, 0) * Rot(0, 0, 90) * extrude(sk, amount=depth / 2, both=True)


def hull(pts):
    """Convex hull of 2D points, counter-clockwise (Andrew's monotone chain)."""
    pts = sorted(set(map(tuple, np.round(pts, 4))))
    def half(seq):
        out = []
        for q in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(q)
        return out
    lo, hi = half(pts), half(pts[::-1])
    return np.array(lo[:-1] + hi[:-1])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    WEB.mkdir(parents=True, exist_ok=True)
    b = read_board(BOARD)
    for ref in SKIP_SCREWS:
        if ref not in b["fps"] or not b["fps"][ref]["lib"].startswith("MountingHole:"):
            raise SystemExit(f"SKIP_SCREWS: the board has no screw hole {ref}")
    W, H, T = b["w"], b["h"], b["t"]
    with tempfile.TemporaryDirectory() as tmp:
        prims = kicad_glb(BOARD, Path(tmp), "--no-board-body", "--no-dnp")
    # every modelled part's vertices by reference; the board's cell clips go to the pack
    grouped: dict[str, list] = {}
    for ref, _, v, _ in prims:
        if ref and ref not in BOARD_CELL_CLIPS:
            grouped.setdefault(ref, []).append(v)
    parts = {k: np.vstack(v) for k, v in grouped.items()}
    clips_b = read_board(PACK_CLIPS)
    with tempfile.TemporaryDirectory() as tmp:
        clip_prims = [pr for pr in kicad_glb(PACK_CLIPS, Path(tmp), "--no-board-body") if pr[0] in BOARD_CELL_CLIPS]
    if {pr[0] for pr in clip_prims} != set(BOARD_CELL_CLIPS):
        raise SystemExit(f"{PACK_CLIPS.name} must hold {BOARD_CELL_CLIPS} with their models")
    if CONN_DEV["ref"] not in b["fps"]:
        raise SystemExit(f"the board lacks the pack's receptacle {CONN_DEV['ref']}")
    # the pack follows the receptacle: its clips too
    pack_dx = b["fps"][CONN_DEV["ref"]]["x"] - PACK_MALE_AT[0]
    clip_prims = [(r_, m_, v_ + np.array([pack_dx, 0, 0]), t_) for r_, m_, v_, t_ in clip_prims]

    back = {ref: v for ref, v in parts.items() if v[:, 2].min() < -0.01}
    # not fitted (DNP: the optional edge buttons) = not there; the case gets no opening for them
    unmodelled = sorted(ref for ref, f in b["fps"].items()
                        if f["layer"] == "B.Cu" and ref not in parts and not f["dnp"] and ref not in BOARD_CELL_CLIPS
                        and not f["lib"].startswith(("TestPoint", "MountingHole")))
    surprise = [r for r in unmodelled if r not in UNMODELLED_MAX_H]
    if surprise:
        raise SystemExit(f"back-side parts with no 3D model and no height bound: {surprise}")

    # (the pack's receptacle does not set the depth either: its face stands in the male's window)
    cam = b["zones"]["no parts: Camera module"]
    cam = (cam[0] + CAM_EAST, cam[1], cam[2] + CAM_EAST, cam[3])
    deepest_ref, deepest = max(((r, -v[:, 2].min()) for r, v in back.items()
                                if r not in (*PROTRUDE, CONN_DEV["ref"])), key=lambda kv: kv[1])
    bounds = {r: UNMODELLED_MAX_H[r] for r in unmodelled}
    depth = max(deepest, *bounds.values())
    driver = deepest_ref if depth == deepest else max(bounds, key=bounds.get)

    # Z levels
    z_back = -T
    z_floor_in = z_back - depth - BACK_CLEAR
    z_floor_out = z_floor_in - FLOOR
    z_split = 0.0
    z_panel = (FOAM_T, FOAM_T + PANEL_T)
    z_lip = z_panel[1] + PANEL_GAP
    z_top = z_lip + LIP
    draft_back = math.degrees(math.atan(DRAFT_BACK_MM / 2 / (z_split - z_floor_out)))
    z_draft = z_split + SLOT_H      # the front's outer wall is straight up to here: a drafted one would thin the skirt
    draft_front = math.degrees(math.atan(DRAFT_MM / 2 / (z_top - z_draft)))
    if max(draft_back, draft_front) >= MAX_UNSUPPORTED:
        raise SystemExit("draft: the walls would need supports when printed")
    if WALL - max(DRAFT_MM, DRAFT_BACK_MM) / 2 < MIN_WALL:
        raise SystemExit(f"draft: the wall thins to {WALL - max(DRAFT_MM, DRAFT_BACK_MM) / 2:.2f} mm at the back/front, under {MIN_WALL}")
    # the bezel's skirt at its top (the drafted outer face leans in)
    skirt_top = WALL - SLOT_OUT     # the front's wall stands straight over the slot, its draft starts above
    for what, t_ in (("the shell's rim", RIM_T), ("the skirt at its top", skirt_top)):
        if t_ < PRINT_MIN_WALL - 1e-9:
            raise SystemExit(f"{what} is {t_:.2f} mm, under the {PRINT_MIN_WALL} mm a resin print needs")
    if RIM_H > SLOT_H - SKIRT_ROOT:
        raise SystemExit("the rim reaches the fillet at the skirt's root")

    px0, py0, pw, ph = panel_outline()
    py0 += PANEL_SOUTH
    panel = (px0, py0, px0 + pw, py0 + ph)
    slot_s = max(sl[3] for sl in b["slots"])
    if slot_s - panel[3] < TAIL_FOLD_MIN:
        raise SystemExit(f"the screen {PANEL_SOUTH} mm south leaves its tails {slot_s - panel[3]:.2f} mm to fold in "
                         f"(the slot ends at y {slot_s}); they need {TAIL_FOLD_MIN}")
    va = (px0 + PANEL_VA[0], py0 + PANEL_VA[1], px0 + PANEL_VA[0] + PANEL_VA[2], py0 + PANEL_VA[1] + PANEL_VA[3])
    win = (va[0] - WINDOW_MARGIN, va[1] - WINDOW_MARGIN, va[2] + WINDOW_MARGIN, va[3] + WINDOW_MARGIN)

    out_o = outline(b, GAP + WALL)
    in_o = outline(b, GAP)
    skirt_o = outline(b, GAP + SLOT_OUT)
    rim_o = outline(b, GAP + RIM_T)
    rim_o = (*rim_o[:4], rim_o[4] + CORNER_EASE)
    fill_o = outline(b, GAP - FILL_IN)       # the bezel's fill inside the rim
    front_o = (*out_o[:3], out_o[3] + FRONT_SOUTH_OUT, out_o[4])       # the bezel's own outline and skirt (print variant)
    skirt_f = (*skirt_o[:3], skirt_o[3] + FRONT_SOUTH_OUT, skirt_o[4])

    report = []

    # ── openings from whatever crosses the board edge ──
    openings = []
    usb_bridge = None
    air_found = False
    air_notch = None     # (x0, y0, x1, y1): the airgap window's notch in the back
    for ref, v in parts.items():
        beyond = {
            "W": v[v[:, 0] < -0.05], "E": v[v[:, 0] > W + 0.05],
            "N": v[v[:, 1] < -0.05], "S": v[v[:, 1] > H + 0.05],
        }
        for side, pts in beyond.items():
            if not len(pts) or (ref, side) in [(o[0], o[1]) for o in openings]:
                continue
            zlo, zhi = z_back + pts[:, 2].min(), z_back + pts[:, 2].max()
            if ref.startswith("J1"):
                mouth = v[v[:, 1] > H - 0.5]
                cx = (mouth[:, 0].min() + mouth[:, 0].max()) / 2
                cz = z_back + (mouth[:, 2].min() + mouth[:, 2].max()) / 2
                # Under PRINT_MIN_WALL of back left under the opening would be a skin that breaks (and
                # that OCC cannot round): the opening runs out through the back there, as it did
                # while the back was thinner than the plug's overmold reaches.
                usb_skin = (cz - USB_PLUG[1] / 2) - z_floor_out
                usb_open = -0.5 < usb_skin < PRINT_MIN_WALL   # (a graze from the other side is the same sliver)
                if usb_open:
                    report.append(f"USB-C opening: {usb_skin:.2f} mm of back would be left under it, so it is open through the back")

                def usb_make(g, side=side, cx=cx, cz=cz, y_in=v[:, 1].max() - PLUG_STOP, usb_open=usb_open):
                    """The opening, grown by g all round (g 0: the opening itself)."""
                    c_ = wall_cut(side, b, cx, cz, USB_PLUG[0] + 2 * g, USB_PLUG[1] + 2 * g, USB_PLUG[2] + g)
                    if usb_open:
                        c_ += box(cx - USB_PLUG[0] / 2 - g, -1, cx + USB_PLUG[0] / 2 + g, H + GAP + WALL + 2, z_floor_out - 1, cz)
                    return c_ & box(cx - USB_PLUG[0] - g, y_in - g, cx + USB_PLUG[0] + g, H + GAP + WALL + 2,
                                    cz - USB_PLUG[1] - g, cz + USB_PLUG[1] + g)
                openings.append((ref, side, usb_make(0.0), usb_make))
                report.append(f"USB-C opening {USB_PLUG[0]} x {USB_PLUG[1]} at x {cx:.2f}, Z {cz:.2f}")
                # The opening's top stops under the rim's: what is left of the rim over it is a bridge with the opening
                # under it, which broke off with the supports (owner, 2026-11-26). It goes, as wide as the opening there.
                w_, h_, r_ = USB_PLUG
                dz = z_split - (cz + h_ / 2 - r_)
                if dz < r_:
                    half = w_ / 2 - r_ + math.sqrt(r_ ** 2 - max(dz, 0) ** 2)
                    usb_bridge = box(cx - half, H + GAP - 0.01, cx + half, H + GAP + WALL + 1, z_split, z_split + RIM_H + 1)
                    report.append(f"the rim over the USB-C opening cut away, {2 * half:.1f} mm")
            elif ref.startswith("SW_AIR"):
                if side != "W":
                    raise SystemExit(f"{ref}: the airgap opening is drawn for the west wall, the lever leaves {side}")
                # the model shows the lever at one end of its travel: the opening spans both ends
                ly0, ly1 = pts[:, 1].min(), pts[:, 1].max()
                toward = 1.0 if b["fps"][ref]["y"] > (ly0 + ly1) / 2 else -1.0
                if abs(abs(b["fps"][ref]["y"] - (ly0 + ly1) / 2) - LEVER_TRAVEL / 2) > 0.3:
                    raise SystemExit(f"{ref}: the modelled lever is not at an end of its {LEVER_TRAVEL} mm travel")
                yc = (min(ly0, ly0 + toward * LEVER_TRAVEL) + max(ly1, ly1 + toward * LEVER_TRAVEL)) / 2
                sy0, sy1 = yc - AIR_WIN_L / 2, yc + AIR_WIN_L / 2
                oz0, oz1 = z_floor_out - AIR_R - 1, z_split + AIR_WIN_TOP
                if not (oz0 < zlo and zhi < oz1 and sy1 - sy0 > LEVER_TRAVEL + ly1 - ly0):
                    raise SystemExit(f"{ref}: the window (Z {oz0:.2f}-{oz1:.2f}) does not clear the lever ({zlo:.2f}-{zhi:.2f})")
                air_notch = (-GAP - WALL - 2, sy0, AIR_NOTCH_X, sy1)

                def air_make(g, side=side, yc=yc, sy0=sy0, sy1=sy1, oz0=oz0, oz1=oz1, air_notch=air_notch):
                    """The window, its flared mouth and its notch in the back, grown by g all round."""
                    c_ = wall_cut(side, b, yc, (oz0 + oz1) / 2, sy1 - sy0 + 2 * g, oz1 - oz0 + 2 * g, AIR_R + g)
                    # the flared mouth: a 45 deg frustum from outside the face (draft included) in to
                    # AIR_FLARE inside the widest face, where it meets the window (a 45 deg face g
                    # further out is the same frustum from a sketch g * sqrt(2) larger)
                    grow = AIR_FLARE + 0.5
                    k = g * math.sqrt(2)
                    mouth = RectangleRounded(sy1 - sy0 + 2 * (grow + k), oz1 - oz0 + 2 * (grow + k), AIR_R + grow + k)
                    c_ += (Pos(-(GAP + WALL) - 0.5, -yc, (oz0 + oz1) / 2) * Rot(0, 90, 0) * Rot(0, 0, 90)
                           * extrude(mouth, amount=grow + k, taper=45))
                    c_ &= box(-GAP - WALL - 2, sy0 - grow - 1 - 2 * g, -GAP + 0.2 + g, sy1 + grow + 1 + 2 * g,
                              oz0 - grow - 1 - 2 * g, oz1 + grow + 1 + 2 * g)   # through the wall only
                    # In the back, on past the board's west edge. Its two inside corners AIR_NOTCH_R in
                    # plan: square, each was a corner a crack starts from. Up past the floor's rounded root.
                    c_ += rr_prism(air_notch[0] - 2, air_notch[1] - g, air_notch[2] + g, air_notch[3] + g, AIR_NOTCH_R + g,
                                   oz0, z_floor_in + 0.01)
                    c_ += box(air_notch[0], air_notch[1] - g, -GAP + 0.2 + g, air_notch[3] + g, z_floor_in, z_floor_in + FLOOR_R + 0.01)
                    return c_
                cut = air_make(0.0)
                x_face = -(GAP + WALL) + DRAFT_BACK_MM / 2 * (z_split - (zlo + zhi) / 2) / (z_split - z_floor_out)
                openings.append((ref, side, cut, air_make))
                report.append(f"airgap switch: a {sy1 - sy0:.1f} x {oz1 - z_floor_out:.1f} mm window through the west wall "
                              f"(open through the back, up to Z {oz1:.2f} across the parting line), the lever's "
                              f"{LEVER_TRAVEL} mm travel centred in it, its mouth flared {AIR_FLARE} mm at 45 deg; the lever "
                              f"{pts[:, 0].min() - x_face:.2f} mm inside the wall's outer face")
                air_found = True
            else:
                raise SystemExit(f"{ref} crosses the {side} board edge and has no opening rule")

    report.append(f"draft: the back {DRAFT_BACK_MM} mm and the front {DRAFT_MM} mm narrower than the parting line "
                  f"({draft_back:.1f} / {draft_front:.1f} deg), wall {WALL - max(DRAFT_MM, DRAFT_BACK_MM) / 2:.2f} mm at its thinnest")

    # ── shell ──
    back_o = (out_o[0], out_o[1] - BACK_ENDS_OUT[0], out_o[2], out_o[3] + BACK_ENDS_OUT[1], out_o[4])
    shell = rr_prism_drafted(*back_o[:4], back_o[4], z_split, z_floor_out, draft_back)
    if any(BACK_ENDS_OUT):
        report.append(f"print variant: the back's outer wall {BACK_ENDS_OUT[0]} mm further out at its north end, {BACK_ENDS_OUT[1]} at its south")
    shell = fillet(shell.edges().group_by(Axis.Z)[0], BACK_FILLET)
    # the same outside RIM_R in from its surface and run on past the parting line: see skin_round()
    up = 4.0
    k_ = up * math.tan(math.radians(draft_back)) - RIM_R / math.cos(math.radians(draft_back))
    shell_core = rr_prism_drafted(back_o[0] - k_, back_o[1] - k_, back_o[2] + k_, back_o[3] + k_, back_o[4] + k_,
                                  z_split + up, z_floor_out + RIM_R, draft_back)
    shell_core = fillet(shell_core.edges().group_by(Axis.Z)[0], BACK_FILLET - RIM_R)
    # The seam's edge is rounded last, by cutting the finished half against this rounded envelope:
    # a fillet here would leave the openings' rims, which cross it, with nothing OCC can round.
    shell_seam = fillet(shell.edges().group_by(Axis.Z)[-1], SEAM_R)
    cavity = rr_prism(*in_o[:4], in_o[4], z_floor_in, z_split + 1)
    shell -= fillet(cavity.edges().group_by(Axis.Z)[0], FLOOR_R)   # the back's root at its walls, rounded
    z_lead = z_split + RIM_H - RIM_LEAD
    ribs = Part()
    rib_out = {w_: RIB_OUT - (BACK_STRETCH / 2 if w_ in "NS" else 0) for w_ in RIBS}
    for wall_, spots in RIBS.items():
        for t_ in spots:
            n_, a_ = {"W": (rim_o[0], -1), "E": (rim_o[2], 1), "N": (rim_o[1], -1), "S": (rim_o[3], 1)}[wall_]
            pts_ = [(n_ - a_ * 0.3, t_ - RIB_W / 2), (n_, t_ - RIB_W / 2), (n_ + a_ * rib_out[wall_], t_), (n_, t_ + RIB_W / 2), (n_ - a_ * 0.3, t_ + RIB_W / 2)]
            pts_ = [(p_, -q_) if wall_ in "WE" else (q_, -p_) for p_, q_ in pts_]
            ribs += Pos(0, 0, z_split - 0.3) * extrude(make_face(Polyline(*pts_, close=True)), amount=RIB_Z[1] - z_split + 0.3, dir=(0, 0, 1))
    rib_o = [rim_o[0] - rib_out["W"], rim_o[1] - rib_out["N"], rim_o[2] + rib_out["E"], rim_o[3] + rib_out["S"], rim_o[4] + RIB_OUT]
    ribs &= (rr_prism(*rib_o, z_split - 1, z_split + RIB_Z[0])
             + rr_prism_drafted(*rib_o, z_split + RIB_Z[0], z_split + RIB_Z[1], math.degrees(math.atan(RIB_OUT / (RIB_Z[1] - RIB_Z[0])))))
    shell += (rr_prism(*rim_o[:4], rim_o[4], z_split - 0.3, z_lead) + rr_prism_drafted(*rim_o[:4], rim_o[4], z_lead, z_split + RIM_H, 45) + ribs
              - rr_prism(*in_o[:4], in_o[4], z_split - 1, z_split + RIM_H + 1))
    if air_notch is not None:
        # the rest of the floor's root over the airgap notch: a 0.6 mm strip left hanging there (audit, 2026-12-29)
        shell -= box(-GAP + 0.1, air_notch[1], air_notch[2], air_notch[3], z_floor_in, z_floor_in + FLOOR_R + 0.01)
    if usb_bridge is not None:
        shell -= usb_bridge     # above the parting line: the shell only (the bezel's skirt stays)

    # A screw where its thread clears the screen (SCREW_GLASS) and its head, in the back,
    # clears the parts there; any other hole locates the board on a pin instead.
    glass = (panel[0] - SCREEN_CLR, panel[1] - SCREEN_CLR, panel[2] + SCREEN_CLR, panel[3] + SCREEN_CLR)
    to_box = lambda hx, hy, e: math.hypot(max(e[0] - hx, 0, hx - e[2]), max(e[1] - hy, 0, hy - e[3]))
    envs = [(r, (v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max())) for r, v in back.items()]
    envs.append(("camera head", tuple(cam)))
    screw_holes, pin_holes = [], []
    mouths = []      # round holes in the back face, their rims rounded with the openings': (x, y, radius, depth)
    for hx, hy, _ in b["holes"]:
        thread = to_box(hx, hy, panel) - M2_SHANK_R
        heads = [ref for ref, e in envs if to_box(hx, hy, e) < CB_R + BOSS_PART_CLR]
        if thread < SCREW_GLASS - 1e-6:
            pin_holes.append((hx, hy))
            report.append(f"hole {hx},{hy}: a pin (a screw's thread would pass {thread:.2f} mm from the glass)")
        elif heads:
            pin_holes.append((hx, hy))
            report.append(f"hole {hx},{hy}: a pin (a screw's head would land on the {', '.join(heads)}, "
                          f"{min(to_box(hx, hy, e) for r_, e in envs if r_ in heads):.2f} mm from the hole's centre)")
        else:
            screw_holes.append((hx, hy))
    if len(screw_holes) < MIN_SCREWS:
        raise SystemExit(f"only {len(screw_holes)} board hole(s) take a screw: the front half needs {MIN_SCREWS}")
    report.append(f"the screen {PANEL_SOUTH} mm south of the board's layout for it (glass y {panel[1]:.2f}-{panel[3]:.2f}): "
                  f"both display tails get {PANEL_SOUTH} mm more slack on the back, and {slot_s - panel[3]:.2f} mm of the "
                  f"slot is left south of the glass for their folds")
    for hx, hy, _ in b["holes"]:
        boss = Pos(hx, -hy, (z_floor_in + z_back) / 2) * Cylinder(STANDOFF_R, z_back - z_floor_in + 0.02)
        # tied into every wall within WEB_MAX of it: the slot between a standoff and the wall was
        # too narrow to print cleanly or to support, and the wall stiffens the standoff
        web = [hx - STANDOFF_R, hy - STANDOFF_R, hx + STANDOFF_R, hy + STANDOFF_R]
        for i_, edge in enumerate(in_o[:4]):
            if abs(edge - web[i_]) < WEB_MAX:
                web[i_] = edge + (-1 if i_ < 2 else 1) * (WEB_R + 0.5)   # on into the wall: its rounded corners end inside it
        boss += rr_prism(*web, WEB_R, z_floor_in - 0.01, z_back) & rr_prism(*outline(b, GAP + 0.01)[:4], outline(b, GAP + 0.01)[4], z_floor_in - 1, z_back + 1)
        nearest = math.inf
        cut_by = []
        for ref, (ex0, ey0, ex1, ey1) in envs:
            ex0, ey0, ex1, ey1 = ex0 - BOSS_PART_CLR, ey0 - BOSS_PART_CLR, ex1 + BOSS_PART_CLR, ey1 + BOSS_PART_CLR
            dx = max(ex0 - hx, 0, hx - ex1)
            dy = max(ey0 - hy, 0, hy - ey1)
            d = math.hypot(dx, dy)
            if d < STANDOFF_R:
                boss -= box(ex0, ey0, ex1, ey1, z_floor_in + 0.01, z_back + 1)   # the floor stays whole
                raw = math.hypot(max(ex0 + BOSS_PART_CLR - hx, 0, hx - ex1 + BOSS_PART_CLR),
                                 max(ey0 + BOSS_PART_CLR - hy, 0, hy - ey1 + BOSS_PART_CLR))
                nearest = min(nearest, raw - M2_SHANK_R)
                cut_by.append(ref)
        if nearest < MIN_SHANK_CLR:
            raise SystemExit(f"standoff at {hx}, {hy}: the screw passes {nearest:.2f} mm from {cut_by}")
        shell += boss
        if (hx, hy) in pin_holes:
            # a pin through the board's hole, its top just under the board's front face
            shell += Pos(hx, -hy, (z_back + z_split - 0.1) / 2) * Cylinder(PIN_R, z_split - 0.1 - z_back + 0.02)
        else:
            # clearance hole, and the head's counterbore in the back face, its flat roof the head's seat;
            # over the roof a disc SEAT_T thick where a part notches the standoff: it lies under the
            # parts there (the camera's head excepted, which stands through the back)
            seat_top = z_floor_out + CB_DEPTH + SEAT_T
            disc = Pos(hx, -hy, (z_floor_in - 0.01 + seat_top) / 2) * Cylinder(STANDOFF_R, seat_top - z_floor_in + 0.01)
            for ref, (ex0, ey0, ex1, ey1) in envs:
                away = math.hypot(max(ex0 - hx, 0, hx - ex1), max(ey0 - hy, 0, hy - ey1))
                if away >= STANDOFF_R + BOSS_PART_CLR:
                    continue
                low = z_floor_out if ref == "camera head" else z_back + back[ref][:, 2].min()
                if low - BOSS_PART_CLR >= seat_top - 1e-6:
                    continue
                if away - SCREW_HEAD_R < BOSS_PART_CLR:
                    raise SystemExit(f"standoff at {hx}, {hy}: the screw's head passes {away - SCREW_HEAD_R:.2f} mm from the {ref}")
                disc -= box(ex0 - BOSS_PART_CLR, ey0 - BOSS_PART_CLR, ex1 + BOSS_PART_CLR, ey1 + BOSS_PART_CLR,
                            z_floor_in + 0.01, z_back + 1)
                report.append(f"standoff {hx},{hy}: the screw's seat notched for the {ref}; "
                              f"the screw's head passes {away - SCREW_HEAD_R:.2f} mm from it")
            shell += disc
            shell -= Pos(hx, -hy, (z_floor_out + z_back) / 2) * Cylinder(CLEAR_R, z_back - z_floor_out + 2)
            shell -= Pos(hx, -hy, z_floor_out - 0.5 + (CB_DEPTH + 0.5) / 2) * Cylinder(CB_R, CB_DEPTH + 0.5)
            mouths.append((hx, hy, CB_R, CB_DEPTH))
        if cut_by:
            what = "pin" if (hx, hy) in pin_holes else "screw"
            report.append(f"standoff {hx},{hy} notched for {', '.join(cut_by)}: the {what} passes {nearest:.2f} mm from it")

    for sx, sy in STOPS:
        ref, room = min(((r_, to_box(sx, sy, e) - STOP_R) for r_, e in envs), key=lambda v: v[1])
        if room < STOP_CLR:
            raise SystemExit(f"the stop behind the joystick at {sx}, {sy} comes {room:.2f} mm from the {ref}")
        shell += Pos(sx, -sy, (z_floor_in - 0.01 + z_back - STOP_GAP) / 2) * Cylinder(STOP_R, z_back - STOP_GAP - z_floor_in + 0.01)
        report.append(f"stop behind the joystick at {sx}, {sy}: {2 * STOP_R:.0f} mm across, {STOP_GAP} mm short of the board, "
                      f"{room:.2f} mm from the nearest part ({ref})")

    # The camera head stands through an open window: tinted plastic blurs QR, and the
    # head is taller than the back cavity.
    corner = CAM_R - math.sqrt(2) * (CAM_R - CAM_CLR)     # a square head's corner to the rounded one
    if corner < CAM_CORNER_MIN:
        raise SystemExit(f"camera window: its {CAM_R} mm corners pass {corner:.2f} mm from the head's corners")
    cam_make = lambda g: rr_prism(cam[0] - CAM_CLR - g, cam[1] - CAM_CLR - g, cam[2] + CAM_CLR + g, cam[3] + CAM_CLR + g,   # noqa: E731
                                  CAM_R + g, z_floor_out - 1, z_floor_in + 1)
    cam_cut = cam_make(0.0)
    shell -= cam_cut
    cam_out = z_floor_out - (z_back - CAM_HEAD_H)
    report.append(f"camera head ({CAM_HEAD_H} mm) stands {cam_out:.1f} mm out of the back through a "
                  f"{cam[2] - cam[0] + 2 * CAM_CLR:.1f} x {cam[3] - cam[1] + 2 * CAM_CLR:.1f} mm window")
    # The buzzer's port is on its top, which faces the back: a hole over it.
    if "LS1" in b["fps"]:
        lx, ly = b["fps"]["LS1"]["x"], b["fps"]["LS1"]["y"]
        shell -= Pos(lx, -ly, (z_floor_in + z_floor_out) / 2) * Cylinder(SOUND_R, FLOOR + 1)
        mouths.append((lx, ly, SOUND_R, FLOOR + 1))
        report.append(f"buzzer port: a {2 * SOUND_R:.1f} mm hole in the back at {lx:.1f}, {ly:.1f}")
    # ── parts allowed into the floor (USB-C): a pocket over each ──
    for ref in PROTRUDE:
        v = parts[ref]
        x0, y0, x1, y1 = v[:, 0].min() - PROTRUDE_CLR, v[:, 1].min() - PROTRUDE_CLR, v[:, 0].max() + PROTRUDE_CLR, v[:, 1].max() + PROTRUDE_CLR
        z_lo = z_back + v[:, 2].min() - PROTRUDE_TOP_CLR
        if z_lo >= z_floor_in:
            continue
        skin = z_lo - z_floor_out
        through = skin < MIN_SKIN
        pocket = box(x0, y0, x1, min(y1, H + GAP + 0.01), z_floor_out - 1 if through else z_lo,
                     z_floor_in + FLOOR_R + 0.01)     # up through the floor's rounded root at the wall
        if through:
            raise SystemExit(f"{ref}: its pocket opens through the back: add it to the skin's cuts so its rim is rounded")
        shell -= pocket
        report.append(f"{ref} ({-v[:, 2].min():.2f} mm) stands into the floor: "
                      + ("opened through" if through else f"a pocket, {skin:.2f} mm of floor left over it, to {v[:, 1].max() - PLUG_STOP:.2f} "
                         f"(its mouth at y {v[:, 1].max():.2f}, the wall's inside at {H + GAP:.2f})"))

    # The wall openings, and every rim rounded, before the pack's channel is cut: a rim that ran
    # out into the channel's ramp could not be rounded (the airgap notch's north end stayed sharp).
    for _, _, cut, _ in openings:
        shell -= cut
    skin_cuts = [cam_make(RIM_R)] + [make(RIM_R) for _, _, _, make in openings]     # each grown by RIM_R: see skin_round()
    skin_cuts += [Pos(mx, -my, z_floor_out - 1 + (md + RIM_R + 1) / 2) * Cylinder(mr + RIM_R, md + RIM_R + 1) for mx, my, mr, md in mouths]
    report.append(f"openings' rims rounded {RIM_R} mm on the outside, all round (the camera window, USB-C, the airgap "
                  f"switch and its notch, the screws' counterbores, the buzzer's port, the pack's channel where it meets "
                  f"the side walls and the back face); the camera window's corners {CAM_R} mm")
    if not air_found:
        raise SystemExit("no airgap switch lever crosses the board edge: no opening to work it through")
    if "LS1" in b["fps"]:
        shell = soften(shell, lambda e: on_circle(e, lx, ly, z_floor_in, SOUND_R), HOLE_R, "buzzer port: its inner mouth", report)

    # ── the battery pack: high on the back, just south of the camera's view ──
    clip_boxes = sorted([tuple(np.r_[fab_world(clips_b["fps"][r]).min(0), fab_world(clips_b["fps"][r]).max(0)] + np.array([pack_dx, 0, pack_dx, 0])) for r in BOARD_CELL_CLIPS])
    cell_cx = sum((c[0] + c[2]) / 2 for c in clip_boxes) / 2
    clip_cy = sum((c[1] + c[3]) / 2 for c in clip_boxes) / 2          # the cell's axis on today's board
    clip_half = max((c[3] - c[1]) / 2 for c in clip_boxes)

    # Z: the tray's ridges seat in the back's grooves and hold the male FACE_GAP off the receptacle's face,
    # which puts the pack board this far out; the cells hang under it.
    z_face = z_floor_in - FLOOR_PACK                  # the floor of the pack's channel in the back
    z_body = z_back - CONN_DEV["face"] - FACE_GAP     # the male's face, in the device's cavity
    z_pcb_top = z_body - CONN_PACK["body_t"]
    if not CONN_PACK["pressed"] + PIN_STAND[0] <= PIN_MATED <= CONN_PACK["work"] + PIN_STAND[1]:
        raise SystemExit(f"the male's pins would stand at {PIN_MATED:.2f} mm: outside {CONN_PACK['pressed'] + PIN_STAND[0]:.2f}-"
                         f"{CONN_PACK['work'] + PIN_STAND[1]:.2f} (working {CONN_PACK['work']}, pressed {CONN_PACK['pressed']})")
    # Up from the pack's board: a disc in its glue, its ceiling, the roof over it, which is the ridge's top and the
    # groove's ceiling (they touch), the back, which is a block's seat.
    z_roof = z_pcb_top + MAG_GLUE + MAG_DISC["t"] + MAG_LIFT
    z_ridge = z_roof + MAG_SKIN
    z_pad = z_ridge + MAG_SKIN
    z_rim = z_face - RIM_DROP
    if z_rim - z_pcb_top < PRINT_MIN_WALL or z_ridge - z_rim < 0.4:
        raise SystemExit(f"the tray's roof is {z_rim - z_pcb_top:.2f} mm thick, its ridges {z_ridge - z_rim:.2f} mm proud")
    z_pcb_bot = z_pcb_top - PACK_PCB_T
    z_cell = z_pcb_bot - CELL_BASE - CELL_D / 2
    z_pack = z_pcb_bot - CELL_BASE - CELL_D          # open: the cells' lowest line is the pack's bottom

    lens = ((cam[0] + cam[2]) / 2, (cam[1] + cam[3]) / 2)
    z_lens = z_back - CAM_HEAD_H
    n = len(CONN_NETS)
    cell_pitch = 2 * clip_half + ARM_GAP             # side by side, the arms ARM_GAP apart
    dev = b["fps"][CONN_DEV["ref"]]
    cx, cy = dev["x"], dev["y"]                      # the receptacle's centre: the male's too
    pads = {}                                        # its contacts as the board places them
    for pd in kids(dev["node"], "pad"):
        if pd[1]:
            (lx, ly), th = xy(kid(pd, "at")), math.radians(dev["rot"])
            pads[pd[1]] = (cx + lx * math.cos(th) + ly * math.sin(th), cy - lx * math.sin(th) + ly * math.cos(th))
    hm = (CONN_PACK["len"] / 2, CONN_PACK["wid"] / 2)
    tw, tl = CONN_PACK["tab"]
    male = (cx - hm[0], cy - hm[1], cx + hm[0], cy + hm[1])
    tab = (cx - tw / 2, male[1] - tl, cx + tw / 2, male[1])     # its tab north: a flange at the pack board, over the MCU
    contacts = [(net, *pads[str(i + 1)]) for i, net in enumerate(CONN_NETS)]
    pins = [(net, cx + (1.5 - i) * CONN_PACK["pitch"], cy) for i, net in enumerate(CONN_NETS)]
    off = max(math.hypot(x - px, y - py) for (_, x, y), (_, px, py) in zip(contacts, pins))
    if off > 0.1:
        raise SystemExit(f"the receptacle's contacts do not meet the male's pins (plus east, minus west): {off:.2f} mm apart")
    # what stands on the board's back: modelled parts, and the bounded ones by their fab outline
    near = [(r, v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max(), -v[:, 2].min()) for r, v in back.items()]
    for r in unmodelled:
        fw = fab_world(b["fps"][r])
        near.append((r, *fw.min(0), *fw.max(0), UNMODELLED_MAX_H[r]))
    overlaps = lambda e, o, m: e[1] - m < o[2] and e[3] + m > o[0] and e[2] - m < o[3] and e[4] + m > o[1]
    z_tab = z_pcb_top + CONN_PACK["tab_t"]           # the tab's face: a flange at the pack board
    to_move = sorted({e[0] for e in near if e[0] != CONN_DEV["ref"] and
                      ((overlaps(e, male, CONN_CLR) and e[5] > z_back - z_body - CONN_CLR) or
                       (overlaps(e, tab, CONN_CLR) and e[5] > z_back - z_tab - CONN_CLR))})
    if to_move:
        raise SystemExit(f"the male (its face {z_back - z_body:.2f} mm off the board, its tab's "
                         f"{z_back - z_tab:.2f}) lands on {to_move}")

    # The pack goes where its male meets the receptacle.
    well_n = cy - PACK_MALE_AT[1]
    pack_n = well_n - PACK_WALL
    if pack_n - PACK_SEAT_CLR < cam[3] + CAM_CLR + PRINT_MIN_WALL:
        raise SystemExit(f"the pack's channel (y {pack_n - PACK_SEAT_CLR:.2f}) runs into the camera's window")
    cell_ys = (well_n + PACK_CLR + clip_half, well_n + PACK_CLR + clip_half + cell_pitch)
    small = [(cx + dx - w / 2, cy + dy - h / 2, cx + dx + w / 2, cy + dy + h / 2, t, label) for dx, dy, w, h, t, label in PACK_SMALL]
    cav = (pack_dx, well_n, W + pack_dx, cell_ys[1] + clip_half + PACK_CLR)    # the tray's opening, which the door closes
    pcb = (cav[0] + PACK_PCB_CLR, cav[1] - PACK_BAY + PACK_PCB_CLR, cav[2] - PACK_PCB_CLR, cav[3] + PACK_BAY - PACK_PCB_CLR)
    if max(male[3], *(sm[3] for sm in small)) + 0.5 > pcb[3]:
        raise SystemExit(f"the pack board (south edge {pcb[3]:.2f}) is too short for the male or its small parts")
    face = outline(b, GAP + WALL - DRAFT_BACK_MM / 2 * (z_split - z_face) / (z_split - z_floor_out))   # the back at the pack's seat
    pack_o = (face[0], pack_n, face[2], cav[3] + PACK_WALL)

    def under_can(x0, y0, x1, y1):
        """The least gap between the cells' cans and the board over this box (inf if no can is over it)."""
        least = math.inf
        for y in cell_ys:
            d = 0.0 if y0 < y < y1 else min(abs(y0 - y), abs(y1 - y))
            if d < CELL_D / 2:
                least = min(least, CELL_BASE + CELL_D / 2 - math.sqrt((CELL_D / 2) ** 2 - d ** 2))
        return least
    for x0, y0, x1, y1, t, label in small:
        if under_can(x0, y0, x1, y1) - t < SMALL_CLR:
            raise SystemExit(f"the pack's {label} stands under a cell's can with under {SMALL_CLR} mm to spare")
    # the male's joints on the inner face: flat, clear of the clips' steel and under the cans
    steel = pack_steel(clip_prims, clip_cy, cell_cx)
    pad_r = CONN_PACK["pad_d"] / 2
    for i, y in enumerate(cell_ys):
        for x0, dy0, x1, dy1 in steel[i]:
            for net, px, py in pins:
                d = math.hypot(max(x0 - px, 0, px - x1), max(y + dy0 - py, 0, py - y - dy1)) - pad_r
                if d < CONN_JOINT_CLR:
                    raise SystemExit(f"the male's {net} joint is {d:.2f} mm from a clip's steel")
    joint_gap = min(under_can(px - pad_r, py - pad_r, px + pad_r, py + pad_r) for _, px, py in pins)
    if joint_gap < SMALL_CLR:
        raise SystemExit(f"the male's joints sit {joint_gap:.2f} mm under a can")
    if clip_boxes[0][0] < pcb[0] + PACK_CLR or clip_boxes[-1][2] > pcb[2] - PACK_CLR:
        raise SystemExit("the clips run past the pack board's ends")
    if "LS1" in b["fps"] and pack_o[1] - SOUND_R < b["fps"]["LS1"]["y"] < pack_o[3] + SOUND_R:
        raise SystemExit("the pack covers the buzzer's port")
    for r_ in (male, tab):
        if r_[0] < pcb[0] + 0.5 or r_[2] > pcb[2] - 0.5 or r_[1] < pcb[1] + 0.5 or r_[3] > pcb[3] - 0.5:
            raise SystemExit(f"the male at {cx}, {cy:.2f} runs off the pack board")

    # the male's window, self-supporting: one convex outline, the body's stadium under a 45 deg
    # roof that takes in the tab, the roof's peak rounded
    male_win = (male[0] - CONN_CLR, male[1] - CONN_CLR, male[2] + CONN_CLR, male[3] + CONN_CLR)
    tab_win = (tab[0] - CONN_CLR, tab[1] - CONN_CLR, tab[2] + CONN_CLR, male[1])
    rw, ym = (male_win[3] - male_win[1]) / 2, (male_win[1] + male_win[3]) / 2
    ends = (male_win[0] + rw, male_win[2] - rw)
    peak = ((ends[0] + ends[1]) / 2, ym - (ends[1] - ends[0]) / 2 - (rw - WIN_PEAK_R) * math.sqrt(2))
    ang = np.linspace(0, 2 * math.pi, 96, endpoint=False)
    ring = lambda c, r: np.c_[c[0] + r * np.cos(ang), c[1] + r * np.sin(ang)]
    win_pts = hull(np.vstack([ring((ends[0], ym), rw), ring((ends[1], ym), rw), ring(peak, WIN_PEAK_R)]))
    edges_ = list(zip(win_pts, np.roll(win_pts, -1, axis=0)))
    cross = lambda p: np.array([(q[0] - o[0]) * (p[1] - o[1]) - (q[1] - o[1]) * (p[0] - o[0]) for o, q in edges_])
    side = np.sign(cross(((ends[0] + ends[1]) / 2, ym))[0])    # the window's centre is inside
    if any((side * cross(p)).min() <= 0 for p in [(tab_win[0], tab_win[1]), (tab_win[2], tab_win[1])]):
        raise SystemExit("the male's tab sticks out of its window's roof")
    # the window's ceiling (material north of it) flatter than 45 deg: only the peak's top
    flat = sum(abs(q[0] - o[0]) for o, q in edges_
               if abs(q[1] - o[1]) < abs(q[0] - o[0]) * math.tan(math.radians(44.5)) and min(o[1], q[1]) < ym)
    if flat > 2 * WIN_PEAK_R:
        raise SystemExit(f"the male's window has {flat:.2f} mm of ceiling flatter than 45 deg")

    # The pack's channel: the back keeps FLOOR_PACK across the tray's footprint, wall to wall; its
    # north and south steps are 45 deg ramps (whichever end the shell stands on, neither hangs).
    step, chan_solid = z_face - z_floor_out, None
    if step > 1e-6:
        cy0, cy1 = pack_o[1] - PACK_SEAT_CLR, pack_o[3] + PACK_SEAT_CLR
        if air_notch is not None and cy1 + step > air_notch[1] and cy0 < air_notch[3]:
            report.append(f"the pack's channel runs into the airgap notch's span by {cy1 + step - air_notch[1]:.2f} mm (both are cuts)")
        def chan_make(g):
            """The channel, grown by g: its floor g higher, each ramp g further out (square to it)."""
            a_, b_ = cy0 - g * (math.sqrt(2) - 1), cy1 + g * (math.sqrt(2) - 1)
            prof = Polygon((-a_, z_face + g), (-a_ + step + g + 1, z_floor_out - 1), (-b_ - step - g - 1, z_floor_out - 1), (-b_, z_face + g), align=None)
            # both ways from the middle: which way a sketch on Plane.YZ extrudes depends on its winding
            return Pos(W / 2, 0, 0) * extrude(Plane.YZ * prof, amount=W / 2 + GAP + WALL + 5, both=True)
        chan_solid = chan_make(0.0)
        skin_cuts.append(chan_make(RIM_R))     # its edges along the side walls and its ramps' tops are rounded too
        before = shell.volume
        shell -= chan_solid
        if before - shell.volume < 0.9 * step * (cy1 - cy0) * W:
            raise SystemExit(f"the pack's channel removed {before - shell.volume:.0f} mm3 of the back: it is not cut wall to wall")
        report.append(f"the pack's channel: {step:.2f} mm deep across the back, y {cy0:.1f}-{cy1:.1f} at its floor "
                      f"({PACK_SEAT_CLR} mm clear of the tray each end), 45 deg ramps up to the back face; "
                      f"the back {FLOOR} mm thick outside it, {FLOOR_PACK} in it")
    shell &= skin_round(shell_core, skin_cuts, RIM_R, "shell")
    # inside, the plate over the window (FRAME_T)
    tx0, tw_ = touch_tail()
    # The TFT tail's lane too (2026-12-02): the tail comes up from the slot into J_TFT with
    # PANEL_SOUTH more slack than the board was laid out for, and a frame over it, FRAME_CLR
    # off the connector, left its bow nowhere to go (owner: the tails push the back out).
    fx0, fw_ = tft_tail()
    grown = {e[0]: sg.box(e[1] - FRAME_CLR, e[2] - FRAME_CLR, e[3] + FRAME_CLR, e[4] + FRAME_CLR) for e in near}
    never = {"the touch tail": sg.box(tx0, -1, tx0 + tw_, H + 1),
             "the TFT tail": sg.box(fx0 - FRAME_CLR, b["fps"]["J_TFT"]["y"] - TFT_BODY_N, fx0 + fw_ + FRAME_CLR, H + 1)}
    if air_notch is not None:
        never["the airgap notch"] = sg.box(air_notch[0] - 1, air_notch[1] - BACK_CLEAR, air_notch[2], air_notch[3] + BACK_CLEAR)
    mid = (ends[0] + ends[1]) / 2
    half = grown["J_CTP"].bounds[0] - mid
    plate = (mid - half, max(cy0 if step > 1e-6 else pcb[1], grown["J_CAM"].bounds[3]), mid + half, grown[CONN_DEV["ref"]].bounds[1])
    foot, z_plate = sg.box(*plate), z_face + FRAME_T
    under = [e for e in near if grown[e[0]].intersection(foot).area > 1e-6]
    bad = [e[0] for e in under if e[5] + FRAME_CLR > z_back - z_plate + 1e-9]
    bad += [n_ for n_, r_ in never.items() if r_.intersection(foot).area > 1e-6]
    if bad:
        raise SystemExit(f"the plate over the male's window runs into {', '.join(bad)}")
    sunk_ = 0.3     # it starts this far down in the floor, that much wider, so its 45 deg sides cross the floor's face
    shell += extrude(Pos(mid, -(plate[1] + plate[3]) / 2, z_floor_in - sunk_)
                     * RectangleRounded(2 * (half + sunk_), plate[3] - plate[1] + 2 * sunk_, FRAME_R),
                     amount=z_plate - z_floor_in + sunk_, taper=45)
    report.append(f"plate over the male's window, inside: the back {FRAME_T} mm thick (measured from the channel's floor; {FLOOR_PACK:.2f} round it), "
                  f"{2 * half:.1f} x {plate[3] - plate[1]:.1f} mm, centred on the window, y {plate[1]:.1f}-{plate[3]:.1f}, 45 deg sides; "
                  f"{z_back - z_plate - max(e[5] for e in under):.2f} mm clear of the tallest part under it")

    # the same outline from true arcs (the hull of its three circles), so its wall is six smooth faces
    win_face = make_hull((Pos(ends[0], -ym) * Circle(rw)).edges() + (Pos(ends[1], -ym) * Circle(rw)).edges()
                         + (Pos(peak[0], -peak[1]) * Circle(WIN_PEAK_R)).edges())
    if abs(win_face.area - sg.Polygon(win_pts).area) > 0.5:
        raise SystemExit("the male's window: its arcs' outline differs from the checked one")
    win_cut = Pos(0, 0, z_floor_out - 0.7) * extrude(win_face, amount=z_back - (z_floor_out - 0.7))   # from below the back up through the frame
    shell -= win_cut
    win_side = win_cut.faces()
    shell = soften(shell, lambda e: level(e, z_face)
                   and min(f.distance_to(e.position_at(0.5)) for f in win_side) < 2e-3, HOLE_R, "the male's window: its rim in the channel", report)
    report.append(f"the male's window: its stadium under a 45 deg roof up to y {peak[1] - WIN_PEAK_R:.2f} "
                  f"(the tab's notch at {tab_win[1]:.2f}), {flat:.2f} mm of its ceiling flatter than 45 deg (the peak)")

    # ── the magnets that hold the pack (MAG_*) ──
    # Discs along the pack board's south edge and its ends; blocks behind the back, their row further out.
    dr = MAG_DISC["d"] / 2
    disc_ys = [pcb[3] - MAG_EDGE - dr - MAG_PITCH * (len(MAG_POLES) - 1 - i) for i in range(len(MAG_POLES))]
    disc_x = {"W": pcb[0] + MAG_EDGE + dr, "E": pcb[2] - MAG_EDGE - dr}
    out_ = {"W": -1, "E": 1}                          # away from the pack's middle
    discs = {s_: [{"x": x_, "y": y_, "d": MAG_DISC["d"], "t": MAG_DISC["t"], "pole": p_} for y_, p_ in zip(disc_ys, MAG_POLES)] for s_, x_ in disc_x.items()}
    blocks = {s_: [{"x": x_ + out_[s_] * MAG_BLOCK_IN, "y": y_ + (MAG_BLOCK_S if i == len(disc_ys) - 1 else 0.0), "w": MAG_BLOCK["w"], "l": MAG_BLOCK["l"],
                    "t": MAG_BLOCK["t"], "pole": p_} for i, (y_, p_) in enumerate(zip(disc_ys, MAG_POLES))] for s_, x_ in disc_x.items()}
    ridges, grooves = {}, {}
    for s_, x_ in disc_x.items():
        xi, xo = x_ - out_[s_] * (dr - RIDGE_BARE), x_ + out_[s_] * (dr + RIDGE_END)
        ridges[s_] = (min(xi, xo), disc_ys[0] - dr - RIDGE_END, max(xi, xo), disc_ys[-1] + dr + RIDGE_END)
        grooves[s_] = tuple(v_ + d_ * RIDGE_CLR for v_, d_ in zip(ridges[s_], (-1, -1, 1, 1)))
    free_ = z_back - z_pad - MAG_BLOCK["t"]
    if MAG_RIM_H - free_ < 0.2:
        raise SystemExit(f"a block whose glue failed rises {free_:.2f} mm to the board, its rib is {MAG_RIM_H}: it could climb out")
    inside = rr_prism(*outline(b, GAP + 0.3)[:4], outline(b, GAP + 0.3)[4], z_floor_in - 1, z_back)     # up to just inside the walls
    for s_, g_ in grooves.items():
        # the blocks' pockets: a low rib round the row, webs between them
        bx = [q for m_ in blocks[s_] for q in (m_["x"] - m_["w"] / 2 - MAG_HOLE, m_["x"] + m_["w"] / 2 + MAG_HOLE)]
        by = [(m_["y"] - m_["l"] / 2 - MAG_HOLE, m_["y"] + m_["l"] / 2 + MAG_HOLE) for m_ in blocks[s_]]
        x0_, x1_ = min(bx), max(bx)
        webs = [b_[0] - a_[1] for a_, b_ in zip(by, by[1:])]
        if min(webs) < PRINT_MIN_WALL - 1e-9:
            raise SystemExit(f"the webs between the blocks' pockets are {min(webs):.2f} mm")
        rib = (x0_ - (MAG_RIM_T if s_ == "E" else 3.0), by[0][0] - MAG_RIM_T, x1_ + (MAG_RIM_T if s_ == "W" else 3.0), by[-1][1] + MAG_RIM_T)
        # the back over the groove, as thick as MAG_SKIN everywhere: its top runs past the groove and under the rib, then falls at 45 deg
        past_ = MAG_SKIN * (math.sqrt(2) - 1)
        rise_ = z_pad - z_floor_in
        foot_ = (min(g_[0] - past_, rib[0]) - rise_, min(g_[1] - past_, rib[1]) - rise_, max(g_[2] + past_, rib[2]) + rise_, max(g_[3] + past_, rib[3]) + rise_)
        south_ = H if air_notch is None or s_ == "E" else air_notch[1]     # the airgap notch cuts the slope's foot off
        if south_ < foot_[3] - rise_:
            raise SystemExit(f"the back's rise over the west groove (to y {foot_[3]:.2f}) runs {foot_[3] - south_:.2f} mm into the airgap notch")
        shell += frustum(foot_[0], foot_[1], foot_[2], foot_[3], z_floor_in - 0.01, z_pad, -1) & inside & box(-20, -20, W + 20, south_, z_floor_in - 1, z_back)
        ribs_ = box(*rib, z_pad - 0.01, z_pad + MAG_RIM_H) & inside
        for e in near:      # open under a part too tall for it: the touch connector, over the north-east corner
            if overlaps(e, rib, 0.2) and z_back - z_pad - MAG_RIM_H - e[5] < MAG_PART_CLR:
                ribs_ -= box(e[1] - 0.2, e[2] - 0.2, e[3] + 0.2, e[4] + 0.2, z_pad, z_back)
                report.append(f"the {'east' if s_ == 'E' else 'west'} blocks' rib is open under {e[0]} (to x {e[3] + 0.2:.2f}, y {e[4] + 0.2:.2f})")
        shell += ribs_
        for y0_, y1_ in by:
            shell -= box(x0_, y0_, x1_, y1_, z_pad, z_back)
        shell -= rr_prism(*g_, RIDGE_R + RIDGE_CLR, z_floor_out - 1, z_ridge)
        # what stands on the board over them
        for e in near:
            if overlaps(e, foot_, 0.0) and z_back - z_pad - e[5] < 2 * MAG_PART_CLR:
                raise SystemExit(f"the back's rise under the {s_} magnets comes {z_back - z_pad - e[5]:.2f} mm from {e[0]}")
        for m_ in blocks[s_]:
            r_, z_ = (m_["x"] - m_["w"] / 2, m_["y"] - m_["l"] / 2, m_["x"] + m_["w"] / 2, m_["y"] + m_["l"] / 2), z_pad + MAG_GLUE + m_["t"]
            for e in near:
                gap_ = z_back - z_ - e[5]
                if overlaps(e, r_, 0.15) and gap_ < MAG_PART_CLR - 1e-9:
                    raise SystemExit(f"a block at {m_['x']:.2f}, {m_['y']:.2f} comes {gap_:.2f} mm from {e[0]} ({e[5]:.2f} mm tall)")
        lane = (tx0, tx0 + tw_)
        if rib[0] < lane[1] - 1e-3 and rib[2] > lane[0] + 1e-3:
            raise SystemExit(f"the {s_} blocks' rib (x {rib[0]:.2f}-{rib[2]:.2f}) stands in the touch tail's lane (x {lane[0]:.2f}-{lane[1]:.2f})")
        if foot_[0] < lane[1] and foot_[2] > lane[0]:
            if rise_ > TAIL_STEP:
                raise SystemExit(f"the back rises {rise_:.2f} mm into the touch tail's lane, over {TAIL_STEP}")
            report.append(f"the back's rise under the {'east' if s_ == 'E' else 'west'} magnets reaches {lane[1] - foot_[0]:.2f} mm into the touch tail's lane, {rise_:.2f} mm high at 45 deg")

    # ── the pack's tray (print part): walls round the cells and a roof on the device's side. The pack board goes in
    # from below, up against the roof. The bottom is closed by the cover, a door on rails.
    z_door_in = z_pack - COVER_CELL_CLR          # the door's inner face
    z_tray = z_door_in - COVER_T                 # the tray's bottom and the door's outer face
    pack_body = rr_prism(*pack_o, PACK_R, z_tray, z_rim)
    pack_body = fillet(pack_body.edges().group_by(Axis.Z)[0], PACK_FILLET)
    flank = COVER_T - COVER_LAND                 # the dovetail's reach past the door's foot

    def door_section(grow):
        """The door's section across the slide (model Y, Z), grown by `grow` on its flanks and its inner face."""
        y0, y1 = cav[1] - COVER_EDGE - grow, cav[3] + COVER_EDGE + grow
        zt = z_door_in + grow
        return Polygon((-y0, z_tray - 1), (-y0, z_tray + COVER_LAND), (-(y0 - flank), z_tray + COVER_T), (-(y0 - flank), zt),
                       (-(y1 + flank), zt), (-(y1 + flank), z_tray + COVER_T), (-y1, z_tray + COVER_LAND), (-y1, z_tray - 1), align=None)

    def along_x(section, x0, x1):
        """A YZ section swept from x0 to x1 (both ways from the middle: see the channel)."""
        return Pos((x0 + x1) / 2, 0, 0) * extrude(Plane.YZ * section, amount=(x1 - x0) / 2, both=True)

    head_x = cav[2] + COVER_FIT                  # the head starts here, under the east wall
    cover = along_x(door_section(0.0), cav[0] + COVER_FIT, head_x + 0.01)
    cover += box(head_x, pack_o[1] - 1, pack_o[2] + 1, pack_o[3] + 1, z_tray - 1, z_door_in)
    cover &= pack_body
    # its outer edges along the slide and its leading edge: the first layers on a plate print wide
    f_ = COVER_FOOT
    for ys_, sgn in ((cav[1] - COVER_EDGE, -1), (cav[3] + COVER_EDGE, 1)):
        cover -= along_x(Polygon((-ys_, z_tray - 0.01), (-ys_, z_tray + f_), (-(ys_ - sgn * f_), z_tray - 0.01), align=None),
                         cav[0], head_x)
    cover -= Pos(0, -(cav[1] + cav[3]) / 2, 0) * extrude(
        Plane.XZ * Polygon((cav[0] + COVER_FIT - 0.01, z_tray - 0.01), (cav[0] + COVER_FIT + f_, z_tray - 0.01),
                           (cav[0] + COVER_FIT - 0.01, z_tray + f_), align=None), amount=(cav[3] - cav[1]) / 2 + COVER_T + 1, both=True)
    # the snap: a bump on the inner face, between the cells, its holding face just inside the east wall
    sh, sw, s_in, s_hold, s_foot = COVER_SNAP
    xb = cav[2] + s_foot                         # the holding face's foot, with the door home
    past = COVER_FIT / math.tan(math.radians(s_hold)) - s_foot
    if past < 0.2:
        raise SystemExit(f"the cover's bump passes the east wall by {past:.2f} mm with the door home: a print that grows that much never snaps")
    run_hold, run_in = sh / math.tan(math.radians(s_hold)), sh / math.tan(math.radians(s_in))
    bump = Polygon((xb, z_door_in - 0.01), (xb - run_hold, z_door_in + sh), (xb - run_hold - 0.3, z_door_in + sh),
                   (xb - run_hold - 0.3 - run_in, z_door_in - 0.01), align=None)
    y_mid = (cell_ys[0] + cell_ys[1]) / 2
    cover += Pos(0, -y_mid, 0) * extrude(Plane.XZ * bump, amount=sw / 2, both=True)
    # the bump under a can would press on the cell: it sits in the valley between them
    for y_ in cell_ys:
        d_ = abs(y_ - y_mid) - sw / 2
        can = z_cell - math.sqrt((CELL_D / 2) ** 2 - d_ ** 2) if d_ < CELL_D / 2 else math.inf
        if can - (z_door_in + sh) < COVER_CELL_CLR:
            raise SystemExit(f"the cover's bump comes {can - (z_door_in + sh):.2f} mm from a cell's can")
    # the grip: grooves in the outer face at the head's end, the steep wall on the east (the way out), its root
    # cut at 45 deg (no sharp inside corner in a 1.2 mm door), a ramp to the face on the west
    gn, gp, gl, gd, gw, g0 = COVER_GRIP
    if COVER_T - gd < 0.6 or gl / 2 > (cav[3] - cav[1]) / 2 - 2 or gw > gp - 0.4:
        raise SystemExit(f"the cover's grip: {COVER_T - gd:.2f} mm of door left under a groove, {gl} mm long, {gp - gw:.2f} mm of face between two")
    for i_ in range(gn):
        xe = pack_o[2] - g0 - i_ * gp
        cover -= Pos(0, -y_mid, 0) * extrude(
            Plane.XZ * Polygon((xe, z_tray - 0.01), (xe, z_tray + gd - 0.15), (xe - 0.15, z_tray + gd), (xe - 0.45, z_tray + gd),
                               (xe - gw, z_tray - 0.01), align=None), amount=gl / 2, both=True)

    bay = (cav[0], cav[1] - PACK_BAY, cav[2], cav[3] + PACK_BAY)      # over the door
    tray = pack_body - box(*cav, z_tray - 1, z_pcb_top) - box(*bay, z_door_in, z_pcb_top)
    tray -= along_x(door_section(COVER_FIT), cav[0], cav[2] + 0.01)
    tray -= box(cav[2], pack_o[1] - 1, pack_o[2] + 1, pack_o[3] + 1, z_tray - 1, z_door_in + COVER_FIT)   # the head's place
    way_in = COVER_EDGE + COVER_FIT - PACK_BAY + PACK_PCB_CLR       # the pack board through the door's opening, each side
    if way_in < PACK_PCB_CLR - 1e-9:
        raise SystemExit(f"the pack board has {way_in:.2f} mm a side to pass the cover's rails")
    # the roof: a ridge over each row of discs, the discs' round pockets from below, the male's window
    for s_, r_ in ridges.items():
        ridge = rr_prism(*r_, RIDGE_R, z_pcb_top + 0.2, z_ridge)
        tray += fillet(ridge.edges().group_by(Axis.Z)[-1], RIDGE_LEAD)
    for s_, r_ in ridges.items():
        x_, hr = disc_x[s_], dr + MAG_DISC_HOLE
        # the pockets as one sketch, up to the roof beside the ridge as well (thinner than a disc there: open). Neighbours open
        # into each other: no knife edge between them
        sk = Pos(x_, -(disc_ys[0] + disc_ys[-1]) / 2) * Rectangle(2.4, disc_ys[-1] - disc_ys[0])
        for y_ in disc_ys:
            sk += Pos(x_, -y_) * Circle(hr)
        under_ridge = Pos((r_[0] + r_[2]) / 2, -(r_[1] + r_[3]) / 2) * Rectangle(r_[2] - r_[0], r_[3] - r_[1])
        for sk_, top_ in ((sk, z_roof), (sk - under_ridge, z_rim + 0.5)):
            before = tray.volume
            tool = Pos(0, 0, z_pcb_top - 0.2) * extrude(sk_, amount=top_ - z_pcb_top + 0.2)
            want = (tray & tool).volume
            tray -= tool
            if want < 0.5 or abs(before - tray.volume - want) > 0.02 * want:     # the CAD kernel can fail without a word
                raise SystemExit(f"the {s_} discs' pockets: {before - tray.volume:.2f} mm3 cut, {want:.2f} expected")
    male_top = rr_prism(*male_win, rw, z_pcb_top - 0.01, z_rim + 1)
    tray -= male_top + box(tab_win[0], tab_win[1], tab_win[2], ym, z_pcb_top - 0.01, z_rim + 1)
    if male_win[0] - (disc_x["W"] + dr + MAG_DISC_HOLE) < PRINT_MIN_WALL or (disc_x["E"] - dr - MAG_DISC_HOLE) - male_win[2] < PRINT_MIN_WALL:
        raise SystemExit("the tray's roof is too narrow between the magnets and the male's window")
    if len(tray.solids()) != 1 or len(shell.solids()) != 1:
        raise SystemExit(f"loose pieces: the tray is {len(tray.solids())} solids, the shell {len(shell.solids())}")

    # The way on and off: straight, and tipped about either long edge (how a hand takes it off), nothing touches.
    male_solid = rr_prism(*male, (male[3] - male[1]) / 2 - 0.01, z_pcb_top, z_body) + box(tab[0], tab[1], tab[2], male[1] + 0.5, z_pcb_top, z_tab)
    hr_ = (CONN_DEV["len"] / 2, CONN_DEV["wid"] / 2)
    receptacle = rr_prism(cx - hr_[0], cy - hr_[1], cx + hr_[0], cy + hr_[1], hr_[1] - 0.01, z_back - CONN_DEV["face"], z_back)
    moving, still = tray + male_solid, shell + receptacle
    for off_z in (0.0, 0.3, 0.8, 2.0):
        v_ = ((Pos(0, 0, -off_z) * moving) & still).volume
        if v_ > 0.02:
            raise SystemExit(f"the pack, {off_z} mm off its seat, meets the device ({v_:.3f} mm3)")
    for edge_, y_, sgn in (("south", pack_o[3], -1), ("north", pack_o[1], 1)):
        for deg in (0.5, 1.0, 2.0, 4.0):
            hinge = Pos(0, -y_, z_rim) * Rot(sgn * deg, 0, 0) * Pos(0, y_, -z_rim)
            tipped = hinge * moving
            if tipped.bounding_box().min.Z > moving.bounding_box().min.Z - 0.01:
                raise SystemExit("the tip check turns the pack into the device")
            v_ = (tipped & still).volume
            if v_ > 0.02:
                raise SystemExit(f"the pack, tipped {deg} deg about its {edge_} edge, meets the device ({v_:.3f} mm3)")
    # turned half round it cannot seat: the male stands in the back
    mid_ = ((pack_o[0] + pack_o[2]) / 2, (pack_o[1] + pack_o[3]) / 2)
    turned_ = Pos(mid_[0], -mid_[1], 0) * Rot(0, 0, 180) * Pos(-mid_[0], mid_[1], 0) * male_solid
    blocked = (turned_ & shell).volume
    if blocked < 20:
        raise SystemExit(f"a pack turned half round meets only {blocked:.1f} mm3 of the back: its pins could reach the board")

    # every magnet, the pack's board and the male really have their room, and the skins between the magnets are there
    for s_ in "WE":
        for m_ in discs[s_]:
            z_ = z_pcb_top + MAG_GLUE + m_["t"] / 2
            if (tray & Pos(m_["x"], -m_["y"], z_) * Cylinder(m_["d"] / 2 + MAG_DISC_HOLE - 0.02, m_["t"])).volume > 0.01:
                raise SystemExit(f"the disc at {m_['x']:.2f}, {m_['y']:.2f} has no room in the tray")
        for m_ in blocks[s_]:
            r_ = (m_["x"] - m_["w"] / 2, m_["y"] - m_["l"] / 2, m_["x"] + m_["w"] / 2, m_["y"] + m_["l"] / 2)
            if (shell & box(*r_, z_pad + 0.01, z_back)).volume > 0.01:
                raise SystemExit(f"the block at {m_['x']:.2f}, {m_['y']:.2f} has no room in the back")
            skin = (shell & box(*r_, z_ridge, z_pad)).volume / (m_["w"] * m_["l"] * MAG_SKIN)
            roof = (tray & box(*ridges[s_], z_roof, z_ridge)).volume / ((ridges[s_][2] - ridges[s_][0]) * (ridges[s_][3] - ridges[s_][1]) * (z_ridge - z_roof))
            if not (0.97 < skin < 1.001 and 0.93 < roof < 1.001):
                raise SystemExit(f"the plastic between the {s_} magnets: {skin:.2f} of the back's, {roof:.2f} of the ridge's volume")
    if (tray & (rr_prism(*pcb, 1.0, z_pcb_bot, z_pcb_top - 0.01) + male_solid)).volume > 0.01:
        raise SystemExit("the pack's board or its connector runs into the tray")

    # what holds it, from these very numbers
    density = {"resin": 1.18e-3, "fr4": 1.9e-3, "magnet": 7.5e-3}
    mass = ((tray.volume + cover.volume) * density["resin"] + (pcb[2] - pcb[0]) * (pcb[3] - pcb[1]) * PACK_PCB_T * density["fr4"]
            + 6 * math.pi * dr ** 2 * MAG_DISC["t"] * density["magnet"] + PACK_PARTS_G + 2 * CELL_G)
    seat_ = (min(r_[0] for r_ in ridges.values()), min(r_[1] for r_ in ridges.values()), max(r_[2] for r_ in ridges.values()), max(r_[3] for r_ in ridges.values()))
    hold_in = {"gap": round(z_pad - z_pcb_top - MAG_GLUE - MAG_DISC["t"], 3), "pack": discs, "device": blocks, "packGrade": MAG_DISC["grade"], "deviceGrade": MAG_BLOCK["grade"],
               "pins": [cx, cy], "seat": list(seat_), "rim": [pack_o[0] + 1, pack_o[1] + 0.5, pack_o[2] - 1, pack_o[3] - 0.5], "drop": RIM_DROP, "reach": round(z_ridge - z_tray, 3), "mass": round(mass, 1), "com": [(cav[0] + cav[2]) / 2, (cell_ys[0] + cell_ys[1]) / 2], "middle": list(mid_)}
    hold = packHold.check(hold_in)
    report.append(packHold.line(hold))
    report.append(f"the pack's magnets: discs {MAG_DISC['d']:.0f} x {MAG_DISC['t']:.0f} mm at x {disc_x['W']:.2f} / {disc_x['E']:.2f}, y {', '.join(f'{y_:.2f}' for y_ in disc_ys)}; "
                  f"blocks {MAG_BLOCK['l']:.0f} x {MAG_BLOCK['w']:.0f} x {MAG_BLOCK['t']} at x {blocks['W'][0]['x']:.2f} / {blocks['E'][0]['x']:.2f}; {MAG_SKIN} mm of roof and {MAG_SKIN} of back between them; "
                  f"the tray's roof {z_rim - z_pcb_top:.2f} mm, its ridges {z_ridge - z_rim:.2f} proud; the pack weighs {mass:.0f} g with two NiMH cells")
    clash = (tray & shell).volume
    if clash > 0.01:
        raise SystemExit(f"the pack's tray runs {clash:.1f} mm3 into the back: it cannot reach its seat")
    # The door home: only its bump is inside the tray (it snaps); slid out by the bump's length it is free,
    # so it slides in from the east with nothing but the snap in its way.
    snap_v = sw * sh * (0.3 + (run_hold + run_in) / 2)
    home = (tray & cover).volume
    if home > 0.25 * snap_v:
        raise SystemExit(f"the cover overlaps the tray by {home:.2f} mm3 when home (its bump is {snap_v:.2f})")
    for dx_ in (2.5, 10.0, 30.0):
        v_ = (tray & (Pos(dx_, 0, 0) * (cover - box(xb - 3, y_mid - sw, xb + 1, y_mid + sw, z_door_in - 0.005, z_door_in + sh + 1)))).volume
        if v_ > 0.001:
            raise SystemExit(f"the cover, {dx_} mm out, meets the tray ({v_:.3f} mm3): it cannot slide")
    lip = PACK_WALL - COVER_EDGE - COVER_FIT - PACK_FILLET     # the rail's flat foot on the tray's bottom face
    wall_at_rail = PACK_WALL - COVER_EDGE - flank - COVER_FIT
    if min(lip, wall_at_rail) < PRINT_MIN_WALL - 1e-9:
        raise SystemExit(f"the cover's rail leaves {lip:.2f} mm of foot / {wall_at_rail:.2f} mm of wall, under {PRINT_MIN_WALL}")
    # how wide a cone the pack leaves the camera, at the cells' lowest line and at the cover's face
    cone = min(2 * math.degrees(math.atan((pack_n + r_ - lens[1] - LENS_R) / (z_lens - z_))) for r_, z_ in ((0.0, z_tray + PACK_FILLET), (PACK_FILLET, z_tray)))
    if cone < CAM_CONE:
        report.append(f"NOTE the pack leaves the camera a {cone:.1f} deg cone, under the {CAM_CONE:.0f} deg of its picture's long side")
    report.append(f"the pack's cover: a {COVER_T} mm door {COVER_CELL_CLR} mm under the cells, on 45 deg dovetail rails "
                  f"({flank:.1f} mm of hold each side, {COVER_FIT} mm clear) in the tray's long walls; slides in from the east, "
                  f"a {sh} x {sw:.0f} mm bump snaps {sh - COVER_FIT:.2f} mm behind the east wall, {gn} grip grooves {gd} mm deep in its outer face; the tray {COVER_T + COVER_CELL_CLR:.1f} mm "
                  f"taller for it, its north edge outside a {cone:.0f} deg cone from the lens's rim")

    report.append(f"the pack {pack_o[2] - pack_o[0]:.1f} x {pack_o[3] - pack_o[1]:.1f} x {z_ridge - z_tray:.2f} mm with its cover, "
                  f"y {pack_o[1]:.1f}-{pack_o[3]:.1f} (placed by the receptacle): "
                  f"{z_top - z_tray:.2f} mm with the device")
    report.append(f"the pack's board {pcb[2] - pcb[0]:.1f} x {pcb[3] - pcb[1]:.1f} x {PACK_PCB_T} mm, glued under the tray's roof; "
                  f"cells at y {cell_ys[0]:.2f} and {cell_ys[1]:.2f} ({cell_pitch:.2f} apart, the arms {ARM_GAP:.1f} mm apart); "
                  f"the male's joints {joint_gap:.2f} mm under the south cell's can")
    report.append(f"contacts: receptacle {CONN_DEV['part']} on the device board at {cx:.2f}, {cy:.2f}; male "
                  f"{CONN_PACK['part']} on the pack (tab north), {FACE_GAP} mm between their faces, "
                  f"its tab {z_back - z_tab:.2f} mm off the board, pins at {PIN_MATED:.2f} mm (working {CONN_PACK['work']}), "
                  f"at most {off:.2f} mm off the contacts' centres; "
                  "contacts " + ", ".join(f"{n_} {x:.2f}" for n_, x, _ in contacts) + " (x)")

    # ── bezel ──
    bezel = rr_prism(*front_o[:4], front_o[4], z_split, z_draft) + rr_prism_drafted(*front_o[:4], front_o[4], z_draft, z_top, draft_front)
    if FRONT_SOUTH_OUT:
        report.append(f"print variant: the bezel's south wall {FRONT_SOUTH_OUT} mm further south (the slot round the rim that much longer)")
    bezel = fillet(bezel.edges().group_by(Axis.Z)[-1], FRONT_FILLET)
    bezel_seam = fillet(bezel.edges().group_by(Axis.Z)[0], SEAM_R)     # the seam's edge: cut against at the end, as the shell's
    bezel -= rr_prism(*in_o[:4], in_o[4], z_split - 1, z_lip)
    bezel -= rr_prism(*skirt_f[:4], skirt_f[4], z_split - 1, z_split + SLOT_H)
    z_ceil = z_split + SLOT_H    # the skirt's root: the fillet up into its corner
    bezel += (rr_prism(*skirt_f[:4], skirt_f[4], z_ceil - SKIRT_ROOT, z_ceil + 0.01)
              - rr_prism_drafted(*skirt_f[:4], skirt_f[4], z_ceil - SKIRT_ROOT, z_ceil + 0.01, 45))
    # One window: the viewing area, and on south over the glass's bottom border (below), its four
    # corners WIN_R; its rim in the front face rounded while the bezel is still a plain frame.
    win_cut = rr_prism(win[0], win[1], win[2], panel[3] + SCREEN_CLR, WIN_R, z_lip - 1, z_top + 1)
    bezel -= win_cut
    win_side = win_cut.faces()
    bezel = soften(bezel, lambda e: level(e, z_top)
                   and min(f.distance_to(e.position_at(0.5)) for f in win_side) < 2e-3, HOLE_R, "display window: its rim in the front face", report)
    # South of the viewing area the front is open (owner, 2026-11-23: the 0.8 mm lip over the
    # glass's bottom border broke off): the window runs on to the glass's south edge. The
    # ribbons' windows stay closed at the front (owner, 2026-11-24): the chin's skin covers
    # their folds; the glass's south corners still stop it.
    # (that run is part of the window's one outline above)
    # Solid where the screen is not: fills along the screen's edges locate it, the chin
    # is solid down to the board, with windows where the display ribbons
    # drop through the board's slots and a pocket over each front part.
    open_ = box(*glass, z_split - 1, z_lip + 0.01)
    for sx0, sy0, sx1, sy1 in b["slots"]:
        open_ += box(sx0 - RIBBON_CLR, glass[3] - 0.01, sx1 + RIBBON_CLR, sy1 + RIBBON_CLR, z_split - 1, z_lip + 0.01)
    z_fill = z_split + BOARD_CLR
    bezel += rr_prism(*in_o[:4], in_o[4], z_fill, z_lip + 0.01) - open_
    bezel -= (rr_prism(*in_o[:4], in_o[4], z_split - 1, z_ceil)
              - rr_prism(*fill_o[:4], fill_o[4], z_split - 2, z_ceil + 1))
    # Beside the rim's slot the fill is a strip between the slot and the screen: where the
    # screen's square corners meet the slot's rounded ones it thins under PRINT_MIN_WALL, and
    # those slivers go (the strips either side still locate the screen).
    holes = [glass] + [(sx0 - RIBBON_CLR, glass[3] - 0.01, sx1 + RIBBON_CLR, sy1 + RIBBON_CLR) for sx0, sy0, sx1, sy1 in b["slots"]]
    thin_fill = slivers(fill_o, holes, PRINT_MIN_WALL)
    if thin_fill.area > 1e-6:
        bezel -= Pos(0, 0, z_split - 1) * extrude(thin_fill, amount=SLOT_H + 1)
        report.append(f"the screen's fill: {thin_fill.area:.2f} mm2 of slivers under {PRINT_MIN_WALL} mm dropped beside the rim's slot")
    joy = b["fps"].get(JOY_REF)
    joy_box = None
    if joy is not None:
        if joy["layer"] != "F.Cu":
            raise SystemExit(f"{JOY_REF}: the joystick must be on the board's front face")
        h = JOY_BODY / 2 + JOY_CLR
        joy_box = (joy["x"] - h, joy["y"] - h, joy["x"] + h, joy["y"] + h)
        if JOY_HOUSING_H + JOY_CLR >= z_top - 0.8:
            raise SystemExit("no room for the joystick's housing under the bezel's front skin")
        bezel -= box(*joy_box, z_split - 1, JOY_HOUSING_H + JOY_CLR)
        bezel -= Pos(joy["x"], -joy["y"], (z_split + z_top) / 2 + 0.5) * Cylinder(JOY_HOLE_D / 2, z_top - z_split + 2)
        if JOY_HOLE_D != joycap.HOLE_D or JOY_H != joycap.STEM_TOP:
            raise SystemExit("joycap.py's hole and stem must match JOY_HOLE_D and JOY_H")
        bezel -= joycap.bezel_well(joy["x"], joy["y"], z_top)
        joy_cap = joycap.joystick_cap(joy["x"], joy["y"], z_top)
        report += joycap.cap_report(z_top)
        report.append(f"joystick at {joy['x']:.1f}, {joy['y']:.1f}: pocket {2 * h:.1f} mm square, a {JOY_HOLE_D} mm hole; "
                      f"its stem stops {z_top - JOY_H:.2f} mm under the front face, under the printed cap")
    front = sorted(ref for ref, f in b["fps"].items()
                   if f["layer"] == "F.Cu" and not f["dnp"] and ref != JOY_REF
                   and not f["lib"].startswith(("TestPoint", "MountingHole")))
    keepouts, chin_h = [], 0.0   # each front part's fab outline plus FRONT_CLR; the tallest part
    for ref in front:
        if ref in parts:
            h = parts[ref][:, 2].max() - T      # parts' z is 0 at the board's back face
        elif ref in UNMODELLED_MAX_H:
            h = UNMODELLED_MAX_H[ref]
        else:
            raise SystemExit(f"front part {ref} has no 3D model and no height bound")
        fw = fab_world(b["fps"][ref])
        if fw.size == 0:
            raise SystemExit(f"front part {ref} has no fab outline to size the chin's pocket from")
        x0, y0 = fw.min(0)[:2]
        x1, y1 = fw.max(0)[:2]
        keepouts.append((x0 - FRONT_CLR, y0 - FRONT_CLR, x1 + FRONT_CLR, y1 + FRONT_CLR))
        chin_h = max(chin_h, h)
    if front:
        # One pocket over the whole chin (owner, 2026-10-26: not one per part), from the
        # northmost part to the south wall, as deep as the tallest part plus FRONT_CLR;
        # the screw boss stays solid through it.
        depth = chin_h + FRONT_CLR
        if depth > z_top - FRONT_SKIN:
            raise SystemExit(f"the chin's tallest front part ({chin_h:.2f} mm) leaves under {FRONT_SKIN} mm of bezel over it")
        # The pocket starts at the northmost part, in three columns: west of the ribbons'
        # window, under it, east of it. With the screen PANEL_SOUTH further south the parts on
        # the west bridge start beside the glass's corner, those east of the window 4 mm south
        # of it: what the east column leaves between the screen's pocket and the chin's is the
        # glass's south stop (the north fill is its other one).
        kos = keepouts + ([joy_box] if joy_box else [])
        clash = [ref for ref, k in zip(front, keepouts) if k[0] + FRONT_CLR < panel[2] and k[2] - FRONT_CLR > panel[0]
                 and k[1] < panel[3]]
        if clash:
            raise SystemExit(f"the screen, {PANEL_SOUTH} mm south, comes within {FRONT_CLR} mm of {', '.join(clash)} on the front")
        rx0 = min(sx0 for sx0, _, _, _ in b["slots"]) - RIBBON_CLR
        rx1 = max(sx1 for _, _, sx1, _ in b["slots"]) + RIBBON_CLR
        cols = []
        for xa, xb in ((in_o[0] - 1, rx0), (rx0, rx1), (rx1, in_o[2] + 1)):
            ys_ = [k[1] for k in kos if k[0] < xb and k[2] > xa]
            if ys_:
                cols.append([xa, xb, min(ys_)])
        for c in cols:      # columns that start within 1 mm of each other start together: no step between them
            near_ = [o[2] for o in cols if abs(o[2] - c[2]) < 1.0]
            c[2] = min(near_)
        north = min(c[2] for c in cols)
        stops = [(c[2] - glass[3], "west" if c[1] <= rx0 else "east") for c in cols if c[1] <= rx0 or c[0] >= rx1]
        stop = max(stops, default=(0.0, ""))
        if stop[0] < 2.0:
            raise SystemExit(f"the chin's pocket leaves the glass no south stop ({stop[0]:.2f} mm of fill at best)")
        chin = lambda z0, z1: sum((box(xa, yn, xb, in_o[3] + 1, z0, z1) for xa, xb, yn in cols[1:]),
                                  box(cols[0][0], cols[0][2], cols[0][1], in_o[3] + 1, z0, z1))
        bezel -= rr_prism(*in_o[:4], in_o[4], z_split - 1, depth) & chin(z_split - 2, depth + 1)
        # Between the ribbons' window and the chin's pocket a wall under PRINT_MIN_WALL is a skin
        # (0.19 mm across the whole width): it shows as a sliver on the print and fails a print
        # service's thickness check (owner, 2026-12-11, JLC). It locates nothing (the glass's
        # south stop is the east column's fill), so the two openings join under the pocket's ceiling.
        skin = 0.0
        for sx0, sy0, sx1, sy1 in b["slots"]:
            ys = sy1 + RIBBON_CLR
            for xa, xb, yn in cols:
                lo_, hi_ = max(xa, sx0 - RIBBON_CLR), min(xb, sx1 + RIBBON_CLR)
                if hi_ > lo_ and 0 < yn - ys < PRINT_MIN_WALL:
                    bezel -= box(lo_, ys - 0.01, hi_, yn + 0.01, z_split - 1, depth)
                    skin = max(skin, yn - ys)
        if skin:
            report.append(f"the {skin:.2f} mm skin between the ribbons' window and the chin's pocket removed")
        for sx0, sy0, sx1, sy1 in b["slots"]:
            step, leg = sy1 + RIBBON_CLR, z_lip - depth
            if step - leg - panel[3] < STRIP_CHAMFER_GLASS:
                raise SystemExit(f"the chamfer under the strip south of the glass comes within {step - leg - panel[3]:.2f} mm of the glass")
            bezel += extrude(Plane.YZ.offset(sx0 - RIBBON_CLR) * make_face(Polyline(
                (-step, depth), (-step, z_lip), (-step + leg, z_lip), close=True)), amount=sx1 - sx0 + 2 * RIBBON_CLR)
            report.append(f"the strip south of the glass: {step - glass[3]:.2f} mm free, {LIP} thick; a {leg:.2f} mm chamfer in "
                          f"its corner with the chin, {step - leg - panel[3]:.2f} mm from the glass")
        # its ceiling meets the walls in a 45 deg chamfer, cut back over every part's keep-out
        c_ = POCKET_CHAMFER
        ring = ((rr_prism(*in_o[:4], in_o[4], depth - c_, depth + 0.01)
                 - rr_prism_drafted(*in_o[:4], in_o[4], depth - c_, depth + 0.01, 45))
                & chin(depth - c_ - 1, depth + 1))
        for x0, y0, x1, y1 in kos:
            ring -= box(x0, y0, x1, y1, depth - c_ - 1, depth + 1)
        bezel += ring
        report.append(f"the glass's south stop: {stop[0]:.2f} mm of fill on the {stop[1]} side "
                      f"(its corner on the other side ends {min(s_[0] for s_ in stops):.2f} mm from the chin's pocket)")
        for hx, hy in screw_holes:
            if not any(xa <= hx < xb and hy >= yn for xa, xb, yn in cols):
                continue
            hit = [ref for ref, (x0, y0, x1, y1) in zip(front, keepouts)
                   if math.hypot(max(x0 - hx, 0, hx - x1), max(y0 - hy, 0, hy - y1)) < BOSS_R]
            if hit:
                raise SystemExit(f"screw boss at {hx}, {hy} (r {BOSS_R}) runs into {', '.join(hit)}")
            bezel += Pos(hx, -hy, (z_fill + depth) / 2) * Cylinder(BOSS_R, depth - z_fill)
        report.append(f"one pocket under the bezel's chin, {depth:.2f} deep ({depth - chin_h:.2f} over the tallest part), "
                      f"{z_top - depth:.2f} mm of bezel over it, from y {north:.1f} to the south wall, "
                      f"a boss round the screw; it covers {', '.join(front)}")

    # The screw: the longest stock M2 whose pilot, PILOT_PAST_TIP over its tip, leaves FRONT_SKIN of bezel.
    seat = z_floor_out + CB_DEPTH
    fits = [L for L in SCREW_LENGTHS if seat + L + PILOT_PAST_TIP <= z_top - FRONT_SKIN]
    if not fits:
        raise SystemExit("no stock M2 length fits between the counterbore and the front skin")
    screw = max(fits)
    thread = seat + screw - z_fill - PILOT_LEAD
    if thread < MIN_ENGAGE:
        raise SystemExit(f"M2x{screw}: only {thread:.2f} mm of thread in the bezel's bosses")
    # Screw bosses: the chin is solid from the board up to the front skin there; the pilot is
    # blind, and open along its side into the nearest pocket.
    pilot_top = seat + screw + PILOT_PAST_TIP
    for hx, hy in screw_holes:
        wall = min(math.hypot(max(o0 - hx, 0, hx - o1), max(p0 - hy, 0, hy - p1)) for o0, p0, o1, p1 in
                   [glass] + [(sx0 - RIBBON_CLR, glass[3], sx1 + RIBBON_CLR, sy1 + RIBBON_CLR)
                                    for sx0, sy0, sx1, sy1 in b["slots"]]) - PILOT_R
        bezel -= Pos(hx, -hy, (z_split - 0.01 + pilot_top) / 2) * Cylinder(PILOT_R, pilot_top - z_split + 0.01)
        bezel -= Pos(hx, -hy, z_fill + PILOT_LEAD / 2) * Cone(PILOT_R + PILOT_LEAD, PILOT_R, PILOT_LEAD)
        if wall < BOSS_MIN_WALL:
            # open to the screen's pocket: a slot from the pilot's axis to the pocket's nearest edge
            nx_ = min(max(hx, glass[0]), glass[2]) - hx
            ny_ = min(max(hy, glass[1]), glass[3]) - hy
            reach_ = math.hypot(nx_, ny_)
            if wall < -1e-6 or reach_ < 1e-6 or abs(reach_ - PILOT_R - wall) > 1e-6:
                raise SystemExit(f"screw boss at {hx}, {hy}: the pilot runs into an opening ({wall:.2f} mm)")
            slot = (Pos(hx, -hy, (z_split - 0.01 + z_lip) / 2) * Rot(0, 0, math.degrees(math.atan2(-ny_, nx_)))
                    * Pos((reach_ + 0.02) / 2, 0, 0) * Box(reach_ + 0.02, BOSS_SLOT, z_lip - z_split + 0.01))
            bezel -= slot
            open_deg = math.degrees(2 * math.asin(BOSS_SLOT / 2 / PILOT_R))
            edge = reach_ - math.sqrt(PILOT_R ** 2 - (BOSS_SLOT / 2) ** 2)
            report.append(f"screw boss at {hx}, {hy}: {wall:.2f} mm between the pilot and the screen's pocket, so it is open "
                          f"to the pocket in a {BOSS_SLOT} mm slot ({360 - open_deg:.0f} deg of thread left, "
                          f"{edge:.2f} mm of wall at the slot's edges); the thread passes "
                          f"{to_box(hx, hy, panel) - M2_SHANK_R:.2f} mm from the glass; "
                          f"the pilot's last {max(pilot_top - z_lip, 0):.2f} mm over the slot is blind")
        else:
            # open to the chin's pocket: a slot through the boss's wall toward the board's middle
            if not front or not any(xa <= hx < xb and hy >= yn for xa, xb, yn in cols):
                raise SystemExit(f"screw boss at {hx}, {hy}: no pocket beside its pilot to open it into")
            sx_ = 1 if hx < W / 2 else -1
            tip_ = (hx + sx_ * (BOSS_R + 0.5), hy)
            if not any(xa <= tip_[0] < xb and tip_[1] >= yn for xa, xb, yn in cols):
                raise SystemExit(f"screw boss at {hx}, {hy}: its vent slot would not reach the chin's pocket")
            bezel -= (Pos(hx, -hy, (z_split - 0.01 + depth) / 2) * Rot(0, 0, 0 if sx_ > 0 else 180)
                      * Pos((BOSS_R + 0.5) / 2, 0, 0) * Box(BOSS_R + 0.5, BOSS_SLOT, depth - z_split + 0.01))
            open_deg = math.degrees(2 * math.asin(BOSS_SLOT / 2 / PILOT_R))
            report.append(f"screw boss at {hx}, {hy}: open to the chin's pocket in a {BOSS_SLOT} mm slot through its "
                          f"{'east' if sx_ > 0 else 'west'} side ({360 - open_deg:.0f} deg of thread left); "
                          f"the pilot's last {max(pilot_top - depth, 0):.2f} mm over the slot is blind")

    report.append(f"screws: {len(screw_holes)}x M2x{screw} pan head from the back, {thread:.1f} mm of thread "
                  f"in the bezel (its tip {z_top - seat - screw:.2f} mm under the front face, in a blind {2 * PILOT_R} mm pilot, "
                  f"{z_top - pilot_top:.2f} mm of bezel over it, each open along its side, its mouth flared {PILOT_LEAD} mm); "
                  f"a locating pin at {len(pin_holes)} hole(s)")
    bezel_cuts = [(cut_, make) for _, _, cut_, make in openings if cut_.bounding_box().max.Z > z_split]
    for cut_, _ in bezel_cuts:
        bezel -= cut_
    if bezel_cuts:
        down = 4.0
        k_ = (z_draft - z_split + down) * math.tan(math.radians(draft_front)) - RIM_R / math.cos(math.radians(draft_front))
        core = rr_prism_drafted(front_o[0] - k_, front_o[1] - k_, front_o[2] + k_, front_o[3] + k_, front_o[4] + k_,
                                z_split - down, z_top - RIM_R, draft_front)
        core &= rr_prism(front_o[0] + RIM_R, front_o[1] + RIM_R, front_o[2] - RIM_R, front_o[3] - RIM_R, front_o[4] - RIM_R,
                         z_split - down - 1, z_top + 1)
        core = fillet(core.edges().group_by(Axis.Z)[-1], FRONT_FILLET - RIM_R)
        bezel &= skin_round(core, [make(RIM_R) for _, make in bezel_cuts], RIM_R, "bezel")

    big = outline(b, GAP + WALL + 3)
    shell -= rr_prism(*big[:4], big[4], z_split - SEAM_R - 0.05, z_split) - shell_seam
    bezel -= rr_prism(*big[:4], big[4], z_split, z_split + SEAM_R + 0.05) - bezel_seam
    report.append(f"the seam: both halves' outer edge at the parting line rounded {SEAM_R} mm")
    report.append(f"skirt root filleted {SKIRT_ROOT} mm; "
                  f"the chin pocket's ceiling chamfered {POCKET_CHAMFER} mm along its walls, clear of the parts")

    # ── checks that the geometry, not prose, has to satisfy ──
    if win[0] < panel[0] or win[2] > panel[2] or win[1] < panel[1] or win[3] > panel[3]:
        raise SystemExit("display window is larger than the glass")
    assert all(p_.is_valid for p_ in (shell, bezel, tray, cover, joy_cap)), "invalid solid"
    clash = (shell & bezel).volume
    if clash > 0.01:
        raise SystemExit(f"the shell and the bezel overlap by {clash:.3f} mm3 assembled")
    # nothing on the board's back stands in the shell: its rounded root and its standoffs' webs included
    for r_, x0, y0, x1, y1, h_ in near:
        v_ = (shell & box(x0, y0, x1, y1, z_back - h_, z_back - 0.01)).volume
        if v_ > 0.001:
            raise SystemExit(f"{r_} ({h_:.2f} mm tall) stands {v_:.3f} mm3 into the shell, at "
                             f"{(shell & box(x0, y0, x1, y1, z_back - h_, z_back - 0.01)).bounding_box()} (its box {x0:.2f}, {y0:.2f} - {x1:.2f}, {y1:.2f})")
    # The halves close straight down, CLOSE_OFF off centre in any direction, at every height.
    joint = box(-GAP - WALL - 1, -GAP - WALL - 1, W + GAP + WALL + 1, H + GAP + WALL + 1, z_split + 0.001, z_split + RIM_H + 0.5)
    rim_ = shell & joint
    for ox in (-CLOSE_OFF, 0, CLOSE_OFF):
        for oy in (-CLOSE_OFF, 0, CLOSE_OFF):
            for lift in (0.0, 0.4, 0.8, 1.2, RIM_H):
                v = (rim_ & (Pos(ox, oy, lift) * bezel)).volume
                if v > 0.001:
                    raise SystemExit(f"the front meets the back's rim ({v:.3f} mm3) {lift} mm above its seat, {ox}, {oy} mm off centre")
    # and an old back still goes in: its rim grown on every face
    g = OLD_GROWN
    old_o, old_i = outline(b, GAP + RIM_T + g), outline(b, GAP - g)
    z_old, z_cham = z_split + RIM_H + g, z_split + RIM_H + g - OLD_CHAMFER
    old_rim = rr_prism(*old_o[:4], old_o[4], z_split + 0.001, z_cham) + rr_prism_drafted(*old_o[:4], old_o[4], z_cham, z_old, 45)
    old_rim += (rr_prism(*old_o[:4], old_o[4], z_split + 0.001, z_old)
                & box(W / 2 - OLD_SQUARE / 2 - g, old_o[1] - 1, W / 2 + OLD_SQUARE / 2 + g, 1, z_split, z_old + 1))
    old_rim -= rr_prism(*old_i[:4], old_i[4], z_split - 1, z_old + 1)
    for ox in (-OLD_OFF, 0, OLD_OFF):
        for oy in (-OLD_OFF, 0, OLD_OFF):
            for lift in (0.0, 0.6, 1.2, RIM_H):
                v = (old_rim & (Pos(ox, oy, lift) * bezel)).volume
                if v > 0.001:
                    raise SystemExit(f"an old back's rim, {g} mm grown, meets the front ({v:.3f} mm3) {lift} mm above its seat, {ox}, {oy} mm off centre")
    report.append(f"the joint: a {RIM_T} x {RIM_H} mm rim, closed but for the openings, {RIM_CLR} mm of air outside it and {FILL_IN} inside; {sum(map(len, RIBS.values()))} ribs leave "
                  f"{RIM_CLR - RIB_OUT:.1f} mm; the front drops straight on up to {CLOSE_OFF} mm off centre; the skirt {skirt_top:.2f} mm; the rim {g} mm grown on every "
                  f"face, an old back's too, still goes in {OLD_OFF} mm off centre; the screws hold it shut")

    size = (out_o[2] - out_o[0], out_o[3] - out_o[1], z_top - z_floor_out)   # the device; the pack adds to it
    print_layout((("shell", shell), ("bezel", Rot(180, 0, 0) * bezel)), OUT / "halves")   # the case alone (resin plate)
    print_layout((("shell", shell), ("bezel", Rot(180, 0, 0) * bezel), ("joycap", Rot(180, 0, 0) * joy_cap)), OUT / "case")
    print_layout((("tray", Rot(180, 0, 0) * tray), ("cover", cover)), OUT / "battery-tray")
    for name, part in (("shell", shell), ("bezel", bezel), ("tray", tray), ("cover", cover), ("joycap", joy_cap)):
        export_step(part, str(OUT / f"{name}.step"))
        export_stl(part, str(OUT / f"{name}.stl"), tolerance=MESH_TOL, angular_tolerance=0.2)
        if name == "shell" and BACK_STRETCH:
            stretch_stl(OUT / "shell.stl", 1 + BACK_STRETCH / size[1], -H / 2)
            report.append(f"print variant: shell.stl (no other file) {BACK_STRETCH} mm longer, in proportion")
        glb = OUT / f"{name}.glb"
        export_gltf(part, str(glb), binary=True, linear_deflection=0.05, angular_deflection=0.3)
        gltf_json(glb, WEB / f"{name}.json")
        glb.unlink()

    with tempfile.TemporaryDirectory() as tmp:
        header, blob = board_model(BOARD, Path(tmp), b)
    header["bin"] = base64.b64encode(blob).decode()
    (WEB / "board.json").write_text(json.dumps(header, separators=(",", ":")), encoding="utf-8")
    hw, hw_blob = pack_hardware(clip_prims, T, clip_cy, cell_cx, cell_ys, (cx, cy), z_pcb_bot, z_back, pcb, (male, tab, pins, [(cx + sg_ * CONN_PACK["magnet_pitch"] / 2, cy) for sg_ in (-1, 1)]), [m_ for s_ in "WE" for m_ in discs[s_]])
    hw["bin"] = base64.b64encode(hw_blob).decode()
    (WEB / "pack.json").write_text(json.dumps(hw, separators=(",", ":")), encoding="utf-8")

    fbox = flame_art.box(flame_art.facets())
    at = flame_art.placement(W, H, fbox)
    flame = {"paths": flame_art.facet_paths(), "box": [round(v, 3) for v in fbox],
             "at": [round(v, 3) for v in at], "gap": flame_art.GAP}
    fw, fh = at[2] - at[0], at[3] - at[1]
    report.append(f"flame {fw:.1f} x {fh:.1f} mm across the back, mask back face at Z {header['maskBack']:.3f}")

    downloads = write_downloads()
    r3 = lambda seq: [round(v, 3) for v in seq]
    data = {
        "generated_from": "board/wallet.kicad_pcb",
        "inputs": {name: hashlib.sha256(p.read_bytes()).hexdigest() for name, p in MODEL_INPUTS.items()},
        "size_mm": [round(v, 1) for v in size],
        "board": {"w": W, "h": H, "r": b["r"], "t": T, "slots": b["slots"], "holes": b["holes"]},
        "z": {"floorOut": z_floor_out, "floorIn": z_floor_in, "boardBack": z_back, "split": z_split,
              "pack": z_pack, "tray": z_tray, "panel": list(z_panel), "lip": z_lip, "top": z_top},
        "panel": list(panel), "viewingArea": list(va),
        "pack": {"outline": r3(pack_o), "r": PACK_R, "board": r3(pcb), "boardT": PACK_PCB_T,
                 "cells": {"x": r3([cell_cx - CELL_L / 2, cell_cx + CELL_L / 2]), "y": r3(cell_ys),
                           "z": round(z_cell, 3), "d": CELL_D},
                 "at": r3([pack_dx, cy - PACK_MALE_AT[1] - 18.367]),   # off where pack/pack.kicad_pcb draws it
                 "receptacle": {"part": CONN_DEV["part"], "lcsc": CONN_DEV["lcsc"]},
                 "male": {"part": CONN_PACK["part"], "lcsc": CONN_PACK["lcsc"], "outline": r3(male), "tab": r3(tab),
                          "free": CONN_PACK["free"], "mated": round(PIN_MATED, 3), "pitch": CONN_PACK["pitch"],
                          "pins": [r3([x, y]) for _, x, y in pins]},
                 "clipSteel": [r3([x0, y + dy0, x1, y + dy1]) for i, y in enumerate(cell_ys) for x0, dy0, x1, dy1 in steel[i]],
                 "magnets": {"discs": [m_ for s_ in "WE" for m_ in discs[s_]], "blocks": [m_ for s_ in "WE" for m_ in blocks[s_]], "blockZ": [z_pad, z_pad + MAG_BLOCK["t"]]},
                 "hold": {"geometry": hold_in, "result": hold},
                 "toMove": to_move,
                 "z": {"face": z_face, "boardTop": z_pcb_top, "bottom": z_pack}},
        "camera": cam,
        "depthDriver": driver,
        "parts": {"shell": "enclosure/shell.json", "bezel": "enclosure/bezel.json", "tray": "enclosure/tray.json",
                  "cover": "enclosure/cover.json", "joycap": "enclosure/joycap.json"},
        "board3d": "enclosure/board.json",
        "pack3d": "enclosure/pack.json",
        "screws": {"length": screw, "d": 2.0, "head": [3.8, 1.6], "seat": seat,
                   "holes": [[hx, hy] for hx, hy in screw_holes]},
        "maskBack": header["maskBack"],
        "flame": flame,
        "schemes": [sc for sc in PRINT_SCHEMES if sc.get("offered", True)],
        "downloads": downloads,
    }
    (WEB / "enclosure.json").write_text(json.dumps(data, indent=1))

    print(f"device {size[0]:.1f} x {size[1]:.1f} x {size[2]:.2f} mm, {z_top - z_tray:.2f} with the pack on "
          f"(back cavity {depth + BACK_CLEAR:.1f} mm, set by the {driver}; deepest modelled part {deepest_ref} {deepest:.2f} mm)")
    for line in report:
        print(" ", line)
    print(f"  unmodelled back parts (height bounds): {', '.join(unmodelled) or 'none'}")
    print(f"wrote {OUT}/ and {WEB}/")


def tessellated(shape, tol=0.02) -> tuple[np.ndarray, np.ndarray]:
    vs, ts = shape.tessellate(tol, 0.3)
    return np.array([[v.X, v.Y, v.Z] for v in vs]), np.array(ts, dtype=np.int64)


def pack_steel(clip_prims, clip_cy, cell_cx) -> list[list[tuple]]:
    """The clips' steel lying on the pack board, per cell (north, south), placed as
    pack_hardware places them: for each clip the foot's body and its tab, as rectangles
    (x0, dy0, x1, dy1) with dy off the cell's axis (board y, south positive)."""
    V = np.vstack([v for _, _, v, _ in clip_prims])
    V = V[V[:, 2] > -LOW_STEEL]                      # the clips stand on the board's back, z 0
    out = []
    for i in (0, 1):
        x, dy = V[:, 0], V[:, 1] - clip_cy
        if i == 0:                                   # the north cell, turned end for end
            x, dy = 2 * cell_cx - x, -dy
        rects = []
        for side in (x < cell_cx, x >= cell_cx):
            for part in (np.abs(dy) <= CLIP_BODY_HALF, np.abs(dy) > CLIP_BODY_HALF):
                m = side & part
                if m.any():
                    rects.append((x[m].min(), dy[m].min(), x[m].max(), dy[m].max()))
        out.append(rects)
    return out


def pack_hardware(clip_prims, T, clip_cy, cell_cx, cell_ys, pins_c, z_pcb_bot, z_back, pcb, conn, discs) -> tuple[dict, bytes]:
    """The pack's board for the preview, packed like board.json: the board (its mask
    follows the print scheme), the magnetic male on its outer face with its pins at
    their mated height, the board's own clip models moved onto its inner face (the north
    cell turned end for end: the cells are in series), the cells and the small parts."""
    groups: dict[tuple, list] = {}
    add = lambda key, shape: groups.setdefault(key, []).append(tessellated(shape))
    dz = z_pcb_bot - z_back
    for i, y in enumerate(cell_ys):
        for _, mat, v, tri in clip_prims:
            P = np.c_[v[:, 0], -(v[:, 1] + y - clip_cy), v[:, 2] - T + dz]
            if i == 0:
                P[:, 0], P[:, 1] = 2 * cell_cx - P[:, 0], -2 * y - P[:, 1]
            r, g_, b_, _ = ((mat or {}).get("pbrMetallicRoughness", {})).get("baseColorFactor", [0.7, 0.7, 0.7, 1])
            groups.setdefault(("part", round(r, 3), round(g_, 3), round(b_, 3)), []).append((P, tri))
    z_top_ = z_pcb_bot + PACK_PCB_T
    add(("mask", 0, 0, 0), rr_prism(*pcb, 1.0, z_pcb_bot, z_top_))
    body, tab, pins, mags = conn
    z_face_ = z_top_ + CONN_PACK["body_t"]
    add(("part", 0.09, 0.09, 0.1), rr_prism(*body, (body[3] - body[1]) / 2 - 0.01, z_top_, z_face_))
    add(("part", 0.09, 0.09, 0.1), box(tab[0], tab[1], tab[2], body[1] + 0.5, z_top_, z_top_ + CONN_PACK["tab_t"]))
    for mx, my in mags:   # its own magnets, in its ends, flush with its face
        add(("part", 0.55, 0.56, 0.6), Pos(mx, -my, z_face_ + 0.01) * Cylinder(CONN_PACK["magnet_d"] / 2, 0.02))
    for _, px, py in pins:
        add(("pads", 0, 0, 0), Pos(px, -py, z_face_ + 0.15) * Cylinder(CONN_PACK["barrel_d"] / 2, 0.3))
        add(("pads", 0, 0, 0), Pos(px, -py, (z_face_ + z_top_ + PIN_MATED) / 2)
            * Cylinder(CONN_PACK["plunger_d"] / 2, z_top_ + PIN_MATED - z_face_))
    for m_ in discs:   # the discs that hold the pack
        add(("part", 0.72, 0.73, 0.76), Pos(m_["x"], -m_["y"], z_top_ + MAG_GLUE + m_["t"] / 2) * Cylinder(m_["d"] / 2, m_["t"]))
    z_cell = z_pcb_bot - CELL_BASE - CELL_D / 2
    for i, y in enumerate(cell_ys):
        add(("part", 0.86, 0.87, 0.9), Pos(cell_cx, -y, z_cell) * Rot(0, 90, 0) * Cylinder(CELL_D / 2, CELL_L - 1.0))
        end = cell_cx + (-1 if i == 0 else 1) * (CELL_L / 2 - 0.5)   # the + terminal: west on the north cell, east on the south
        add(("part", 0.62, 0.63, 0.66), Pos(end, -y, z_cell) * Rot(0, 90, 0) * Cylinder(1.9, 1.0))
    for dx, dy, w, h, t, label in PACK_SMALL:
        colour = (0.78, 0.62, 0.22) if label.startswith("PTC") else (0.13, 0.13, 0.15)
        add(("part", *colour), box(pins_c[0] + dx - w / 2, pins_c[1] + dy - h / 2, pins_c[0] + dx + w / 2, pins_c[1] + dy + h / 2,
                                   z_pcb_bot - t, z_pcb_bot))
    return pack_mesh(groups)


def stretch_stl(path: Path, k: float, y0: float) -> None:
    """Scale a binary STL along y about y0, in place."""
    raw = path.read_bytes()
    n = struct.unpack_from("<I", raw, 80)[0]
    if len(raw) != 84 + 50 * n:
        raise SystemExit(f"{path}: not a binary STL")
    t = np.frombuffer(raw, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84).copy()
    t["v"][:, :, 1] = y0 + (t["v"][:, :, 1] - y0) * k
    c = np.cross(t["v"][:, 1] - t["v"][:, 0], t["v"][:, 2] - t["v"][:, 0])
    t["n"] = c / np.maximum(np.linalg.norm(c, axis=1), 1e-12)[:, None]
    path.write_bytes(raw[:84] + t.tobytes())


def gltf_json(glb: Path, dest: Path):
    """GLB bytes as base64 in a .json file: the artifact host serves .json but not .glb,
    and its CSP blocks fetching data: URIs, so the page parses the GLB in memory."""
    dest.write_text(json.dumps({"glb": base64.b64encode(glb.read_bytes()).decode()}))


def print_layout(parts, stem: Path):
    """(name, part) pairs, each already in its print pose, laid out in a row on the bed:
    stem.3mf keeps them as named parts, stem.stl is the same layout for any slicer."""
    m = Mesher()
    x = 0.0
    for name, part in parts:
        bb = part.bounding_box()
        m.add_shape(Pos(x - bb.min.X, -bb.min.Y, -bb.min.Z) * part, linear_deflection=MESH_TOL, angular_deflection=0.2, part_number=name)
        x += bb.size.X + 8
    for suffix in (".3mf", ".stl"):
        m.write(str(stem.with_suffix(suffix)))


FAB_SETS = {
    "jlc": [("Gerbers", ORDER / "jlc-plain/wallet_gerbers.zip"),
            ("Bill of materials", ORDER / "jlc-plain/wallet_bom-jlc.csv"),
            ("Pick and place", ORDER / "jlc-plain/wallet_positions-jlc.csv")],
    "pcbway": [("Gerbers", ORDER / "jlc-plain/wallet_gerbers.zip"),
               ("Bill of materials", ORDER / "pcbway/wallet_bom-pcbway.csv"),
               ("Pick and place", ORDER / "pcbway/wallet_centroid-pcbway.csv")],
}
PACK_FILES = [("Gerbers", PACK_ORDER / "pack_gerbers.zip"),
              ("Bill of materials", PACK_ORDER / "pack_bom-jlc.csv"),
              ("Pick and place", PACK_ORDER / "pack_positions-jlc.csv")]


def write_downloads() -> dict:
    """The DIY files for the page. The host serves text only: CSVs go as they are,
    binaries (zip) as base64 .txt; the page rebuilds each file and hands it to the
    viewer's downloads capability."""
    files_dir = WEB / "files"
    if files_dir.exists():
        shutil.rmtree(files_dir)
    files_dir.mkdir()

    def entry(label, src: Path):
        raw = src.read_bytes()
        # the viewer saves them as v4's: wallet_gerbers.zip -> ambire-ice-v4_gerbers.zip
        name = src.name.replace("wallet_", "ambire-ice-v4_").replace("pack_", "ambire-ice-v4-pack_")
        if src.suffix == ".csv":
            part, b64 = name, False
            (files_dir / part).write_bytes(raw)
        else:
            part, b64 = name + ".b64.txt", True
            (files_dir / part).write_text(base64.b64encode(raw).decode())
        return {"label": label, "filename": name, "bytes": len(raw), "part": f"enclosure/files/{part}", "b64": b64}

    # The viewer saves only allowlisted types (zip, csv, ...), so each print layout goes as a zip.
    def print_zip(stem, readme):
        dest = OUT / f"ambire-ice-{stem}.zip"
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
            for suffix in (".3mf", ".stl"):
                z.write(OUT / f"{stem}{suffix}", f"{stem}{suffix}")
            z.writestr("README.txt", readme)
        return dest

    return {"fabs": {fab: [entry(l, p) for l, p in files] for fab, files in FAB_SETS.items()},
            "pack": [entry(l, p) for l, p in PACK_FILES],
            "case": [entry("Case: 3MF and STL (zip)", print_zip("case", CASE_README)),
                     entry("Battery pack tray: 3MF and STL (zip)", print_zip("battery-tray", TRAY_README))]}

if __name__ == "__main__":
    sys.exit(main())
