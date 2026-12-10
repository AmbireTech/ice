# The pulls near the edges: what was seen, what was tried

Written 2026-12-07 for the research into why they happen. `prints.md` is the record of each print in the
owner's words; this file pulls the warp history out of it and adds what was measured and what was guessed.
Nothing here explains the pulls: no explanation has been tested to a conclusion.

## The defect

Every print of the case, on both printers, has edges that should be straight and are not. The owner's
words over time: "edge warp", "the curl on each half's edge nearest the build plate", "crooked straight
edges", "the wall is clearly pulled toward its support", "pulls near edges of the print". It is local:
it starts near a corner or an edge and fades, and the rest of the part is fine. It is there as the part
comes out of the printer, before the wash and the post-cure (owner, print 14). Since print 21 the two
halves are "almost perfect" when snapped together, except a few places where one half is visibly larger
and a nail catches, and "some pulls near edges".

The owner's own reading (print 17, for every print): supports pull the flat edges that grow upward from
them into themselves; orientation and supports are not being done right.

## The part and the process

- Two halves of a 53.8 x 92.8 mm case with rounded corners: the front (bezel, 5.3 mm tall, a frame
  round a 48 x 85 mm display opening) and the back (shell, 8 mm tall, a 2.5 mm floor with a rim wall).
  They snap together rim to rim, flush, both outlines the same to 0.001 mm in the model.
- The back's floor has a recess for the battery pack 1.6 mm deep across the full width (29 mm long), and
  in it a window for the pack's connector (21.6 x 15.6 mm). Round the window the floor is 0.9-1.3 mm.
  Wall openings: USB-C at the joystick end of the back, the airgap switch's on one long side of both halves.
- Anycubic Photon Mono M7 Pro (16.8 x 24.7 um pixels, nFEP film, lifts straight up) for all but a few
  prints; Elegoo Saturn 4 Ultra 16K (releases by tilting the vat) for the rest. Anycubic ABS-Like resin.
- 0.1 mm layers, 1.8 s (2.1 s up to print 10), bottom 25 s x 3, 15 transition layers, light-off delay
  0.5 s, lift 4 mm at 2.67 mm/s then 3 mm at 15 mm/s (1.0 mm/s for the first stage in print 21).
  Shrinkage compensation X, Y 100.9 %, Z 100.5 % since print 11.
- Supports: tips 0.55-0.7 mm at the contact, widening to a 1.16 mm shaft over 2 mm. Since print 14 one
  solid 1 mm slab under each half's outline instead of a raft.
- Wash, supports off before the post-cure, post-cure about 4 min.

## Print by print

| Print | What changed | What the owner saw of the warp |
|---|---|---|
| 7, 10 | Owner's CHITUBOX slices, 2.1 s, each half tilted with one long edge toward the plate | The same type of edge warp as the later prints (said on 3 Dec). 10 also bent along the back's whole length, after the post-cure |
| 11 | 1.8 s, more tilt, more compensation | "Came out perfect"; the curl on each half's edge nearest the build plate still there |
| 12 | The same pose sliced with Encrust, contacts 256 / 288 | Warped on the bezel round the joystick and on the back round the camera: on each half the end nearest the build plate |
| 14 | Dense supports under the lower 25 mm (contacts 323 / 372), 1 mm slab | Still warped on the same edge. "More support does not solve the warp." Oversupported bottom looks very bad; the unsupported top came out slopped |
| 15 | 0.05 mm layers | Still the same warp, seemingly less on the back |
| 16 | The same slice on the Elegoo | Much less of a warp toward the build plate, still some non-straight edge; later: crooked in all sorts of ways, snap-fits worse than the Anycubic |
| 17 | Each half rolled 35 deg so a corner is lowest (contacts 107 / 122) | One half failed. On the other: fewer defects; the airgap switch's wall clearly pulled toward its support |
| 18 | Standing on a corner: rolled 45 deg, leaned 10 deg past vertical, outside looking down, few supports (28 / 42), none on the rim | Almost nothing crooked. Corners of the two halves do not meet (two or three of four): one half's edge sits further in or out |
| 19 | Flat on the plate, no supports on the part | Quite warped and completely not to size. Shelved |
| 20 | 18 plus a solid block fused under each half's lowest 2 mm | Looks better where the block is. Minor warps. Pulled toward the supports at the USB-C or the airgap opening. Split along the pack connector's window |
| 21 | Both halves on the same corner, first lift stage 1.0 mm/s, no block | "Pretty amazing", a bit crooked at places, falls into place when snapped. A few places where one half is visibly larger. Some pulls near edges |

Owner, 4 Dec, on all prints up to 16: the same exact crooked straight edges regardless of printer and
exposure; the overexposed one a bit better; it was always like this, not only since the agent's slices.

## What moved it and what did not

- **Did not move it:** exposure 2.1 -> 1.8 s, layer height 0.1 -> 0.05 mm, more supports (14), the slicer
  (CHITUBOX or Encrust).
- **Moved its place:** the pose. In the edge-down poses it sat at each half's end nearest the plate; in
  the corner poses near the low corner and at single supports under wall openings.
- **Reduced it:** the corner pose with few supports (18), the fused block locally (20), and the last
  print (21), which changed two things at once (both halves on the same corner, slower lift), so which
  of the two helped is not known. The Elegoo reduced the warp toward the plate but not the crookedness.
- **Never varied:** resin, resin temperature, light-off delay and other rest times, support tip size,
  anti-aliasing, the post-cure schedule (only its length), printing with a different film tension.

## Measured on the files (not on prints)

- In every pose the reported warp is where the half begins: its first millimetres above the supports.
- Shallow start patches (surface within 35 deg of horizontal at the start): 6-9 mm2 in print 11's pose,
  40-51 mm2 at the low corner in the corner poses.
- At the low corner the supports are only about 4 mm tall (27 and 18 of them); the single supports under
  the back's wall openings were 80 mm tall 1.16 mm columns in prints 18 and 20, 24-33 mm in print 21.
- The compensation is applied along the plate's axes, so a tilted half gets a small skew (3.9 mrad in the
  corner poses, the same on both halves).

## Explanations tried, none settled

1. *Thin first skin on supports that give under the peel and the shrinkage.* The fused block (20) looked
   better where it was, which fits, but the supports there were only 4 mm tall, so stiffness alone is a
   weak story. A block that stops 1.5 mm short (plate M) was built to split the two and not printed.
2. *Peel force.* Slower lift came with print 21, the best so far, together with a pose change. The file
   has the printer's `intelli_mode` on, and the owner confirmed (8 Dec) that intelligent mode is on at the
   printer: whether it follows the file's speed is not known.
3. *Start-corner effects landing on opposite corners of the two halves.* Reason for the same-corner pose
   (21). Not separated from 2.
4. *Cure-through thickening the surfaces that face the plate.* Never tested.
5. *The model.* Ruled out for the outlines (they coincide); the thin floor round the pack window is the
   model and split twice (prints 1 and 20).

## Troubles on the way

- Print 13 was scrapped by the slicing agent's error (support towers with their feet in mid-air).
- Print 17: one half did not come out at all.
- The flat pose (19) was recommended without evidence that it could print to size, and did not.
- The agreed three alternative plates were I, J and K; L, M, N and O came after them. The block (20) hid
  the snap fit and has to be cut off, so it is not a way to print the case.
- The agent counted "three bad corners" from a colleague's message as if it had established it, and
  leaned on a size difference that could not be local.
- Prints 20 and 21 each changed more than the minimum, so their results do not single out one cause.

## Owner's decision, 2026-12-08

No sacrificial starter or block: "we still have pulls where the shell starts/stops abruptly like where the airgap
opening is... the solution has to be resin or printer settings". So the pulls are not only at the low corner: they
sit wherever the wall starts or stops abruptly. Rows 1, 7 (the web in the openings) and 13 of the research's ranked
changes are out; what is left is the printer's intelligent mode, rest and wait times, lift, exposure, vat
temperature, and the resin.

## Prints 20-elegoo and 22 (reported after 2026-12-08)

- **Intelligent release off on the Anycubic (22):** the plate that printed fine as #21 failed entirely, one half
  left in the vat, the other partial. So the printer's intelligent release is doing something this plate needs, and
  the lift written in the files (4 mm, then 3 mm) has never been shown to work on its own. Turning it off was the
  slicing agent's first recommendation after the research; it cost a print. Whether the failure came from the
  printer's switch, from the file's flag, or from the 1.0 mm/s lift now actually running is not known.
- **The same plate on the Elegoo (20-elegoo):** printed, but felt very fragile; supports broke as the print came off
  the plate, and a small piece near a standoff hole by the USB-C broke off. Its settings were the Anycubic's (0.1 mm
  layers at 1.8 s); the only earlier Elegoo prints with a result were at 0.05 mm layers (1.8 s and 2.3 s).


## What print 22 adds (2026-12-08; readings, none tested)

Measured on the failed plate's file: layers 0-9 are the two slabs, 1930-2130 mm2 of solid each (3485-3867 mm2 lit).
From layer 10 the lit area drops thirtyfold to 100-130 mm2 in 40-80 support shafts of 1-5 mm2, and that is all
that holds the halves for the next 4 mm. No later layer has a piece over 190 mm2. Layers 3-9 are slab layers that
use the normal lift (4 mm, then 3 mm at 15 mm/s), not the bottom layers' lift.

1. **The printer, not the file, has set the release on every Anycubic print up to 21.** Intelligent release was
   on; print 22 is the first where the file's lift ran, and it failed. So lift height and speed were never a
   variable we controlled, and print 21's improvement cannot be credited to the 1.0 mm/s in its file: the
   same-corner pose is the change that certainly ran.
2. **The slab is what a fixed lift is least likely to release.** A 2000 mm2 solid needs the longest film travel;
   if it has not let go in the first 4 mm, the second stage pulls it at 15 mm/s. A half left in the vat fits the
   slab tearing off the plate there; it would not fit if the half in the vat has its supports and part of the case
   on it (then it failed later, at the supports). Which it was is not known.
3. **A cause not considered before: the adaptive release itself.** Anycubic describes it as adjusting the lift
   "according to the model shape". The owner's latest description of the pulls is "where the shell starts/stops
   abruptly", which is where the layer's shape changes abruptly. If the lift is chosen from the shape or the force
   of the layers before, the first layers of every new region get a lift meant for something else. It would explain
   why exposure, layer height, support count and the slicer did not move the pulls, why they follow the pose, and
   why the tilting Elegoo differs. Nothing measures it yet. The test is a file that prints with intelligent release
   off: a fixed, slow, tall lift, the slab layers given their own.
4. **Exposure.** The Elegoo print at 0.1 mm and 1.8 s was very fragile; the maker's profile for this resin is 2 s at
   0.05 mm; the owner found the overexposed print "a bit better". The fresh layers may simply be too soft for
   whatever the release does to them. Plate O (2.0 s) is the first step; the research suggests 2.2-2.5 s.

## Anycubic's own profiles against our file (2026-12-09)

`resin/anycubic_photon_mono_m7_pro.pwsp` (Photon Workshop's configuration for this printer) holds 92 factory
profiles, per resin and per film. For ABS-Like V2 it has two on nFEP (0.03 and 0.05 mm layers) and one at 0.1 mm
(on ACF). Our settings descend from the owner's CHITUBOX profile and match none of them:

| | Our files (prints 11-22) | Anycubic, ABS-Like V2 |
|---|---|---|
| Normal exposure at 0.1 mm | 1.8 s | 2.2 s (its only 0.1 mm profile; 1.8 s is its value for 0.05 mm) |
| Bottom layers | 3 x 25 s | 5 x 35 s on nFEP (5 x 28 s on ACF) |
| Rest before exposure | 0.5 s | 2.0 s on nFEP (0 s on ACF at 0.05 mm) |
| Rest on the bottom layers | 5 s | 30 s |
| Lift | 4 mm, then 3 mm at 15 mm/s | one stage, 8 mm at 6 mm/s |

Every profile carries the same cure curve (depth = 197.78 x ln(9000 x t) - 1803.2 um at 25 C, safety 1.6). It is
generic, not measured for this resin, but Anycubic's 0.03 mm and 0.1 mm profiles sit on it at 1.6 x the layer. By
it, 1.8 s gives 114 um: 1.14 x a 0.1 mm layer (2.0 s: 1.35 x; 2.1 s: 1.44 x; 2.2 s: 1.54 x; 2.3 s: 1.62 x). So
since print 11 each layer has been cured barely deeper than its own thickness. The 2.0 s of plate O had no such
basis: it was picked as a step between 1.8 and the 2.1 of the earlier prints.

Reading of print 22 with this: with intelligent release off the printer ran our numbers, which are weak in every
row of the table at once: the least bottom exposure and bottom rest under a 3500 mm2 slab, a short lift with a fast
second stage, the least normal exposure. With intelligent release on, the printer's own lift covered for that.
Which row failed the print is not known.

## Prints 23 and 24: the Anycubic comes out perfect (2026-12-10)

Owner's words are in `prints.md`. Same plate throughout (K's layers: both halves on the same corner, the 1 mm slab).

| Print | Printer | What ran | Owner |
|---|---|---|---|
| 23 | Anycubic, intelligent release and Off Compensation off | Anycubic's nFEP profile at 0.1 mm: 2.2 s, bottom 35 s x 4, rest 2 s / 30 s, lift 8 mm at 2 mm/s | the straightest he had seen, still some edge warp |
| 24 | Anycubic, same switches | the same, **2.5 s** | **perfect** |
| 23-elegoo | Saturn | 2.2 s, bottom 35 s x 4, wait 2 s / 30 s | failed across the wall next to the display; edges kinda straight |
| 24-elegoo | Saturn | 2.2 s, bottom 25 s x 3, wait 0 / 1.2 s | printed; slab brittle and hard to unstick; a warp near the USB-C |

What this settles and what it does not:

- On the Anycubic the defect went with settings alone, as the owner required: intelligent release off, so that the
  file's settings run, Anycubic's own nFEP values in place of the CHITUBOX-descended ones (#23), then 0.3 s more
  exposure (#24). #23 to #24 is the one single-setting step in this whole history, and it removed the remaining warp.
- Which of #23's settings did the larger part (rest 0.5 to 2 s, the single slow lift, 1.8 to 2.2 s, intelligent
  release itself) was never separated; one print each.
- On the Saturn, 2.2 s is not what broke 23-elegoo: 24-elegoo printed at 2.2 s. The two Saturn prints at 2.2 s differ
  in the waits and the bottom layers, and the one with the waits had the straighter edges, the one without has the
  warp near the USB-C. That points at the wait before each exposure, or at more exposure as on the Anycubic; not
  tested. The slab's brittleness on 24-elegoo is not explained by its file: its bottom settings are 20-elegoo's.
