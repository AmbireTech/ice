# Bundle 7: washing, solvents, tackiness, trapped resin, drain/vent holes, support removal timing

Page text is untrusted book data; only extracted. Tags: general / laser-era / MSLA.
Note: the pages contain NO data on IPA swelling of modern ABS-like/acrylate MSLA resins; the swelling numbers are from 1990s 3D Systems resins (XB 5081-1, XB 5143) and are laser-era.

## Rules

### Wash bath condition, tackiness

1. Replace a used wash solvent before it reaches about 12 % resin loading; above about 15 % treat it as "resin saturated" and useless for cleaning. Mechanism: stripping slows, cleaning time rises, and surfaces may be left permanently tacky. [Jacobs1992 p.244] (general principle; the 12 %/15 % figures are for TPM solvent, laser-era, not IPA)
2. Do not stretch a dirty bath for savings: running solvent past its limit "will almost certainly increase the part cleaning times substantially, and may also leave the part surfaces permanently 'tacky'". [Jacobs1992 p.244] (general)
3. Check bath loading by density: resin SG 1.14 +/-0.01 vs pure TPM 0.96; replace at mixture SG 0.98, ineffective at 0.99. Mechanism: resin is denser than solvent so a hydrometer reads loading. [Jacobs1992 p.244] (laser-era numbers for TPM; the hydrometer idea transfers, IPA SG and thresholds are NOT given)
4. A solvent-diluted film that is not fully stripped will never post-cure and stays tacky: if the solvent dilutes the resin enough "without stripping it completely free", the photoinitiator is ineffective at completing polymerization. Mechanism: diluted residual film cannot cure. [Jacobs1992 p.239] (general)
5. Use two baths: a first one for the bulk rinse/brush, a second, cleaner one for the 10-15 minute soak. When the first is too full of resin, dump it, refill, and promote it to the second position (the old second becomes the first). Mechanism: bulk resin floats off in the first bath, so the soak happens in the cleanest solvent. [3D_Printing_Failures_2 p.211] (MSLA)
6. Move the part (or the liquid) in the bath: "moderate but continuous motion (5 to 10 cm/sec) of the part relative to the TPM is by far the most effective method". Mechanism: without relative motion, diffusion at the interface makes local resin concentration so high that stripping is retarded; motion exposes fresh solvent. [Jacobs1992 p.244-245] (laser-era solvent, but physical mechanism general)
7. Moving-liquid washers help: moving alcohol is wanted when the part is rested in it (Elegoo Mercury-type station); the book recommends moving the alcohol around periodically during the 10-15 minute soak. [3D_Printing_Failures_2 p.211] (MSLA)
8. Wipe excess liquid resin off the part and platform with paper towel or Q-tips before the solvent: it extends solvent life. [Jacobs1992 p.35] (general)
9. Clean-time figures (TPM, laser-era): flat plate in fresh solvent with continuous motion under 5 minutes; solvent already at 12 % loading about 15 minutes for a flat part and 40 to 50 minutes for complex parts. Without motion, complex parts may take many hours. [Jacobs1992 p.245] (laser-era numbers, trend general: dirtier bath + complex part = much longer)
10. Blind holes with depth:diameter ratio greater than 4:1 may never be truly cleaned by immersion only: "the liquid resin at the base of these holes may never be truly cleaned". Mechanism: no flow at the hole bottom, only diffusion. Agitate/flush these. [Jacobs1992 p.245] (general; applies to the M2 screw boss holes if blind and deep)
11. Ultrasonic cleaning was NOT very effective in TPM: parts cleaned within 10 minutes with relative motion needed about 40 minutes with ultrasonics and no motion. [Jacobs1992 p.245] (laser-era solvent; avoid assuming ultrasonic is needed)
12. Ultrasonic cleaning in IPA roughened surfaces: longer bath time gave higher Ra; ultrasonic gave surfaces "3-4 mm Ra rougher than hand cleaning" (page prints "mm", almost certainly micrometres, OCR/typo). Hand cleaning (shaking in IPA with tweezers) gave smoother surfaces. [Bartolo p.210] (laser-era resin, general trend)
13. Brush the outside with a toothbrush in the first alcohol bath, gloves on throughout. [3D_Printing_Failures_2 p.211] (MSLA)
14. Keep the wash vat out of UV/sunlight: small resin particulates can cure in the alcohol. [3D_Printing_Failures_2 p.211, page cut off mid-sentence] (MSLA)
15. Resin vat: scrape the platform clean each print, check by gloved finger for bumps; strain the vat resin through a paint filter after a failure; use a smooth plastic scraper (not metal) on the vat bottom; stray cured bits between window and print can break the glass. [JoanHorvath_RichCamero p.8.19-8.20] (MSLA)
16. Keep resin in the vat extremely clean: stray cured bits can damage a print in progress or the printer. [JoanHorvath_RichCamero p.7.12] (MSLA)

### Solvent effects: swelling, softening, drying

17. IPA/alcohol swells green (uncured-core) parts of the 1990s resins: swelling over 25 mils on a 2.000 in (50.80 mm) dimension within 24 hours, as much as 2 mils in one hour (XB 5081-1, WEAVE). [Jacobs1992 p.241] (laser-era resin; swelling direction general, magnitude not transferable)
18. XB 5143 in alcohol: about 7.4 mils (0.37 %) after 30 minutes, up to 24 mils after 2.5 hours on the same 2.000 in dimension; the text says brief exposure of a green part to alcohol can degrade accuracy within about one minute. Mechanism: solvent absorbed into under-cured polymer. [Jacobs1992 p.242-243] (laser-era; the lesson for MSLA is "minimise wash time, do not soak for hours")
19. Keep solvent immersion short: with TPM under one hour "negligible swelling should occur". General inference to take: swelling grows with contact time (Fig 9-1/9-2 plot swelling vs contact time up to ~30 hours). [Jacobs1992 p.246, p.242] (laser-era)
20. Solvent behaviour is not linear or dependable: regions of lesser cure may be removed by IPA or other solvents, adding uncertainty to dimensions. [Bartolo p.211] (laser-era, general)
21. Cured polymer also absorbs uncured resin if left in the vat long ("swelling"); do not leave parts submerged in resin of a swelling-prone resin. [Jacobs1992 p.207] (laser-era, /nodrain option; part of the mechanism general)
22. Epoxy QuickCast patterns soften and distort in contact with water or water-bearing solvents, or humidity above 50 % for hours. [Jacobs1996 p.197-198] (laser-era, epoxy resin specific; acrylate ABS-like resins not covered)

### Tackiness and residue before cure

23. Alcohol and other solvents inhibit photocuring of liquid resin: clean with IPA, then fully dry before post-cure. Mechanism: solvent-wet resin film cures poorly. [Jacobs1996 p.198] (general)
24. TPM leaves a shiny film which "could impede surface postcure"; rinse with tap water first. [Jacobs1992 p.246] (laser-era solvent; principle of rinsing off non-volatile solvent film general. Not relevant to IPA which evaporates)
25. High humidity can inhibit surface curing, giving a tacky surface; post-cure as quickly as possible after cleaning. [Jacobs1996 p.198] (laser-era, epoxy resin; humidity effect worth a check)
26. Prolonged low-level fluorescent/UV light on green parts or trapped liquid resin partially cures resin inside and outside, giving tacky surfaces and inadequate drainage. Drain, wipe, post-cure soon. [Jacobs1996 p.197] (general)
27. Cure underwater: a 5 gallon bucket with a UV light and a container of water cures prints under water, "stops the resin from reacting with the air", gives smooth prints "with no residual tackiness". Mechanism: oxygen inhibition at the surface. [LizaWallachKloskiNickK p.153] (MSLA/general, hobby source, no numbers)
28. Post-cure a test sample for one hour in the PCA to ensure it is tack free (cure-depth test parts; 30 minutes at 80 C to drain on absorber first). [Jacobs1992 p.292] (laser-era; includes warm absorbent drain step, general)
29. Prints emerge "a little sticky" and the surface may be marred if touched before washing. [JoanHorvath_RichCamero p.5.13, p.8.19] (MSLA)
30. Dry the cleaned part with low-pressure compressed air, especially complex parts with recesses. [Jacobs1992 p.35] (general). Contrast: for QuickCast patterns never use high-water-content air. [Jacobs1996 p.198]

### Trapped / uncured resin, drain and vent holes

31. Incomplete cleaning leaves uncured resin in corners, blind holes or narrow passages; on post-cure this "relatively undiluted liquid resin may polymerize, leading to errors in the final" part (sentence cut off). Mechanism: undiluted trapped resin cures hard in place. [Jacobs1992 p.239] (general; matches screw boss with uncured resin)
32. Incompletely drained features "become completely solid on postcuring". [Jacobs1996 p.215] (general)
33. Hollow parts need escape holes of at least 4 mm diameter, so resin drains during the alcohol wash; smaller holes leave uncured resin. [Handbook p.219] (MSLA)
34. Place two escape holes opposite each other (one can suffice for some designs); put holes at the lowest and highest point or in corners where drainage is hard; they can be hidden when the part is in its natural orientation. [Handbook p.219] (MSLA)
35. Drain-hole sizing rule: a single drain hole about 10 % of the largest diameter that fits in the trapped cross-section on any layer; multiple holes for very large regions. [Jacobs1992 p.179-180] (laser-era, general geometry)
36. Totally enclosed volumes must have drain holes; the holes can be plugged afterward. [Jacobs1992 p.179-180] (general)
37. A vent hole is needed in addition to a drain hole: without it a partial vacuum slows or stops flow. QuickCast guidance: drain holes about 0.25-0.4 in (6-10 mm) spaced about 2 in (50 mm); vent holes can be as small as 0.040-0.080 in (1-2 mm). [Jacobs1996 p.151, p.187, p.197] (laser-era numbers; drain+vent principle general)
38. Resin flow in thin channels scales with the fourth power of channel size (laminar, Hagen-Poiseuille): 20 % larger gives more than 2x drain rate; 0.150 in to 0.250 in gives almost 8x. Mechanism: viscous laminar flow. [Jacobs1996 p.189, p.200] (general physics)
39. Lower viscosity drains faster: epoxy about 180-200 cP at 86 F (30 C) vs acrylate 2,000-2,500 cP; acrylates took 12-24 hours for simple shapes, 4-7 days for complex ones and still not fully drained. [Jacobs1996 p.187, p.189] (laser-era; shows viscous ABS-like resin drains slowly)
40. Warm the draining resin modestly: ideal 28-35 C (82-95 F) for the epoxy resins; viscosity falls with heat but above 40 C (104 F) the green modulus drops and parts can distort. [Jacobs1996 p.197-198] (laser-era resin specific; mechanism general)
41. Orient the longest dimension vertically to increase hydrostatic head and speed draining. [Jacobs1996 p.197] (general)
42. Assist draining with low-speed centrifuge or vacuum; excessive force can damage delicate thin walls. [Jacobs1996 p.198, p.200] (laser-era, caution general)
43. Tip the part on the platform to near 90 degrees to the build axis to drain trapped volumes; drain a few minutes before removing from the machine. [Jacobs1992 p.34, p.241] (laser-era; for MSLA the platform is raised and tilted similarly)
44. In MSLA hollow prints, holes at the top of the print (bottom as seen by the printer) are needed so liquid can escape, and trapped resin is more likely; thicker walls on hollow prints because walls too thin can warp. [3D_Printing_Failures_2 p.210] (MSLA)
45. Avoid completely enclosed hollows or cups: air trapped in a bowl displaces resin needed for the next layer at peel, so add holes to let air escape during the print and resin drain after. Software may flag "cups". [JoanHorvath_RichCamero p.8.19, p.12.4] (MSLA)
46. Suction in hollow areas with thin walls: a large hollow with thin walls stresses the walls as the plate peels; add drain holes near and perpendicular to the build plate for an air gap. Mechanism: suction/vacuum on peel. [LizaWallachKloskiNickK p.114] (MSLA)
47. Plugging drain holes: the book glues them back with resin, cures, then sands. [LizaWallachKloskiNickK p.114] (MSLA)
48. Orientation change can remove a trapped volume (a cup upside down has none). [Jacobs1992 p.179] (general)
49. Do not use trapped hollows even for a thicker solid mass: undrained solid wall regions over 2 mm exert expansion stresses (investment-casting context, shell cracking). Not an enclosure rule; ignore except as sign that thick undrained liquid pockets cure hard. [Jacobs1996 p.197] (laser-era, low transfer)

### Timing: support removal vs wash vs post-cure

50. Remove supports BEFORE the alcohol bath and certainly before post-cure: you are "far more likely to scar your print from the support structures if you attempt to remove them after curing". Mechanism: green supports detach easier; cured ones tear the surface. [3D_Printing_Failures_2 p.211] (MSLA)
51. Contrasting practice: prints can be washed and cured and then supports snipped off with flush cutters. [JoanHorvath_RichCamero p.5.13, p.8.20] (MSLA, lighter-weight source; the two sources disagree on order, no test data given)
52. Support-induced damage: heavy support removal can tear holes (0.5-1 mm) at attachment points; use a hot knife, castellated supports (short attached sections), triple downfacing skins make the support, not the skin, break. [Jacobs1996 p.193, p.197, p.200] (laser-era; castellated/small-contact supports idea general)
53. Reduce supports by stronger resin: higher green strength reduced the number of supports and cut post-processing labour 50 %. [Jacobs1996 p.241] (laser-era)
54. Large flat surface on the plate is very hard to remove; angle the print or lift it with a Z lift (about 5 mm in the book) plus heavy supports on the floating undersides; contact area on the plate should be minimal. [3D_Printing_Failures_2 p.210; JoanHorvath_RichCamero p.12.4] (MSLA)
55. Printing flat objects at 45 degrees minimises support scarring and peel force. [JoanHorvath_RichCamero p.12.4] (MSLA)
56. Do not leave a green part sitting before cleaning/post-cure: dimensional error grows with days in the green state; best results drained and post-cured in low humidity "within eight hours of build completion". [Jacobs1996 p.42, p.197] (laser-era; direction general)
57. Green creep distortion: when a part is released from supports and platform, the residual internal stress produces delayed warpage while still green (test strip 8 x 1/4 x 1/4 in, 200 x 6.4 x 6.4 mm, deflection measured over 24 hours). Supports/platform restrain it; releasing them lets it move. Mechanism: curing shrinkage stress locked in layers. [Jacobs1996 p.43] (laser-era data, mechanism general: relevant to a long flat back bending after support removal / post-cure)
58. Green epoxy-based resins with higher green modulus show much less creep (about 4x green flexural modulus vs acrylate). [Jacobs1996 p.189, p.43] (laser-era)
59. Resin supports a green part: a cured part is less than 6 % denser than liquid resin, so the resin helps support a delicate green part left submerged. [Jacobs1992 p.207] (laser-era /nodrain note; not for MSLA where the plate is lifted)

### Post-cure and sequence

60. The part is only partially polymerised ("green state") after printing; much of final strength arrives with post-cure exposure beyond the print. Post-cure with minimal temperature rise. [Jacobs1992 p.35] (general)
61. Standard sequence in one old lab: IPA rinse with several minutes then 5 min ultrasonic in IPA, then 30 min post-cure bath of UV. [Bartolo p.207] (laser-era)
62. Typical post-cure duration: most parts within an hour or two, very large parts up to 10 hours; QuickCast hollow patterns post-cure about 25 % faster than solid. [Jacobs1992 p.35; Jacobs1996 p.198] (laser-era)
63. Post-cure does not rescue an incompletely cleaned part: see rules 4, 31. [Jacobs1992 p.239]

### Safety / housekeeping

64. Nitrile, not latex, gloves; a fresh pair for pouring and for cleaning; resin in vat must be covered from UV; leave resin in the vat no more than about a day to be safe, a few days possible if no UV, mix before restart. [3D_Printing_Failures_2 p.204, p.207] (MSLA)
65. IPA bath and tool cleaning: isopropyl alcohol also cleans the vat and scrapers; denatured alcohol is an accepted substitute; 90 % or higher IPA suggested. [3D_Printing_Failures_2 p.207; LizaWallachKloskiNickK p.153] (MSLA)
66. FEP film is a consumable: keep spares. [3D_Printing_Failures_2 p.207] (MSLA)
67. Dispose of spent solvent/resin mixture as hazardous waste; wipe resin-soaked padding. [Jacobs1992 p.244, p.35; JoanHorvath_RichCamero p.8.20] (general, low relevance)

## Diagnosis

**Tackiness traced to a dirty wash bath.** The pages support: (a) bath past about 12-15 % resin loading leaves a diluted film that does not cure ([Jacobs1992 p.244], [Jacobs1992 p.239]); (b) solvent not fully dried before post-cure (solvent inhibits cure) ([Jacobs1996 p.198]); (c) humidity or oxygen inhibition at the surface ([Jacobs1996 p.198], [LizaWallachKloskiNickK p.153]); (d) UV-exposed trapped resin on the surface ([Jacobs1996 p.197]). Tests the text suggests: measure bath density (resin 1.14 vs solvent; laser-era thresholds, would need re-deriving for IPA); try a fresh second-bath final rinse then dry fully before cure; cure a test piece under water vs air ([LizaWallachKloskiNickK p.153]). The pages give no IPA contamination threshold, so the numbers are not directly usable.

**Screw boss with uncured resin inside.** Candidates: blind hole deeper than 4:1 depth:diameter never washed by immersion ([Jacobs1992 p.245]); no vent/drain path so cleaning solvent and air cannot exchange ([Jacobs1996 p.187], [Handbook p.219]); resin cures solid in place at post-cure ([Jacobs1992 p.239], [Jacobs1996 p.215]). Changes the text suggests: add a through or opposing vent/drain hole (4 mm minimum for hollows per [Handbook p.219]; the 1-2 mm vent figure is from casting patterns, [Jacobs1996 p.197]), flush with moving solvent, orient so the boss opens downward or at an angle to drain, or tilt before removing from the plate.

**Display pocket too tight, part broke; snap-fit too tight.** Bundle bears only indirectly: solvent swelling of green parts (rules 17-19) can add dimension if the part soaks long, and under-drained/under-washed pockets may hold resin film that cures on. Test: shorter wash (the book's figures: soak 10-15 minutes, [3D_Printing_Failures_2 p.211]) and compare dimensions pre/post wash. No numbers for ABS-like resin.

**Back bent after post-cure.** Bundle offers: green creep after the part is released from supports/platform ([Jacobs1996 p.43]); release of locked-in shrinkage stress; solvent swelling then drying (rules 17-20) not stated to bend flat parts. Test suggested: measure deflection in the green state over time before post-cure (the GCD test, 8 x 1/4 x 1/4 in strip, [Jacobs1996 p.43]), and keep supports attached until post-cure is complete is implied (supports "restrain" distortion, [Jacobs1996 p.43]) but the other source says remove supports before post-cure ([3D_Printing_Failures_2 p.211]): the two conflict; a direct A/B on the flat back (supports on vs off during post-cure) is the test the pages imply but do not describe.

**Thin walls and slivers breaking at support removal; brittleness.** Supports removed when green are easier and scar less ([3D_Printing_Failures_2 p.211]); castellated supports, hot knife and larger contact count reduce damage ([Jacobs1996 p.197, p.200]). Brittleness: no cause in this bundle other than over-cure or solvent (not stated).

**Edge sag / came off plate / layer lines.** Little in this bundle: peel suction in hollows ([LizaWallachKloskiNickK p.114]) and large plate contact ([3D_Printing_Failures_2 p.210]) only.

## Gaps

- No data on IPA swelling, softening or cracking of modern ABS-like acrylate MSLA resins; all swelling data is 1990s resins in alcohol/TPM. No safe maximum IPA immersion time for such resins is given beyond the hobbyist 10-15 minutes.
- No numeric limit for how dirty an IPA bath may become before tackiness (only TPM thresholds, 12 %/15 %, SG 0.98/0.99).
- No guidance on IPA concentration versus water content for modern resins (only 90 % or higher, and RG-IPA under 1 % water for epoxy patterns).
- No test of whether supports should stay on during post-cure to prevent bending; sources disagree on order and give no data.
- No MSLA-specific minimum hole size for small blind bosses (M2 screw holes) or minimum drain/vent diameter below the 4 mm hollow-escape rule.
- No post-cure time/temperature/atmosphere rules for MSLA resins, nor guidance on post-cure-induced warp of long flats.
- OCR/page cuts: [3D_Printing_Failures_2 p.211] ends mid-sentence, [Jacobs1992 p.239] sentence "errors in the final" is cut off, [Bartolo p.210] "mm Ra" is evidently micrometres.
