---
name: sla-enclosure
description: Resin (MSLA) printing of the Ambire case - diagnosing halves that do not match (seam step), warp, bend after post-cure, sagging edges, plate release, broken thin walls, tight fits, trapped resin and tackiness, with rules extracted from the stereolithography literature and web research on the resin and on why Formlabs prints the case right. Use when a case print fails or is reported, when changing the case's walls, fits, bosses or holes, or when advising on orientation, supports, exposure, wash, post-cure or a resin change.
---

# SLA enclosure: what the books say about our failures

Rules pulled from 28 books and papers (2026-12-02), filtered to resin printing and then to the
failures in `enclosure/resin/prints.md`. Read that log first: it is the ground truth, this is
the literature.

## How far to trust this

- **Almost everything numeric is 1990s laser SLA** (Jacobs 1992 and 1996: 0.1-0.25 mm layers,
  top-down vats, acrylate and epoxy resins). Take the mechanism, not the number. Every rule in
  `rules/` is tagged `general`, `laser-era` or `MSLA`.
- The books hold **no settings for our printers**: no support tip sizes or density, no lift or
  exposure values, no nFEP data, no clearance numbers, no wash or cure times for ABS-like resin.
  The owner's CHITUBOX slices are the reference for those (see the print log).
- Citations are `[Source p.N]`, N being the PDF page of the scan (for EPUBs, chapter.chunk).
  Every citation in this file was checked against its page. The 332 rules in `rules/` were
  extracted by reader agents and are not individually checked: open the page before relying on
  a number. Two Jacobs books are OCR: unreadable table cells are marked, not guessed.
- Source names in `rules/`: `Jacobs1992` = Rapid Prototyping & Manufacturing: Fundamentals of
  StereoLithography; `Jacobs1996` = Stereolithography and other RP&M Technologies; `Bartolo` =
  Stereolithography: Materials, Processes and Applications; `Handbook` = The 3D Printing
  Handbook; `SLAguide` = resin_3d_printing_guide.pdf; `LizaWallachKloskiNickK` = Kloski, Make:
  Getting Started with 3D Printing; `JoanHorvath_RichCamero` = Horvath, Mastering 3D Printing;
  `3D_Printing_Failures_2` = Aranda, 3D Printing Failures; others by author name.
- Print files come from the Encrust pipeline (`enclosure/resin/encrust/`), never from this skill.
- **Web research (2026-12-16)** is in `research/`: `[F:Sn]` = source Sn of
  `research/formlabs-jlc-vs-lcd.md`, `[A:xn]` = source of `research/anycubic-resin.md`. Each
  file lists only pages opened in that run, tagged M (maker claim), P (measured / peer-reviewed),
  R (reviewer test), U (user report), and ends with what could not be opened or established.
  Three were re-opened and confirmed here: the Avnet enclosure test [A:R1], Anycubic's product
  page [A:A1], the shrinkage range of the model-resin study [F:S50].

## Diagnosis by failure

### The halves do not match; size varies along one part (seam step: #24, 24g-2, #25)
Owner, 2026-12-16: the same model is **perfect from a Formlabs printer**. **JLC's SLA service has not printed it
right** (owner, 2026-12-29, correcting 2026-12-16): two batches, neither goes together (`prints.md`); passages below or in
`research/` that say JLC prints it right are wrong. Calipers on our prints (prints.md): width varies up to 1.0 mm along one half, length
up to 1.4 mm across one half, and the tray (back) and the open frame (front) distort differently.
The books say nothing on this (`rules/designers-books.md`); what follows is the web research.

**What it is** (corrected by the owner, 2026-12-16)
- **Owner's observation, which overrides the research's picture: the long edges are straight.**
  No edge is visibly bent except at the very end, just before the 90 degree corners. The
  research files explain the caliper spread as long walls bowing (a beam formula, 0.4 mm of bow
  per wall): that picture is contradicted for this case. Do not use it.
- What the caliper table says with straight edges: on the Anycubic (#24) the halves agree in
  width at every station (within 0.2 mm) and differ in **length by 0.6-0.8 mm at all three
  stations** (front longer): a size difference between the halves. Each half is also about
  0.9 mm wider at the bottom station (W3, 10 mm from the bottom corners) than at the other two.
  On the Elegoo (24g-2) the back is narrower at the top station only and its length falls
  1.4 mm from west to east; the front is right.
- So an offset on one half is a legitimate tool for the length difference: plate X's +0.3 mm
  made #25's top edge flush (and overshot at the bottom edge).
- One scale for both halves cannot fix it: the halves differ from each other at the same scale.
- **100.9 % XY fits** (owner's calipers on #29 and 29-elegoo, 2026-12-29, `prints.md`): width +0.16 mm,
  length +0.15 mm, the joystick's hole -0.2 mm. The width and the length are off by the same amount although
  one is 1.7 times the other, and the hole is off the other way: that is growth of about 0.1 mm on every
  edge, not scale (the fit leaves -0.05 % for the scale; three readings, so good to about 0.1 %). Jacobs' two
  acrylate resins needed 0.7 and 0.9 %, his epoxies 0.05 to 0.2 % [Jacobs1996 p.41, table read by eye].
  A slot loses 0.2 mm and a tongue gains 0.2 mm to that growth, whatever the scale: correct fits in the model.
- **What no scale can fix: uneven shrinkage inside one half.** On the same prints the joystick's hole sits
  0.2 mm to one side, alike on both printers, while the model and the files have it centred. A scale, even a different
  one per axis, keeps a centred hole centred, and so does growth that treats every edge facing the plate alike (an earlier
  explanation of ours, wrong). One side of the front shrank about 0.4 mm less than the other. The books' candidates: liquid left
  in the part finishing its cure unevenly [Jacobs1992 p.270, p.436] [light p.227: 3D Printing with Light]; peel
  bending the soft part, layer on layer [Handbook p.87]; stress let go when the supports come off [Jacobs1996 p.43].
  **Plate AF (2026-12-29, `prints.md`)**: turned onto the other lower corner the offset changes sides, and it is there before
  the post-cure (0.28 mm, 0.25 after). So it arises in the print. **It is the resin** (owner, 2026-12-30): Formlabs printed nearly
  the same pose with the hole centred, so the pose only sets the direction; our two printers, unlike in layer height, exposure
  and release, give the same offset, so it is not the printer. Do not propose more pose or settings tests for it, and no
  model offset as the fix. Next: the same front in another resin. Candidate: Formlabs Clear V5, the family of the good print
  (405 nm; Formlabs publishes settings for the Elegoo Mars 4 and Anycubic Photon M2, none for our two printers; 119.79 EUR
  for 1 L incl. VAT, in stock at Formlabs' EU store on 2026-12-30). Liqcreate Tough-X, the lowest quoted shrinkage, is opaque black: out.

**Is it the resin? Yes, by our own prints (above, 2026-12-30).** What the web research of 2026-12-16 had, which said
"not as a special cause" (nobody has measured ABS-Like 2.0):
- Its quoted shrinkage is the lowest of Anycubic's line and below what Siraya (about 6 %) and
  Sunlu (6-8 %) quote [A:A1, A:C1; Sunlu's sheet in `research/resin-alternatives.md`].
- The same symptom is reported in other resins on desktop LCD printers: a two-half enclosure on
  four LCD printers in four resins, Siraya Blu and Build included: "not one of the dozens of
  resin test parts printed without failure", some warped, "warping aside, tolerances fell within
  +/- 0.05 mm" [A:R1]; Sunlu ABS-Like container halves [A:U12]; Elegoo ABS-Like 3.0 at 0.6 mm
  over 100 mm [A:U13]; a Formlabs user whose Anycubic M7 parts in ABS-Like 3.0 were "ok after
  removing them from the build plate" and warped after wash and cure [A:U10].
- In the same resin our Elegoo front came out within 0.4 mm, and #24 was "Perfect".
- What the resin class does contribute: every acrylate of this kind keeps moving for days after a short post-cure (5 min of post-cure:
  error roughly doubled over 28 days; 60 min: much less [A:P8]). Cured ABS-Like Pro 2 takes up
  4.29 % of its mass in IPA, the standard resin little [A:P3].

**Why the other two get it right**
- **JLC: another chemistry and no peel.** Industrial 355 nm laser resins are epoxy/acrylate
  hybrids (inferred for JLC from the Somos safety sheets [F:S10, F:S11]; JLC does not say).
  Epoxy against acrylate against urethane acrylate, measured by 3D Systems: linear shrinkage
  0.06 / 0.7 / 0.6 %, curl 1 / 10 / 10 %, green modulus 1700 / 620 / 310 MPa, green creep
  0.5 / 3.7 / 11.5 [F:S15]. The platform lowers into the vat: nothing peels [F:S1]. JLC quotes
  +-0.2 mm under 100 mm. **None of it transfers**: those resins do not cure at 405 nm [F:S12].
- **Formlabs: the owner's perfect print was in Clear resin** (printer model not recorded). Clear
  is a methacrylate resin (V5: methacrylate oligomers 10-15 %, monomers 65-85 %, from a
  reseller-hosted safety sheet seen as a search snippet only, not opened), the same family as
  the consumer resins and not JLC's epoxy class. No shrinkage figure was found for Clear; the
  7.66-11.2 % by volume in the research is for a group that includes Formlabs Grey [F:S50], not
  Clear. What differs in the process: exposure validated per resin, post-cure shrinkage
  compensated in the slicer, orientation at 45 degrees with dense even supports, low peel force,
  cure on a turntable lit from all sides [F:S19, F:S22, F:S27, F:S30, F:S31]. Formlabs describes
  distortion of "boxy or C-shaped parts" on its own printers and fixes it with orientation and
  supports [F:S30]. Form 4 quotes +-0.2 % at 31-80 mm, +-0.3 % at 81-150 mm.

**Candidate causes on our printers, by strength of evidence** (none tested on this geometry)
1. **Green cure state**: a part that leaves the vat soft and under-converted has about 35 % of
   its shrinkage still to come [F:S16] and creeps [F:S15]. Our settings: 2.5 s at 0.1 mm; the
   maker gives 2 s at 0.05 mm and nothing for 0.1 mm [A:A1]; the calibration study chose 3 s at
   0.05 mm for the sister resin [A:P1].
2. **Post-cure delivering the rest unevenly**: about 4 min, unheated, the tray's floor shading
   its inside, the frame lit from both sides [F:S49, F:S52, F:S34, F:S37].
3. **On end, tall, on supports**: each layer's shrinkage pulls across an open section; taller
   parts are worse [F:S30, F:S36].
4. **Peel**: 2-20 N measured [F:S48]; plausible, unsupported for a thin part on end, and the
   tilt-release Saturn distorts too.
- Too small to make a 1 mm difference: light non-uniformity (0.05-0.2 mm [A:P1]); vat temperature
  (both printers heat the vat: 25 C and 30 C [F:S41, F:S43]); a short clean IPA wash.

**Our own log points at 1 and 2**
- On the Anycubic at 0.1 mm the edges got straighter with every step in exposure: 1.8 s (#21,
  "still a bit crooked"), 2.2 s (#23, "the straightest I've seen"), 2.5 s (#24, "Perfect"); owner
  on 2026-12-04: "the overexposed one is a bit better".
- #10 looked straight off the printer and was bent after post-cure.

**Tests, cheapest first**
- Free: the same caliper stations on the part before post-cure and after it. It says whether
  the size difference arrives in the print (1, 3, 4) or in the cure (2).
- Settings only: more exposure (3.0 s at 0.1 mm), the trend the log already shows; and a
  post-cure that is even: short doses, turned, both faces lit, parts dry.
- Resin against process, one print: same file, printer, wash and cure, another resin. No
  third-party resin has independent evidence of fixing this; with maker data only: Liqcreate
  Premium Model (linear 0.5 % printing + 0.5 % cure, scaling published for the M7 Pro).
  `research/resin-alternatives.md` has the table.
- For parts that must mate out of the box, the one reviewer who tested enclosures concludes
  "a commercial laser SLA 3D printer will produce good results and will be more reliable than
  MSLA" [A:R1]: JLC is that route.

### What in this resin makes the defects, and what to set (2026-12-18)
Full table and sources: `research/resin-parameters.md` (`[N..]` ids are its own). Nothing in it was
printed; it is measured on the resin's family, not on this resin.
- **The resin** (Anycubic's safety sheet, read twice): 30-50 % PEG diacrylate, 25-40 % TEGDMA,
  5-10 % UDMA, a phosphine oxide initiator. Small crosslinkers, little oligomer, no filler.
- **Pulls and warp near supports and starts**: this family turns stiff late and steeply with
  conversion [N6], so a lean layer is peeled while still soft. The handle is dose: our log's
  1.8 -> 2.2 -> 2.5 s. **2.5 s is the floor at 0.1 mm; never back to 1.8-2.2.** 2.8 s only as an
  isolated test: it tightens the snap and closes holes.
- **Shrinkage that is hard to predict**: the part leaves the vat far from fully converted and
  finishes in the post-cure and over days, by an amount set by UV dose, shading and time
  [N7][N8][N10]; the network also takes up alcohol and gives it back [N28]. The handles are
  handling, and they cost nothing: wash 2 + 2 min in two baths, the second clean, out at once
  (flush blind holes with a syringe instead of soaking); dry at least 30 min in the dark, each
  half lying on its rim; post-cure in four doses of 90 s, turned between doses, the same every
  time; judge fits a day later.
- **"Too much" compensation**: 100.9 % is print shrinkage (about 0.4 % on the sister resin
  [N9]) plus post-cure shrinkage: ordinary for an unfilled resin, not a sign of under-cure.
  Settings cannot remove it; a filled or low-shrink resin can. Light bleed (an offset, about 0.1 mm an edge)
  comes on top of it and is not hidden in it: see "100.9 % XY fits" above.
- **Not settable**: a wait between exposure and lift (the one print setting the research
  wanted added). The Anycubic file has no field for it: only the rests before exposure
  (`off_time`, `bott_off_time`) and the lift itself.
- Keep as they are: rest 2 s (30 s bottom), lift 8 mm at 2 mm/s, intelligent release off,
  anti-aliasing off, vat preheat on at its 25 C.

### Design and plate rules adopted with the plate of 2026-12-18 (not yet printed)
- No sharp 90 degree edge on the outside, none at the back's root inside: `generate.py` rounds
  the seam (0.3), every opening's rim (0.5, by offsetting the whole outer skin: edge-by-edge
  fillets fail where a rim crosses the back's rounded edge), the back's root at its walls (1.0).
  Fits stay square: tongue, slot, hook, standoff tops, the screen's pocket, the pack's seat.
- A blind hole that faces the film keeps its resin, which half-cures there: vent it at its
  blind end (the joystick cap's socket, as the bosses before it).
- A ring or box lying on the plate with its opening to the film is a sealed cup: suction at
  every layer. Never on a plate with the case. The pack's tray stands on a corner like the halves.
- Parts that lie on the plate get no slab (`add_slab.py --skip`), and their plate-side edges a
  small chamfer: the bottom layers print wide.
- **The pack's cover never lies on the plate** (owner, 2026-12-18, plate AA: "a disaster"). A
  1.2 mm door flat on the plate is printed entirely by the bottom and transition layers. It
  stands on supports. Next plate: on its end bar's outer edge, 3 degrees off upright
  (`encrust/plate_ab_cover.json`, 16 supports, all on the end bar's rounded outer edge), so the
  rails print as one section the whole way up and no support touches a fit.
  28-elegoo (2026-12-22): of the two standing covers (one on its head's corner with seven braces on its
  inner face, one on its end bar) one was missing entirely; which is not known. The end-bar pose holds a
  54 mm tall door by one row of tips at its foot, and the corner pose was on plate AA when the owner
  called everything but the lying cover OK, so plate AD carries two on the corner and one on the end bar.
  Owner, 2026-12-23: 28-elegoo's surviving cover has three support marks on one corner, so the corner pose
  printed and the end-bar pose is the one that was lost. Plate AD (#29, 29-elegoo): the Saturn gave one cover
  of three, so at least one corner cover failed too. The pull per contact does not explain it (41 mm2 of
  layer on the worst contact; the halves live with 43 to 59): the covers are a 1.2 mm sheet standing 22 mm
  (corner) or 50 mm (end bar) free above their last support, on 14 to 16 contacts. **Rule from plate AE on:
  both covers on the head's corner, supports over the whole inner face** (7 mm apart, up to 4 mm from the
  top, 35 contacts; the face is hidden). Not printed.
- **The cover's grip** (owner, 2026-12-22: "no grip notch on that lid"). A 0.7 mm chamfer in the head's
  top edge gave a nail nothing to pull against. Now three grooves in the outer face at the head's end
  (`COVER_GRIP`): a steep wall toward the way out, a ramp behind it, 0.5 mm deep. Printed (#29, 29-elegoo):
  works, not grippy enough. Now five, 20 mm long (was 14), 0.6 deep. Not printed.
- **The cover's click** (owner, 2026-12-26: slides nicely, no click at the end). With the door home the bump
  passed the east wall by 0.08 mm, less than a print grows. Now 0.25 mm, and the bump holds 0.55 mm (was 0.30);
  `generate.py` refuses less than 0.2. A snap needs more overtravel than the print's growth. Not printed.
- **Slab on the Anycubic** (owner, 2026-12-19: not brittle as before, but never off the plate by accident). With
  bottom 25 s x 3 it came off in one piece and sometimes let go in the print; with 35 s x 4 it holds and comes off
  in pieces. Plate AB keeps the four bottom layers and brings the exposure down in 4 layers instead of 15
  (`set_settings.py --transition 4`), which gives the slab the old one's total dose (221 s for 1 mm).
  **Settled** (#27, #29; owner, 2026-12-23: near perfect, off with a single motion and in one piece). Keep it.
- **Saturn: layers split at 0.1 mm** (27-elegoo, 2026-12-21: split along the layer lines in many places).
  The record: every 0.1 mm print on it at 1.8 to 2.5 s was fragile, broke across a wall, lost a half or split,
  bar two; both 0.05 mm prints came out whole. The owner's own Elegoo profile for this resin is 2.3 s at
  0.05 mm, so 0.1 mm at 2.2 to 2.5 s gives each layer about the dose of one half as thick: too little
  overlap into the layer below, which is what delaminates [Jacobs1992 p.62]. Fix on trial: that profile
  whole (`resin_saturn_print9.toml`: 0.05 mm, 2.3 s, bottom 32 s x 5). 28-elegoo printed with it: the
  best result ever (owner), no split reported. One print, so not proven; the seconds of the two
  printers are not comparable (the Anycubic bonds 0.1 mm at 2.5 s). The printer's release is preset and it
  starts in fast mode; slow mode is chosen on the printer, not in the file [Elegoo's Saturn 4 FAQ].
- **Slab on the Saturn at 0.05 mm** (28-elegoo: extremely stuck, came off in little pieces). That profile gives
  the 1 mm slab 343 s (32 s x 5, then 10 transition layers), against about 209 s for the 0.1 mm slab that
  came off in one piece. Plate AD: `resin_saturn_print9_soft.toml`, bottom 32 s x 3 and 4 transition layers,
  195 s; the first layers on the plate are unchanged. **Settled** (29-elegoo; owner, 2026-12-23: nearly
  perfect, one piece broke). Keep it.
- **The slab's rule, both printers**: what makes it stuck and brittle is the light the whole slab gets, not
  the first layers' exposure. Bottom and transition counts are in layers, so at half the layer height the
  same counts over-expose twice the share of a 1 mm slab (28-elegoo: 15 of its 20 layers). Hold the slab near
  200 s per mm (Anycubic 221 s, Saturn 195 s) and recount whenever the layer height or the slab's thickness
  changes. One thing this does not explain: 20-elegoo's slab came off whole and 24-elegoo's chipped on
  nearly the same exposures.
- **The joint must close with whatever the printer adds.** The tongue in a slot and north hook (up to 2026-12-29) had
  0.15-0.2 mm of room a side; growth used it up at home (the front had to be stretched to snap) and at JLC (two
  batches would not close). Now: walls 0.5 mm apart, small ribs that touch first, no snap (`RIM_*`, `RIB_*` in
  `generate.py`, `docs/design.md` Fastening). Never put a wall-to-wall fit under 0.5 mm a side back into this joint.
- **Print variants are built for the boards in hand.** The board has a fourth screw hole (H5) since
  2026-12-19 and `generate.py` makes a screw of it; until those boards arrive a plate is generated from a
  board copy without H5 (`ENCLOSURE_BOARD`, with `3d/` beside its folder: the models are found from there).

### The back bends after post-cure (print #10: straight off the printer)
Causes the text supports, and what tells them apart:
1. **Post-cure from one side.** A flat slab cured from the top only is "the absolute worst case";
   cure from both sides for uniform exposure. [Jacobs1996 p.50] [Jacobs1992 p.279]
2. **Liquid resin left inside the cured part** shrinks at post-cure; distortion tracks the
   fraction of uncured resin. [Jacobs1992 p.218, p.270]
3. **Green creep**: locked-in stress relaxes once the part leaves the supports and plate. A thin
   strip with a high aspect ratio is the hardest case. For the acrylate resins tested, over 60 %
   of the 20-hour creep happened in the first two hours. [Jacobs1996 p.43, p.45]
4. More supports are unlikely to fix flatness: slab flatness was "influenced very little" by
   support spacing, as long as supports hold. [Jacobs1992 p.231]

**Test (the books' own protocol):** measure the back's straightness off the printer, after
support removal, after post-cure, one day later and one week later. [Jacobs1992 p.279]
Bends before post-cure: creep (3). Bends only at post-cure: 1 or 2; then cure one print from
both sides and one as usual. Stiffening ribs on the slab are the design-side lever.

### Edges warp or sag
- Cantilever curl grows with the **square of the unsupported length**: halve the gap between
  supports along an edge, a quarter of the lift. Support the edge itself, not only the interior.
  [Jacobs1992 p.61, p.275]
- More exposure gives more curl, but too little overlap delaminates. [Jacobs1992 p.62]
- Tell curl (edge lifts toward the light side) from sag (skin droops between support points).

### A half comes off the plate (print #5)
- Bottom-up peel force scales with the layer's cross-section: tilt flat parts, avoid large flat
  layers, give the base the full outline of the first layer. [Handbook p.218] [JoanHorvath_RichCamero p.12.4]
- A large thin-walled hollow is pulled on by suction at every peel, which stresses its walls:
  drain holes near the plate. [LizaWallachKloskiNickK p.114]
- The print log's own numbers are better than any book here: #5 released with first layers of
  1062/1210 mm2 per half on nFEP, #4 held with 1275/1487.

### Thin walls and slivers break at support removal (#1, #3, #9)
- Keep support contacts 0.25 mm in from part edges. [Jacobs1992 p.182]
- Cut supports, don't snap them: a sharp knife, or fine sharp scissors on delicate geometry.
  Tougher resins "slice or cut rather than undergoing brittle fracture". [Jacobs1992 p.264]
- Sources conflict on removing supports before or after cure. The owner's result decides:
  before post-cure they come off easily (print #10.2).
- Resin keeps curing in daylight and gets more brittle with age (one author's hammer test, not
  data). [3D_Printing_Failures_2 p.213]

### Fits: tongue and slot, display pocket
- **One XY scale cannot fix every fit.** Post-cure shrinkage depends on feature size: low for
  thin walls, highest for medium walls, lower again for large dimensions. [Jacobs1992 p.270]
- Cured line width grows outside dimensions and shrinks holes and slots, by half a line width
  per edge on a laser machine. [Jacobs1992 p.199] On our printers the analogue is exposure bleed:
  changing exposure (2.1 s to 1.8 s at #11) moves the fits as well as the scale does.
- So: measure an outside dimension, a slot and a pocket separately on each print, and tune
  scale (shrinkage compensation) and per-feature clearance in the model as two knobs.
- Parts keep shrinking for days after post-cure: judge a fit at a fixed age.
- Z dimensions land on multiples of the layer height. [Jacobs1992 p.194-195]

### Screw boss with uncured resin inside (#3)
- Blind holes deeper than 4:1 depth to diameter clean slowly; resin at the bottom "may never be
  truly cleaned" by immersion alone. Flush or agitate them. [Jacobs1992 p.245]
- Whatever stays in cures solid at post-cure. Hollows need escape holes (the 4 mm minimum is
  for large hollow parts, not an M2 boss). [Handbook p.219]
- Orient a blind hole so it does not face the film as a cup.

### Tackiness (owner: it is the wash bath)
- A resin-loaded bath stops cleaning; solvent left on the part inhibits cure, so dry fully
  before post-cure. Moving the part in the bath cleans far faster than still immersion or
  ultrasonics. [Jacobs1992 p.244-245] [Jacobs1996 p.198]
- The books' bath limits (replace near 12 % resin) are for TPM solvent, not IPA.

### Layer lines (#6)
- Stair-steps are worst on faces at a shallow angle to the layer plane; thinner layers shrink
  them, never remove them. Put cosmetic faces vertical or flat, supports off them.
- Nothing in the books explains layer lines on an LCD printer beyond that.

## Rule files (read only the one the question needs)

| File | Rules | Covers |
|---|---|---|
| `rules/warp-postcure.md` | 54 | curl, shrinkage, creep, post-cure distortion, swelling |
| `rules/supports-sag.md` | 59 | overhangs, cantilevers, support geometry, bottom-up orientation |
| `rules/adhesion-thin-walls.md` | 58 | peel, suction, first layers; brittleness, support removal |
| `rules/fits-accuracy.md` | 47 | scale compensation, line width, tolerances, holes, inserts |
| `rules/orientation-surface.md` | 47 | stair-stepping, layer thickness, surface finish |
| `rules/wash-trapped-resin.md` | 67 | wash bath, solvents, trapped resin, drain holes, sequence |
| `rules/designers-books.md` | 36 | Loy 2023 and Muralidhara 2021 (added 2026-12-16): general design-for-AM rules, 13 of them from powder bed or filament; nothing on mismatched halves |
| `research/formlabs-jlc-vs-lcd.md` | 60 sources | why Formlabs and JLC print the case right: chemistry, process table, ranked causes, tests |
| `research/anycubic-resin.md` | | Anycubic ABS-Like 2.0 and its sisters: maker data, measurements, user reports, ageing, wash |
| `research/resin-alternatives.md` | | other resins: quoted shrinkage, evidence, price, EU stock, profiles for our printers |
| `research/resin-parameters.md` | 41 sources | the resin's composition, what in it makes each defect, which parameter controls it, ranked table |

Each rules file ends with a Diagnosis and a Gaps section.

## What the books do not answer

Support tip size, spacing and density at 0.05-0.1 mm layers; tilt angle for a flat plate;
lift and exposure settings; nFEP peel; IPA wash and UV cure times for ABS-like resin; fit
clearances; minimum wall for clean support removal; layer-line causes on LCD printers. These
come from the print log and from one-change-at-a-time test prints.

Not established by the web research either: any measured behaviour of ABS-Like Resin 2.0; a
controlled resin-against-resin comparison on a thin-walled part; which Formlabs printer and
resin and which JLC resin printed our good parts, and how they were oriented; an epoxy hybrid
resin for 405 nm LCD printers.

## Rebuilding or extending

This folder is tracked at `enclosure/resin/sla-enclosure/`. `.claude/` is gitignored, so on a
fresh clone link it in for it to load as a skill:
`ln -s ../../enclosure/resin/sla-enclosure .claude/skills/sla-enclosure`

`pipeline/` holds the scripts: `epub2txt.py` and `pdftotext -layout` for text, `ocrpage.sh`
for scanned PDFs, `filter.py TEXTDIR OUTDIR 26000` for the two-stage page filter (resin pages
only, then scored per failure mode), `brief.md` for the reader agents. To add a failure mode,
add its pattern to `MODES` in `filter.py`. The books' text is copyrighted and stays out of git.
