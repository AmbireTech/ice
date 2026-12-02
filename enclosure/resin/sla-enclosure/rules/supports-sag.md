# Supports, overhangs, cantilevers, sag, islands, spacing, orientation (bundle 2)

Unit note: Jacobs gives inches with mm in brackets; both quoted as printed. Numbers below are for 1990s laser SLA (0.25 mm layers, acrylate/epoxy resins); thresholds will not transfer 1:1 to 0.05-0.1 mm MSLA layers.

## Rules

### A. Curl, cantilevers, overhang thresholds

1. Treat any unsupported overhang beyond 0.05" (1.27 mm) as curling when unconstrained; support it. Why: layer n+1 shrinks after bonding to layer n and pulls it up (bimetallic-strip effect). [Jacobs1992 p.183] **laser-era** (the mechanism, shrinkage after attachment, transfers to MSLA; the 1.27 mm number is for 0.25 mm layers).
2. Flat down-facing areas longer than 0.05" (1.27 mm) must be supported; treat any feature sloping 0 to 30 degrees from horizontal as flat down-facing. A "ceiling" must be held or it sags. Convex/arched surfaces self-support because layer-to-layer overhang is tiny. [Jacobs1992 p.183] **laser-era** (the 30 degree rule and the arch reasoning are geometric and plausibly transfer; the 1.27 mm figure is layer-height dependent).
3. Design-stage supports check: no unsupported cantilever beam feature should exceed 6 mm, preferably less than 3 mm; no unsupported span should exceed 12 mm. [Jacobs1992 p.191] **laser-era** (SLA-250, 0.25 mm layers; use as an order-of-magnitude guide only).
4. Feature scale changes the support need: a 0.12" (3 mm) cantilever beam can often be built without support; at 2x scale it is a 6 mm overhang that must be supported. [Jacobs1992 p.189-190] **laser-era**.
5. Curl is proportional to the square of the unsupported length, so halving the support spacing cuts curl about 4x; place supports close together. Why: curl model delta = L^2 * s / (2a), and measured correlation with L^2 is "very good". [Jacobs1992 p.61; p.275 "In all build styles, curl is directly proportional to the square of the unsupported cantilever length ... imperative that supports be positioned sufficiently close together"] **laser-era** (the L^2 scaling follows from geometry/shrinkage mechanics and should hold qualitatively; the constants do not transfer).
6. Curl model: delta = R(1 - cos(L/R)), R = a/s (a = layer thickness, s = linear shrinkage during/after attachment); for L much smaller than R, delta ~ s*L^2/(2a). Predicts curl rises with shrinkage and falls with layer thickness; the book says the layer-thickness dependence is "generally correct, but exceptions have been found" and that the direct proportion to linear shrinkage does not match total liquid-to-solid shrinkage. Worked example: L = 6 mm, a = 0.25 mm, s = 0.01 gives delta = 0.72 mm, curl factor 12%. [Jacobs1992 p.58-61] **laser-era** (equation OCR is partly garbled, form given above is the one in the text; do not use for MSLA numbers).
7. Curl factor is defined as vertical distortion S divided by cantilever length L from the closest support, in percent: C = (S/L)*100. Measured on 6 mm cantilevers on the twin-cantilever test. [Jacobs1992 p.58; p.274] **general** (the metric), values are laser-era.
8. Distortion of the first unsupported single layer is nil or slightly downward; upward curl only appears once later layers bond to it and then shrink. [Jacobs1992 p.56] **laser-era** (an MSLA layer is exposed all at once, so the "first layer free to shrink" part may not apply; the bonded-layer shrinkage moment is the transferable part).
9. Curl is generated throughout a part regardless of whether a true cantilever is present; if large enough it can break supports from the platform or delaminate layers. [Jacobs1992 p.58] **general**.
10. Cantilever curl depends on the resin and build style: low-viscosity resins generally show more curl; a measured set shows 7.5% to 17.7% across five acrylates and four build styles (e.g. XB 5139 at 11 mil WEAVE = 17.7%; XB 5131 at 50 mil hatch = 8.4%). [Jacobs1992 p.275, Table 10-3] **laser-era** (shows resin choice moves curl by 2x; no MSLA data).
11. Epoxy resins curl about an order of magnitude less than acrylates, despite similar volumetric shrinkage (about 6 to 7%, about 2% linear). Curl is not proportional to total volumetric shrinkage; the acrylate system showed much more curl than a methacrylate at essentially identical volumetric shrinkage. [Jacobs1996 p.40] **general** (resin-dependence of warp is photopolymer physics; ABS-like acrylate resins are in the high-curl family).
12. Resins with high curl "reduce productivity by increasing blade collisions", give inaccurate geometry, and "flat parts often cannot be obtained from these resins". [Jacobs1996 p.40] **laser-era** for the blade collision; **general** for the flatness point.
13. With proper supports curl can be minimized or effectively eliminated; real parts are built so that negligible unsupported cantilever sections occur. The twin-cantilever test is for comparing resins, with "limited applicability to real SL parts built with proper supports". [Jacobs1996 p.40] **general**.
14. Marutani's predicted ways to reduce curl: high exposure and slow scan speed so polymerization is essentially complete under the beam; faster-polymerizing resin; lower laser power; low-shrinkage resin; thicker layers for strength. The book says experiments show only weak or even negative correlation with this model. [Jacobs1992 p.61] **laser-era** (scan-speed items do not apply to MSLA; do not use as exposure advice).

### B. Delayed warp after support removal / after leaving the platform

15. Warp can appear after the part is removed from supports and platform, even if it was flat while attached: residual internal stress from shrinkage during layer bonding is released as "green creep distortion" (GCD). Supports and the metal platform restrain it. [Jacobs1996 p.43] **general** (the mechanism matches the team's straight-off-printer, bent-later observation).
16. GCD test: a long thin strip 8" x 1/4" x 1/4" (200 mm x 6.4 mm x 6.4 mm), fully supported flat, then supports removed; maximum midpoint (or end) deflection recorded over 24 hours. A thin strip with high aspect ratio is "one of the most difficult parts" to build accurately in any layer-additive process. [Jacobs1996 p.43] **general** (test idea transferable; the text cuts off before results).
17. Creep distortion is the delayed warp phenomenon that "poses a potential problem after the supports have been removed". Residual stresses during build may cause creep "long after the part is built". [Jacobs1996 p.40; Jacobs1992 p.58] **general**.
18. Slab flatness (laser SLA, 6X6 slab diagnostic): after building many slabs with different support spacings, geometries and overcure levels, departure from planar was "influenced very little by the supports", provided supports are properly positioned and "do not separate from either the platform or the part". Flatness was instead improved by staggering hatch (offset X and Y hatch by exactly h/2 each layer) and by build style. [Jacobs1992 p.231] **laser-era** (hatch stagger is a laser-scan thing; the transferable claim is that more supports do not by themselves flatten a large slab, so a bent back is probably not cured by more support density alone).
19. WEAVE builds have much higher flexural modulus than cross-hatched ones, and flexural forces dominate on green parts (they are "almost always flexural rather than tensile"). [Jacobs1992 p.56] **laser-era** (what transfers: green, un-post-cured parts are weak in bending, so handle/support them flat before cure).
20. Flat-part design: if large flat surfaces are essential, consider splitting into multiple components. [Handbook p.186, text starts mid-sentence, only the end is visible] **general**.

### C. Islands, bases, support geometry (laser-era numbers)

21. Islands (layers not connected to anything below) must be anchored to the platform or to earlier layers of the part; anchoring to the part is acceptable if rigid and cures less material, especially for small islands high above the platform. [Jacobs1992 p.182-183] **general**.
22. Supports and islands also exist to stop isolated segments floating away. [Jacobs1996 p.6] **general**.
23. Supports must overlap into the succeeding part layers by at least 0.02" (0.5 mm), or two to three layer thicknesses, so they truly connect to the part. [Jacobs1992 p.182] **laser-era** (the 2 to 3 layer penetration idea is the transferable bit; tip penetration depth in CHITUBOX is a related setting but the text does not say so).
24. Support webs are a single cured line width, 0.007" to 0.012" thick (0.18 to 0.3 mm). [Jacobs1992 p.182] **laser-era** (a laser line-width; not an MSLA support tip size).
25. Every part needs a base support that follows the periphery of the bottom layer, including corners; this restricts curl as later layers build, gives a collision buffer, and allows safe removal from the platform. [Jacobs1992 p.182] **laser-era** (collision part is recoater-specific; "support the periphery and corners of the first layer" transfers).
26. Offset the base support's border inward by 0.01" (0.25 mm) to prevent the part edges being broken during support removal. [Jacobs1992 p.182] **laser-era** (idea transfers to MSLA: keep support footprint inside the part edge; number is for 0.25 mm layers). Relevant to slivers breaking off at removal.
27. Egg-crate base: project the retracted border to the platform and use 0.25" (6.35 mm) x and y hatch spacing. [Jacobs1992 p.182-183] **laser-era**.
28. A support built with negative hatch overcure (WEAVE default) has layers connected only at hatch intersections and "wilts"; the fix is to change overcure for base style supports. [Jacobs1992 p.211] **laser-era** (the transferable lesson: supports that are under-exposed are weak and floppy, relevant if support tips or bodies are under-cured).
29. Gussets: triangular supports attached to a vertical wall near an overhang; they are strong, easily removed, small in file size; extend 0.015" (0.38 mm) into the wall and 2 to 3 layer thicknesses or 0.03" (0.76 mm) into the cantilevered area. [Jacobs1992 p.183; p.162 Bridgeworks description: "optimal support for overhang areas as minimal resources are required"] **laser-era** (a wall-to-overhang bracing concept; relevant to the snap tongue or ledges).
30. Bridgeworks support categories: gussets (overhangs near walls), projected feature edges (edges of unsupported areas, "optimally controlling curl and providing the most accurate results"), single webs (narrow features/sharp edges), webs (interiors of large areas, connected to projected edges), columns (islands and small areas; a plus-shape two-wall cross wide enough to build on its own). Webs are kept away from vertical surfaces to preserve finish. [Jacobs1992 p.162] **laser-era** (the key transferable point: put supports along the actual edge of an unsupported area, not only in its interior).
31. Support spacing parameter controls web spacing; gusset spacing and length are separate parameters. [Jacobs1992 p.162] **laser-era** (no numbers).
32. Support footprint rules: minimum horizontal extent of 16 mm where they meet the platform to avoid falling through 7 mm diameter holes; cross bracing is required for web supports; tall supports (above 50 mm) should be longer or wider than 16 mm because recoating blade bending moment and viscous drag can topple them (100 mm tall, 16 mm cruciform could fall over). [Jacobs1992 p.191] **laser-era** (top-down recoater/perforated platform; not applicable to bottom-up MSLA, listed only so nobody imports it).
33. Do not place supports significantly outside the part; it wastes time and material. [Jacobs1992 p.376] **general**.
34. Automatic support software works except for complex geometry, small overhangs or thin sections, where supports must be added manually. [Jacobs1992 p.376] **general**.
35. Automatic supports can miss a feature if the STL triangles do not connect correctly; analyze/verify the part file before generating supports. [Jacobs1992 p.191] **general** (mesh check before support generation).
36. Check the support file for cantilevers, overhangs, corners and other important features before building. [Jacobs1992 p.191] **general**.
37. Large thin-shell sagging of skin spanning a sparse support: an upfacing single skin supported only by a triangular lattice "sags ever so slightly as it spans each triangle"; high-green-strength epoxy minimizes but does not eliminate it; triple upfacing skins (each layer supporting the next) cut RMS roughness from 100 to 160 microinches (2.5 to 4 micrometers) to 10 to 18 microinches (0.25 to 0.45 micrometers). [Jacobs1996 p.201] **laser-era** (QuickCast shell, but the sag-between-supports mechanism is general; a single thin back wall between support points will print-through similarly).
38. Castellated (comb) supports under downfacing surfaces reduce contact area; this works with low-curl epoxy resins and gives easier removal and lower surface stress; with high-curl acrylates the contact area could not be cut as much. [Jacobs1996 p.199] **laser-era** (low-curl resin permits lighter supports; ABS-like acrylates are on the high-curl side).
39. Support removal that shears or bends the surface causes pinholes on downfacing surfaces; a hot knife that softens and burns through supports, or a pinpoint butane flame, removes shear/bending stress. [Jacobs1996 p.199] **laser-era** (casting patterns, epoxy; the shear-on-the-surface mechanism is general; heat on a cured ABS-like part not tested in the text).
40. Remove support structures before post-cure when the part geometry matters (polishing hides details); with tough resins supports can be cut with a sharp long-bladed knife; X-acto for small parts; fine sharp scissors for delicate geometry. Brittle early resins broke instead of cutting; "newer tough resins ... are significantly less brittle." [Jacobs1996 p.337; Jacobs1992 p.264] **laser-era** for the resins; **general** for "remove supports before final cure" (the 1996 page is medical-model context, but the stated reason is generic) and for cutting rather than snapping.
41. Brittle resins shatter when dropped or stressed; brittleness was a main early problem. [Jacobs1992 p.376] **general** (supports the team's brittle-part complaint but gives no fix beyond resin choice).
42. Light sanding (100 or 150 grit) removes residual support traces. [Jacobs1992 p.264] **general**.

### D. Orientation and supports on bottom-up (MSLA-like) printers

43. In bottom-up printers, large horizontal surfaces create large peel forces; if the peel cannot separate the print from the vat film the print fails. Print parts at an angle; reducing support is not the primary concern. [Handbook p.79] **MSLA** (desktop bottom-up).
44. Four orientation guidelines for bottom-up: (1) longest axis parallel to the front of the machine; (2) reduce the cross-sectional area of each layer to lower peel forces; (3) enclosed cavities must not face the resin tank; (4) orient so features build off previous layers, reducing support dependence, "particularly important for small or intricate features that may become damaged during support removal." [Handbook p.218] **MSLA**.
45. Rule-of-thumb orientation for bottom-up: longest axis parallel to x-axis, rotate 60 degrees about y, rotate 30 degrees about z, then generate support. [Handbook p.218] **MSLA** (generic starting point; the 92 x 53 mm case halves may not want it).
46. Print a flat object at about 45 degrees in resin to minimize support scarring and peel force; keep platform contact area minimal because those layers may be compressed or distorted. [JoanHorvath_RichCamero p.12.4] **MSLA**.
47. Resin prints should sit on a base (raft-like) with the object angled on top of support; a good base holds the print yet has a clean edge for a removal tool. [JoanHorvath_RichCamero p.12.3] **MSLA**.
48. Supports must resist peel as well as hold overhangs: during printing the part hangs from the platform, so supports must stop pieces falling off and also withstand peel force off the bottom of the tank. [JoanHorvath_RichCamero p.8.19; p.6.22] **MSLA**.
49. Inverted SLA supports attach overhangs to the platform, prevent deflection due to gravity, and retain newly created sections during peel; peel forces require larger support structures than right-side-up systems. [SLAguide p.6] **MSLA** (vendor guide).
50. Initial layers are often overcured for adhesion so a base is hard to print accurately; software prints entirely on top of supports with a widening lip. The cured resin "glues" the print to the platform much more strongly than FDM, and removal can damage the base. [JoanHorvath_RichCamero p.8.19] **MSLA**.
51. A large surface touching the plate is very hard to remove; raise the print off the plate with a Z lift (author uses 5 mm off the plate) and add heavy supports to the floating undersides. [3D_Printing_Failures_2 p.210] **MSLA** (hobbyist author, single data point on 5 mm).
52. Hand-added supports by severity: heavy for sections floating in air, medium for extreme angles, light for small sections so they come out clean; authors do not trust auto supports, which have "damaged the undersides" of prints or offered too little support. [3D_Printing_Failures_2 p.209-210] **MSLA** (anecdotal, no mm values).
53. Tall slender parts can break and be hard to remove from supports when printed at an angle. [JoanHorvath_RichCamero p.12.4] **MSLA**.
54. Thin hollow shells: too thin walls on a hollow print can warp; increase wall thickness; overhangs are still an issue when hollow. [3D_Printing_Failures_2 p.210] **MSLA** (anecdotal).
55. Suction on large hollow areas with thin walls stresses those walls as the plate rips each layer off; add drain holes near and perpendicular to the build plate to let an air gap form. [LizaWallachKloskiNickK p.114] **MSLA** (relevant to a thin back wall with a cavity behind it).
56. Support marks/stubs remain after removal; keep surfaces that matter visually or for fit away from support contact; leave tool access to supports to avoid damage when removing them. Upward-facing surfaces (away from supports) get a superior finish; orient the critical surface upward. [Handbook p.217; p.186] **general**.
57. Resin parts need a Z-axis consideration: finite layer thickness causes stair-stepping; thinner layers improve surface quality but increase build time. [Jacobs1996 p.6; Jacobs1992 p.190] **general**.
58. Orientation trade-off: orientation sets which faces suffer staircase effect, support volume and contact area; fewer supports shorten build and removal time. [FouadSabry p.58.2] **general**.
59. Drain holes: totally enclosed volumes need drain holes for uncured resin; multiple holes may be needed on large trapped regions; avoid cups that trap air or resin. [Jacobs1992 p.180; JoanHorvath_RichCamero p.12.4; p.8.19] **general**. (Relevant to the screw boss that retained uncured resin; a blind boss is a cup if open side faces the film.)

## Diagnosis

### Long flat back bent along its length (straight off the printer, bent after post-cure)
Candidate causes the text supports:
- Delayed (latent) warp from residual stress released when the part leaves its restraint: the GCD mechanism; a high-aspect strip is "one of the most difficult parts" (rules 15-17). In the text the restraint was supports plus the platform; the team's part may have been released by support removal and/or by cure shrinkage during post-cure. The pages say nothing about post-cure shrinkage in MSLA specifically.
- Resin dependence: acrylate-type resins carry large residual stress; epoxy-type ones about 10x less curl (rules 11, 12). ABS-like resins would be on the acrylate side.
- Supports are probably not the dominant lever for flatness once supported adequately (rule 18), unless supports detached from the part or platform.
- One-sided stress: only some layers/edges bonded vs. free (rule 8).
Tests/changes suggested by the text:
- GCD-style test: print a thin strip (text: 200 x 6.4 x 6.4 mm, fully supported), release it, measure midpoint deflection over time (rule 16); do the same before and after cure to separate "released from supports" from "post-cure".
- Compare supported-and-attached vs. support-removed-then-cured states (rule 40 says remove supports before final cure).
- Compare two resins on the same strip (rule 10).
- Consider splitting or ribbing is only hinted at (rule 20, text fragment).

### Edge warping / sagging, presumed under-supported
- Unsupported edge length: curl scales with L squared (rules 5, 6), so doubling the gap between supports along an edge makes about 4x the lift; the text recommends supporting the actual edges ("projected feature edges", rule 30), not just the interior.
- Down-facing flat areas over 1.27 mm (at 0.25 mm layers) are treated as needing support (rules 1, 2). At 0.05-0.1 mm layers the text gives no equivalent number.
- Sparse support under a thin skin sags between points; use more or denser support points (rule 37).
- Alternatively the edge may be warping from curl rather than gravity; differentiate by checking whether the lift is up (curl) or down (sag), and whether it appears on the edge nearest the nearest support (curl factor is measured from the closest support, rule 7).
Test: a twin-cantilever style coupon at the team's layer height with measured distortion at several overhang lengths (rules 7, 10); a flat slab print with different support spacing (rule 18 says spacing hardly matters if supports hold).

### Visible layer lines on one print
- Staircase effect from orientation: surfaces nearly parallel to the plate show it most; thinner layers help (rules 57, 58).
- Sagging skin between supports (rule 37) can add waviness.
- Support print-through is named a cause of downface roughness in the QuickCast text (the sentence is cut off before the remedies). [Jacobs1996 p.201]

### One half came off the build plate with light supports
- Peel force scales with the layer cross-section; reduce cross-section by angling (rules 43, 44, 46). Large flat footprints are the worst case.
- Support base: peripheral base with the full outline of the first layer (rule 25); base at the plate overcured for adhesion (rule 50); support must withstand peel, not just gravity (rules 48, 49).
- Supports must penetrate the part by two to three layers (rule 23); heavy supports for floating areas (rules 51, 52).
- Resin curl can break supports from the platform in extreme cases (rule 9).
- Test: reorient to 45 degrees (rule 46) or lift 5 mm with heavy supports (rule 51), change one thing at a time.

### Thin walls and slivers breaking off during support removal; parts brittle
- Offset support borders inward 0.25 mm in the laser case (rule 26); keep contacts off thin edges; orient so small features build off earlier layers (rule 44).
- Cut rather than snap (rules 39, 40); remove supports before post-cure while the part is tough (rule 40, laser text; "newer tough resins ... slice or cut rather than brittle fracture"). Brittleness is resin-related (rule 41).
- Leave tool access (rule 56).
- The pages give no MSLA numbers for support tip diameter or wall thickness.

### Screw boss with uncured resin inside
- A blind hole facing the film is a cup/trap (rules 59, 55); orient so it faces away or add a drain hole near the plate (suction rule 55). The text does not give diameters.

### Not covered here
Snap-fit tightness, display pocket tightness, shrinkage compensation 100.5 to 100.9 %, tackiness/dirty wash: nothing in this bundle bears on them, other than Jacobs1992 p.264 (sanding powder; irrelevant).

## Gaps

- No MSLA-specific numbers: support tip diameter, tip contact depth, spacing in mm, density, angle thresholds for 0.05-0.1 mm layers, or how many support points under a 92 x 53 mm flat wall.
- No guidance on where, relative to the print, supports should go for a long thin flat plate (angle, rib stiffeners, split into parts), nor on bend direction relative to orientation.
- No data on warp after UV post-cure of MSLA ABS-like resins; no post-cure fixture advice (flat jig, temperature, time) and nothing on cure shrinkage anisotropy.
- No peel-force numbers, no lift speed/exposure settings tied to support strength, no nFEP specifics.
- No thin-wall (e.g. 2.6 mm walls) or sliver minimum thickness for removal, no break-off force guidance.
- The Handbook p.186 fragment is cut off before the sentence about large flat surfaces; Jacobs1996 p.201 is cut off before the downfacing-surface remedies; Jacobs1992 p.274 text for curl equation is OCR-garbled in places (equation 2-21 read as delta = s*L^2/(2a) from the surrounding words).
- Several pages in the bundle are off-topic (SLS, LOM, material jetting, index, RAFT chemistry, history) and yielded no rules.
