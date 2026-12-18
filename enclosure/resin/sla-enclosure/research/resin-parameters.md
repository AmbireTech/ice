# What in the resin makes the defects, and which parameter controls each

> Checked after the research run, 2026-12-18. (1) The composition: read again from the safety sheet's own text
> (section 3: CAS 26570-48-9 at 30-50 %, CAS 109-16-0 at 25-40 %, CAS 72869-86-4 at 5-10 %); it holds. (2) [N6]: its
> modulus figures are final values of separate cure conditions (20 s at low intensity: 46.9 % conversion, 73 MPa;
> 600 s at 100 mW/cm2: 65.7 %, 1093 MPa), not points of one curve; the steep late rise holds, and dark cure is
> large only after short exposures (52.8 % of the shrinkage after 10 s, 8.3 % after 60 s). (3) Row 4, the wait
> before the lift: **our `.pwsz` has no such field.** Its resin block carries `off_time` and `bott_off_time` (the
> rests before exposure) and the lift's height and speeds, nothing that waits between exposure and lift. So
> row 4 cannot be set in the file; the plate of 2026-12-18 keeps print #24's settings unchanged.

Research run 2026-12-18. Question (owner): "research what in this resin creates the defects (warp near
support edges, hard to predict shrinkage, requires too much size compensation) and adjust those parameters".
Setup assumed: Photon Mono M7 Pro, nFEP, Anycubic ABS-Like Resin 2.0, 0.1 mm layers, recipe of print #24/#25
(2.5 s, bottom 4 x 35 s, rest 2 s, one lift 8 mm at 2 mm/s, intelligent release off, no anti-aliasing,
scale 100.9 % XY / 100.5 % Z, IPA wash, supports off, about 4 min UV).

Source ids `[N..]` are in the table at the end: every one was opened in this run. `[A:..]`, `[F:..]`,
`[PR:..]` point to sources of `anycubic-resin.md`, `formlabs-jlc-vs-lcd.md` and `../../pulls-research.md`:
read there in this run, the web page itself not re-opened. "Shrinkage" = uniform, a scale fixes it.
"Distortion" = local, no scale fixes it. Nothing below was printed.

## Verdict

1. The resin [N1]: 30-50 % PEG diacrylate, 25-40 % TEGDMA, 5-10 % UDMA, 2-5 % phosphine oxide initiator. Small crosslinkers on polyether chains, little oligomer, no filler listed.
2. **Warp near support edges** (distortion): this family gets stiff late and steeply (73 MPa at 47 % conversion, 1093 MPa at 66 % [N6]), and a lightly dosed layer does much of its shrinking after the light is off [N6], while it is peeled on support tips.
3. Its knob is dose per layer (our log: 1.8 -> 2.2 -> 2.5 s), then a wait before the peel.
4. **Hard to predict shrinkage**: printed dimethacrylates leave the vat at 36-65 % conversion and end at 73-90 % [N7][N8]. The rest of the shrinkage happens in the post-cure and over days, free, by an amount set by UV dose, shading, oxygen and time [N10][N30][N33].
5. The polyether network also takes up alcohol and gives it back on drying [N28][A:P3].
6. Its knobs are handling: a short wash, full drying, an even post-cure that is the same every time, fits judged at a fixed age.
7. **Too much compensation**: 100.9 % is print shrinkage (about 0.4 % on the sister resin [N9]) plus post-cure shrinkage. That is ordinary for an unfilled resin; settings cannot remove it, only a filled or low-shrink resin can.
8. Part of it may be light bleed (an offset) hidden in the scale: calibrate scale and offset separately.
9. High compensation is not a sign of under-cure: more exposure raised print shrinkage on the sister resin [N9]. Under-cure shows as distortion and drift.

## 1. Composition and what follows from it

Anycubic's safety sheet for ABS-Like Resin 2.0 (SGS, version 1.0, 11 Oct 2025, composition "as per applicant
submission", not verified by SGS) [N1]:

| CAS | Name on the sheet | Common name | Share |
|---|---|---|---|
| 26570-48-9 | 1,2-Ethanediyl bisacrylate | polyethylene glycol diacrylate (PEGDA); the CAS number is the polymer's, chain length not given [N4] | 30-50 % |
| 109-16-0 | 2,2'-ethylenedioxydiethyl dimethacrylate | TEGDMA (my reading of the name) | 25-40 % |
| 72869-86-4 | 7,7,9(or 7,9,9)-trimethyl-4,13-dioxo-3,14-dioxa-5,12-diazahexadecane-1,16-diyl bismethacrylate | UDMA (my reading of the name) | 5-10 % |
| 270586-78-2 | [bis(4-methylphenyl)phosphoryl](mesityl)methanone | a TPO-type phosphine oxide photoinitiator, sold as a TPO replacement [N5] | 2-5 % |

- The sheet lists hazardous ingredients "with nonhazardous additions": the ranges add up to 62-105 %, so up to
  about a third can be unlisted (pigment, non-classified oligomer). The data sheet says only "acrylate
  oligomers, reactive monomers, photoinitiators, additives" [N2]. No ACMO, IBOA, HDDA or TMPTA is listed.
- Viscosity on the sheet: 200-500 mPa.s at 25 C [N1]; data sheet 270-290 [N2].
- It is a mixed acrylate / methacrylate resin, and TEGDMA + UDMA is the pair the dental literature and one
  LCD-printing study measure [N6][N7][N28]. That makes those measurements "on the class", closer than usual.
- For comparison, Formlabs Clear V4.1: methacrylate monomers 65-85 %, methacrylate oligomers 10-15 %, UDMA
  10-15 %, photoinitiator under 3 % [N36]. All methacrylate, and two to three times more oligomer + UDMA.
  (Clear V5's composition was not opened.)
- Inference: with 3.9-4.9 % volume shrinkage [N2] for a resin that is mostly small crosslinkers, the PEGDA is
  probably a long-chain grade or the unlisted part is large. Long polyether chains mean a soft, alcohol-loving
  network. Not confirmed by any source.

## 2. Mechanism chain, defect by defect

### 2.1 Warp near support edges, "pulls" (distortion, made in the printer)

1. **Stiffness arrives late and steeply.** BisGMA/TEGDMA, measured: final modulus 73 MPa at 46.9 %
   conversion, 107 at 49.1 %, 224 at 53.1 %, 415 at 56.4 %, 1093 at 65.7 %; vitrification starts near 45 %
   [N6]. Urethane acrylate laser resin, measured by 3D Systems: green modulus 310 MPa and green creep 11.5
   against 1700 MPa and 0.5 for epoxy [F:S15].
2. **Green conversion in an LCD printer is low.** UDMA/TEGDMA 70/30 printed on an LCD machine at 0.1 mm
   layers: 36.0 % at 25 C, 72.95 % after post-cure [N7]. A model dimethacrylate on a DLP machine: 43.9 % at
   23 C, 89.3 % after post-cure [N8, citing Steyrer 2018]. Both used other lamps and doses than ours: the
   point is the gap, not the number.
3. **Dark cure.** When the light stops early, the reaction goes on: after 10 s at 10 mW/cm2 the dark period
   supplied 52.8 % of the final shrinkage and 73.6 % of the final stress; after 60 s, 8.3 % and 26.2 % [N6].
   So a lightly dosed layer shrinks and builds stress after the light is off, which is when it is peeled.
4. **Load on it.** nFEP peel stress about 13 kPa of cured area [N24]; on our 100-190 mm2 layers that is
   1.3-2.5 N per layer (my arithmetic). Longer exposure raises separation force [N25].
5. **Result:** the first layers above support tips and at abrupt starts are the softest material under the
   most local load and shrinkage restraint. More dose moves each layer up the steep part of the modulus curve.
   Our log agrees: 1.8 s "still a bit crooked", 2.2 s "the straightest", 2.5 s "Perfect" (`prints.md`).

Parameters: exposure (dose), wait before lift, lift speed, resin temperature (weak, see 3.3).

### 2.2 Hard to predict shrinkage (uniform part and distortion made after the printer)

1. **A third to a half of the conversion is left for post-cure** (2.1, point 2). That shrinkage is free and
   depends on how much UV each region gets. "Light alone cannot post-cure much beyond the surface of a part";
   thin parts not evenly exposed are the ones that warp [N33]. Review: one face contracting more than the
   other bends a wall; longer print exposure "can consume more residual double bonds ... and decrease the
   available secondary shrinkage", though the direction can change [N8].
2. **Oxygen holds back the surface in air.** Conversion in nitrogen was significantly higher than in air for
   10 to 300 s of post-cure; air caught up at 600-900 s [N30]. Our about 4 min is inside the window where the
   surface is still behind.
3. **It keeps moving.** LCD-printed thin dental parts: error grew most between day 0 and day 1 and went on to
   28 days; with 5 min of post-cure 95 -> 207 um, with 60 min 89 -> 126 um; the authors want at least 30 min
   for that resin and lamp [N10]. Siraya Fast "continues to shrink for about 3 months"; curing at 50 C
   reaches the final size in about an hour [N11].
4. **Alcohol uptake.** Cured dimethacrylate networks take up 6.6-13.3 wt % ethanol at equilibrium (UDMA 12.0,
   TEGDMA 10.1 in ethanol/water), with diffusion coefficients of 1.5-11 x 10^-8 cm2/s [N28]. Cured ABS-Like
   Pro 2 gained 4.29 % in IPA [A:P3]. From those coefficients a 4-10 min wash reaches 20-80 um into cured
   resin (my arithmetic, sqrt(D t)); green resin is looser and should be faster (inference, no data). So a
   short wash swells a skin, a long one the wall: uncured parts "can deform when exposed to IPA / Ethanol for
   >60 minutes", and parts under 2 mm warp in IPA above 30 C [N23]. Among 5, 7, 9 and 11 min IPA rinses the
   5 min one was the most accurate [N27]. 90 min of IPA lowered flexural modulus from 1.30 to 1.01 GPa [N26].
   24 h in IPA changed Formlabs parts noticeably, 24 h in water did not [N37].
5. **Residual solvent at post-cure.** It plasticises: in a methacrylate model, solvent raised conversion but
   20 wt % lowered modulus from 3.55 to about 3.0 GPa [N29]. A wall cured while swollen is cured at the wrong
   size and shrinks again when it dries (inference; the review warns that drying
   shrinkage can be mistaken for chemical shrinkage [N8]).
6. **Temperature.** A shift of about 0.1 percentage point in shrinkage with resin temperature, and more bleed
   when warm [N11]. Small against the rest, but it is a run-to-run term.

Parameters: wash time and bath, drying time, post-cure dose, evenness and schedule, fixed age at measurement,
constant vat temperature.

### 2.3 Too much size compensation (shrinkage)

- Free volume shrinkage 3.9-4.9 % [N2] is 1.3-1.7 % linear if nothing restrains it [A, section 1].
- In the printer the sister resin realised 0.36 % (solid) and 0.44 % (with a hole) in plane, at 0.05 mm
  layers, and "the longer the exposure time, the greater the ... shrinkage" [N9]. Other consumer resins:
  0.21-0.90 % [N11].
- The rest comes in post-cure and ageing. Our 0.9 % in XY is therefore about 0.4 % print + 0.5 % after
  (inference from those figures). Liqcreate's unfilled model resin: 0.5 % + 0.5 % and an M7 Pro scale of
  100.85 % XY [A, section 5].
- **Scale against offset.** Model: measured = s x nominal + 2e for outside sizes, - 2e for inside sizes;
  s is shrinkage, e the growth per face from bleed. Fit both from one 100 mm piece with three outer and three
  inner lengths (20, 50, 100 mm), printed at 100 %, cured, settled [N11]. Typical: s 0.2-0.9 %, e 10-110 um
  per face [N11]; sister resin on an Anycubic printer: scale 1.0044 plus 0.06 mm offset took the error from
  0.159 to 0.017 mm, scale first, then offset [N9]. Erosion only works in whole pixels (ours: 16.8 x 24.8 um)
  [N11][N21]. An offset of 0.06 mm per face reads as 0.22 % on a 53.8 mm outside size (my arithmetic): a
  scale fitted on outside sizes only absorbs it, and the slots and pockets then come out wrong the other way.
- **Exposure and XY size.** Longer exposure made parts slightly oversized in a 1.8 / 2.2 / 2.6 s factorial
  with ABS-like resin on an Anycubic Mono 6K [N16], closed holes on the sister resin [N9], and adds growth
  on plate-facing surfaces (typically 50-500 um of cross-layer cure, less on steep faces) [N13].
- **Z.** One measured practice scales XY only, on the ground that Z shrinkage is made up by the next
  layer during printing [N11]. Liqcreate's M7 Pro value is Z 100.10 % [A, section 5]. Ours is 100.5 %. A user measured
  Z -0.87 % on a 150 mm box on an M7 Max [A:U4]. Conflicting, and not measured for this resin.

## 3. The eight questions

### 3.1 Green conversion against exposure; is high compensation under-cure?
- Covered in 2.1 and 2.3. No measurement of green conversion, Dp or Ec exists for this resin.
- **Cure depth over layer thickness.** No source I could open states a recommended multiple. Anycubic's own
  profiles sit at 1.6 x on their generic curve (`../../pulls.md`). On that curve (my arithmetic): 1.8 s =
  1.14 x, 2.2 s = 1.54 x, 2.5 s = 1.79 x, 2.8 s = 2.01 x, 3.0 s = 2.15 x at 0.1 mm. For scale: Liqcreate's
  M7 Pro values for its own unfilled resins at 0.1 mm are 3.0 s (Premium Model, Premium White) to 6 s [N21];
  the sister-resin study picked 3 s at 0.05 mm [N9]; Anycubic's data sheet says 1.5-2.3 s without tying it to
  a layer height [N2].
- **What more exposure costs:** bleed (fits tighten), holes close, more print shrinkage, more separation
  force [N9][N16][N25]; the review warns the net effect on later distortion can go either way [N8].

### 3.2 Rest before exposure, oxygen, dark cure
- Rest before exposure lets the resin stop moving in the gap. Visual test on a solid 30 mm cube: defects gone
  at 1 s, "0.5 s to 1 s ... is generally enough", more only for large cross-sections [N14]. Practitioner
  guide: "2s-3s is a good start point" [N15]. Factorial on an Anycubic Mono 6K with ABS-like resin: light-off
  delay was the largest contributor to diameter error (43 %), best at 1.0 s of 0.5 / 1.0 / 1.5 s, not
  monotonic, single runs, low-tier journal [N16].
- **No evidence that more than 2 s helps a thin-walled part.** Our 2 s is at or above every figure found.
- Wait after exposure, before the lift: 1-2 s on normal layers, about 5 s on bottom layers; stated reason:
  the layer cools and releases more easily [N15]. The dark-cure data [N6] give a second reason: the layer is
  stiffer when peeled. Our recipe has none.
- Oxygen in the vat: nothing usable found (see "Not established").

### 3.3 Resin temperature
- UDMA/TEGDMA on an LCD printer at 25 / 40 / 55 C: green conversion 36.0 / 36.5 / 56.8 %; shrinkage rose
  with temperature; deformation at 40 C similar to or worse than at 25 C, better only at 55 C (as the text states it; figures not read); viscosity fell
  by more than 300 mPa.s from 25 to 40 C; parts printed hot changed less over 7 days [N7]. So for this monomer
  pair a few degrees buy viscosity, not conversion, and cost shrinkage.
- Warm resin bleeds more and shifts shrinkage by about 0.1 point [N11].
- Our resin is thin already (270-290 mPa.s at 25 C [N2]); maker range 20-35 C recommended [N3].
- **The M7 Pro:** "automatic resin heating, maintaining the optimal printing temperature of 25 C" [N18];
  manual: "Enable preprint heating. The printing starts when the resin temperature reaches 25 C"; heating can
  be skipped in the pre-print dialog [N17]; maximum heating time 25 min [N18]. **No page opened shows a
  user-set temperature.** The earlier note "range 20-40 C" (`pulls-research.md`, from a search extract) is
  not confirmed. The print file and Photon Workshop's resin profile do carry `target_temperature` (25.0 in
  all 92 factory profiles) [N20]; whether the printer obeys another value is not known.
- Formlabs holds about 35 C on every printer [N35].
- Conclusion: preheat on, 25 C, same room temperature every print. Chasing 30-35 C has no measured benefit
  for this chemistry at that range. This replaces row 5 of `pulls-research.md` (vat at 30 C).

### 3.4 Peel and lift
- nFEP 127 um: 13 kPa peel stress; FEP 127 um: 17; ACF: 12 [N24].
- Force rises about linearly with lift speed on PDMS windows (27.5 N at 5 mm/s to 2.5 N at 0.2 mm/s for a
  600 mm2 square); on FEP, tilting gave 11 % more force than a straight pull; force is proportional to
  viscosity; pull-up force can deform the cured part [N25]. No speed series on nFEP was found.
- Slower lift (40 against 80 mm/min) gave better accuracy in the Mono 6K factorial [N16].
- The M7 Pro manual's fast 0.1 mm parameter groups "must work with the ACF release film" [N17]; ours is nFEP
  and our lift (8 mm at 2 mm/s) is slower than any Anycubic profile. Nothing found argues for changing it.

### 3.5 Wash and drying
- Numbers in 2.2, points 4 and 5.
- Maker: at least 3 min (data sheet) or about 10 min (page), "remove models promptly after washing" [N2][N3].
  Liqcreate: 2 x 2 min, second bath fresh, then "dry and completely free from solvent (no shiny resin spots)"
  [N23]. Formlabs: Clear V4 10 min, Clear V5 5 min; one resin not "for longer than 20 minutes total"; one resin
  "air dry for at least 30 minutes" before post-cure [N32].
- A bath loaded with resin: deviations from 20 wt % [N8, citing Flierl]. Owner: tackiness was the dirty bath.
- No measurement of size change of a green part against minutes in IPA was found for any consumer resin.

### 3.6 Post-cure
- Numbers in 2.2, points 1 to 3.
- Maker: 3 min (data sheet), 3-5 min (page), 25-30 mW/cm2, 18-30 C [N2][N3].
- Formlabs: Clear V4 15 min at 60 C (30 min "full"), Clear V5 5 min without heat (15 min at 60 C for better
  properties); heat "accelerates the post-curing process, but it may also warp some materials"; its print
  settings "account for the expected shrinkage during printing and post-curing"; turntable and light from all
  sides against warping of thin parts [N31][N33][N34].
- More post-cure is not always more accurate: crowns, 10 min 78 um against 30 min 90 um [N8]; rigid resins
  gain deviation with UV post-cure [A:P5]; smallest change at 15 min and 40 C, highest conversion at 30 min
  and 60 C in one study [N8, citing Katheng]. Small solid blocks of the sister resin did not move over 0-120 s
  of UV [A:P2].
- Under water or glycerine: the only measured data are for nitrogen (2.2, point 2). No controlled water test
  was found. With a polyether network that takes up liquids, water adds a variable. Not recommended.

### 3.7 Anti-aliasing, blur, tolerance compensation
- "The best accuracy is obtained by switching Anti-Aliasing (AA) and blur off" (Liqcreate, pixel-level test,
  no dimensions published on the page) [N22]. Grey pixels at an edge cure a partial depth: the edge position
  then depends on dose and temperature (inference).
- The M7 Pro manual says the opposite in one line: for high accuracy "modify the anti-alias level as 16 and
  the image blur as 3" [N17]. A maker's remark about surface, with no data. Keep ours off.
- Scale and offset: 2.3. Liqcreate: scaling is "a mathematical solution averaged over the complete part", and
  "a combination of these two settings are often needed" [N39]; uncorrected M7 Pro models deviate "upto
  0,2mm" [N40].

### 3.8 Why Formlabs Clear and industrial SLA do not show it, in our parameters
| Parameter | Formlabs (Clear) | Ours | Can we set it? |
|---|---|---|---|
| Resin | all methacrylate, 20-30 % oligomer + UDMA [N36] | 30-50 % PEG diacrylate, 5-10 % UDMA [N1] | only by changing resin |
| Resin temperature | about 35 C, sensed and held [N35] | 25 C, preheat [N17][N18] | preheat on; setpoint not confirmed |
| Dose per layer | validated per resin and layer; values not published | 2.5 s, found by our own three prints | yes |
| Wash | 5-10 min IPA in an agitated washer [N32] | manual IPA | yes |
| Post-cure | 5 min no heat (V5) or 15-30 min at 60 C (V4), turntable, light all round [N31][N33] | about 4 min, 18-30 C | time, turning and evenness yes; heat only with an oven |
| Post-cure shrinkage | compensated in the slicer per material [N33][N34] | folded into 100.9 % | by calibration |
- Industrial top-down 355 nm (JLC): epoxy/acrylate resin with linear shrinkage 0.06 % against 0.6-0.7 % and
  green modulus 1700 against 310-620 MPa, and no peel [F:S15][F:S1]. Nothing there is a setting of ours. What
  it shows is which property matters: green stiffness. Dose and the wait before the peel are our only handles
  on it.

## 4. Parameters, ranked by expected benefit per risk

"Evidence": **log** = our own prints; **class** = measured on this resin family or printing method;
**maker** = maker claim; **user** = user report; **inf** = inference. Nothing is measured on this resin
except our log.

| # | Mechanism | Parameter | Value to try on our setup | Expected effect | Risk to fits / adhesion | Evidence |
|---|---|---|---|---|---|---|
| 1 | Residual solvent, swollen skin cured at the wrong size (2.2.4-5) | Drying before UV | Blow off, then at least 30 min in air, in the dark, each half lying on its rim on a flat surface; no shiny spots | Less run-to-run size spread; no cure-in of a swollen state | None to fits. Green part can creep if left hanging or leaning | class [N28][N29][N8]; maker [N23][N32] |
| 2 | Uneven and short post-cure (2.2.1-3) | Post-cure schedule | 4 doses of 90 s (6 min in all), flipped between doses: outside up, inside up, twice; the same every time; judge fits 24 h later | Tray and frame get the same dose on both faces: less bend and less half-to-half difference; less drift | Final size slightly smaller than at 4 min (more conversion): the scale may need +0.1 %. Slightly more brittle | class [N10][N30][N33][N8]; log (#10 bent in the cure) |
| 3 | IPA uptake (2.2.4) | Wash time and bath | Two baths, 2 min + 2 min, second one clean, room temperature (under 30 C), out at once; flush blind holes with a syringe instead of soaking longer | Thinner swollen skin, less softening of 0.9-1.3 mm sections | Under-washing leaves tack and resin in holes | class [N27][N26][N28]; maker [N23][N2] |
| 4 | Soft layer peeled while still curing (2.1.3) | Wait before lift | 1.0 s on normal layers (0 now), 5 s on bottom layers. **Not available: the Anycubic file has no field for it** (see the note at the top) | Layer is stiffer and cooler at the peel: fewer pulls at starts and support tips | None to fits. +17 min per plate. Not confirmed that the M7 Pro obeys the field | class [N6]; practitioner [N15]; inf for the pulls |
| 5 | Low green stiffness (2.1.1-2) | Normal exposure | **Keep 2.5 s as the floor at 0.1 mm.** Never go back to 1.8-2.2 s. A step to 2.8 s (2.0 x on Anycubic's curve) only as an isolated test with a fit check | 2.5 s already removed the visible warp; 2.8 s would add margin for green stiffness and cut the post-cure share | 2.8 s: outside sizes grow, slots and the snap tighten, holes close, peel force up; the snap fit is tuned at 2.5 s | log (1.8 / 2.2 / 2.5 s); class [N6][N9][N16][N25] |
| 6 | Temperature moves bleed and shrinkage (2.2.6, 3.3) | Vat temperature | Preheat on every print (25 C); room 22-26 C; do not raise the target | Same dose response every print | None | class [N7][N11]; maker [N17][N18] |
| 7 | Offset hidden in the scale (2.3) | Scale and offset, fitted separately | One 100 mm bar with outer and inner lengths at 20 / 50 / 100 mm, upright in the plate's frame, same recipe, wash and cure, measured at 24 h; fit s and e; then scale first, offset second | Slots, pockets and outside sizes right together; tells how much of 0.9 % is bleed | None (a separate coupon). Changing scale or offset moves every fit: do it on an isolated print | class [N9][N11]; maker [N39] |
| 8 | Z shrinkage unknown (2.3) | Z scale | Do not change now. Add a 60-80 mm tall bar to row 7's coupon and measure Z | Removes a skew of tilted parts if 100.5 % is wrong | Changing it blind moves both halves' outlines | conflicting: practitioner [N11], maker [A], user [A:U4] |
| 9 | Resin still moving at exposure (3.2) | Rest before exposure | Keep 2 s (30 s on bottom layers) | Already above every published figure | Longer only costs time | maker test [N14]; practitioner [N15]; class, weak [N16] |
| 10 | Peel load on a soft part (3.4) | Lift | Keep 8 mm at 2 mm/s, retract 6 mm/s, intelligent release off | No change expected | Faster lift: more force; shorter lift: the slab may not release (#22) | class [N25][N24]; log |
| 11 | Grey edge pixels (3.7) | Anti-aliasing, blur, grey level | Keep all off | Edge position does not depend on partial cure | None | maker [N22] |
| 12 | Shrinkage left to finish over days (2.2.3) | Thermal finish after UV | Later, isolated: after UV, 1 h at 45-50 C in the dark, halves flat, cooled before handling | Final size reached in an hour instead of days to months | Thin walls may sag: the resin's heat deflection temperature is not published (sister resin 60-65 C [A:P2]); maker says cure at 18-30 C | practitioner, other resin [N11]; maker for Formlabs resins [N31] |
| 13 | Total shrinkage of an unfilled resin (2.3) | Resin | Later: a filled or low-shrink resin (table in `resin-alternatives.md`) | Less to compensate, less to arrive late | Everything recalibrated; no independent proof on a two-half case [A] | maker data only |
| 14 | Oxygen at the surface during post-cure (2.2.2) | Cure under water or glycerine | Do not | - | Adds liquid uptake as a variable | class for nitrogen only [N30]; none for water |

For the next plate, cautious reading: rows 1, 2, 3 and 6 are handling and cannot hurt the print; row 4 is the
only printer setting worth changing with them (it changes no geometry); row 5 stays at 2.5 s.

## 5. What contradicts the current recipe

- **No wait before the lift.** Practitioner guidance is 1-2 s [N15], and the dark-cure data say a lightly
  dosed layer is still gaining stiffness then [N6]. Not tested on our part.
- **Post-cure of about 4 min is short and one schedule is not fixed.** Air-cured surfaces lag up to 300 s
  [N30]; thin LCD parts post-cured 5 min drifted twice as far as those cured 60 min [N10]. Against that, the
  maker says 3 min [N2] and more UV is not always more accurate [N8][A:P5]. Hence 6 min in even doses, not 30.
- **Z scale 100.5 %** against "do not scale Z" [N11] and a maker's 100.10 % on this printer [A]. Unverified
  for this resin: measure before touching.
- **Exposure 2.5 s is above the data sheet's 1.5-2.3 s** [N2] and above Anycubic's 0.1 mm profile (2.2 s,
  `pulls.md`). The evidence (our log, [N6], [N9], [N21]) supports staying there; it is not a fault.
- **Wash length is not written down.** The product page's "about 10 minutes" [N3] is longer than what the
  measured studies and Liqcreate favour (4-5 min) [N27][N23].
- Not a contradiction but a correction of earlier advice: raising the vat to 30 C (`pulls-research.md`, row 5)
  has no support for this chemistry [N7], and no opened page shows that the M7 Pro's target can be changed.

## 6. Not established

- Green conversion, green modulus, Dp, Ec, heat deflection temperature and linear shrinkage of ABS-Like
  Resin 2.0. The chain length of its PEG diacrylate and what the unlisted remainder of the formula is.
- How much of our 0.9 % is print shrinkage, post-cure shrinkage and bleed. Row 7 measures it.
- Z shrinkage of this resin on this printer.
- Whether the M7 Pro obeys `wait_before_lift` and a `target_temperature` other than 25 with intelligent
  release off; whether its heater holds 25 C during the print or only before it.
- Any measured effect of rest time, wait before lift or lift speed on distortion of a thin-walled part on
  nFEP. The sources measure surface defects, forces or a cylinder's diameter.
- Oxygen in the vat: how much dissolved oxygen or the film's permeability sets the dose threshold of this
  resin, and whether the rest time changes it. Nothing found.
- IPA uptake and size change of a green part against minutes of washing, and how long drying takes to
  reverse it. The figures above are for cured resin at equilibrium and for hours.
- A recommended cure-depth to layer ratio from a source I could open (a patent that says 2 to 4 times was
  seen as a search extract only and is not used).
- Post-cure under water or glycerine for a consumer resin; a heated post-cure for this resin.
- Formlabs' exposure and green conversion for Clear; Clear V5's composition.
- The full text of the one paper on post-cure bending of thin DLP strips against print exposure [N38]: only
  the abstract opened (it says the bending was correlated with single-layer print time, layer height, print
  intensity, post-cure intensity and strip thickness, without numbers).

## 7. Sources opened in this run

| id | URL | What it is | What was read |
|---|---|---|---|
| N1 | https://cdn.shopify.com/s/files/1/0245/5519/2380/files/ABS-Like_Resin_2.0-MSDS.pdf?v=1783911475 | Anycubic ABS-Like Resin 2.0 safety data sheet, prepared by SGS, 11 Oct 2025 (maker data) | whole text: section 3 composition, section 9 viscosity and density |
| N2 | https://cdn.shopify.com/s/files/1/0245/5519/2380/files/ABS-Like_Resin_2.0-TDS.pdf?v=1783911474 | Technical data sheet (maker) | whole text |
| N3 | https://store.anycubic.com/products/abs-like-resin-2-0 | Product page (maker) | document links, M7 Pro row (0.05 mm, 2 s, off 0.5 s, 8 mm at 6 mm/s), wash, drying, cure, temperature |
| N4 | https://m.chemicalbook.com/CASEN_26570-48-9.htm | Chemical catalogue entry | CAS 26570-48-9 = poly(ethylene glycol) diacrylate; "1,2-Ethanediyl bisacrylate" as synonym; monomer water-soluble |
| N5 | https://www.sinocurechem.com/new-alternative-options-for-photoinitiator-tpo.html | Photoinitiator vendor page (maker claim) | CAS 270586-78-2 = (2,4,6-trimethylbenzoyl)bis(p-tolyl)phosphine oxide, sold as a TPO replacement; no absorption data |
| N6 | https://pmc.ncbi.nlm.nih.gov/articles/PMC3862026 | Abu-Elenain, Lewis, Stansbury, Dental Materials 2013 (measured; BisGMA/TEGDMA 70/30, 365 nm, 10 mW/cm2) | tables 1-4: conversion, modulus, shrinkage and stress against light-off point |
| N7 | https://www.mdpi.com/2073-4360/14/15/2988/htm | Sameni et al., Polymers 2022, 14, 2988 (measured; UDMA/TEGDMA on an LCD printer at 25 / 40 / 55 C) | text and tables 3-5; shrinkage and deformation only as stated in the text (figures not read) |
| N8 | https://www.mdpi.com/2073-4360/18/24/3151 | Du et al., Polymers 2026, 18, 3151 (review of post-cure distortion) | first 200 000 of 242 655 characters; figures quoted from the studies it cites (Steyrer, Katheng, Flierl), which were not opened |
| N9 | https://www.mdpi.com/2076-3417/15/13/7412 | Turek et al., Appl. Sci. 2025, 15, 7412 (measured; ABS-Like Resin Pro 2, Anycubic M3 Premium) | first 100 000 characters: exposure series, shrinkage, scale and offset |
| N10 | https://pmc.ncbi.nlm.nih.gov/articles/PMC8539717 | Shin et al., Materials 2021, 14, 6185 (measured; LCD printer, dental model resin) | full table of trueness against post-cure time and days |
| N11 | https://blog.honzamrazek.cz/2022/06/getting-perfectly-crisp-and-dimensionally-accurate-3d-prints-on-a-resin-printer-fighting-resin-shrinkage-and-exposure-bleeding/ | J. Mrazek, blog (practitioner, measured) | method, per-resin table, temperature, settling, Z advice |
| N12 | https://blog.honzamrazek.cz/2022/06/preventing-warping-of-resin-printed-pieces-alternative-way-of-fighting-resin-shrinkage/ | J. Mrazek, blog (practitioner) | read; not cited above (staged exposure halved shrinkage at three times the print time) |
| N13 | https://blog.honzamrazek.cz/2022/11/cross-layer-curing-and-layer-bulging-on-resin-printers-enemy-of-overall-dimensional-accuracy-and-printed-threads/ | J. Mrazek, blog (practitioner) | cross-layer cure magnitude and its dependence on exposure |
| N14 | https://ameralabs.com/blog/light-off-delay-blooming/ | AmeraLabs (maker's own visual test) | delay series 0-1.25 s |
| N15 | https://github.com/sn4k3/UVtools/wiki/Rest-times-and-TSMC | UVtools wiki (practitioner) | the three wait times and their suggested values |
| N16 | https://iieta.org/node/21256 | Abdulrazaq et al., RCMA 2025 (measured, low-tier journal, single runs; Anycubic Mono 6K, black ABS-like resin) | factors, contributions, directions |
| N17 | https://manuals.plus/anycubic/m7-pro-lcd-photon-mono-manual.pdf | M7 Pro user manual, third-party copy (maker) | text extracted from the PDF: parameter groups, preprint heating, Off compensation, Intelligent release |
| N18 | https://wiki.anycubic.com/en/resin-3d-printer/photon-mono-m7-pro and /faq | Anycubic wiki (maker) | page text by direct download: 25 C, 25 min maximum heating time |
| N19 | https://store.anycubic.com/products/photon-mono-m7-pro | Product page (maker) | heating and light-off compensation lines; no temperatures given |
| N20 | https://raw.githubusercontent.com/sn4k3/UVtools/master/UVtools.Core/FileFormats/AnycubicZipFile.cs and local `enclosure/resin/anycubic_photon_mono_m7_pro.pwsp` | Reverse-engineered file format; Photon Workshop's machine file | `target_temperature` field, default 25; 25.0 in all 92 factory profiles |
| N21 | https://liqcreate.com/?p=19716 | Liqcreate settings for the M7 Pro (maker) | exposure table per resin and layer; "25 C stabilizer" |
| N22 | https://www.liqcreate.com/?p=13822 | Liqcreate anti-aliasing article (maker) | text; no dimensional numbers on the page |
| N23 | https://liqcreate.com/?p=18672 | Liqcreate washing article (maker) | wash times, 60 min and 30 C warnings, dryness check |
| N24 | https://ameralabs.com/?p=45569 | AmeraLabs release-film comparison on an Asiga with load cells (maker, measured) | peel stress table |
| N25 | https://pmc.ncbi.nlm.nih.gov/articles/PMC10302688/ | Paral et al., Polymers 2023 (review of separation) | first 100 000 characters |
| N26 | https://pmc.ncbi.nlm.nih.gov/articles/PMC8705711 | Hwangbo et al., Polymers 2021 (measured; dental resins, IPA and TPM, 3-90 min) | first 100 000 characters |
| N27 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=33205562&rettype=abstract | Mostafavi et al., J Prosthodont 2021 | abstract only |
| N28 | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=21783239&rettype=abstract | Sideridou and Karabela, Dental Materials 2011 | abstract only |
| N29 | https://pmc.ncbi.nlm.nih.gov/articles/PMC6750967 | Fugolin et al., Dental Materials 2019 (measured; residual solvent in methacrylates) | text |
| N30 | https://pmc.ncbi.nlm.nih.gov/articles/PMC10969432 | Dentistry Journal 2024 (measured; post-cure in air against nitrogen) | text; conversion values are in a figure, only the significance statements were read |
| N31 | https://formlabs.com/support/Form-Cure-Time-and-Temperature-Settings/ | Formlabs support (maker) | Clear V4, V5 and other rows |
| N32 | https://formlabs.com/support/Form-Wash-Time-Settings/ | Formlabs support (maker) | wash times, 20 min limit and 30 min drying (each stated for one resin) |
| N33 | https://formlabs.com/blog/how-to-post-cure-3d-prints/ | Formlabs blog (maker) | heat and light, shrinkage compensation, warping of thin parts |
| N34 | https://formlabs.com/support/Introduction-to-Post-Curing-Prints/ | Formlabs support (maker) | shrinkage and heat statements |
| N35 | https://formlabs.com/support/Maintaining-Resin-Temperature/ | Formlabs support (maker) | "around 35 C" |
| N36 | https://makerspaces.northeastern.edu/wp-content/uploads/2026/01/FormLabs_Clearv4_1_SDS.pdf | Formlabs Clear V4.1 safety data sheet, 8 Aug 2024, hosted by a university | section 3 |
| N37 | https://forum.formlabs.com/t/how-long-can-prints-be-left-in-water/7902 | Formlabs forum, staff reply (maker statement, no figures) | thread |
| N38 | https://web.archive.org/web/2id_/https://pubs.rsc.org/en/content/articlepdf/2019/SM/C9SM00725C | Wu et al., Soft Matter 2019, 15, 6151 | landing page with the abstract only |
| N39 | https://liqcreate.com/supportarticles/3d-resin-shrinkage-compensation-database | Liqcreate (maker) | text only; the values are in linked pages |
| N40 | https://www.liqcreate.com/supportarticles/accurate-dental-model-anycubic-m7-pro-resin/ | Liqcreate (maker) | text only; the scaling values are in images that were not readable |
| N41 | https://liqcreate.com/?p=11055 | Liqcreate (maker) | read; not cited above (one resin's Ec 5.00 mJ/cm2 and Dp 0.1714 mm at 405 nm) |

## 8. Would not open

| What | Result |
|---|---|
| https://pubs.rsc.org/en/content/articlehtml/2019/sm/c9sm00725c (Wu et al., full text) | 403; its supplement on rsc.org 404; the archive copy of the HTML 429. Abstract only [N38] |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC9457181 | browser check; Europe PMC copy 503. Not used |
| https://pubmed.ncbi.nlm.nih.gov/33205562/ | cookie wall; abstract read through the NCBI API instead [N27] |
| https://manual.chitubox.com/en-US/docs/basic/latest/setting/tolerance-compensation | 404. Nothing on CHITUBOX's or Photon Workshop's own offset setting was read |
| https://store.anycubic.com/pages/resin-user-manual | navigation only in the first 100 000 characters. Not used |
| Anycubic wiki pages through the fetch tool | title only; read by direct download instead [N18] |
| Steyrer et al., Additive Manufacturing 21 (2018) 209; Katheng et al. 2021; Flierl et al. | originals not found open; figures taken from the review [N8] |
| Liqcreate's scaling values for the M7 Pro (images on [N40]) | not readable; the 100.85 % / 100.10 % figures are the earlier run's screenshot readings in `anycubic-resin.md` |
| A study of post-cure under water; a Formlabs forum thread on it | found only as search extracts. Not used |
