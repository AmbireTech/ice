# Orientation, stair-stepping, surface finish, layer thickness (bundle 6)

Pages are thin and mostly laser-era. Nothing in this bundle is written for MSLA. Rules are only what the pages state.

## Rules

### Stair-stepping and orientation vs surface finish

1. Stair-stepping is worst on surfaces at a small angle to the layer plane; steps are as tall as the layer thickness used there. Mechanism: finite layers approximate a slope like milling cusps. [Jacobs1996 p.273] [Jacobs1992 p.179] general
2. Orient curved/visible surfaces as vertical as possible (the book's example: turbine blades stand on the root). Correct orientation reduces finishing effort. Mechanism: vertical walls have no stair-step. [Jacobs1996 p.273] general
3. Sloping surfaces that run along the build (slice) axis get a distinct stair-step look; the step height is the layer thickness. [Jacobs1992 p.179] general
4. Flat up-facing regions give the best surface finish on SL parts, because of fill vectors and no support structure. Put the cosmetic face up-facing and flat, not on supports. [Jacobs1992 p.179] general (the "fill vectors" mechanism is laser-era; the up-facing/no-support conclusion should transfer)
5. Sections with stair-steps and intersecting supports can be hand-finished afterwards. Plan supports away from cosmetic faces. [Jacobs1992 p.179] general
6. The orientation choice affects build time, part resolution and surface finish; minimising Z height cuts layer count and build time, but the operator may trade build time for resolution. [Jacobs1992 p.179] general
7. Orientation determines which faces suffer the staircase effect and how much support volume/contact area is needed; fewer supports means shorter build and support-removal time, and better surface quality cuts polishing time. [FouadSabry p.58.2] general
8. There may be no single optimal orientation when several criteria are optimised at once (in theory endless orientations). Expect a compromise. [FouadSabry p.58.2] general
9. Where orientation conflicts with supports, address the support issue first; stair-step artifacts can be worked on afterwards. [Jacobs1996 p.294] general (written for tooling patterns)
10. Stair-stepping is noticeable when the surface is not perpendicular to the beam and layer thickness is higher. [Bartolo p.27] laser-era (beam-angle idea; for MSLA the layer-plane angle is what transfers)
11. All layer-building processes show stair-stepping, with every orientation having some. [Jacobs1992 p.420, p.437; Jacobs1996 p.175] general

### Layer thickness

12. Decreasing layer thickness reduces stair-stepping but usually increases build time. [Jacobs1992 p.146] general
13. Smaller layers give a smaller stair-step but do not eliminate it. Choose the smallest practical layer for visible sloped surfaces. [Jacobs1996 p.294] general
14. Layer thickness affects surface texture, Z accuracy and build speed. When Z accuracy is paramount, consider 0.005" (0.127 mm) or less. [Jacobs1992 p.194] general
15. Slice-axis dimensions round to multiples of the layer thickness measured from the origin, not the part bottom. Example: 0.010" layers turned a 0.854"-3.066" part into 0.850"-3.070", a 0.008" error; 0.005" layers gave 0.002"; 0.007" gave none. Check heights against layer thickness. [Jacobs1992 p.194-195] general
16. Do not blindly use the same layer thickness for every part; assess per geometry. [Jacobs1992 p.195] general
17. Z error appears whenever a Z dimension is not evenly divisible by layer thickness; example: 1.002" with 0.005" layers gives 1.000" or 1.005" depending on slicer. [Jacobs1996 p.176] general
18. Surface quality improves with reduced layer thickness; the finer the layer the harder the lines are to see. [Jacobs1996 p.174, p.273] general
19. Variable/adaptive layer thickness: thin layers where curvature/slope needs them, thick elsewhere. Benefit scales with the part's surface-to-volume ratio. Surface quality improves, post-processing falls. [Jacobs1992 p.196-197; Bartolo p.18; FouadSabry p.58.2] general
20. Surfaces perpendicular to the resin plane can use the maximum allowable layer; angled ones with high resolution wanted should use the minimum layer. [Jacobs1996 p.231] general (a wish for software, not a feature)
21. Thicker layers do not always shorten build time in laser SLA (drawing time grows). The fastest was near 8 mil (about 0.2 mm), 10-12 mils with >200 mW. Not applicable to MSLA, where exposure is per whole layer. [Jacobs1992 p.195-196] laser-era (only the "very thin layers add per-layer overhead" point transfers)
22. Very thin layers add total time through per-layer overhead; very thick through extended drawing. [Jacobs1992 p.197] laser-era (overhead part transfers: each MSLA layer has a lift/peel cycle)
23. Desktop vat printers: operator inputs are essentially part orientation/support location, layer height and material; layer height and light-source resolution govern surface finish and accuracy. Typical 25-100 microns. [Handbook p.77] MSLA/general
24. Resin prints look smoother than FDM at the same layer height because the new layer interacts with the previous one, smoothing the staircase. [SLAguide p.15] general (written for desktop SLA)
25. Layer lines cut mould-ejection force linearly with layer thickness; remedy is re-orient or use thinner layers (surfaces parallel to build direction). Shows roughness on vertical walls scales with layer thickness. [Bartolo p.261] general (mould context; roughness relation is what transfers)

### Surface finish values and remedies

26. Reported roughness: flat up-facing surfaces measured Ra = 15 microinches (about 0.38 micron) repeatedly on ACES/QuickCast; a 6.1 degree down-facing slope measured 11.6 micron Ra with stair-steps clearly visible; 45 degree surfaces earlier measured 12.7 micron Ra. [Jacobs1996 p.174; Bartolo p.208-209] laser-era (relative ordering transfers: flat up-face best, shallow slopes and 45 degree worst)
27. Passive finish remedy: wiping/cleaning that leaves a film of liquid resin fills in stair-steps to a variable degree. Hard to quantify. [Jacobs1996 p.174] laser-era (suggests resin film left in the steps before cure fills them; not tested on MSLA)
28. Meniscus smoothing (curing the liquid meniscus in stair-step corners) gave about 90 % roughness reduction on a 45 degree up-facing surface, 0.006" (0.15 mm) layers. Needs raising the part above resin level; not available on bottom-up printers. [Jacobs1996 p.175] laser-era (top-down only)
29. Surface roughness can be improved in postprocessing, and finishing steps listed include bead blasting, sanding, milling, polishing, painting. [Jacobs1992 p.194; Bartolo p.27] general
30. SL display-model finish flaws are noticeable at five to six feet, correctable with filler, sanding and painting. [Jacobs1992 p.352] laser-era
31. Resin print post-processing is about stabilising and finishing the cure, not smoothing; resin surfaces start out quite smooth. For sanding resin, depend on the manufacturer's suggestions. [JoanHorvath_RichCamero p.9.1] general

### Accuracy, distortion, supports

32. Warpage: thermal post-curing is where a large majority of warpage occurs, a concern for thin-walled sections. UV exposure alone changes cure little. [Bartolo p.261] general (cites [17]; thermal step, so relevant only if the team heats; UV post-cure effect not stated)
33. Thinner sections may suffer distortion in the postcure cycle; 0.050" (1.27 mm) given as minimum wall that can be consistently reproduced. Team walls (2.6 mm) are above this. [Jacobs1992 p.352] laser-era
34. Minimum feature is a single cured line width (0.007-0.012", 0.178-0.305 mm laser); thin features may be fragile even if drawable. Larger walls supporting thin features help. [Jacobs1992 p.178] laser-era (fragility point transfers)
35. Unsupported down-facing part showed a slight bow in the build (lack of support structures). [Bartolo p.209] general (one observation, 1.0 mm tall part)
36. Overcure error and print-through: curing down-facing features deeper than one layer thickness adds Z error. Example: skin cure depth 0.010" vs 0.005" layer. Exposure that is too deep on down-faces thickens them. [Jacobs1996 p.176] general (mechanism; numbers laser-era)
37. If cure is too deep / hatch vectors touch (WEAVE), excessive distortion and curl follow; if too shallow, soft parts. Clues are soft parts vs distortion. [Jacobs1992 p.226] laser-era (soft-vs-distorted tradeoff of cure depth transfers loosely)
38. Layer-thickness calibration matters: resin layer too thick risks delamination; too thin, excessive curl. [Jacobs1992 p.226] laser-era (recoater specific)
39. Supports occupy the first 0.25" (6.35 mm) to 0.35" (8.9 mm) of Z on SLA-250/500 so recoater starts above the platform, and start above platform improves layer uniformity regardless of platform warpage. [Jacobs1992 p.178-179] laser-era (the raised-start idea: supports absorb platform non-uniformity; recoater reason does not apply)
40. Trapped volumes: reorient (cup upside down) to eliminate them; else drain holes about 10 % of ... (sentence cut off on the page; number incomplete). Relevant to screw boss with trapped resin. [Jacobs1992 p.179] general (the page names liquid-based systems; cut-off, do not guess the full rule)
41. Residual uncured liquid at edges between exposed and unexposed areas must be cured in a second UV exposure; it produces surface roughness and dimensional inaccuracy on vertical surfaces. [Jacobs1992 p.437] laser-era (SGC process, but the "residual wet resin cured later hurts the surface" effect resembles post-cure of leftover resin)
42. Part accuracy is strongly influenced by part configuration; typical 0.005" per inch (0.005 mm/mm); tolerance tables for SLA-250 +/-0.004" at 0.125-4.75" and +/-0.007" at 9.5" (SLA-500 +/-0.009"): error grows with size. [Jacobs1992 p.352; Jacobs1996 p.174] laser-era
43. Photopolymer shrinks as it cures, accuracy loss grows with part size; features and thin walls below printer spec cause most accuracy problems (Material Jetting page). [Handbook p.128] general (written for jetting; the shrink-with-size statement is generic)
44. Compensate shrinkage by scaling in software; scale each axis separately is possible in some slicers. Large scaling should be done in CAD. [Jacobs1992 p.178; p.194] general
45. Mechanical anisotropy exists in SLA parts; orient for the best property. Edge orientation had higher tensile strength than flat; 45 degree sub-orientation slightly better than 0 and 90; layer thickness mattered more than orientation. Tensile strength increased with layer thickness while flexural strength decreased (one study); reason cited: better inter-layer bonding. [ed p.143-145] general (sample numbers: dental resin flexural strength 117.48 / 130.73 / 135.69 MPa at 0 / 45 / 90 degrees, 0.05 mm layers, p.148)
46. Datasheet strength values may reflect favourable conditions; do not treat as final for your build. [ed p.143] general
47. Material Jetting uses orientation to minimise support and tolerates more orientation freedom; not applicable (no supports on the vat printers' schedule). [Handbook p.128] skip-ish; noted only for the "minimise support dependence" principle, general

## Diagnosis

**Long back bent after post-cure (straight off the printer).**
Candidates supported: (a) post-cure distortion of thin sections; text says thin sections may distort in the postcure cycle [Jacobs1992 p.352] and that thermal post-cure is where most warpage occurs [Bartolo p.261]. UV exposure is said not to change cure much, so check whether the post-cure unit heats the part. (b) Under-cured, under-supported down-face release stress is not addressed by these pages. Tests the text suggests: compare a thick versus thin section; vary orientation (anisotropy/orientation is the lever the pages name); measure straightness after wash but before post-cure, after UV only, after heat. The pages do not say a tilt reduces bow.

**Edge warping/sagging presumed under-supported.**
Candidates: bow from lack of supports on a down-facing surface was observed on a small unsupported part [Bartolo p.209]; overcure/print-through on down-facing surfaces [Jacobs1996 p.176]; post-cure warpage as above. Test: add support on the sagging edge only (one change), versus lowering down-face exposure depth (the cure-depth balance in [Jacobs1992 p.226]).

**Visible layer lines on one print.**
Candidates: shallow angle to the layer plane [Jacobs1996 p.273; Jacobs1992 p.179]; layer thickness too coarse [Jacobs1992 p.146]; intersecting supports on that face [Jacobs1992 p.179]. Tests: re-orient so the cosmetic face is vertical or flat up-facing; drop layer thickness (0.1 to 0.05 mm); change nothing else. Residual resin film left in steps fills them [Jacobs1996 p.174] (laser-era, untested on MSLA).

**Half came off the build plate with light supports.**
These pages say little. Only: supports hold the part and absorb platform non-uniformity [Jacobs1992 p.178-179]; fewer supports trades against orientation and support-removal time [FouadSabry p.58.2]. Orientation vs supports conflict resolves in favour of supports [Jacobs1996 p.294].

**Thin walls/slivers broke during support removal; brittle.**
Candidates: sections thinner than the process's reliable minimum are fragile (single line width; 1.27 mm minimum consistently reproduced) [Jacobs1992 p.178, p.352]; contact area with supports on thin features. Orientation changes which faces carry supports [FouadSabry p.58.2]. Brittleness: not explained here (only that mechanical properties depend on material, orientation, layer thickness [ed p.144-145]).

**Snap-fit/display pocket too tight; shrinkage 100.5 to 100.9 %.**
Candidates: layer-quantised Z (round-off error up to a layer or more) [Jacobs1992 p.194-195; Jacobs1996 p.176]; shrinkage and overcure in the part; edge cured liquid residue adding roughness/inaccuracy [Jacobs1992 p.437]; linewidth/border compensation concept (cured line offset by half linewidth) [Jacobs1992 p.147]. Tests: pick Z feature heights that are multiples of the layer thickness; measure XY and Z separately before changing compensation (accuracy grows worse with size, tolerance table [Jacobs1996 p.174]).

**Screw boss with uncured resin inside.**
Trapped volume: reorient to eliminate, else drain holes [Jacobs1992 p.179]. Page cut off before the hole-size rule; do not guess. Uncured captured resin is cured in postprocessing in laser builds [Jacobs1992 p.197], so a closed blind boss may not get it.

**Tackiness.** Not covered here.

## Gaps
- Nothing on MSLA tilt angle, peel force, suction cups/trapped volumes on a FEP, or a recommended tilt (5-45 degrees) for flat plates; the long flat back is not addressed.
- No numbers for support density/tip size, raft, or plate adhesion on Anycubic/Elegoo.
- No MSLA-specific post-cure warpage data; only a laser-era note that thermal post-cure causes most warpage. No guidance on staged/low-temperature post-cure, post-cure fixtures, or supporting a part during cure.
- No hole/pocket/screw-boss orientation guidance for resin (cup example only), no vertical-vs-horizontal hole accuracy numbers.
- No MSLA exposure/shrink compensation values, no per-axis resin shrinkage.
- No ABS-like resin brittleness mechanisms or support removal technique (green vs cured state).
- Anisotropy studies are on dental/other resins; nothing for ABS-like.
