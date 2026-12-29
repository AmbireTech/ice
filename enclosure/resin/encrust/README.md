# Slicing the case with Encrust

How the plates in `~/ResinPrints` were cut, so they can be cut again:
`2026-12-03 A - Encrust, print 11 model and settings, no coupon`, `2026-12-03 B edge supports` (A plus
starting-edge supports) and `2026-12-03 C new model` (thicker back, vented bosses, with B's supports).
Keep file names short and plain: under its first name (88 characters, with parentheses and an apostrophe) the
Anycubic refused C with "Slicing file error"; renamed, with the same bytes, it seems to have been accepted (owner, 2026-12-03).
`enclosure/slicer/check.py` is the gate on every file.

Printed so far (`../prints.md`): A, print #12, whole. B and C have not been printed. The same plate with the
coupon on it, written before the container fixes of `49159e8`/`9b8d1ab`, came off the build plate at once;
which of the two did it is not known. Until the coupon has printed on a plate of its own, cut it out of the
case's plates: `scripts/drop_coupon.py IN.pwsz OUT.pwsz` (blanks the coupon's two bars in every layer and
recomputes the areas).

## Settings in use

Read back from the two files of plate AD (prints #29 and 29-elegoo); plate AE carries the same. Start every new plate from these.

| | Anycubic Photon Mono M7 Pro | Elegoo Saturn 4 Ultra 16K |
|---|---|---|
| Layer | 0.1 mm | 0.05 mm |
| Exposure | 2.8 s | 2.3 s |
| Bottom | 35 s x 4 | 32 s x 3 |
| Transition layers | 4 | 4 |
| Rest before the light, normal / bottom | 2 s / 30 s | 0 s / 1.2 s |
| Lift | 8 mm at 2 mm/s; first 10 layers 12 mm at 1 mm/s; down 6 mm/s | the printer's own (the file holds none) |
| Slab under the supports | 1 mm = 10 layers | 1 mm = 20 layers |
| Model scale X / Y / Z | 1.009 / 1.009 / 1.005 | the same |
| Model variant | `BACK_ENDS_OUT=0.3,0.15 FRONT_SOUTH_OUT=0.15` | `BACK_ENDS_OUT=0.3,0.15` |
| Set by | `resin_print11.toml`, then `set_settings.py` twice (commands under Plate AD); the toml alone is print 11's 1.8 s | `resin_saturn_print9_soft.toml`, then `goo_bottom_rest.py FILE.goo 1.2` |
| On the printer | untick Intelligent Release and Off Compensation (the file cannot: it carries `intelli_mode` 1) | nothing |

## The slicer

Encrust 0.9.0, https://github.com/vvvlladimir/Encrust, AGPL-3.0, commit `a9ec72e2fe80cd197e9a2e6794a0b30a0f8163ac`.

    git clone https://github.com/vvvlladimir/Encrust.git ~/src/slicer-eval/Encrust
    cd ~/src/slicer-eval/Encrust && git checkout a9ec72e
    cargo build --release -p encrust-cli --bin encrust      # Rust 1.99.0, from its rust-toolchain.toml; 4 min

Run it with `HOME=~/src/slicer-eval/encrust-home` so its own profile folder stays out of the real home.
Every command below takes the printer from its catalogue: `--printer anycubic-photon-mono-m7-pro`
(13312 x 5120 px over 223.642 x 126.48 mm, the same as our reference file states).

## Files here

| File | What it is |
|---|---|
| `resin_print11.toml` | Print 11's exposure and lift settings, as Encrust's resin file |
| `supports_reference_weight.toml` | Supports of plates A, B, C |
| `supports_light.toml` | The same with thin trunks (not used for A, B, C) |
| `scripts/` | The helpers that prepare inputs and point lists and run the checks. Paths are relative to the repo; Encrust is taken from `$ENCRUST` (default `~/src/slicer-eval/Encrust/target/release/encrust`) and run with `HOME=$ENCRUST_HOME` (default `~/src/slicer-eval/encrust-home`) |

`resin_print11.toml` came from `encrust profiles import "<print 11>.pwsz"` and was then edited by hand.
The import does not carry everything; these values were set to match the reference's layer table:

- `transition_layers` 0 -> 15
- `bottom_lift_distance_mm` 8 -> 5
- `bottom_lift_speed_mm_min` 65 -> 160

and, for the settings block only: `bottom_retract_speed_mm_min` 150 -> 180, `density_g_cm3` 1.1 -> 1.2,
currency. Its `[compensation]` stays at 100 % with every offset 0 (see below).

Both support files are Encrust's shipped `light` profile with: tip contact 0.3 -> 0.5 mm, pillar foot
6 -> 10.2 mm across and 0.5 -> 1.0 mm thick (first layer of each half in the reference's range),
`land_on_model = false` (no support stands on the part).

The feet have a scraper undercut without any setting for it: Encrust bevels a straight pad over its whole
height, so each foot meets the plate on a rim pulled in from its widest point (`mesher/foot.rs`, its
ADR 0044). Measured in the layers: 9.4 mm across on the plate widening to 11.2 mm at 1.0 mm (0.9 mm a
side, 42 degrees from vertical); `platform_diameter_mm` 10.2 is the circle the widest ring's corners sit
on. The reference's pads: 6.3 mm on the plate widening to 8.5 mm at 1.0 mm (1.1 mm a side, 47 degrees).
No patch to Encrust is needed for this. (Its `cone` foot and its raft's `slope_deg` go the other way,
wider on the plate.) `supports_reference_weight.toml` also lets
trunks grow to 2.6 mm where tips merge (1.3 in the light file); pillars stay 1.0 mm, because a 1.15 mm
or thicker head no longer fits at some contacts of the starting edge.

## How the pose and the compensation get in

Encrust keeps an STL where the file puts it and takes its height above z = 0 as the lift. So the pose is
baked into the STLs: `scripts/place_inputs.py OUTDIR [shell=STL bezel=STL]` writes each half in print 11's pose
(`enclosure/resin/profiles/print11/profile.json`: rotation, place on the plate, lowest point 5.025 mm),
scaled 1.009 / 1.009 / 1.005. The resin file's compensation is plate-wide, so it stays at 100 %: the
calibration coupon (`enclosure/out/resin_calib.stl` of commit `6fd3b31`: a 0.8 mm undercut at 45 degrees along
each bar's long edges at the plate; turned 180 degrees, bars at 1 mm from the plate's west and south edges) is on the same plate at scale 1.000 with no offset; `place_inputs.py` writes it
too, and the profile folder (`OUTDIR/profile`) the checks read.

For another model revision pass its STLs: the same rotation, scale and place are used, and a half whose
lowest point moved is shifted in z back to the reference's (the script prints the shift).

## The commands

`scripts/make_plate.sh OUTDIR INPUTS_DIR PROFILE_DIR supports_reference_weight.toml [EDGE_MAX_GAP]` runs
all of it (A: no gap given; B and C: 0.6). The same inputs give the same plate, layer for layer. What it does, as Encrust commands (each with the printer and `--material resin_print11.toml`):

1. Automatic supports for each half, one half per command, saved as a project:

       encrust estimate shell_placed.stl --support-profile supports_reference_weight.toml --json --project-out auto/shell.encrust

   `--json` lists every contact under `models[0].supports.contacts_at_mm` (plate mm).

2. The contact list is edited (`scripts/filter_contacts.py`): contacts on surfaces that lean outward
   (normal within 60 degrees of the half's cosmetic direction) are dropped. Each half is then built
   from exactly that list (`scripts/place_all.py`):

       encrust estimate shell_placed.stl --support-profile supports_reference_weight.toml \
           --support-at=X,Y,Z --support-at=X,Y,Z ... --support-only-at --json --project-out base/shell.encrust

   A point Encrust reports as `head-blocked` is moved along x in 0.3 mm steps until it stands; a point
   it reports as `no-ground` (it could only stand on the part) is left out and listed.

3. Plates B and C only (`EDGE_MAX_GAP` 0.6): `scripts/edge_points.py` adds points on each half's
   starting edge (its lower outline up to 6 mm above its lowest point) wherever neighbouring tips are
   more than 0.6 mm apart, and step 2 is repeated with the longer list.

4. The coupon as a project without supports, and the three projects on one plate:

       encrust estimate coupon_placed.stl --json --project-out coupon.encrust
       encrust slice shell.encrust bezel.encrust coupon.encrust --no-anti-alias --json -o plate.pwsz

Do not pass `--support-at` beside several STLs in one command: every model gets every point, the
coupon too. `--edits` with support edits on loose STLs builds nothing (0.9.0).

## The file that goes to the printer

`scripts/stack_to_pwsz.py plate.pwsz OUT.pwsz --work DIR --profile PROFILE_DIR` puts Encrust's layers
(its plate is ours turned 180 degrees) into the reference's container with partslice's writer: the
reference's resin/machine block byte for byte and its layer table. Encrust's own `.pwsz` has the same
zip entries and the same layer table (938 of 938 rows), but its settings block is not identical to
CHITUBOX's (no factory resin list, `use_indivi_layerpara` 1 instead of 0, second-stage values, the
machine picture's name), so it is not the one delivered. Then `scripts/eval_check.py OUT.pwsz --work DIR --profile PROFILE_DIR` runs
`enclosure/slicer/check.py` on the result and draws the views. It reads the reference's own measurements from
`PROFILE_DIR/reference_check/`: copy `enclosure/resin/work/reference_check/check_*.npz` and `uvtools.txt`
there first, or the reference is measured again through the widened windows and its column is wrong.

Neither container has been printed from on the M7 Pro yet.

## Plate C: the new model

Plate C is the model of commit `c7fd5bb` (the pack's channel cut wall to wall across the back, 45 degree
ramps), HEAD's `enclosure/out/shell.stl` and `bezel.stl`, with exactly B's rules:

    scripts/place_inputs.py work/slicer-eval/final/inC shell=../out/shell.stl bezel=../out/bezel.stl
    scripts/make_plate.sh work/slicer-eval/final/C work/slicer-eval/final/inC work/slicer-eval/final/inC/profile supports_reference_weight.toml 0.6

With print 11's pose the new shell's lowest point stays at 5.025 mm (no shift needed) and its top is at
93.84 mm (939 layers). The plate of commit `2bc3cac` was not delivered: its channel had not been cut and
its upper wall drew 14 contacts onto the outer side of the back.

## The same plate for the Elegoo Saturn 4 Ultra 16K (.goo)

`scripts/make_goo.sh OUTDIR INPUTS_DIR STAGE_DIR DX DY NAME.goo` takes a plate cut for the Anycubic (the placed
STLs and the stage's support points), moves both halves and their points by DX, DY (the Saturn's plate is
smaller, 211.68 x 118.37 mm; plate C: -13.2, -21.45, which centres it), stands the same points again and lets
Encrust write the `.goo` itself, without the coupon. Resin settings: `resin_saturn_print9.toml`, the owner's
settings of print #9 on that printer (0.05 mm layers, 2.3 s, bottom 32 s x 5, 10 transition layers);
`scripts/goo_bottom_rest.py` then sets that print's 1.2 s rest on the bottom layers, which Encrust 0.9.0
cannot express. The halves keep the 100.9 / 100.9 / 100.5 % baked in for the Anycubic.

`scripts/goo_check.py PLATE.goo PLATE.pwsz DX DY` reads the `.goo` with a reader written from Elegoo's
published layout and compares sampled layers with the Anycubic plate: lit area, overlap, handedness, the lit
box against the panel, grey pixels. No `.goo` that printed on the Saturn was at hand to compare the container
with (print #9's project is a `.goo.3mf` from Elegoo's slicer, not the printed file), and no Encrust `.goo`
has been printed yet. Against that project the header differs in: mirror flag on x (project: y; the image is
the Anycubic's turned 180 degrees either way), lift fields 0.05 (project: 0; UVtools' profile for this
printer also writes 0.05), anti-alias level 4 and blur 2 stated though every sampled pixel is black or white.

## Plate D: held at the bottom end only (2026-12-03)

Print 13 (plate C) failed: the feet of the tall towers under each half's far end came out hanging at mid
height. Plate D (owner's call) has no supports at the far end at all and many more at the bottom end:

    scripts/bottom_points.py work/slicer-eval/final2/C/edge work/slicer-eval/final2/inC work/slicer-eval/final2/inC/profile work/slicer-eval/final2/D/points.json

keeps C's standing points below 40 mm and adds a 2.5 mm grid on the downward-looking, non-cosmetic surface
below 25 mm; `place_all.py` stands them, `encrust slice shell.encrust bezel.encrust` (no coupon), then
`run_stack.sh` as before. Delivered as `2026-12-03 D bottom supports.pwsz`.

`enclosure/slicer/preview3d.py FILE.pwsz [OUT.html]` writes a 3D preview built from the file's own layer
images (three.js, one HTML page, height slider, red for anything not joined to the first layer or starting
in mid-air). It reads the file with the same reader the checker uses, so it shows what our tools believe is
in the file: for plate C it shows every foot on the plate, which is not what printed.

The first D (feet only under the bottom supports: 1072 / 1031 mm2 per half) was withdrawn the same day.
With nothing under the far end, the peel on the upper layers levers on the foot: taking the foot as a rigid
bonded section, its edge is pulled at 3.3 / 4.8 times the peel pressure at the worst layer (the foot's own
layers load it at 1.1). `scripts/add_slab.py IN.pwsz OUT.pwsz` draws one solid slab per half into the first
10 layers, the convex hull of the half's whole shadow plus 1 mm, bevelled like the feet (0.9 mm undercut
all round for the scraper): feet 2976 / 3182 mm2, worst edge load 0.35 / 0.37. First layer 6158 mm2,
largest slab layer 6536 mm2 (print 11's largest layer: 5817). Delivered as `2026-12-03 D2 bottom supports slab.pwsz`.

Print 14 (D2, owner): **the slab is the keeper**, the print comes off the plate very easily; keep `add_slab.py`
on every plate. The rest of D2 is withdrawn: the dense bottom grid left a bad surface and a half broke at
support removal, the unsupported top of the bezel came out slopped, and the edge warp was unchanged, so
more support is not the cure for it. Back to plate A's supports.

`scripts/roll_inputs.py SRC_INPUTS OUTDIR --roll DEG` rolls each half about its face's normal so a corner is
highest (at -35 the top end wall goes from 28 to 45 degrees off horizontal). A plate cut that way
(`work/slicer-eval/final2/F`) was not delivered: it has 23 places that start with nothing under them, against
13 in D2, and the owner went back to the original supports first. `bottom_points.py` takes `-` as STAGE_DIR
(no earlier points) and `--mid-below/--mid-spacing` for a sparser band above the dense one.

## Plate G: the original supports at 0.05 mm layers (2026-12-03)

The edge warp is on every Anycubic print (0.1 mm layers, 1.8 and 2.1 s, any supports) and comes out of the
printer that way; the Elegoo print (0.05 mm layers) has none. Plate G changes the layer height only:
plate C's base supports (`work/slicer-eval/final2/C/base/*.encrust`, no extra edge tips), sliced with
`resin_print11_005.toml` (print 11's settings at 0.05 mm, 1.8 s), a profile with `layer_height` 0.05, then
`add_slab.py --layers 20 --layer-height 0.05`. 1877 layers, 44.0 ml, 9255 s; first layer 6459 mm2.
`pwsz.write_pwsz` now writes the layer height into the resin file's user resin (`zthick`), as CHITUBOX does;
before, a 0.05 mm file would have carried print 11's 0.1 there. Delivered as `2026-12-03 G half layers slab.pwsz`.

`preview3d.py` now draws the surface from each voxel's lit share (flat tilted faces come out flat).

Plate G for the Saturn with the Anycubic file's settings (owner, 2026-12-04):
`SATURN_RESIN=encrust/resin_saturn_print11_005.toml scripts/make_goo.sh OUT inC C/base -13.2 -21.45 G.goo`, then
`scripts/goo_slab.py G.goo G_slab.goo` (add_slab.py for a .goo: only the first 20 layers' images are rewritten;
the header's volume and time are not updated). Encrust's reader decodes every layer of the result. Delivered as
`2026-12-04 G half layers slab saturn.goo`. make_goo.sh still sets print 9's 1.2 s rest on the bottom layers.

## Plate H: a corner up (2026-12-04)

Print 15 (plate G, 0.05 mm layers) still had the edge warp. Plate H changes the orientation only (owner's
call): each half rolled -35 degrees about its face's normal (`roll_inputs.py inC F/in --roll -35`), then the
usual `make_plate.sh F/orig F/in F/in/profile supports_reference_weight.toml` (no edge gap), its base stage
sliced without the coupon at 0.1 mm, `run_stack.sh`, `add_slab.py`. Encrust needs far fewer supports in this
pose: 107 / 122 contacts (plate G: 256 / 292). 963 layers, 36.1 ml; first layer 6803 mm2, largest slab layer
7228 mm2. `scripts/drop_speck.py IN OUT LAYER X Y` blanked one stray 8-pixel speck (layer 833) that never
joined the print. Delivered as `2026-12-04 H corner up slab.pwsz`.
For the Saturn (`2026-12-04 H corner up slab saturn.goo`): the shell and its points moved 9.5 mm toward the
bezel first (the two slabs span 210.9 mm on the Anycubic, the Saturn's plate is 211.68), then
`SATURN_RESIN=encrust/resin_saturn_print11.toml make_goo.sh ... -0.96 -3.67` and `goo_slab.py --layers 10`:
0.1 mm layers, 1.8 s, as the Anycubic file. The stray speck at layer 833 was not removed from the `.goo`.


## Plates I and J: off the supports (2026-12-04)

The owner's reading after #17: supports pull the flat edges that grow upward from them, and the crooked edges are on
every print whatever the printer, exposure or support count. Research (web, the book rules, a second model's
recheck of both) found the same thing reported for thin plates and frames, and two ways out; both are test plates,
neither has been printed.

- **I, flat on the plate** (`flat_inputs.py`, sliced without supports, `flat_pillars.py`): each half's outside face
  on the build plate, the rim printed last with nothing touching it. 81 layers. 107 pillars (0.8 mm, 3 mm apart)
  stand under the back's pack recess, whose roof starts 1.6 mm up. Known costs: the plate's texture and the
  bottom exposure on the outside faces, the window and the joystick's hole inside the bottom layers, and each half
  is a cup closed by the plate (UVtools: 8 suction cups).
- **J, steep on a corner** (`corner_inputs.py --bezel 45,100 --shell -135,80`, `corner_points.py`, `place_all.py`,
  `add_slab.py`): each half rolled 45 deg in its plane and leaned 10 deg past vertical with the outside looking
  down, so the rim looks up. Supports only under the places where the model starts in mid-air, a cluster at the low
  corner, and one every 9 mm on the outer side wall's lower stretch, none on the rim's band: contacts 28 (bezel)
  and 42 (back) against H's 122 / 107. One start is left without a support (the bezel's north hook, 0.05 mm2,
  joined to the body 0.3 mm higher): no support can stand there without landing on the part.

`stack_to_pwsz.py` now matches a stack shorter than 300 layers at its middle layer.

## After prints 18 and 19: plate K, both halves on the same corner (2026-12-06)

Print 19 (plate I, flat on the plate) printed but came out warped and not to size: flat is shelved. Print 18
(plate J) fits and is almost straight, with three of the four corners of the two halves not meeting.

Two facts found while looking for the corners' cause. The model's two outer outlines coincide at the seam all the
way round (to 0.001 mm), and the seam is flush, edge to edge, both walls widest there. And in every plate so far the
two halves stood on diagonally opposite corners: the back on its north-west (camera end) and the bezel on its
south-east (joystick end) in print 11's pose and in H; the back north-east and the bezel south-west in J. So
whatever the print does near its start corner lands on opposite corners of the two halves.

Plate K is J with that one thing changed: `corner_inputs.py J/in K/in --bezel 45,100 --shell 45,80` (the back on
its south-west corner too, the two halves mirror images across the seam), then as J. One support point was added
by hand under a spot of the back that started in mid-air at 33 mm (`K/points.json`); contacts 28 / 42. The bezel's
north hook still starts without a support, as in J. 1024 layers, 26.8 ml. Not printed.
The compensation is applied along the plate's axes (X, Y 1.009, Z 1.005), so in J's and K's pose each half gets
1.00706 along both its width and its length and a 3.9 mrad skew (0.36 mm over the length), the same on both halves;
in print 11's pose it was 1.0090 across and 1.0058 along.

`flat_inputs.py --turn` lays the flat halves along the plate's x; `goo_pillars.py` is `flat_pillars.py` for a
`.goo` (both written for a flat plate for the Saturn, which was not delivered).

## Plate L: J with a solid block under each half's start (2026-12-07)

The owner's reports put the warp, on every print, where each half begins: the end nearest the build plate in the
edge-down poses (11, 12, 14, 15; less on the Elegoo, 16), the low corner in J (18). Exposure, layer height, support
density and the slicer did not move it. Untested reading: the first few millimetres are a thin skin on thin support
columns that give under the peel and the cure shrinkage, while everything higher grows on a stiff body.

Plate L tests that with one change to J's delivered file: `corner_block.py J/J_slab.pwsz J/in/profile L/L3.pwsz
--height 2.0` lights every pixel under each half's lowest 2 mm in every layer below the half's first layer there,
so the low corner grows out of a solid block that stands on the slab (footprint 69 mm2 under the back, 55 mm2 under
the bezel, 0.5 ml; the supports there stay, inside it; wells enclosed by the block's outline are filled). The block
is fused to the corner, seam edge included, and has to be cut off and sanded. Layers 10-85 differ from J, no pixel
of J removed. UVtools: 3 islands, 20 resin traps, 3 suction cups (J: 1; the two new ones are thin gaps between the
block and the half, the larger 8.7 x 2.4 mm over layers 55-69). 27.7 ml. Not printed.

## Plate M: J with a block that stops 1.5 mm under each half's start (2026-12-07)

Print #20 (plate L, the fused block): "it looks better where the cube is", but a fused block is not usable. M is the
same block stopping 1.5 mm short of the half, so only the tips of the 27 / 18 supports that stand there reach the
part (0.55 mm at the contact, 0.84 mm at the block's top). What it tests: whether what helped in L was the stiffer
footing or the fusing itself. It is a small change in footing: J's supports at the low corner are only about 4 mm
tall already, so a corner as bad as J's would mean the fusing is what helped.

    corner_block.py J/J_slab.pwsz J/in/profile M/M.pwsz --height 2.0 --gap 1.5

The block's top follows the half's underside, which makes a pit facing the film; `--gap` cuts a 1.2 mm slot from each
pit's floor to the block's side (one per block). Checked: layers 10-70 differ from J, no pixel removed, no block pixel
with the half less than 1.5 mm above it, UVtools 3 islands / 18 resin traps / 1 suction cup (J's own), the same three
mid-air starts as J, 27.6 ml. Not printed.

## Plate N: K with a slower lift (2026-12-07)

After print #20 (split along the pack connector's window, minor warps, a pull toward the supports at one of the
wall openings) the owner asked for a change of orientation within the corner style, or of the lift or exposure.

- **Pose: K's** (both halves on their south-west corner). Besides K's own reason (whatever depends on the height
  above the start lands on the same place of both halves), it puts the back's two wall openings low: their supports
  touch at 24-33 mm, against 80 and 81 mm in J and L, where each was a single 1.2 mm column.
- **Lift: 4 mm at 1.0 mm/s** instead of 2.67 mm/s (`set_lift.py K/v2/K_slab.pwsz N/N.pwsz --speed 1.0`), layers
  3-1023. Every print so far had 2.67 mm/s, so the log holds no evidence on it; the only hint is print #16 (the
  Saturn, which releases by tilting the vat: much less warp from the same slice). The second stage (3 mm at 15 mm/s),
  the way down, the bottom layers and the exposure are unchanged. The file has `intelli_mode` 1: whether the
  printer follows the file's speeds is not known.

Not addressed: the split. The floor is thinnest around the window (1.0-1.3 mm in the 2 mm between its south edge and
the recess's step, 0.9 mm in the strip at x 37-43), which is the model, not the pose; the window sits at mid height
in every corner pose.

Checked: N differs from the delivered K in `layers_controller.conf` (zup_speed only), the resin file (two numbers)
and the time estimate; every layer image and every zip header is K's. UVtools reads lift 4 mm at 60 mm/min and lists
2 islands (K's: the bezel's north hook and one pixel), 31 resin traps, 1 suction cup. Not printed; K's pose has not
been printed either.

## Plate O: N at 2.0 s (2026-12-07)

Print #21 (plate N): "pretty amazing", still a bit crooked at places, falls into place when snapped together. The
owner's next step: slightly more exposure. O is N with the normal exposure at 2.0 s instead of 1.8 s
(`set_exposure.py N/N.pwsz O/O.pwsz --exposure 2.0`; the 15 transition layers run 23.56 .. 3.44 s). The log's
earlier exposures: 2.1 s up to print 10, 1.8 s from print 11, which also moved the fits. Checked: only the exposure
times, one number in the resin file and the time estimate differ from N; UVtools reads 2 s, lift 4 mm at 60 mm/min.
Not printed.

## Plate P: N with the intelligent mode off (2026-12-08)

The owner confirmed that the printer's intelligent mode is on; Anycubic describes it as adjusting the lift per
layer by itself (see `../pulls-research.md`). P is the plate of print #21 with the file's `intelli_mode` set to 0
(`set_intelli.py N/N.pwsz P/P.pwsz --mode 0`): one number in the resin file differs, nothing else. Whether the file's
flag or the printer's own switch decides is not known, so the switch on the printer has to be off too. Not printed.

## Plate N for the Saturn (2026-12-08)

The owner asked for the latest print's plate on the Elegoo, to be counted as "20-elegoo" (in `prints.md` the
Anycubic twin is #21, plate N; #20 is the cube print). As for H: the shell and its points moved 9.5 mm toward the
bezel (`K/sat_in`, `K/sat_stage`, from K's stage `base2`), then
`SATURN_RESIN=encrust/resin_saturn_print11.toml make_goo.sh K_saturn K/sat_in K/sat_stage -1.23 -4.05 N.goo` and
`goo_slab.py N.goo N_slab.goo --layers 10`: 0.1 mm layers, 1.8 s, bottom 25 s x 3, 15 transition layers, as the
Anycubic file; the lift fields mean nothing on this printer (it tilts the vat). All 42 / 28 points stood, none moved.
Checked with our own `.goo` reader against the Anycubic plate at 16 heights: lit area within 0.6 %, each half's
shape overlaps at 0.96-1.00 turned 180 degrees (same handedness; under 0.8 for every mirror image), no grey pixels,
lit box x 3.8-207.9 of 211.68 mm. UVtools: 1 island (the bezel's north hook), 21 resin traps, 1 suction cup, as K.
The header's volume and time describe the file without the slab. No Encrust `.goo` of a corner pose has been
printed. Delivered as `2026-12-08 N same corner saturn.goo`.

## Plate Q: N's layers with Anycubic's nFEP profile, for intelligent release off (2026-12-09)

Print #22 (N's plate with intelligent release off) failed entirely. Anycubic's own profiles for this resin
(`../pulls.md`, "Anycubic's own profiles against our file") differ from ours in every setting that holds a print on
the plate and releases it. Q is K's layers with those values, for printing with intelligent release off:

    set_settings.py K/v2/K_slab.pwsz Q/Q.pwsz --exposure 2.2 --bottom 5,35 --rest 2.0 --bottom-rest 30 --down 6 --lift 8,2

Exposure 2.2 s (Anycubic's value for 0.1 mm layers), bottom 5 x 35 s, rest 2 s (bottom 30 s), one lift stage of 8 mm
(all as its nFEP profile) at 2 mm/s instead of its 6 mm/s (slower on purpose: the 2000 mm2 slabs, and the owner's
own "slow-lift 2mms rest1.5s" file of November). The unused two-stage table says the same motion, so no 15 mm/s
stage is left in the file. `intelli_mode` stays 1, as in Anycubic's profiles and every file that has printed; the
printer's switch is what turns intelligent release off. Checked: only the settings entries differ from K, the layer
images and zip headers are K's; UVtools reads 2.2 s, bottom 5 x 35 s, rests 2 / 30 s, lift 4 + 4 mm at 120 mm/min,
retract 360 mm/min. Time estimate 2.9 h. Not printed.

## Plate R: Q with the slab's own lift (2026-12-09)

The owner, before printing Q: the slab is far bigger and more solid than what Anycubic's profiles are made for, so
the lift and the exposure near the bottom deserve their own values; too much bottom exposure and the slab is hard to
get off the plate, too little and it lets go. R replaces Q (Q was not printed and is out of the print folder):

    set_settings.py K/v2/K_slab.pwsz R/R.pwsz --exposure 2.2 --bottom 4,35 --rest 2.0 --bottom-rest 30 --down 6 --lift 8,2 --bottom-lift 12,1,10

- Bottom 4 x 35 s (Anycubic's layer count for 0.1 mm layers, its nFEP dose) instead of Q's 5; then the 15-layer ramp
  down to 2.2 s, so the slab's last layer still gets 22.7 s.
- The ten slab layers ask for a 12 mm lift at 1 mm/s, in their own rows of the layer table and in the two-stage
  table's bottom stages. The file has `use_indivi_layerpara` 0, as every file so far: whether the printer follows
  either is not known; if not, the slab layers get the normal 8 mm at 2 mm/s.
- Everything else as Q: 2.2 s, rest 2 s / 30 s, 8 mm at 2 mm/s, down 6 mm/s, no fast stage anywhere.

Checked as Q; UVtools reads bottom 4 x 35 s, bottom lift 6 + 6 mm at 60 mm/min, lift 4 + 4 mm at 120 mm/min. Time
estimate 2.9 h. To be printed with Intelligent Release and Off Compensation both unticked. Not printed.


## Plate R for the Saturn (2026-12-09)

The owner: "do the exact same for the elegoo". K's Saturn staging (as "Plate N for the Saturn") with
`resin_saturn_nfep.toml`, which is R's settings: 2.2 s, bottom 4 x 35 s, 15 transition layers, rest 2 s, bottom 30 s.

    SATURN_RESIN=encrust/resin_saturn_nfep.toml BOTTOM_REST=30 make_goo.sh R_saturn K/sat_in K/sat_stage -1.23 -4.05 R.goo
    goo_slab.py R.goo R_slab.goo --layers 10;  goo_bottom_rest.py R_slab.goo 30 2.0

Encrust writes a `.goo` that rests by wait times, with the wait after the retract at 0 on normal layers: the 2 s
light-off delay it also writes is then not what the layers wait (UVtools read "WaitTimeBeforeCure: 0").
`goo_bottom_rest.py` takes a third argument now and sets the normal layers' wait too. The same was true of
`2026-12-08 N same corner saturn.goo` (print 20-elegoo): its normal layers carried a 0 s wait, not 0.5 s. R's lift
settings have no counterpart: the Saturn tilts the vat and its release is preset. Checked: all 1024 layer images
equal N's Saturn file (which was compared with the Anycubic plate); per-layer records read 35 s / 30 s rest on
layers 0-3, the ramp 32.95 .. 4.25 s, then 2.2 s with 2 s rest; UVtools and Encrust's reader agree; UVtools: 1 island,
21 resin traps, 1 suction cup. Delivered as `2026-12-09 R nfep profile saturn.goo`. Not printed.

## Plate S: R at 2.5 s (2026-12-10)

Print #23 (plate R, intelligent release and Off Compensation off) survived: the owner's "straightest I've seen, but
still some edge warp". One change, the exposure, which the owner asked about:

    set_settings.py R/R.pwsz S/S.pwsz --exposure 2.5

R's 2.2 s is the number of Anycubic's *fast* profile, its leanest: by the cure curve in its profiles 2.2 s cures
54 um beyond a 0.1 mm layer, where its normal nFEP profile (1.8 s at 0.05 mm) cures 64 um beyond its layer. 2.5 s
cures 79 um beyond. Checked: against R only the exposure entries differ (the settings, the layer table with its ramp
35 .. 4.53 s, the time); layer images and zip headers are R's. Time estimate 3.0 h. To be printed as R: Intelligent
Release and Off Compensation unticked. Delivered as `2026-12-10 S exposure 2.5.pwsz`. Not printed.

## Plate T for the Saturn: 20-elegoo's settings at 2.2 s (2026-12-10)

The Saturn's print of R's settings (23-elegoo) failed across the wall next to the display, where 20-elegoo (1.8 s,
bottom 25 s x 3, no wait) had printed, fragile. Three things had changed at once: exposure, the bottom layers, the
waits. T is 20-elegoo's file with the exposure alone raised, to tell whether the exposure is what broke it:

    SATURN_RESIN=encrust/resin_saturn_22.toml make_goo.sh T_saturn K/sat_in K/sat_stage -1.23 -4.05 T.goo
    goo_slab.py T.goo T_slab.goo --layers 10

Elegoo's own profiles for this printer (in the ELEGOO SatelLite app, `resources/resin/material/*.data`; 104 for
the Saturn 4 Ultra 16K, every one at 0.05 mm) give its ABS-like resins 1.8 or 2.3 s, bottom 5 x 27-42 s, 10
transition layers, no wait on normal layers and 1.2 s on the bottom ones. None is for 0.1 mm layers or for
Anycubic's resin. So 1.8 s at twice their layer height was lean, and the 2 s / 30 s waits of 23-elegoo have no
counterpart in them. Checked: the file is the size of 20-elegoo's and differs from it in 4073 bytes (the header and
each layer's exposure); UVtools reads 2.2 s, bottom 25 s x 3, waits 0 / 1.2 s, 15 transition layers. Delivered as
`2026-12-10 T saturn 2.2 only.goo`. Not printed.

## Plate V for the Saturn: T at 2.5 s with a 2 s wait (2026-12-10)

Print 24 (plate S, Anycubic) was perfect; 24-elegoo (plate T) printed with a brittle slab that barely unstuck and a
warp near the USB-C. The owner: "fix the elegoo and lets reprint". V gives the Saturn the two parts of the Anycubic's
recipe that have a counterpart on it:

    SATURN_RESIN=encrust/resin_saturn_25.toml make_goo.sh U_saturn K/sat_in K/sat_stage -1.23 -4.05 U.goo
    goo_slab.py U.goo U_slab.goo --layers 10;  cp U_slab.goo V_slab.goo;  goo_bottom_rest.py V_slab.goo 1.2 2.0

- Exposure 2.5 s: the one step that took the Anycubic from "some edge warp" (#23) to perfect (#24).
- A 2 s wait before each normal layer's exposure: of the two Saturn prints at 2.2 s, the one with it (23-elegoo) had
  the straighter edges. 23-elegoo also failed across a wall, cause unknown; if V fails the same way, the wait is it.
- Bottom layers as T and 20-elegoo (25 s x 3, 1.2 s wait): nothing in the file explains T's brittle slab, so they
  are left where the slab had come off in one piece.

Two changes at once, on purpose. U (2.5 s alone) was cut first and is kept in the work folder, not delivered.
Checked: V differs from U in 1022 bytes (the waits), U from T in 3067 (the exposures), same size; UVtools reads
2.5 s, bottom 25 s x 3, waits 2 / 1.2 s, 15 transition layers. Delivered as `2026-12-10 V saturn 2.5 wait 2.goo`.
Owner, 2026-12-10: printing it now, labelled **24g-2**; no result yet.

## Plate W: S with the locating ribs (2026-12-10)

On print 24 the owner saw the front stand out along the top edge. The model of `e47a18b` adds four locating ribs on
the back's tongue (2 mm wide, 0.15 mm proud, on its north and south faces) so the front seats flush; the bezel's STL
is byte-identical. W is S with that back half and nothing else: K's pose, K's support points, S's slab and settings.
From `enclosure/resin`, with `work/slicer-eval/final2/` left out of the paths:

    W/src/profile = J/in/profile with reference_shell.stl = ../out/shell.stl of e47a18b
    encrust/scripts/corner_inputs.py W/src W/in --bezel 45,100 --shell 45,80
    encrust/scripts/place_all.py W/in/shell_placed.stl encrust/supports_reference_weight.toml K/points.json shell W/base/shell.encrust   # and bezel
    encrust slice W/base/shell.encrust W/base/bezel.encrust --printer anycubic-photon-mono-m7-pro --material encrust/resin_print11.toml --no-anti-alias -o W/base/plate.pwsz
    PROFILE=W/in/profile encrust/scripts/run_stack.sh W/base/plate.pwsz W/v2 ref "Encrust 0.9.0" W
    encrust/scripts/add_slab.py W/v2/ref.pwsz W/v2/slab.pwsz
    encrust/scripts/set_settings.py W/v2/slab.pwsz W/R.pwsz --exposure 2.2 --bottom 4,35 --rest 2.0 --bottom-rest 30 --down 6 --lift 8,2 --bottom-lift 12,1,10
    encrust/scripts/set_settings.py W/R.pwsz W/W.pwsz --exposure 2.5

(`W/make_w.sh` runs the chain, `W/compare_w.py` the comparison.) The same chain run with the old back half gives
K's projects, `K_ref`, `K_slab`, R and S byte for byte, so whatever differs below comes from the model.

- The pose is K's (same `profile.json`); the bezel's placed STL and Encrust project equal K's. All 44 / 36 points were
  handled as in K: the same 42 / 28 stood, the same nudges and the same points left out; the back's 42 contacts are
  at K's coordinates.
- Zip: same members, same headers. Equal to S: settings and layer table (`layers_controller.conf`), resin file,
  software info, previews. Different: `print_info.json` (volume 26.7750 -> 26.7766 ml, and the cost from it; print
  time unchanged), and in `scene.slice` / `calc_layer_volumes.data` the area records of the 75 layers that changed.
- Pixels: 1024 layers each; 75 differ, in four runs of 17-18 layers (87-103, 337-353, 719-736, 969-985), one per rib;
  the slab's layers and the bezel's window are identical to S's in every layer. 39 705 pixels differ, 39 702 added
  (about 9 925 per rib: 0.41 mm3, the rib's volume), 3 removed. Mapped back to the back half's model frame
  (`pwsz.to_model`), 39 698 lie within 0.3 mm of the rib boxes. The other 7 are single pixels on the tongue's north and
  south faces (on the old surface, 4-28 mm along), which the new model splits into other triangles around the ribs;
  none is on a support.
- UVtools: 2 islands and 1 suction cup, as S. Resin traps 31 against 30: the one new trap is 8 px2 in one layer (733),
  a 1-2 px hairline at the root of the north-west rib's east end; one trap at layers 164-169, where W's pixels equal
  S's, is grouped differently (W's grouping is what UVtools listed for K). `check.py` reads as for K: 42 / 28 contacts,
  no support group off the plate, the bezel's north hook the only island.

Not checked: the ribs' fit after printing, or anything in the printer. To be printed as S: Intelligent Release and Off
Compensation unticked. Delivered as `2026-12-10 W locating ribs.pwsz`. Not printed.

## Plate Y for the Saturn: V with the back on its north-east corner (2026-12-11)

On the Saturn the back comes out bent where, in K's pose, the wall beyond the USB-C opening and the wall beyond the
airgap window start in mid-air; in J's pose those walls grow from the floor. Y is V with that one change: the back
in J's pose and with J's points, the bezel in K's (45,100, the same in J and K) with K's points. Model: HEAD's
`../out/shell.stl` and `bezel.stl`, the same geometry as J's, K's and V's halves. From `enclosure/resin`, with
`work/slicer-eval/final2/` left out of the paths (`Y_saturn/make_y.sh` runs the chain, `Y_saturn/compare_y.py` the
comparison with V):

    Y_saturn/src/profile = J/in/profile with reference_shell.stl = ../out/shell.stl
    encrust/scripts/corner_inputs.py Y_saturn/src Y_saturn/in --bezel 45,100 --shell -135,80
    encrust/scripts/place_all.py Y_saturn/in/shell_placed.stl encrust/supports_reference_weight.toml Y_saturn/points.json shell Y_saturn/base/shell.encrust   # and bezel
    Y_saturn/sat_in, Y_saturn/sat_stage: the back and its points moved by -11.75, +13.5 mm, the bezel left
    SATURN_RESIN=encrust/resin_saturn_25.toml make_goo.sh Y_saturn/goo Y_saturn/sat_in Y_saturn/sat_stage -1.23 -4.05 Y.goo
    goo_slab.py Y.goo Y_slab.goo --layers 10;  cp Y_slab.goo Y_final.goo;  goo_bottom_rest.py Y_final.goo 1.2 2.0

(`points.json`: the key `shell` of `J/points.json`, `bezel` of `K/points.json`.) The points stood exactly as in J's
and K's plates: 42 of 46 on the back (the same 4 left blocked) and 28 of 36 on the bezel; on the Saturn all 42 / 28
stood again, none moved.

- Staging differs from K's 9.5 mm toward the bezel: in J's pose the back's low-corner feet reach 5.4 mm past its end
  toward the bezel, and side by side its shadow touched the bezel's, so `goo_slab.py` drew one slab under both
  (4624 mm2). Moved 2.25 mm further and 13.5 mm across the plate, each half keeps its own slab, 3.3 mm apart
  (V: 2.0); slab box x 4.09-207.87 of 211.68 mm, y 32.5-71.3 of 118.37 (V: x 3.75-207.87, y 44.9-74.5).
  First layer 3705 mm2 (V: 3477), largest slab layer 4108 (V: 3868).
- Settings equal to V's: header (2.5 s, bottom 25 s x 3, 15 transition layers, waits 2.0 / 1.2 s, 0.1 mm) and every
  layer's own record (z, exposure, wait), 1024 layers each.
- The bezel stands where V has it: inside its slab's region, every layer image equals V's, pixel for pixel.
- UVtools: 2 islands (the bezel's north hook, as V; and 3 px on the back at layer 816 that joins the body 0.1 mm
  higher, as in J), 17 resin traps (V: 21), 1 suction cup (V: 1).

Not checked: anything in the printer; the header's volume and time describe the file without the slab, as in V.
Delivered as `2026-12-11 Y saturn back on NE corner.goo`. Not printed.

## Plate X: S with the back 0.3 mm longer at each end, for the Anycubic (2026-12-11)

Owner's calipers on print 24 (`prints.md`): the front prints 0.6 mm longer than the back at the seam and its window
1.3 mm long, while the display already sits tight in its pocket, so the front cannot be shrunk. X is S with the back
from `BACK_ENDS_OUT=0.3 ENCLOSURE_OUT=X/model enclosure/generate.py` (the back's outer wall 0.3 mm further out at its
north and south ends below the seam, draft kept; tongue, hook, fills and pocket unchanged; plate W's ribs are gone
from the model, `9adba6d`), then W's chain (`X/make_x.sh X/plate X/model/shell.stl X`): K's pose and points (42 / 28
contacts), the slab, R's settings, 2.5 s. The back's lowest corner moved with its end, so the back sits 0.21 mm
higher and 0.21 mm along x on the plate (1025 layers, S 1024); the bezel differs from S by 20 pixels. In the file the
back's north end, just under the seam, reaches y 3.182 (S 2.883); its width is S's. Delivered as
`2026-12-11 X back ends 0.3 anycubic.pwsz` (md5 0813b4fc57a80fe94cf75dfba06aff6e), to be printed as #24, Intelligent
Release and Off Compensation unticked. Not printed.

## Plate Z for the Saturn: V with X's back (2026-12-16)

The owner, on print #25 (plate X, Anycubic): "since it came out so well, can you open it in saturn". Z is V (24g-2:
K's Saturn staging, `resin_saturn_25.toml`, 10-layer slab, waits 1.2 / 2.0 s) with X's back, the outer wall 0.3 mm
further out at its north and south ends, and X's stood points; the bezel is K's, as in V and X.
`work/slicer-eval/final2/Z_saturn/make_z.sh` runs it:

    Z_saturn/sat_in, Z_saturn/sat_stage: X/plate/in and X/plate/base, the back and its points moved by -9.5, 0 mm
    SATURN_RESIN=encrust/resin_saturn_25.toml make_goo.sh Z_saturn/goo Z_saturn/sat_in Z_saturn/sat_stage -1.23 -4.05 Z.goo
    goo_slab.py Z.goo Z_slab.goo --layers 10;  cp Z_slab.goo Z_final.goo;  goo_bottom_rest.py Z_final.goo 1.2 2.0

All 42 / 28 points stood, none moved. Against V (`Y_saturn/compare_y.py`, log `Z_saturn/compare_v.log`): every header
setting equal; 1025 layers (V: 1024; the 1025th lights 0.011 mm2, as X on the Anycubic); in the bezel's region one
layer differs, by 34 pixels (0.007 mm2); two slabs 2.25 mm apart (V: 2.03), slab box x 3.36-207.87 of 211.68 mm.

The 0.3 mm per end was sized on the Anycubic's print #24 (its front 0.6 mm longer than its back). On the Saturn's
24g-2 the front was to size and the back short toward its USB-C side only (92.9 / 92.1 / 91.5 against the front's
92.9): by those readings Z's back comes out about 0.6 mm long on the west side and 0.8 short on the east.
Delivered as `2026-12-16 Z saturn back ends 0.3.goo`. Not printed.

## Plate AA: the rounded case, two trays, two covers, two caps (2026-12-18)

The owner's order: one plate with one case (every sharp 90 degree edge rounded), one or two battery holders (now
with a sliding cover), two joystick caps (their socket vented), for the Anycubic; then the same for the Saturn.
Model: `generate.py` of this commit; the back from `BACK_ENDS_OUT=0.3,0.15` (print #25, 0.3 at both ends: top edge
perfect, the back slightly proud at the bottom). From `enclosure/resin`, with `work/slicer-eval/final2/` left out:

    AA/model = shell.stl (the variant), bezel.stl, tray.stl, cover.stl; cap2.stl, cap4.stl from joycap.py 5.33 OUT 2|4
    AA/src/profile = J/in/profile with reference_shell.stl and reference_bezel.stl from AA/model
    encrust/scripts/corner_inputs.py AA/src AA/in --bezel 45,100 --shell 45,80          # K's pose
    encrust/scripts/corner_points.py AA/in AA/points_new.json                           # J's rules on the new mesh
    encrust/scripts/place_all.py AA/in/shell_placed.stl encrust/supports_reference_weight.toml AA/points_new.json shell AA/base/shell.encrust   # and bezel
    encrust/scripts/extra_parts.py encrust/plate_aa_extra.json AA/extra                 # the other six parts, and the standing ones' points
    encrust/scripts/place_all.py AA/extra/trayB_placed.stl ... AA/extra/points.json trayB AA/base/trayB.encrust             # and trayA, coverB
    encrust estimate AA/extra/coverA_placed.stl --printer ... --material ... --json --project-out AA/base/coverA.encrust   # and cap2, cap4: no supports
    encrust slice AA/base/{shell,bezel,trayA,trayB,coverB,coverA,cap2,cap4}.encrust --printer anycubic-photon-mono-m7-pro --material encrust/resin_print11.toml --no-anti-alias -o AA/base/plate.pwsz
    PROFILE=AA/in/profile encrust/scripts/run_stack.sh AA/base/plate.pwsz AA/v2 ref "Encrust 0.9.0" AA
    encrust/scripts/add_slab.py AA/v2/ref.pwsz AA/v2/slab.pwsz --skip 14,9,66,39 --skip 86,8,98,20 --skip 86,26,98,38
    encrust/scripts/set_settings.py AA/v2/slab.pwsz AA/R.pwsz --exposure 2.2 --bottom 4,35 --rest 2.0 --bottom-rest 30 --down 6 --lift 8,2 --bottom-lift 12,1,10
    encrust/scripts/set_settings.py AA/R.pwsz AA/AA.pwsz --exposure 2.5

- **The halves**: K's pose. The points are `corner_points.py`'s on the new mesh, not K's list: 46 / 34 asked, 44 / 26
  stood (X: 42 / 28), the same nudges and the same points left blocked as in X; every K point but its hand-added one
  has a new point within 1.5 mm.
- **Trays** (both on a corner on supports, as the halves): `trayB` seat up (45, 80; 36 contacts), `trayA` seat down
  (45, 100; 31 contacts). A tray lying on the plate was sliced first and withdrawn: UVtools lists it as one suction
  cup of 48 x 24 mm over its whole height (a ring closed by the plate, open to the film).
- **Covers**: `coverA` lying on the plate on its outer face, no supports; `coverB` on its head's corner (225, 115),
  15 contacts: on the head and seven braces on its inner face, none on the rails' flanks.
- **Caps**: pad on the plate, no supports: `cap2` two vents, `cap4` four.
- `add_slab.py --skip`: the three parts that lie on the plate get no slab (it would fill the cover's and the caps'
  outlines); five slabs. First layer 8112 mm2, largest slab layer 8963 mm2 (X: about 3900; print 14: 6536), 43.4 ml.
- **Settings: print #24's, unchanged.** Against X's file (`AA/compare_x.py`): the resin block is byte-identical and
  no layer's exposure or lift differs; 1023 layers (X 1025). The research asked for one more setting, a wait before
  the lift; the file format has no field for it (`sla-enclosure/research/resin-parameters.md`).
- Checks: `check.py` reads 44 / 26 contacts, no island over 0.05 mm2 on the back, the bezel's north hook the only one
  on the front (as K). UVtools: 4 islands (the hook, and three single pixels on the back at layers 122 and 347),
  52 resin traps, 2 suction cups (the back's own, as K; and 1.9 mm3 on `trayA` over layers 77-83).

Not checked: anything in the printer. The cover, the vents, the rounded edges, both tray poses and a plate this full
have never printed. Delivered as `2026-12-18 AA rounded case tray caps.pwsz` (md5 7bf63524c2b891b36448c3f5c8ca9535), to
be printed as #24: Intelligent Release and Off Compensation unticked.

### AA for the Saturn

`AA_saturn/make_aa_saturn.sh`: AA's placed STLs and stood points, the back and its points moved 9.5 mm toward the
bezel (K's Saturn staging), then everything by -1.36, -4.4 mm; all 44 / 26 / 31 / 36 / 15 points stood, none moved.
Settings: plate T's (24-elegoo), `resin_saturn_22.toml`: 2.2 s, bottom 25 s x 3, 15 transition layers, no wait before
the normal layers, 1.2 s before the bottom ones. Reason: of the Saturn's 0.1 mm prints, every one that lost or broke
a half had the 2 s wait (23-elegoo, 25-elegoo, Z); none without it did (#16, 20-elegoo, 24-elegoo). 2.5 s has never
run there without the wait. Z2 (2.5 s, the wait, bottom 35 s x 5) was started on 2026-12-16; its result is not known.

    goo_slab.py AA_saturn/goo/AA.goo AA_saturn/AA_final.goo --layers 10 --skip 150,84,197,114 --skip 115,103,127,115 --skip 115,85,127,97

(`--skip` boxes are in the file's own image, which is the plate turned 180 degrees.) Against T's file: every header
setting and every layer's exposure and wait equal; 1023 layers; five slabs, lit box x 3.7-207.9 of 211.68 mm,
y 5.5-112.8 of 118.37; lit area per layer as the Anycubic file's. Delivered as `2026-12-18 AA saturn 2.2 no wait.goo`
(md5 1d4b9f05f8991e351241755935d7d6a4). Not printed.

Owner, 2026-12-18, on plate AA's print: the cover lying on the plate (coverA) is a disaster; never again. The next
plate's replacement is `plate_ab_cover.json` (an `extra_parts.py` spec, part coverC): corner 260, 87, the end bar down,
16 points asked and 16 standing with `supports_reference_weight.toml`, all on the end bar's rounded outer edge
(model x >= 49.39, z <= -16.93), no face looking down above the start zone. A lean of exactly 90 has no single
lowest vertex and `extra_parts.py` stops on it.

## Plate AB: AA with both covers standing, more exposure, a softer slab on the Anycubic (2026-12-19)

The owner's order after AA: no cover on the plate, "a bit more exposure", and on the Anycubic a slab that is not
brittle as before but does not come off the plate by accident. Model, poses and points are AA's; `coverA` is replaced
by `coverC` (`plate_ab_cover.json`, 16 contacts). `AB/base` = AA's projects of the other seven parts and `coverC.encrust`.

    encrust slice AB/base/{shell,bezel,trayA,trayB,coverB,coverC,cap2,cap4}.encrust --printer anycubic-photon-mono-m7-pro --material encrust/resin_print11.toml --no-anti-alias -o AB/base/plate.pwsz
    PROFILE=AA/in/profile encrust/scripts/run_stack.sh AB/base/plate.pwsz AB/v2 ref "Encrust 0.9.0" AB
    encrust/scripts/add_slab.py AB/v2/ref.pwsz AB/v2/slab.pwsz --skip 86,8,98,20 --skip 86,26,98,38
    encrust/scripts/set_settings.py AB/v2/slab.pwsz AB/R.pwsz --exposure 2.2 --bottom 4,35 --rest 2.0 --bottom-rest 30 --down 6 --lift 8,2 --bottom-lift 12,1,10
    encrust/scripts/set_settings.py AB/R.pwsz AB/AB.pwsz --exposure 2.8 --transition 4

- **Exposure 2.8 s** (AA 2.5).
- **Slab**: the four bottom layers that hold the plate are as they were (35 s, 30 s rest, lift 12 mm at 1 mm/s). The
  exposure then comes down in 4 layers instead of 15 (`set_settings.py --transition`, new): the slab's layers get
  35, 35, 35, 35, 28.6, 22.1, 15.7, 9.2, 2.8, 2.8 s (AA: 35 x 4, then 33.0 down to 22.8), 221 s in all against 307.
  The slab that came off in one piece (bottom 25 s x 3, 15 transition layers, prints 14 to 21) got 209 s, 75 of them
  in its bottom layers. Written in the resin block (`transition_layercount`) and in every layer's row, so either
  reading gives the same. The supports' first 0.9 mm above the slab now print at the normal exposure.
- Against AA's file: the resin block differs in `transition_layercount` and `exposure_time` only; no layer's lift
  differs. 1023 layers, six slabs (the caps none), first layer 7234 mm2, largest slab layer 8067 mm2, 43.9 ml, 3.0 h.
- Checks: `check.py` as AA (no island over 0.05 mm2 on the back, the bezel's hook on the front); UVtools 4 islands
  (AA's four), 55 resin traps (AA 52), 2 suction cups (AA's two).

Not checked: anything in the printer. 2.8 s, the short transition and `coverC`'s pose have never printed. Delivered as
`2026-12-19 AB anycubic 2.8 soft slab.pwsz` (md5 c953ec3904861b25b8c88380fb1af94e), to be printed as #24: Intelligent
Release and Off Compensation unticked.

### AB for the Saturn

`AB_saturn/make_ab_saturn.sh` (AA's script with `coverC` for `coverA` and `resin_saturn_25.toml`): 2.5 s, otherwise
plate T's settings (bottom 25 s x 3, 15 transition layers, no wait before the normal layers, 1.2 s before the bottom
ones). All 44 / 26 / 31 / 36 / 15 / 16 points stood, none moved. 2.5 s has not run on the Saturn without the 2 s wait.

    goo_slab.py AB_saturn/goo/AB.goo AB_saturn/AB_final.goo --layers 10 --skip 115,103,127,115 --skip 115,85,127,97

Against AA's Saturn file: the header differs in the exposure (and time, volume, weight) only; every layer's rest equal;
1023 layers; six slabs, first layer 7214 mm2, largest slab layer 8068 mm2. The slab's exposures are unchanged (the
owner asked for the Anycubic's). Delivered as `2026-12-19 AB saturn 2.5 no wait.goo`
(md5 61337e0e1348f15015632d3b7f2294c3). Not printed.

## Plate AC (Anycubic) and AB at 0.05 mm (Saturn), 2026-12-21

The owner on AB: the Anycubic print (#27) is the best so far, but the front has to be stretched over the back to
snap, most easily toward the bottom; the Saturn print (27-elegoo) split along the layer lines in many places.

**AC, Anycubic.** AB with one change: the bezel from `FRONT_SOUTH_OUT=0.15` (`generate.py`, new: the bezel's south
wall, outer face and skirt, 0.15 mm further south, so the slot round the back's tongue is that much longer and the
front's south face ends up where the stretched one sits now).

    AC/trial/board/wallet.kicad_pcb = today's board less the footprint H5; AC/trial/3d -> the repo's 3d/
    ENCLOSURE_BOARD=AC/trial/board/wallet.kicad_pcb ENCLOSURE_OUT=AC/gen BACK_ENDS_OUT=0.3,0.15 FRONT_SOUTH_OUT=0.15 generate.py
    AC/src/profile = AA/src/profile with reference_bezel.stl from AC/gen
    corner_inputs.py, corner_points.py, place_all.py (shell, bezel) as AA; the other six projects are AB's
    slice, run_stack.sh, add_slab.py, set_settings.py as AB

- The board got a fourth screw hole (H5, `228aeb7`) on 2026-12-19, and the generator takes it as a screw. This plate
  is for the boards in hand, so it is built from a copy of the board without H5: three screws, as AB. Checked: the
  back's STL is AA's byte for byte once placed, the tray and cover unchanged, the bezel differs only at its south
  end (y -90.02 to -83.71, by 0.15 mm at most).
- Bezel points: 37 asked, 29 stood (AB: 34 / 26; the moved wall is at the corner it stands on). Back 44, as AB.
- Settings: AB's (2.8 s, bottom 35 s x 4, 4 transition layers): the resin block is identical to AB's file and no
  layer's exposure or lift differs. 1024 layers, first layer 7235 mm2, largest slab layer 8069 mm2, 43.9 ml, 3.0 h.
- Checks: `check.py` no island over 0.05 mm2 on either half (the bezel's hook reads 0.0498); UVtools 4 islands,
  51 resin traps, 2 suction cups (AB: 4, 55, 2).

Delivered as `2026-12-21 AC front south 0.15.pwsz` (md5 06353868a83e5cec34fbdcc3958d4206), to be printed as #24. Not printed.

**AB at 0.05 mm, Saturn.** `AB_saturn_005/make_ab_saturn_005.sh`: AB's Saturn plate (same models, places and stood
points; all 44 / 26 / 31 / 36 / 15 / 16 stood) with `resin_saturn_print9.toml`, the owner's own Elegoo profile:
0.05 mm layers, 2.3 s, bottom 32 s x 5, 10 transition layers, no wait before the normal layers, 1.2 s before the
bottom ones. Why: on the Saturn every 0.1 mm print was fragile, broke, lost a half or split (20-elegoo, 23-elegoo,
25-elegoo, Z, 27-elegoo; 24-elegoo and 24g-2 came out whole), at 1.8 to 2.5 s, which is no more than that profile
gives a layer half as thick; both prints at 0.05 mm (12-elegoo with this profile, #16 at 1.8 s) came out whole.

    goo_slab.py AB_saturn_005/goo/AB.goo AB_saturn_005/AB_final.goo --layers 20 --skip 115,103,127,115 --skip 115,85,127,97

Against 12-elegoo's file (`2026-12-03 C new model saturn.goo`): every header setting equal (layer count, time,
volume aside), the first 18 layers' exposures and rests equal. 2045 layers, six slabs of 1 mm, first layer 7218 mm2.
Delivered as `2026-12-21 AB saturn 0.05 print9.goo` (md5 759b74a2f909002f13e0aa999a31ab88). Printed as 28-elegoo (owner, 2026-12-22: the best result so far; the slab
extremely stuck and in little pieces; one of the two covers missing).

## Plate AD: covers with a grip, three of them; a softer slab on the Saturn (2026-12-22)

The owner on 28-elegoo: the best result so far, the sizing right, almost no warp. Three things to fix: the slab
(extremely stuck, came off in little pieces), one of the two covers missing entirely, and the cover that printed has
no grip notch. The two printers' settings differ from here on: the Anycubic stays on 0.1 mm at 2.8 s (#27, its best),
the Saturn on 0.05 mm at 2.3 s (28-elegoo).

Printed as #29 (Anycubic) and 29-elegoo (Saturn), reported 2026-12-23: the slab near perfect on both (the Saturn's
broke one piece), so both slab recipes stay. Covers: the Saturn gave one of three, the Anycubic had two failed
pieces; details in `../prints.md`.

**The cover** (`generate.py`, `COVER_GRIP`): three grooves across its outer face at the head's end, 0.5 mm deep, a
steep wall toward the way out and a ramp behind it; the 0.7 mm chamfer in the head's top edge is gone. Tray unchanged
(its STL is AA's byte for byte). `plate_ad_covers.json`: `coverB` and `coverB2` on the head's corner with seven braces
on the inner face (AA's `coverB`, 14 contacts each), `coverC` on its end bar (AB's, 16 contacts), the caps moved to
x 66 to make room. Which pose lost its cover on 28-elegoo is not known; two trays need two covers, so three print.

    ENCLOSURE_BOARD=AC/trial/board/wallet.kicad_pcb ENCLOSURE_OUT=AD/gen BACK_ENDS_OUT=0.3,0.15 FRONT_SOUTH_OUT=0.15 generate.py   # AD/model/cover.stl
    encrust/scripts/extra_parts.py encrust/plate_ad_covers.json AD/extra
    encrust/scripts/place_all.py AD/extra/coverB_placed.stl encrust/supports_reference_weight.toml AD/extra/points.json coverB AD/base/coverB.encrust   # and coverB2, coverC
    encrust estimate AD/extra/cap2_placed.stl ... --project-out AD/base/cap2.encrust                                               # and cap4

**To cut plate AD again**, start from `../plates/ad/`: the Encrust projects of both plates (each part's mesh, place and
every support) and the Anycubic's container and profile. No other step needs `work/`. Anycubic: the commands below with
`plates/ad/anycubic/*.encrust` and `stack_to_pwsz.py --profile plates/ad/anycubic/profile`; the result is the delivered
file byte for byte. Saturn: `encrust slice plates/ad/saturn/{shell,bezel,trayA,trayB,coverB,coverB2,coverC,cap2,cap4}.encrust
--printer elegoo-saturn-4-ultra-16k --material encrust/resin_saturn_print9_soft.toml --no-anti-alias -o AD.goo`, then
`goo_bottom_rest.py AD.goo 1.2`, then the `goo_slab.py` line below; only the header's creation time differs.

**AD, Anycubic.** AC's halves (the front's south wall 0.15 mm out) and trays, the three covers, the caps.

    encrust slice AD/base/{shell,bezel,trayA,trayB,coverB,coverB2,coverC,cap2,cap4}.encrust --printer anycubic-photon-mono-m7-pro --material encrust/resin_print11.toml --no-anti-alias -o AD/base/plate.pwsz
    PROFILE=AC/in/profile encrust/scripts/run_stack.sh AD/base/plate.pwsz AD/v2 ref "Encrust 0.9.0" AD
    encrust/scripts/add_slab.py AD/v2/ref.pwsz AD/v2/slab.pwsz --skip 60,8,72,20 --skip 60,26,72,38
    encrust/scripts/set_settings.py AD/v2/slab.pwsz AD/R.pwsz --exposure 2.2 --bottom 4,35 --rest 2.0 --bottom-rest 30 --down 6 --lift 8,2 --bottom-lift 12,1,10
    encrust/scripts/set_settings.py AD/R.pwsz AD/AD.pwsz --exposure 2.8 --transition 4

- Settings: AC's. Against AC's file: the resin block identical, no layer's exposure or lift differs. 1024 layers,
  seven slabs, first layer 8100 mm2 (AC 7235), largest slab layer 9047 mm2, 46.5 ml, 3.0 h.
- Checks: `check.py` no island over 0.05 mm2 on either half; UVtools 5 islands (AC's four and the second corner
  cover's single pixel, the twin of the first's), 48 resin traps, 2 suction cups. No cover section starts in mid-air
  at 0.05 mm steps in either pose.

Delivered as `2026-12-22 AD anycubic grip covers.pwsz` (md5 3fe369c2b2c449be29826e5e7914fe34), to be printed as #24:
Intelligent Release and Off Compensation unticked. The slab is AB's (bottom 35 s x 4, 4 transition layers).

**AD, Saturn.** `AD_saturn_005/make_ad_saturn_005.sh`: 28-elegoo's halves and trays (AB's: the Saturn's sizing is
right, so no `FRONT_SOUTH_OUT`), the three covers, the caps; all 44 / 26 / 31 / 36 / 14 / 14 / 16 points stood.
`resin_saturn_print9_soft.toml` is `resin_saturn_print9.toml` with bottom 3 layers (5) and 4 transition layers (10).

    goo_slab.py AD_saturn_005/goo/AD.goo AD_saturn_005/AD_final.goo --layers 20 --skip 141,103,153,115 --skip 141,85,153,97

- **Slab**: its 20 layers get 32, 32, 32, 26.1, 20.1, 14.2, 8.2 s and then 2.3 s: 195 s in all, against 343 s on
  28-elegoo (32 s x 5, ten transition layers down to 5.0 s). The 0.1 mm slab that came off in one piece on both
  printers got 209 s. The three layers on the plate keep 32 s and their 1.2 s rest.
- Against 28-elegoo's file: the header differs in the bottom layer count, the transition count, time, volume and
  weight only; layers 3 to 14 differ in exposure (and layers 3, 4 in the bottom layers' rest), no other layer's
  record differs. 2045 layers, seven slabs, first layer 8082 mm2 (28-elegoo 7218), largest slab layer 9067 mm2.

Delivered as `2026-12-22 AD saturn 0.05 soft slab.goo` (md5 8378a7933c24a5222a3f00f50b0a8cab). The first layer is
12 % larger than 28-elegoo's.

## Plate AE: the case for the receptacle boards, both covers fully supported (2026-12-26)

**Do not print** (2026-12-29): its halves have the old joint. The new one (loose rim, no snap) has not been sliced yet.

For the boards of batch W2026122615140749 (pack receptacle, four screws); no earlier board
works with its pack, the four-screw v4 · H5 ones included: their bare pads sit too deep for the pins.
Today's model: the latch, the corners that cannot bind, and the cover's new snap and grip. Settings as in the table
above: no layer's row differs from plate AD's on either printer.

- **Covers**: two, both on the head's corner (225, 115), 28 supports over the inner face besides the 7 at the corner.
- **Trays**: both at 225, 80 (30 contacts), so the thin latch lever is on the upper side; one support on its side edge,
  none on its thumb face. At the old roll of 45 the lever took three or four.
- **Start finder** (`corner_points.py`, `extra_parts.py`): a level edge has no single lowest vertex, so the back's
  start 28 mm up (the pack channel's edge at the side wall) got no support; level neighbours now count as one place.
- Halves: 46 / 27 contacts (Saturn's bezel 30). Encrust finds no unsupported island on either plate.
- `add_slab.py --skip 102,8,114,20 --skip 102,26,114,38`; `goo_slab.py --layers 20 --skip 99,102,111,115 --skip 99,84,111,97`.
- Spec `plate_ae_extra.json`; projects in `../plates/ae/` (no `coverC`), re-cut as plate AD's.

Delivered as `2026-12-26 AE anycubic new boards.pwsz` (md5 192aa5a25ee94d01a6fa7b3e5103aeaf; untick Intelligent Release and Off
Compensation) and `2026-12-26 AE saturn 0.05 new boards.goo` (md5 00e27f85d823d15c569d8c35f32d8a82). Not printed.

## Plate AF: two fronts on opposite corners, to find why the joystick's hole sits off-centre (2026-12-29)

The owner asked for a test plate measured before and after the post-cure. Two copies of the front and nothing else: `frontL`
is plate AE's (roll 45, lean 100: it stands on its lower-left corner, seen from the front) with AE's stood supports, `frontR`
the same mesh rolled -45, on its lower-right corner. Each printer keeps its own front from AE (the Anycubic's with
`FRONT_SOUTH_OUT=0.15`). Settings are AE's: no layer's row differs on either printer.
An offset that swaps sides between the two comes from how the part stands; one that appears only after the post-cure comes
from the cure; one that is there before it and on the same side in both comes from the front's shape or the resin.

- `../plates/af/setup.py` places the parts and picks the points, `make_af.sh any|sat` stands the supports, slices and adds the slabs
  (both from `work/slicer-eval/final2/AF/`); the Encrust projects are in `../plates/af/`.
- Contacts: left 27 (Saturn 30), right 28 (38 asked; those left out are the spots left out on the left front too, plus one at the airgap
  window's edge that joins the body in its first layer).
- UVtools: Anycubic no island, 18 resin traps, 3 suction cups; Saturn one 1-pixel island, 39 and 3. The cups are the right front's
  three screw posts, 0.7 mm tall: their vents are cut for the other corner. Slabs 3994 and 4075 mm2.

Delivered as `2026-12-29 AF anycubic two fronts.pwsz` (md5 afb3993df46726933a398066ddce55a6; untick Intelligent Release and Off
Compensation) and `2026-12-29 AF saturn two fronts.goo` (md5 9513080e5fb241b7a48a022a355763bc). Printed 2026-12-29:
the pose is the cause (`../prints.md`). The Anycubic lost the right front early: its base alone was in the vat.
