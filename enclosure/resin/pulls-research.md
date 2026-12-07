# The pulls: what the literature says, what our data allows, what to try

Written 2026-12-07. Web and paper research (seven parallel threads), checked against `pulls.md`, `prints.md`
and the book rules in `sla-enclosure/`. Nothing here has been printed. The owner's observations are taken as
facts; everything marked **[I]** is my inference and is not established.

Grades on every claim: **[P]** measured or peer-reviewed, **[M]** maker's guidance, **[E]** experienced
practitioner (instrumented or long practice), **[A]** forum anecdote, **[I]** inference made here.
Source numbers like (S12) point to section 6. Quotes were pulled through page-extraction tools; a few sources
were only reachable as search extracts and are marked "extract only" in section 6.

## 1. Verdict

**The literature does not settle which mechanism makes the pulls, and our prints so far cannot settle it
either.** Three mechanisms survive our data. In every pose we have printed they sit in the same place, so the
prints could not tell them apart: where each half begins it is at once (a) a thin, soft, half-cured skin,
(b) the spot most rigidly tied to the plate, and (c) the shallowest surface that faces the plate.

1. **A thin soft start, bent and frozen.** The first 1-5 layers above the supports are a film about 300 times
   less stiff in bending than a 2 mm wall, made of resin at roughly half conversion. Release, approach and the
   film's own shrinkage bend it; the next layer cures onto the bent shape. Known on Formlabs machines as the
   flat edge "printing right after the supports are ending" (S20) and as "crowned features around the contact
   point" (S21). Confidence that this contributes: **medium**. Nobody has measured it.
2. **Shrinkage against rigid anchors.** Material held by a stiff slab and short supports cannot shrink; material
   above it can. Result: a band at the start that is slightly oversize and walls that lean relative to it.
   Measured on bottom-up DLP as walls "more narrow in the horizontally connected regions" and flaring where free
   (S1). Confidence that this contributes: **medium**. It is the only candidate that predicts "more supports do
   not help".
3. **Cure-through.** Light passes through each new layer and cures resin on its plate side. Every surface that
   faces the plate grows toward the plate; a surface at 45 degrees grows 0.7 of that, a near-vertical one 0.17
   (S11; the factors are geometry, S13). It cannot curl an edge. It can make one half "visibly larger" where its plate-facing wall meets the
   other half's film-facing wall. Confidence for the **size steps**: **medium**. For the pulls themselves: low.

Our data contradicts these, plainly: anything in wash, drying or post-cure (the pulls are there off the
printer); bottom and transition exposure (they end 1.8 mm above the plate, the halves start at 5 mm); stretching
of the supports along their axis under peel (micrometres, and more supports did not help); classic curl of
unsupported spans as the main cause (its remedy is closer supports, which failed; its direction is away from
the plate); the slicer; the model's outlines.

Two of our "it did not move" results are weaker than they look. 2.1 to 1.8 s is a 14 % dose step: every
mechanism predicts a change too small to see (S8, S9). 0.1 to 0.05 mm at the same exposure moves the candidates
in opposite directions. And the Elegoo is not "the same slice with a tilting vat": its tank is held at 30 °C,
its film, light engine and pixels differ (S30, S31). So that result does not prove a peel cause.

**The top three things to change**

1. **Start each half in sacrificial material, off the seam.** A small solid starter fused to the outer corner
   only (not to the seam edge), cut off and sanded later. It moves the bad first millimetres out of the part
   under all three mechanisms. It is the one remedy our own log supports (print 20: "looks better where the
   cube is") and the block of print 20 failed only because it covered the seam.
2. **Give the layer time and warmth, and confirm the printer runs our file.** Rest before exposure 0.5 s to
   2-3 s, a 1-2 s wait before lift, vat heater at a fixed 30 °C, exposure up toward 2.2-2.5 s. Our 0.5 s rest is
   at the bottom of every published range. Anycubic's own profile for this resin is 2 s at 0.05 mm; we run less
   light on layers twice as thick. First check that "Intelligent release" is off and time a layer: the M7 Pro
   can change lift height and rest time by itself (S28, S29).
3. **Measure and compensate the plate-facing growth and the XY offset.** A roof coupon gives the cure-through
   depth; then remove that many layers from plate-facing skins in our own files, as Formlabs' "Z-Bleed
   Compensation" does (S14). Fit scale and per-face offset from one bar with six lengths (S10). Keep both halves
   in the same pose on the same corner so what is left is the same on both.

The cheapest next step is not a print. Section 5 lists what to look at on prints 18, 20 and 21; two of those
checks can confirm or kill cure-through as the cause of the nail-catch steps today.

## 2. Section A: mechanisms against our observations

### 2.1 Two facts from the files that change the reading (computed 2026-12-07 from the poses' rotations)

**Which walls faced the plate.** "Plate-facing" means the surface starts in liquid resin with nothing printed
between it and the plate. The angle is from vertical.

| Pose | Back: plate-facing | Bezel: plate-facing | At the seam |
|---|---|---|---|
| Print 11's (7-16) | North end wall (camera end) at 63°, inside at 26° | South end wall (joystick end) at 61°, inside at 29° | Opposite ends |
| J (18, 20) | East and north side walls at 44°, outside at 10° | West and south side walls at 44°, outside at 10° | Everywhere one half's wall faced the plate and the other's faced the film |
| K / N (21) | West and south side walls at 44°, outside at 10° | West and south side walls at 44°, outside at 10° | The same walls on both halves |

So in print 11's pose the wall that warped (the back's camera end, the bezel's joystick end) was not only the
start: it was also a wall lying 27-29° from horizontal and facing the plate. And in print 18 any growth of
plate-facing walls put the bezel proud along the west and south sides and the back proud along the east and
north, all the way round. Print 21 removed that by construction. This is a confound in every result so far, and
it is checkable on prints in hand (section 5).

**How stiff the starts are [I].** Beam formulas with a green modulus of 1 GPa assumed (S1 measured about 1 GPa
at half conversion; a dental resin went from 73 to 1093 MPa between 47 and 66 % conversion, S2):
- The 4 mm supports at the low corner stretch micrometres under any plausible peel load. Axial compliance is
  not the story there. `pulls.md` already suspected this.
- Sideways it is the opposite. One gram-force (0.01 N) moves the tip of a single 1.16 mm column about 1 mm at
  30 mm height and about 2 cm at 80 mm. The single supports under the back's wall openings were 80 mm tall in
  prints 18 and 20 and 24-33 mm in print 21. A wall section that starts on one such column is not located
  sideways at all until it joins the walls beside it.
- A 0.3 mm skin is about 300 times less stiff in bending than a 2 mm wall of the same material.

### 2.2 The table

"Pred." is what the mechanism predicts. Our observations are abbreviated: OFF = present straight off the
printer; EXP = not moved by 2.1 to 1.8 s; LH = not moved by 0.05 mm layers; SUP = not cured by many more
supports; POSE = place follows the pose; ELE = much less toward the plate on the Elegoo; BLK = better over the
fused block; N21 = better with same corner plus slower lift.

| # | Mechanism | Where, which way, what moves it (pred.) | Against our data | Standing |
|---|---|---|---|---|
| 1 | Thin soft start bent by release or approach and frozen by the next layer (S20, S21, S11 "layer bulging") | First layers above supports; worst on long or shallow starts and at lone supports; toward the film if peel does it, toward the plate if approach or spring-back does it. Moved by lift speed, rest times, resin temperature, start shape | OFF yes. POSE yes. BLK yes. N21 yes. ELE yes. EXP, LH: no clear prediction. SUP: weak fit (more tips, same thin skin) | **Survives.** Forces on thin walls are small: adhesion about 12-19 kPa of cured area on films (S5), so about 1 N per layer here [I]. Needs the sideways direction or a very soft skin |
| 2 | Shrinkage restrained by rigid anchors: slab plus short supports (S1, S16) | A band at the start slightly oversize, fading with height; walls lean relative to it; touchpoints hold, spans move. Not moved by lift or release. Worse with more or stiffer anchors | OFF yes. POSE yes. SUP yes (the only one). EXP, LH: too small to tell. ELE and N21: not predicted, but both are confounded | **Survives.** Fits "visibly larger" and "pulled toward its support" |
| 3 | Cure-through on plate-facing surfaces (S11, S13, S14) | Added material on the plate side of every plate-facing surface, times the cosine of its angle from horizontal. Log in dose. Worse with thinner layers at equal exposure. None on solid starts | OFF yes. EXP yes (expected change 8-31 µm). POSE yes. BLK yes. LH: predicts about 0.1 mm worse, owner saw the same or less. ELE, N21: not predicted (confounded). Cannot make a curl | **Survives for size steps**, not for pulls |
| 4 | Classic interlayer curl of free spans (S16; the books' L² rule) | Spans between and beyond supports move away from the plate; grows with unsupported length; cured by closer supports | SUP contradicts. "Toward the build plate" contradicts if that is the edge's own movement | **Not the main cause** |
| 5 | Within-layer cure gradient: a released skin bends away from the light (S3) | First skin bends toward the plate on release; falls as dose rises; dies as thickness builds | Fits "toward the build plate" and "the overexposed one is a bit better". Measured only on single films | Open; a version of 1 driven by shrinkage instead of load |
| 6 | Peel stretching the supports along their axis | Start pulled toward the film each layer | Magnitude is micrometres [I]; SUP contradicts | **Contradicted** |
| 7 | Resin not drained from the gap before exposure (squeeze flow) (S6, S7) | Thick layers and squeezed-out gel on wide solid areas near the plate; scales with width cubed over gap cubed | Thin walls settle in milliseconds [I]. LH contradicts (should be 8 times worse at half the gap) | Explains print 19 (flat on the plate). **Not the pulls**, unless the structure (not the resin) is still moving at exposure |
| 8 | Lone tall supports letting a start wander sideways [I] | A wall section that starts on one column is displaced until it joins its neighbours; frozen as a step or lean at that support | Fits prints 17 and 20 at the wall openings; fits N putting the openings low | Likely for the "pulled toward its support at the opening" reports; unmeasured |
| 9 | Bottom and transition exposure | Oversize and warp within 1.8 mm of the plate | The halves start at 5 mm | **Contradicted** for the supported prints; explains print 19 |
| 10 | Wash swelling, post-cure, creep after release (S23, S24; books) | Change after the printer | OFF contradicts | **Contradicted** as the cause of the pulls; still the cause of the older bend of the whole back |
| 11 | Light not uniform across the panel (S17) | Size differs with plate position; halves at different positions differ in outline | Does not follow the pose or the start | Not the pulls. A candidate for part of the half-to-half steps |
| 12 | Scale applied along plate axes (skew) | A parallelogram if the applied XY-minus-Z difference misses the real one; same on both halves in J and K | Common to both halves per the README's own figures | Not the pulls |
| 13 | Exotherm then cooling (S4) | Curl of large solid layers | Walls here are thin and bathed in resin | Minor here; relevant to the slab and to flat printing |

### 2.3 Notes

- **Direction is the missing measurement.** Classic curl moves free edges away from the plate (S16:
  "curl upwards, away from the build platform", for an inverted machine). A cure-gradient skin bends toward the
  plate (S3). Peel pulls toward the film; approach and spring-back push toward the plate. Cure-through adds
  material on the plate side without moving anything. One look with a straightedge and calipers separates
  "displaced" from "thicker", and "at the contact" from "between contacts". See section 5.
- **Why exposure and layer height told us little.** Cure depth changes by 0.15 × Dp for 2.1 to 1.8 s, 8-31 µm
  for any plausible resin (S8). The two shrinkage mechanisms move in opposite directions with dose (S3 against
  S18). A dose test needs a factor of about 1.4-2, and it can be confined to the first millimetres with
  per-layer exposure.
- **A possible trap in the exposure result.** UVtools' reverse-engineered Anycubic header describes the
  `IntelligentMode` flag as "When true, normal exposure time will be auto set" (S29). Our files carry
  `intelli_mode` 1. Whether the M7 Pro then uses the file's 1.8 s is not documented. The printer's screen shows
  the exposure it runs.
- **Why the Elegoo result does not prove peel.** Tank at 30 °C against the M7 Pro's default 25 °C or ambient,
  PFA film, another light engine, another pixel size, and no plate retract stroke (S30, S31). The one controlled
  comparison of tilt against straight pull found about 20 % lower force on PDMS and about 11 % *higher* on FEP
  (S32). On a tilting vat the stress is higher far from the hinge (S32), so a peel-driven defect there should
  follow the machine, not the part.
- **Why the corner pose and the block help under every mechanism.** A corner start is a point that grows, not a
  long thin edge. Formlabs: tilt about both axes, "minimize the change in area between layers" (S16). The block
  moves the start of the part into sacrificial material, as a raft does. Neither result ranks the mechanisms.
- **Lift speed.** Separation force is linear in speed on PDMS (0.72 to 2.44 N for 0.63 to 3.0 mm/s, S5). On FEP
  film the fracture energy of a straight pull rose only 1.19 times for a 15 times faster lift (S32). So 2.67 to 1.0 mm/s may have done
  little on our film, and the same-corner change may have done the work in print 21 through the seam geometry
  of 2.1. Not known until the two are separated.
- **Mating halves need common-mode errors.** A nail catches a few hundredths of a millimetre. Uncalibrated LCD
  prints are 0.1-0.2 mm off (S19); calibrated ones 0.02-0.07 mm (S10, S15). A flush seam between two separately
  printed halves is only reachable if both carry the same errors: same pose, same corner, mirrored plate
  positions.

### 2.4 Where the modern sources agree and disagree with the 1990s books in `sla-enclosure/`

- **Agree.** Shrinkage after bonding drives the stress. Resin choice is a large lever. More supports do not
  flatten a part that is already held (Jacobs 1992 p.231; two dental studies found no significant effect of
  support amount, S22). Thinner layers carry more residual stress (Jacobs 1992 p.279; S18). Green parts are
  soft and creep.
- **Changed by the film.** In a top-down vat a free edge visibly curls up. In a bottom-up printer every layer
  is formed flat against the film, so the stress is stored and the error is frozen into the first-printed
  surface instead (S1, S16) **[I for the frozen-error picture]**.
- **Disagree.** Jacobs: more exposure, more curl. Modern: a thin skin bends less with more dose (S3), and a
  peer-reviewed mSLA calibration deliberately chose more exposure for strength and removed the growth with an
  offset (S15). Jacobs: support closer (L² rule). On our prints and in the dental studies that did nothing.
  Jacobs: post-cure off the platform. Formlabs: cure on the supports (S23); Anycubic and Henkel: supports off
  first (S25, S26).
- **Absent from the books.** Rest time and squeeze flow, release mechanics, vat temperature, light uniformity,
  layer-offset compensation of plate-facing surfaces.

## 3. Section B: how precision parts are printed on MSLA

**Orientation**
- No large face parallel to the plate on supports; tilt about two axes; keep the cross-section small and
  changing slowly; grow features from a common base instead of merging them; mating and cosmetic faces away
  from supports [M] (S16). Carbon: under 50 x 50 mm sections, "gradual changes in cross section" [M] (S33).
- A one-axis tilt is the pose Formlabs ties to curled edges: "can curl dramatically when printed nearly flat or
  when angled only in a single direction" [M] (S16). That was print 11's pose. Standing on a corner is the
  two-axis pose.
- Flat on the plate gives the least warp only with tuned early layers: Formlabs grades exposure and XY offset
  over the first 0.2 mm and still says the bottom layers "will often be oversized" [M] (S16). Hobby profiles
  over-expose the first 1.8 mm. Our print 19 is the expected result.
- Best build angle is printer-specific in the measured studies (S22). Find it by printing copies at several
  rotations in one job [M] (S34).

**Supports**
- Sources disagree. Formlabs and Phrozen: more or larger touchpoints to anchor [M]. Forum practice: many
  0.25-0.3 mm tips along the starting edge [A]. Mrázek: dense, thin, soft supports that "act as a spring", and
  sparse thick ones are the error [E] (S12). The one measured study (Anycubic Photon, 55 x 35 x 5 mm plate
  printed vertically) found flatness best near 50 % density with 1.2-1.6 mm contacts, and still about 0.4 mm
  [P] (S35). Our print 14 says density alone is not the cure. The two camps can be tested on one plate.
- Even, symmetric spacing matters: a thin plate "pulled" toward unsymmetrically placed supports and came out
  flat with supports even on both sides [A] (S21).
- The lowest points get their own treatment: PreForm has "Larger Touchpoints on Minima", "Smaller Touchpoints
  on Edges" and an edge offset of 0-1.5 mm [M] (S16). Nobody publishes a recipe for the start itself.
- Sacrificial geometry is established forum practice: a flange on snip-off tabs, an attached sacrificial part
  that "completely solved" bending [A] (S21). Carbon ships "fence" supports, a thin break-away wall [M] (S33).

**Exposure and calibration**
- Calibrate by measurement, not by detail tests: one bar with three outer and three inner lengths (20, 50,
  100 mm), fitted to a scale and a per-face offset [E] (S10). A peer-reviewed version on an Anycubic printer
  with Anycubic ABS-Like Pro 2 took error from 0.159 to 0.017 mm with scale 1.0044 and a 0.06 mm offset [P]
  (S15). Measured in-printer shrinkage is 0.2-0.9 % linear, most resins 0.3-0.6 % (S10); the data-sheet volume
  figure (3.9-4.9 % for ABS-Like 2.0, S25) is a different quantity.
- One offset for outer and inner contours under-corrects one of them (S15). Outer walls, holes and slots, and
  plate-facing skins each need their own value. We can do this; slicers mostly cannot.
- Exposure: "lowest that bonds" for accuracy on plate-facing surfaces [E] (S11), or higher for green strength
  with the growth removed by offset [P] (S15). For a part that distorts while soft, the second fits better.
- Anti-aliasing and blur off for accuracy [M] (S27). Offsets in millimetres per axis: one pixel is 16.8 µm one
  way and 24.7 µm the other.

**Rest times, lift, temperature**
- Rest before exposure: 0.5-1 s minimum [M] (S7), 2-3 s as a start [E] (S36), longer for viscous resin. An
  Anycubic Mono 6K factorial with ABS-like resin found light-off delay the largest contributor to diameter
  error, ahead of exposure and lift speed [P, low-tier journal, single runs] (S37).
- Wait after exposure before lift: 1-2 s on normal layers [E] (S36).
- Slow first stage until the film has let go, then fast [E] (S36). Anycubic's own fix for surface lines:
  "increase the lift distance and reduce the lift speed and lowering speed" [M] (S28).
- Hold the resin temperature. Viscosity roughly halves per 10 K (S26); warmer resin cures deeper and shrinks
  more, and whether deformation rises or falls is resin-specific [P] (S38). Mrázek names cold resin, short rest
  and sparse supports as the "holy trio of printing failure" [E] (S12). Constant matters more than which value.

**Resin**
- Few makers publish shrinkage and none publish flatness. Green stiffness is the property that matters during
  the build and almost nobody publishes it; Henkel does (Loctite 3843: flexural modulus 1113 MPa green, 1783 MPa
  cured) [M] (S26). Practitioners name Siraya Tech Build for assembly parts [E] (S39). No reliable number found
  that ranks ABS-like resins for warp.

**Wash, dry, post-cure** (none of this acts on the pulls; it acts on the whole-back bend and on fit drift)
- Short IPA wash: 5 min was the most accurate in a bar study, and TPM beat IPA [P] (S24). Thin fins warped
  after 2 x 20 min in IPA and straightened when dried overnight before cure [A] (S24). Dry fully before curing.
- Supports on or off for the cure: Formlabs says on, "to prevent features from warping" (S23); Anycubic's own
  steps and Henkel say off first (S25, S26). No measured comparison exists.
- Thin parts distort from uneven post-cure and drift for weeks if under-cured: thin LCD denture bases were
  201 µm off after 28 days with no post-cure against 126 µm with 60 min [P] (S40). Our 4 min is the maker's
  3-5 min and at the short end for functional parts.

**Design**
- Uniform 1-2 mm walls, ribs at about 60 % of wall thickness, fillets; a 90 x 50 x 16.5 mm board case is
  AmeraLabs' own worked example [M] (S41).
- A temporary cross bar across an open frame is established in orthodontic model printing [P, extract only]
  (S42). It addresses the whole frame, not the local pulls.

## 4. Section C: what to do

### 4.1 Ranked changes

| # | Change | Mechanism addressed | Evidence and strength | Cost or risk | The knob in our terms |
|---|---|---|---|---|---|
| 1 | **Sacrificial starter fused to the outer corner, clear of the seam** | All three (moves the first millimetres out of the part) | Our print 20 (one print, strong for us); sacrificial geometry in forum practice [A]; the raft logic [M] | Cutting and sanding one outer corner per half; 0.5 ml | `corner_block.py` with the footprint cut back so the block touches the outer face and the corner's fillet only and stops 1-2 mm short of the seam edge. Plate M (block ending 1.5 mm below the half) is the companion test: it says whether fusing or stiff footing did the work |
| 2 | **Confirm the printer runs the file** | Validity of every test | Anycubic: Intelligent Release "dynamically adjusts the build plate's lifting height for every layer", Light-Off Compensation "dynamically adjusts the light-off time" [M] (S28); `IntelligentMode` "normal exposure time will be auto set" [E, reverse-engineered] (S29) | None | On the printer: Intelligent release off; read the exposure and vat temperature on the screen; time 20 layer cycles with a stopwatch against the file's lift, rest and exposure |
| 3 | **Rest before exposure 0.5 to 2-3 s** | 1 (structure still moving at exposure), 7 | [M] S7, [E] S36, [P low-tier] S37; never varied here. Against: thin walls drain in milliseconds [I] | +26 to +43 min per case | The global light-off time (`off_time`); the format has no per-layer rest |
| 4 | **Wait 1-2 s after exposure before lift** | 1, 5 (peel hits a stiffer layer) | Dark cure supplies up to half the shrinkage and three quarters of the stress after a short exposure in a dental resin [P, different resin] (S2); 1-2 s advised [E] (S36) | +17 to +34 min per case | `wait_before_lift` (never set so far) |
| 5 | **Vat heater at a fixed 30 °C** | 1, 7; removes a confound with the Elegoo | Viscosity halves per 10 K [M] (S26); [E] S12. Sign of the effect on deformation is resin-specific [P] (S38) | Exposure and scale shift; re-measure after | The M7 Pro's per-print preheat option, setpoint 30 °C (default 25, range 20-40, S28). Log the temperature shown |
| 6 | **Exposure 2.2-2.5 s at 0.1 mm** (plate O is 2.0 s) | 1, 5 (stiffer green layer) | Maker's profile is 2 s at 0.05 mm (S25); [P] S15 chose 3 s over 2.25 s for strength; owner: "the overexposed one is a bit better". Against: more residual stress (S18), more bleed and cure-through | Fits tighten; needs the offset of row 9 | `set_exposure.py`; or raise only the layers of each half's first 3 mm (per-layer exposure) to learn whether the start is what responds |
| 7 | **No lone tall columns under wall openings** | 8 | Beam arithmetic [I]; prints 17 and 20 pulled at the openings; N lowered them | A few more contacts on the outer wall, or a thin break-off bar across each opening (owner's call) | Pair each lone column with a second and tie the two, or branch from a short tower beside the wall; alternatively a 0.4 mm sacrificial web closing the USB-C and switch openings so the wall above starts on solid |
| 8 | **Remove N layers from plate-facing skins** | 3 | Formlabs ships it [M] (S14); Mrázek's script [E] (S11); "compensation zone" [P] (S43). No LCD measurement of thickness against angle exists | Needs the measured depth first (roof coupon). Wrong N thins the floor round the pack connector's window | A per-layer image edit in our own writer: for each lit pixel with no lit pixel in the N layers toward the plate, switch it off. N from test T1 |
| 9 | **Scale and per-face offset from a six-length bar** | XY bleed; size steps | [E measured] S10; [P] S15 (0.159 to 0.017 mm) | One small print; the frozen snap clearances then land where designed | Scale in plate X and Y; erosion in mm per axis, outer contours and openings separately |
| 10 | **Both halves: same pose, same corner, mirrored about the plate's centre** | 11, 3, 12 (errors made common) | Print 21; NIST found corner-to-corner sizes "non-overlapping" between plate positions until the light was flattened [P] (S17) | None | Already K's pose; add the mirrored placement |
| 11 | **Tip test both ways** before changing the support style | 1 against 2 | Sources disagree (section 3) | Coupon only | 0.3 mm dense against 0.9 mm sparse, and 3 mm against 12 mm tall, on the coupon |
| 12 | **Slow the last part of the retract** | 1 (structure settling) | No source examines it [I] | Seconds per layer | Second-stage down speed; current retract speeds are not in `pulls.md` |
| 13 | **Temporary cross bars across the bezel's display opening** | Whole-frame distortion, handling, post-cure | [P extract only] S42; [A] S21 | Two or three stubs to trim inside the opening; owner's decision | Sacrificial bars in the file, cut after the post-cure |
| 14 | **Post-cure both halves snapped together or flat, both sides, longer** | The bend of the back; drift | [M] S23; [P] S40 | Time | Process step; does nothing for the pulls |
| 15 | **A stiffer or filled resin** | 1, 2 | Laser-era books: resin is the largest lever; modern numbers missing | Recalibration of everything | Last, after the cheaper levers |

Not recommended: more supports of the same kind (print 14; S22). Thinner layers at the same exposure. Flat on
the plate, unless someone wants to tune the first 2 mm layer by layer.

### 4.2 A coupon that is the real print

At any layer, the only material that exists is what lies below it. So the first 15 mm of plate N **is** the
real print up to that height: same corner, same shallow patch, same supports, same slab, same settings. A plate
cut off 15 mm above each half's lowest point prints in about 200 layers (roughly half an hour) instead of 1024.

What it cannot show is anything that later layers do to the start (shrinkage of the growing body pulling on
the anchored corner). That makes the first coupon print a test in itself:

- **If the cut-off corner shows the same pulls as print 21's corner:** the pulls are made locally in the first
  millimetres. Mechanisms 1, 3, 5, 8 stay; accumulated shrinkage from above is out. Coupons are valid for
  everything after.
- **If the cut-off corner is clean:** the pulls are made by the layers above. That points to mechanism 2 and
  rules out a purely local cause. Coupons then need to be taller.

At 15 mm height each corner piece is about 30 mm wide, so a plate holds eight or more. Start-geometry variants
can share one print under identical settings and temperature. Settings (rest, lift, temperature, exposure) are
global and need one short print each.

The wall openings start at 24-33 mm in pose N and are not in a 15 mm coupon. A second coupon height of 40 mm
covers them when their turn comes.

### 4.3 The test prints, in order of what they teach per print

Each plate carries two untouched reference corners at mirrored positions; their difference is the noise floor.
Judge off the printer, before the wash. Measure with a straightedge against a backlight, a micrometer for wall
thickness, and by holding a bezel corner against a back corner for the nail test.

| # | Plate | The one change | Confirms | Kills |
|---|---|---|---|---|
| T0 | None: prints in hand and the printer's screen (section 5) | - | Cure-through as the cause of size steps, if the proud sides match the table in 2.1 and plate-facing walls are thicker | The same, if they do not |
| T1 | Corner coupons of plate N, cut at 15 mm, N's settings. Eight pieces: two references; starter fused off the seam; block ending 1.5 mm below (plate M's idea); tips 0.3 mm dense; tips 0.9 mm sparse; supports 12 mm tall instead of 4; one roof coupon (0.5 mm roofs at 0°, 45° and 80° from horizontal) | Start geometry, within one print | Local origin, if references show print 21's pulls. Fusing, if the fused starter is clean and the 1.5 mm gap is not. "Springs" or "anchors", whichever tip set is straighter. Compliance, if tall supports are worse. The roof gives the cure-through depth for row 8 | Local origin, if references are clean. Stiff footing, if the gap block is as bad as the reference. Mechanism 2's "stiffer is worse", if thick short tips are straighter |
| T2 | T1's file | First lift stage back to 2.67 mm/s | A release cause, if the references get worse | Lift speed as the reason print 21 improved, if nothing changes (then the same-corner pose did it) |
| T3 | T1's file | Rest before exposure 3 s | Settling at exposure | Settling, if nothing changes. Then the cause is in the cure or the release |
| T4 | T1's file | Vat at 30 °C (then 35 °C if it moved) | A viscosity or cure-rate cause; and it tells how much of the Elegoo's advantage was temperature | Temperature as a factor at this level |
| T5 | T1's file | Exposure 2.5 s | Green stiffness or the cure gradient (pull shrinks). Cure-through and bleed (roof and walls thicken by about 0.33 × Dp) | Dose as a lever on the pull, if the pull is unchanged while the roof thickens |
| T6 | T1's file | Wait 2 s before lift | Peel on a too-fresh layer | That, if unchanged |
| T7 | Coupons cut at 40 mm with the back's two wall openings | Lone column against a tied pair against a sacrificial web in the opening | Mechanism 8 | Mechanism 8, if the lone column is as straight as the others |
| T8 | Six-length bar in pose N beside any of the above | - | Scale and per-face offset for row 9 | - |
| T9 | Full case | Everything that won | - | - |

On the Elegoo, one extra print separates peel from shrinkage there: the same plate turned 180° about the
vertical. A peel-driven defect follows the machine's hinge; a shrinkage-driven one follows the part (S32).

Predictions in T1-T6 are reasoned from the cited mechanisms. No source has run them on a supported start.

## 5. Things to look at on prints already in hand

Phrased as things to look at. Each one moves a row of the table in 2.2.

- **Print 18, along the seam.** With the halves together, which half stands proud on each side? If the bezel is
  proud along the west and south sides and the back along the east and north, growth of plate-facing walls is
  what the colleague saw at the corners. If the pattern is something else, it is not.
- **Print 21, wall thickness.** On one half, the west and south side walls faced the plate and the east and
  north faced the film. A micrometer on each, at the same height on the wall: a thicker west and south wall is
  cure-through, and the difference divided by 0.7 is its depth.
- **Print 21, the "few places".** Are they near the low corner (south-west, joystick end, airgap side), beside
  the wall openings, or somewhere unrelated to both?
- **Any pulled place.** Is the wall there thicker than it is a few millimetres further along (added
  material), or the same thickness and shifted (displaced)? Does a pulled edge leave a straightedge toward the
  side that faced the plate, or toward the side that faced the film?
- **Any crooked edge that had a row of supports.** Does the waviness repeat at the supports' spacing, with the
  edge closest to the supports at each contact (cusps), or is it one smooth lean?
- **Print 20, where the block was.** After cutting, is the surface there true, or only hidden?
- **Print 16 (Elegoo).** Is its crookedness lined up with the printer (the same side of the plate on both
  halves) or with each half's own start?
- **The M7 Pro's screen during any print.** Is Intelligent release on? What exposure time does it show: 1.8 s?
  Is resin preheating on, and what temperature does it read? How long is one layer cycle by stopwatch?
- **The film.** Anycubic lists the M7 Pro's stock film as ACF; ours is an nFEP since 25 Nov. The machine's
  release presets were tuned for the other film. Worth knowing when reading its lift behaviour.

## 6. Sources

"Extract only" means the page could not be opened and the claim rests on a search extract; treat it as a lead.

| # | Source | Grade | Used for |
|---|---|---|---|
| S1 | Westbeek et al., Additive Manufacturing 40 (2021) 101922, bottom-up DLP model and µCT. https://publications.tno.nl/publication/34638480/nqzc5M/westbeek-2021-prediction.pdf | P | Walls narrow where tied, flare where free; E ≈ 1 GPa at conversion ≈ 0.5; widened first layers; print-through; no separation force in the model |
| S2 | Abu-Elenain, Lewis, Stansbury, Dental Materials 2013. https://pmc.ncbi.nlm.nih.gov/articles/PMC3862026 | P (dental dimethacrylate) | Modulus 73 to 1093 MPa between 47 and 66 % conversion; dark-cure share of shrinkage and stress |
| S3 | Zhao et al., Science Advances 2017, frontal photopolymerisation. https://pmc.ncbi.nlm.nih.gov/articles/PMC5409495 | P (single films) | A released film "bends toward the newly cured side"; "curvature decreases with both illumination time and incident light intensity" |
| S4 | Pruksawan et al., A*STAR manuscript. https://oar.a-star.edu.sg/storage/5/5r5wgqd1xp/subdivision-strategy-mauscript-clean-version.pdf | P | Exotherm 44.6 °C in 4 s on a 20 mm disc; sequential exposure cut curl tenfold |
| S5 | Pan, He, Xu, Feinerman, Rapid Prototyping J. 23 (2017). https://yayuepan.lab.uic.edu/wp-content/uploads/sites/779/2021/01/8edafea83b2e3d9d65896da53bcf9ab108dc.pdf ; AmeraLabs film comparison https://ameralabs.com/?p=45569 | P (PDMS); E | Force linear in speed, F ∝ R⁴/h³; 12-19 kPa on FEP, nFEP, ACF |
| S6 | Mrázek, "resin viscosity, the common denominator" (2022-01). https://blog.honzamrazek.cz/2022/01/prints-not-sticking-to-the-build-plate-layer-separation-rough-surface-on-a-resin-printer-resin-viscosity-the-common-denominator/ | E, instrumented | 120-200 N sink and lift forces near the plate; film peel "units of newtons"; first layer 260-340 µm against 50 |
| S7 | AmeraLabs, light-off delay and blooming. https://ameralabs.com/blog/light-off-delay-blooming/ | M, own test | "0.5 s to 1 s of light-off delay rest time is generally enough" |
| S8 | Kolibaba et al. (NIST), Additive Manufacturing 84 (2024) 104082. https://pmc.ncbi.nlm.nih.gov/articles/PMC10986335 ; second study https://www.osti.gov/servlets/purl/2583263 | P | "Dp values varied by as much as 7x while reported Ec values varied by up to 70x"; the protocol that fixed it |
| S9 | Bennett, Additive Manufacturing 2017. https://pmc.ncbi.nlm.nih.gov/articles/PMC5828039 ; Liqcreate Dp/Ec https://liqcreate.com/?p=11055 | P; M | Published Dp and Ec pairs; none for our resin |
| S10 | Mrázek, "perfectly crisp and dimensionally accurate" (2022-06). https://blog.honzamrazek.cz/2022/06/getting-perfectly-crisp-and-dimensionally-accurate-3d-prints-on-a-resin-printer-fighting-resin-shrinkage-and-exposure-bleeding/ | E, measured | Six-length fit; shrinkage 0.21-0.90 %; bleed 10-110 µm per face; "80mm pieces came within 70µm" |
| S11 | Mrázek, cross-layer curing and layer bulging (2022-11). https://blog.honzamrazek.cz/2022/11/cross-layer-curing-and-layer-bulging-on-resin-printers-enemy-of-overall-dimensional-accuracy-and-printed-threads/ | E | "The typical amount of cross-curing is between 50-500 µm"; first overhang layer "very thin (100-200 µm) and thus soft and fragile"; layer-offset script |
| S12 | Mrázek, preventing warping (2022-06). https://blog.honzamrazek.cz/2022/06/preventing-warping-of-resin-printed-pieces-alternative-way-of-fighting-resin-shrinkage/ | E | Supports "act as a spring"; "holy trio"; island-first exposure halved shrinkage |
| S13 | Geometry of S11 applied to our poses; summed-dose estimate 0.05-0.25 mm at 0.1 mm layers | I | Growth = depth × cosine of the angle from horizontal |
| S14 | Formlabs PreForm release notes (Z-Bleed Compensation, 3.55-3.63). https://formlabs.com/support/PreForm-Release-Notes/ | M | "you now enter the maximum compensation amount directly in millimeters" |
| S15 | Turek et al., Appl. Sci. 15 (2025) 7412, Anycubic M3 Premium, ABS-Like Resin Pro 2. https://www.mdpi.com/2076-3417/15/13/7412 | P | Shrinkage 0.36-0.44 %; scale 1.0044 plus 0.06 mm offset; 3 s chosen over 2.25 s; error 0.159 to 0.017 mm |
| S16 | Formlabs: Form 4 best practices https://formlabs.com/support/Best-practices-for-printing-with-Form-4-generation-printers/ ; Model orientation https://formlabs.com/support/Model-Orientation/ ; Advanced support settings https://formlabs.com/support/Advanced-Support-Structure-Settings/ ; elephant foot https://formlabs.com/support/Build-platform-flashing-or-elephant-foot/ | M | Curl direction; two-axis tilt; "bottom layers will often be oversized in the XY plane"; minima and edge touchpoints |
| S17 | Caplins et al. (NIST), Additive Manufacturing 62 (2022) 103381. https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935474 | P | Irradiance "varies almost a factor of 3" across one LCD engine; part sizes by position |
| S18 | UMass Lowell / Georgia Tech project summary. https://www.uml.edu/docs/Project%20B2-18_tcm18-327752.pdf | P (summary only) | "decreasing the curing time and increasing the layer thickness decreased residual stress" |
| S19 | LCD against DLP trueness, https://pmc.ncbi.nlm.nih.gov/articles/PMC9600557 ; five printers, https://pmc.ncbi.nlm.nih.gov/articles/PMC10925989 ; Liqcreate on the M7 Pro https://www.liqcreate.com/supportarticles/accurate-dental-model-anycubic-m7-pro-resin/ | P; M | 0.1-0.2 mm RMS uncalibrated; "upto 0,2mm" |
| S20 | Formlabs forum 44983 (Form 4L, 2025). https://forum.formlabs.com/t/unexpected-bend-in-relatively-flat-print-near-supports-on-form-4l-4bl/44983 | E / A | "the flat edge that is printing right after the supports are ending"; start from a corner |
| S21 | Formlabs forum 33303 https://forum.formlabs.com/t/extra-material-on-support-side/33303 ; 26342 https://forum.formlabs.com/t/printing-a-rectangle-thin-cuboid-curling-issue/26342 ; 35670 https://forum.formlabs.com/t/excessive-part-warpage-during-curing/35670 ; 4953 https://forum.formlabs.com/t/still-curved-non-usable-results/4953 | A | Crowns at contacts; "pulled" toward unsymmetric supports; sacrificial flange and part |
| S22 | Hussein & Hussein 2022 https://pmc.ncbi.nlm.nih.gov/articles/PMC9259348 ; Namano et al. 2024 https://www.jstage.jst.go.jp/article/jpr/68/1/68_JPR_D_22_00266/_article ; Unkovskiy et al. 2021 https://pmc.ncbi.nlm.nih.gov/articles/PMC7961584 | P | Support amount: no significant trueness change; crowding gives positive deviation; build angle results |
| S23 | Formlabs, post-curing best practice https://formlabs.com/support/Best-practices-for-post-curing-prints/ ; Warping https://formlabs.com/support/Warping-SLA/ | M | "Leave supports in place whenever possible to prevent features from warping during post-curing" |
| S24 | Mostafavi et al., J Prosthodont 2021 https://pubmed.ncbi.nlm.nih.gov/33205562/ ; forum case in S21 (35670) | P; A | Shortest IPA rinse most accurate; long wash warps thin fins |
| S25 | Anycubic ABS-Like Resin 2.0 product page. https://store.anycubic.com/products/abs-like-resin-2-0 | M | 280 mPa·s at 25 °C; volume shrinkage 3.9-4.9 %; M7 Pro profile 2 s at 0.05 mm, lift 8 mm at 6 mm/s; supports off before wash |
| S26 | Henkel Loctite 3D 3843 data sheet https://design.engineering.ucdavis.edu/sites/g/files/dgvnsk10031/files/inline-files/Loctite-3D-3843-HDT60-High-Tough.pdf ; BASF Ultracur3D RG 35 data sheet (583 mPa·s at 30 °C, 154 at 50 °C) https://cdn.shopify.com/s/files/1/0264/8791/4555/files/Ultracur3D_RG_35_V3.0.pdf | M | Green against cured modulus; viscosity against temperature |
| S27 | Liqcreate, anti-aliasing test https://www.liqcreate.com/?p=13822 | M | Accuracy best with anti-aliasing and blur off |
| S28 | Anycubic: M7 Pro product page https://store.anycubic.com/products/photon-mono-m7-pro ; M7 buying guide https://store.anycubic.com/blogs/3d-printing-guides/choosing-a-resin-3d-printer-anycubic-photon-mono-m7-buying-guide ; wiki FAQ https://wiki.anycubic.com/en/resin-3d-printer/photon-mono-m7-pro/faq ; print quality page https://wiki.anycubic.com/en/resin-3d-printer/photon-mono-m7-pro/printing-effect-is-not-good | M (manual: extract only) | Force sensor; Intelligent Release; Light-Off Compensation; heater default 25 °C, 20-40 °C; 5500 ±10 % µW/cm²; ACF stock film |
| S29 | UVtools source: AnycubicFile.cs https://github.com/sn4k3/UVtools/blob/master/UVtools.Core/FileFormats/AnycubicFile.cs ; AnycubicZipFile.cs https://github.com/sn4k3/UVtools/blob/master/UVtools.Core/FileFormats/AnycubicZipFile.cs | E, reverse-engineered | `IntelligentMode`; which rest and lift fields a .pwsz carries; no per-layer rest |
| S30 | Elegoo Saturn 4 series FAQ https://www.elegoo.com/blogs/3d-printer-user-guide/saturn-4-series-frequently-asked-questions ; product page https://www.elegoo.com/products/saturn-4-ultra-16k-10inch-monochrome-lcd-resin-3d-printer | M | "The release time of Saturn 4 Ultra is preset"; tank at 30 °C; PFA film |
| S31 | UVtools GooFile.cs https://github.com/sn4k3/UVtools/blob/master/UVtools.Core/FileFormats/GooFile.cs ; Formware forum https://forum.formware.co/t/elegoo-saturn-4-ultra | E; A | Lift fields meaningless on the tilting machine; head moves one layer |
| S32 | Wu, Lian, Li, Jin, J. Mater. Process. Technol. 243 (2017) https://eprints.whiterose.ac.uk/109861/ ; review, Polymers 2023 https://pmc.ncbi.nlm.nih.gov/articles/PMC10302688/ ; Xu et al. 2021 https://par.nsf.gov/servlets/purl/10281578 | P | Tilt 20 % lower force on PDMS, 11 % higher on FEP; stress higher far from the hinge; weak speed dependence on FEP; separation starts at edges and corners |
| S33 | Carbon, orientation and supports. https://learn.carbon3d.com/process/orientation-and-supports | M | Small, gradual cross-sections; fence supports |
| S34 | Prusa, geometrically precise objects. https://help.prusa3d.com/article/geometrically-precise-objects_1507 | M | Supports along the edges; several rotations in one job |
| S35 | Tulcan et al., Polymers 12 (2020) 1941. https://www.mdpi.com/2073-4360/12/9/1941 | P | Flatness against support density and contact size on an Anycubic Photon |
| S36 | UVtools wiki, rest times and TSMC. https://github.com/sn4k3/UVtools/wiki/Rest-times-and-TSMC | E | 2-3 s rest after retract; 1-2 s before lift; slow then fast lift |
| S37 | Abdulrazaq et al., IIETA. https://iieta.org/node/21256 | P, low-tier, single runs | Light-off delay 43 % of diameter-error variance on an Anycubic Mono 6K |
| S38 | Sameni et al., Polymers 14 (2022) 2988. https://www.mdpi.com/2073-4360/14/15/2988 | P | LCD printing at 25, 40, 55 °C: more cure depth and shrinkage when hot; deformation resin-specific |
| S39 | J3DTech calibration guide. https://sites.google.com/j3dtech.com/calibrate | E | 2 s wait; constant 20-26 °C; Siraya Tech Build for assembly parts |
| S40 | Lee et al. 2021. https://pmc.ncbi.nlm.nih.gov/articles/PMC8539717 | P | Thin LCD parts: 201 µm after 28 days without post-cure, 126 µm with 60 min |
| S41 | AmeraLabs, designing parts for SLA. https://ameralabs.com/blog/3d-design-parts-sla-3d-printing/ | M | Walls 1-2 mm, ribs 60 %, the board-case example |
| S42 | Angle Orthodontist 94(4):375. https://angle-orthodontist.kglmeridian.com/view/journals/angl/94/4/article-p375.xml | P, extract only | Horseshoe models with a posterior cross bar |
| S43 | Limaye & Rosen 2006. https://www.doi.org/10.1108/13552540610707040 ; US 10,737,479 | P, extract only; M | Print-through and the "compensation zone"; layer-offset rule |

**No reliable number found for:** Dp and Ec of Anycubic ABS-Like 2.0; its green modulus; separation force on
nFEP in an LCD printer; how far a part or its supports move during release, approach or rest; thickness error
against surface angle on a desktop LCD printer; run-to-run scatter of warp. The researchers' full notes (about
380 kB, every claim with its quote and URL) are in `enclosure/resin/work/pulls-research-notes/` (local only, not in git).
