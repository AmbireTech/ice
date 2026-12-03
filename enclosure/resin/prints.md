# Case prints

Anycubic Photon Mono M7 Pro (all but #5.2, #8 and #9, on an Elegoo Saturn 4 Ultra 16K, as its slicer project names it), Anycubic ABS-like resin (colour per print; the
translucent prints before this table were not tracked), on an nFEP (the ACF it
replaced had a hole: prints before 2026-11-25 are not comparable). Only prints the owner
reported go here; not every sliced file was printed.

| # | Date | Resin | Model | Settings (as reported) | Result |
|---|---|---|---|---|---|
| 1 | 2026-11-25 (out 17:10, reported 17:35) | blue | the 24 Nov model (`24 nov model but 1.9 instead of 2.2 new resin settings shell.stl…2026_11_25_14_15_00.pwsz`, named by the owner) | post-cure 4 min per side | Fragile, a tiny bit tacky. The back split round the magnetic connector while the supports came off. Screw boss too shallow for the M2. Airgap switch hard to reach, the joystick's hole a bit tight. Display hard to fit. 92.0 (maybe 91.9) x 52.7 mm. Used in the first assembled device (owner, 2026-11-30) |
| 2 | 2026-11-25 (reported 19:42) | blue | as #1 | post-cure 5 + 7 min, before the supports came off | Still brittle and tacky |
| 3 | 2026-11-25 (evening; reported 26 Nov 11:45) | blue | `93c3c80` (most likely `same settings 25 nov update case…2026_11_25_18_18_00.pwsz`) | shrinkage compensation X 100.5 %, Y 100.5 %, Z 100.3 %; post-cure 2 + 1 min at first (team chat, 25 Nov 22:48), 2 + 3 min as reported | Settings perfect: not tacky, the display goes in easily and sits snug. 92.3 x 53.0 mm, the back a tad larger than the bezel. Screw boss solid, half-cured resin inside. The USB-C sliver broke off with the supports. Top snap hard: the centre rail shaves plastic |
| 4 | 2026-11-26 (sliced 12:24, reported 14:53) | blue | `0accffc` | from its file (`vent hole case…2026_11_26_12_23_00.pwsz`): layer 0.1 mm, exposure 2.1 s, bottom 25 s x 3, 15 transition layers, lift 4 mm at 2.67 mm/s (shrinkage compensation is not stored in the file) | Snap fit amazing. The back too thin at the pack's recess, supports in it |
| 5 | 2026-11-26 | blue | `b37cc6f` | light supports (CHITUBOX) | Complete fail: one half came off the build plate entirely, the other held partly |
| 5.2 | 2026-11-26 (evening) | blue | `b37cc6f` (heart-shaped pack window, the screen in its old place) | Elegoo Saturn (16K), the first print on it; settings not reported | Came out perfect (owner). (Added 2026-11-30 from the team chat of 26 Nov) |
| 6 | 2026-11-27 | yellow | `6de6511` | `enclosure/resin_plate.py`'s file (2 mm trunks, 583 contacts, first layer 1561 / 1630 mm2), settings as #4 | The first print with the top screw bosses and the new size. Rejected by the owner: visible layer lines, warping, the supports "a nightmare to take off" |
| 7 | 2026-11-27 (evening) | yellow | `6de6511` | sliced by the owner in CHITUBOX (most likely `case.3mf…2026_11_27_20_24_00.pwsz`: layer 0.1 mm, exposure 2.1 s, bottom 25 s x 3, 15 transition layers, lift 4 mm at 2.67 mm/s) | Printed whole; no feedback on it yet |
| 8 | 2026-11-27/28 | blue | `6de6511` | Elegoo Saturn (16K), from the STL, sliced with Elegoo's slicer; settings not reported | Printed whole; no feedback on it yet |
| 9.s | 2026-11-30 | blue translucent | `81c08ac` (third screw at the north-west hole, the back closed over USB-C, the north hook's clearance fix) | Elegoo Saturn 4 Ultra 16K, slanted: both halves about 45 deg off vertical. From `enclosure/out/print nov 30.goo.3mf` (local only): layer 0.05 mm, exposure 2.3 s, bottom 32 s x 5, 10 transition layers, no anti-aliasing, scale 100 % (no shrinkage compensation) | Tacky. The rear wall broke off while the supports were removed ("kind of a skill issue", but the supports there could be fewer or gone) (feedback given for #9 as a whole) |
| 9.u | 2026-11-30 | blue translucent | `81c08ac` | Elegoo Saturn 4 Ultra 16K, upright: the back about 25 deg off vertical, the bezel about 19. Same plate and settings as #9.s | Tacky. The rear wall broke off while the supports were removed ("kind of a skill issue", but the supports there could be fewer or gone) (feedback given for #9 as a whole) |
| 10 | 2026-11-30 | yellow | `81c08ac` | Anycubic; sliced by the owner in CHITUBOX (`case.3mf…2026_11_30_17_42_00.pwsz`: same project, orientation and settings as #7); post-cure 3 min | Came out OK. A slight bend along the whole length of the back; it looked straight when it came off the printer, so the owner thinks it bent in the post-cure. Still tacky |
| 10.2 | 2026-12-01 | yellow | `81c08ac` | a reprint of #10's file, to see whether the bend and the tackiness repeat | Not tacky: it was the wash bath, which has to be clean (owner). The supports came off very easily before the post-cure: that is when to remove them. The snap fit still questionable: it goes together with force, the back's tongue still looks slightly larger than the bezel's slot. The display's pocket far too tight: the print broke as the display was pressed in |
| 11 | 2026-12-01 | ? | `81c08ac` (sliced before the roomier fits of `4b36747`) | Anycubic; the owner's CHITUBOX slice `more tilt, 1.8 expo, more size comp case.3mf…2026_12_01_16_48_00.pwsz`: shrinkage compensation X 100.9 %, Y 100.9 %, Z 100.5 %, exposure 1.8 s, more tilt; bottom 25 s x 3, 15 transition layers, lift 4 mm at 2.67 mm/s (from the file) | Came out perfect. The supports came off easily. Slightly tacky again, not very: probably the wash bath dirty again; the owner may wash and cure it again. The snap (owner, 2026-12-02): perfect once in, but slightly hard, it needs pressure to go in, almost like #10.2. The curl on each half's edge nearest the build plate is still there. The display's tails, slack on the back, push the back out |
| 12 | 2026-12-03 | ? | `81c08ac` (#11's model) | Anycubic; the first print sliced with Encrust (`enclosure/resin/encrust/`, container writer of `9b8d1ab`): `2026-12-03 A - Encrust, print 11 model and settings, no coupon.pwsz`. #11's pose, compensation and resin settings; Encrust's supports (contacts 256 / 288, tips 0.5 mm, first layer 3394 mm2) | Printed whole. Warped on the bezel around the joystick, as on earlier prints, and on the back around the camera: on each half that is the end nearest the build plate |
| 13 | 2026-12-03 | ? | `c7fd5bb` | Anycubic; Encrust slice `2026-12-03 C new model.pwsz`: the new model, #11's pose, compensation and resin settings, Encrust's supports with extra tips on each half's lowest edge (first layer 3491 mm2), no coupon | Owner: "your supports are not even on the build plate" (what exactly was seen is not recorded yet; in the file's layers both halves' supports start on the first layer). The edge warp is still there, especially on the joystick side |

The owner's photo of 2026-11-28 shows four prints, left to right: #5.2, #6, #7 and #8.

Two prints got "the back too thin": #1 (it split round the magnetic connector) and #4 (at the pack's
recess). #3 is the one a colleague took off the printer and cured on the evening of 25 Nov; its back had the
same thickness as #1's, and no thin back was reported because he takes supports off more carefully (owner).

From #11 on the owner slices with shrinkage compensation X 100.9 %, Y 100.9 %, Z 100.5 %
(was 100.5 / 100.5 / 100.3), exposure 1.8 s (was 2.1) and a tilt. The model from `4b36747` on has more
room too: the tongue's outer side 0.2 mm (was 0.15), the north hook 0.15 (was 0.1), the display's pocket 0.3 (was 0.25).

Before #12, on 2026-12-03, the first Encrust plate (a `2026-12-02` file: the same halves plus the calibration
coupon in the plate's corner, written before the container fixes of `49159e8` and `9b8d1ab`) detached from the
build plate almost at once: a little stayed on the plate, most on the vat's film. #12 changed both the
container and the coupon, so which one caused it is not known.
