# Warping, curl, shrinkage, creep, post-cure distortion: findings (bundle 1)

Tags: general = photopolymer physics; laser-era = 1990s laser SLA specific; MSLA = written for desktop LCD/DLP (none of these pages are strictly MSLA; Handbook p.87 and Bartolo p.28 mention bottom-up/mask systems in passing).
Note: the pages contain no dedicated MSLA warp guidance; most numbers are laser-SLA acrylate/epoxy data and are mechanism evidence, not settings for the M7 Pro / Saturn 4 Ultra.

## 1. Rules

### A. Why a part straight off the printer bends later (post-cure, creep)

1. Expect post-cure to move parts: incomplete cure at print time leaves low-molecular-weight components and liquid resin in the network; their relaxation, diffusion and evaporation warp the part, and the liquid trapped in the lattice shrinks when post-cured. Mechanism: green part is under-polymerised. [Bartolo p.28] - general
2. Post-cure itself shrinks and warps parts (extra polymerisation, more cross-linking, thermal effects of UV plus heat); acrylates are more prone than epoxides. Mechanism: further conversion densifies the network. [Bartolo p.143] - general
3. Post-cure distortion is proportional to the fraction of liquid resin still inside the cured part. Mechanism: that liquid cures and shrinks later, non-uniformly. [Jacobs1992 p.218] - general
4. The more uncured liquid inside the laser-cured part, the larger and more non-uniform the post-cure shrinkage and distortion. Mechanism: same as above. [Jacobs1992 p.270; Jacobs1992 p.277-278] - laser-era (the build style fixes the liquid fraction; for MSLA the equivalent knob is how fully each layer is cured, i.e. exposure; transfer is plausible but the pages do not say it)
5. Post-cure shrinkage is not uniform with feature size: percent shrinkage is low for thin walls, peaks at medium wall thickness, then falls for large dimensions (the "airfoil" curve; test walls 2.5 to 12.5 mm). A single global scale factor is therefore only a compromise. [Jacobs1992 p.270] - general
6. Measured post-cure linear shrinkage at 2 in (50 mm) for acrylates ranged 1.15-1.34 % (50 mil Tri-Hatch, much liquid) down to 0.19-0.73 % (11 mil WEAVE / STAR-WEAVE). X and Y shrinkage were identical within standard deviation. [Jacobs1992 p.270] - laser-era (shows order of magnitude and that X = Y)
7. Define the shrink factor from your own measurement: Spc = (green - postcured)/green x 100 %, and the factor applied when building is related to, but not identical to, it. Green measurements there did not include linewidth or shrinkage compensation. [Jacobs1992 p.269] - general
8. Effective linear shrinkage (what you compensate for), not bulk volumetric shrinkage, is the useful number; bulk shrink of about 6-7 % by volume (about 2 % linear) was seen in both acrylate and epoxy resins whose effective linear shrinkage differed by an order of magnitude (acrylates 0.7-0.9 %, epoxies 0.05-0.2 % in Table 2-2). [Jacobs1996 p.38; Jacobs1996 p.40; Jacobs1996 p.41] - laser-era (recommended compensation came from a measured test part; the principle that compensation = measured effective shrink transfers)
9. Table values for effective linear shrinkage "correspond to recommended SLA linear shrinkage compensation" and were measured on a test part post-cured in the PCA for one hour. Mechanism: compensation is empirical, per resin and per post-cure protocol. [Jacobs1996 p.41] - general
10. Parts left green (unsupported, off the plate) keep deforming: strips in acrylate resins distorted 0.048 in (1.219 mm) over 8 in (200 mm) after 20 h, with about 73 % (0.035 in, 0.889 mm) already at 2 h; more than 60 % of the 20 h value occurs in the first two hours. [Jacobs1996 p.45] - laser-era (acrylate resins; ABS-like MSLA resins are acrylates, so the trend plausibly transfers, but time constants are unproven for them)
11. Clean, finish and post-cure acrylate parts as quickly as possible after supports are removed, especially high-aspect-ratio sections with the long axis in the plane. Mechanism: creep after removal of the restraint. [Jacobs1996 p.45] - laser-era (mechanism general)
12. Green creep is log-linear in time (about constant mils per decade of time); acrylate SL 5143 about 0.0144 in (366 microns) per decade versus about 0.0003 in (8 microns) for the best epoxy. Mechanism: residual build stress relaxes once the supports and platform stop restraining the part. [Jacobs1996 p.45; Jacobs1996 p.46] - laser-era
13. Residual stress generated while building is released when the part is detached from the platform and supports; the platform restrains distortion that would otherwise appear. [Jacobs1996 p.43; Bartolo p.28] - general
14. Long thin strips (8 x 0.25 x 0.25 in, 200 x 6.4 x 6.4 mm) are among the hardest shapes to hold straight; a long thin flat part is the worst case for creep. [Jacobs1996 p.43] - general
15. Delayed relaxation exists after post-cure too: slabs were measured post-cure, one day and one week later, and creep (week minus post-cure) was 1.5-91.8 mils on a 150 mm slab in acrylates, up to 57.5 mils for the 50 mil hatch XB 5143. [Jacobs1992 p.279-280] - laser-era (shows measurable drift for a week after post-cure; measure straightness at 0 h, 24 h, 7 d)
16. Post-cure a flat slab off the platform: creep increases dramatically when parts are cured on the platform, and post-curing off it "is strongly recommended with very few exceptions". [Jacobs1992 p.280] - laser-era (as written for the SLA; for MSLA the relevant analogue is being fully released and supported before UV)
17. Thin slab creep depends more on layer thickness than on build style; thinner layers showed greater post-cure distortion (0.005 in layers versus 0.010 in). Slab build distortion is significantly reduced for the thicker layers. [Jacobs1992 p.279; Jacobs1992 p.280] - laser-era (direction of effect: thicker layers distorted less; no MSLA data)

### B. Uneven post-cure exposure

18. UV post-cure from one side only is the worst case for a flat slab; post-cure both sides to give uniform exposure. In the slab test most distortion occurred in the UV post-cure step, producing a shallow bowl (concave upward). [Jacobs1996 p.48; Jacobs1996 p.50; Jacobs1992 p.279] - general
19. Non-uniform light exposure of a 3D part gives a non-uniform conversion rate, uneven stress relaxation, and uneven wall thickness gives different relaxation in each direction; the result is deformation, cracking, crimping, imprecise size. [PuXiao_JingZhang p.253] - general
20. A flat part left lying with the top facing the lamps cures from the top; the test setup that simulated this worst case gave domes/bowls of order 0.2-0.3 in (5-8 mm) on a 6 in square, 0.25 in slab in the old Tri-Hatch style (full numbers unreadable in several OCR cells, e.g. "259.5", "322.1" mils in Table 10-6 are post-cure distortion for 50 mil hatch). [Jacobs1992 p.280; Jacobs1996 p.48] - laser-era (shows how big the one-side effect can be)
21. Strong low-irradiance post-cure penetrates deeper: lamps peaking near 360 nm at about 250 microwatts/cm2 (versus about 20 mW/cm2 mercury lamps) gave deeper, more uniform post-cure, a peak part temperature of 40-45 C versus 189 C for mercury lamps in air, and lower exotherm. [Jacobs1992 p.258] - laser-era (lamp types obsolete; the principle that high intensity makes hot, shallow, non-uniform cure may transfer; no MSLA numbers)
22. Post-cure wavelength matters: the best post-cure efficacy was near 360 nm for XB 5081-1 and near 375 nm for XB 5139, and 350-370 nm gave over 5 cm3 per joule for both. [Jacobs1992 p.257; Jacobs1992 p.258] - laser-era (resin-specific; check your resin datasheet)
23. Surface cure time is independent of part mass and depends mainly on irradiance (oxygen inhibition); a 1 g part's interior was cured at about 10 min but the exterior was still tacky. Interior cure time scales with the cube root of part mass. [Jacobs1992 p.262] - general
24. Leaving parts in the post-cure unit too long does not degrade accuracy in that unit; the only cost is time. Resin datasheets give optimal UV exposure times. [Jacobs1992 p.263; Handbook p.87] - laser-era for the accuracy claim (PCA with fluorescent lamps); datasheet advice general

### C. Curl and warp during the build (edges, sagging, flat surfaces)

25. Layers shrink while solidifying; a layer shrinking on a pre-shrunk layer creates stress between them, giving curl, "bimetallic strip" bending. Large flat surfaces are most at risk. [Handbook p.87; Handbook p.185; Jacobs1992 p.58] - general
26. Use supports to anchor at-risk sections to the plate; orient parts and limit large flat layers to reduce curl. [Handbook p.87] - general
27. Curl scales with the square of the unsupported length and (model) with linear shrinkage divided by layer thickness: delta ~ L^2 x s / (2a). Experiment: curl proportional to L^2 in all build styles; the inverse dependence on layer thickness "generally correct, but exceptions". Keep support points close together. [Jacobs1992 p.61; Jacobs1992 p.275] - general (the L^2 scaling and "close supports" transfer to any bottom-up layered process)
28. Example from the model: L = 6 mm, a = 0.25 mm, s = 0.01 gives delta = 0.72 mm (curl factor 12 %), "close to those commonly encountered" for commercial acrylates; measured twin-cantilever curl factors 7.5-17.7 % across acrylates and build styles. [Jacobs1992 p.61; Jacobs1992 p.275] - laser-era (10 mil layers; layers on MSLA are thinner)
29. Properly supported cantilevers can have curl minimised or eliminated; curl matters mainly for unsupported sections. [Jacobs1996 p.40] - general
30. Higher exposure/overcure typically gives large increases in curl, contrary to the intuitive model; zero overcure would give almost no curl but also almost no layer adhesion, so some overcure is needed to avoid delamination. Mechanism: shrinkage that lags behind exposure after the layer is bonded to the one below. [Jacobs1992 p.62; Jacobs1992 p.63] - general (the exposure-curl trend is for laser SLA; no MSLA test, but mechanism is generic)
31. The shrinkage that happens after attachment to the lower layer (post-gel shrinkage, continuing for seconds after exposure) drives curl more than total shrinkage. Faster polymerisation can give more curl (acrylate versus methacrylate). [Jacobs1992 p.64; Jacobs1992 p.65] - general
32. Curl does not track total volumetric shrinkage: formulations with the same bulk shrinkage (about 6-7 %) had curl factors 8-13 % (acrylates) versus about 1-3.5 % (epoxies). Resin choice matters more than shrink percentage. [Jacobs1996 p.40; Jacobs1996 p.41; Jacobs1996 p.160] - general
33. Resins with higher flexural properties (less stiff) are at a greater risk of warping and may not suit high-accuracy work. Conversely a stiffer (epoxy) resin gave flatter slabs; epoxies were about 3x as flexurally rigid as urethane-acrylates. [Handbook p.87; Jacobs1996 p.67] - general (stiffer-is-flatter is a claim for green and cured parts in this data set)
34. Curl forces exist throughout a part, not only at cantilevers; large enough stresses can break supports holding the part to the platform or delaminate the part. [Jacobs1992 p.58] - general
35. Dimensional errors can also come from the separation stage of bottom-up printers: the force can bend the soft print, and this accumulates as layers build. [Handbook p.87] - MSLA (bottom-up printers; no numbers given)
36. Hatch/scan sequence set the bending direction on thin walls: with a fixed drawing order, a propagating curing wave from one side gave a thin wall concave curvature; reversing/alternating the sequence per layer alternates the moment. [Jacobs1992 p.232] - laser-era (vector order does not exist in a masked exposure; nothing here transfers directly)
37. Retracted hatch (hatch vectors attached to a border at only one end, 0.25 mm gap, alternated) avoids loading the borders with hatch shrinkage ("bowstring" effect). [Jacobs1992 p.236] - laser-era (no MSLA analogue given; for a mask the nearest idea would be to avoid rigid ties at both ends of a long feature, but the pages do not say this)
38. Parts without sufficient green strength sag under gravity, collapse, and can get damaged when supports are removed; internal stiffening features on a thin horizontal slab reduce its distortion (flatness improves with geometrical complexity). [Jacobs1996 p.58; Jacobs1996 p.48] - general
39. Keep wall thickness constant over the design and avoid large thick areas connected to thin features; large flat surfaces should be avoided where possible; assemble from smaller parts. (Page text cut off after "Assembly of".) [Handbook p.185] - general (the page frames it for thermal processes but states the design rule for all 3D printing; for photopolymers it states warping arises from curing)

### D. Swelling, solvents, wash (dimension changes after print)

40. Solvent immersion swells green parts: alcohol on XB 5143 gave 24 mils on a 2.000 in dimension after 2.5 h, and about 7.4 mils (0.37 %) after 30 min; swelling errors comparable to the whole error budget may occur within about one minute (interpolation, the text says data insufficient). Jacobs recommends not using alcohol on green parts; DPM/TPM glycol ethers swelled less (TPM less than DPM for XB 5081-1). [Jacobs1992 p.242; Jacobs1992 p.243] - laser-era (resins and solvents differ; IPA is the standard MSLA wash, so keep IPA time short and measure; the pages give no IPA time for MSLA resins)
41. Keep green parts out of liquid resin longer than needed: swelling rises with wetted surface to cured volume ratio, lower degree of cure, longer immersion; a low swelling resin needs adequate cross-link density. [Jacobs1996 p.53; PuXiao_JingZhang p.253] - general
42. Swelling in the vat was strongly dependent on build style: more fully cured parts swelled less (for example 2.2 versus 0.2 mils per inch in XB 5081-1 from 50 mil Tri-Hatch to STAR-WEAVE; flexible resins XB 5134-1 and XB 5143 swelled most, 15.2 and 10.8 mils/in worst case). [Jacobs1992 p.274; Jacobs1992 p.273] - laser-era
43. Alcohol and solvents inhibit photocuring of liquid resin, so wipe/clean the exterior with solvent and dry it fully before post-cure. Mechanism: residual solvent in the surface blocks cure. [Jacobs1996 p.198] - general (page is about an epoxy QuickCast pattern; drying-before-cure transfers)
44. Excess humidity/water softens and distorts epoxy QuickCast parts within hours and high humidity inhibits surface cure, leaving a tacky surface; best results with low humidity and post-cure within eight hours of build completion. Exposure above 50 % humidity for extended periods softened parts. [Jacobs1996 p.197; Jacobs1996 p.198] - laser-era (epoxy resins; acrylate ABS-like resins may differ; page does not say)
45. Hours of low-level fluorescent/UV light on green parts or liquid resin partially cures resin on the part's exterior, leaving tacky surfaces and inadequate drainage; drain, wipe and post-cure promptly. Mechanism: stray light cures residual resin unevenly. [Jacobs1996 p.197] - general
46. Drain temperature for the epoxy resins was best at 28-35 C; above 40 C the resin modulus drops with temperature and the part can distort. Mechanism: warm green parts are soft. [Jacobs1996 p.197; Jacobs1996 p.198] - laser-era (epoxy; transfer of the "do not heat green parts" caution is plausible but the pages only cover this resin)

### E. Resin/material level

47. Epoxies shrink less than acrylates after printing, with fewer trapped radicals; hybrid epoxy-acrylate commercial resins exist. Acrylates harden fast and leave a large fraction of groups unreacted, hence post-cure shrinkage. [Bartolo p.143] - general
48. A resin with high primary cure (high conversion while printing), strong wet-state (green) strength and low swelling needs little post-cure and deforms less; high wet-state strength includes layer adhesion so that parts do not delaminate during post-cure. [PuXiao_JingZhang p.253] - general
49. Rapid photopolymerisation outpaces shrinkage, producing unsynchronised shrinkage and internal stress; the polymer chains then move after polymerisation, which deforms printed objects. This is given as the main reason photocured objects warp in use. [PuXiao_JingZhang p.244] - general
50. Printed photopolymers have low cross-link density from small molecules, giving brittleness and insufficient toughness; post-cure increases conversion. Properties stabilise with UV post-cure (e.g. Flexible parts double strength). [PuXiao_JingZhang p.244; SLAguide p.11] - general
51. Strength grows with energy beyond the gel point; "green strength must be sufficiently large that a part will not distort before or during the final post-cure"; the green flexural modulus depends on cure depth, hatch/beam overlap and layer thickness. [Jacobs1992 p.54; Jacobs1996 p.58] - laser-era
52. When many layers must carry shrinkage stress, residual stress rises with exposure; photomodulus (modulus development with exposure) can lead to strength and internal stress at once. [Jacobs1996 p.93] - general (page truncated: remainder of the passage not in this bundle)
53. Exposure and overlap trade-off: too small a layer overlap (overcure) gives weak interlayer bonding that eventually delaminates; too large hurts XY accuracy. [Bartolo p.327] - general (hydrogel/laser text; the principle is general)
54. Thin-layer post-cure distortion is greater (see rule 17); thicker layers reduce build distortion. [Jacobs1992 p.279] - laser-era

## 2. Diagnosis (team failures)

### Back bent along its length: straight off the printer, bent after post-cure
Candidate causes supported by the text:
- One-sided UV on a long flat part (rules 18-20). Test: post-cure the next one flipped/rotated, or both sides evenly (turntable or two stages), and compare with one-sided; measure flatness before and after each stage.
- Residual liquid/uncured resin in the part shrinking during post-cure (rules 1-4). Test: change exposure/cure so more resin is cured in the printer (the pages say distortion tracks the fraction of liquid), or hold longer wash-and-dry before cure; compare straightness.
- Stress release after detachment from the plate and supports, then creep (rules 10-14, 16). Test: record straightness at off-printer, post-cure, 24 h and 7 days (the pages' own protocol: case A/B/C/D/E). If it bends before post-cure, creep; if only at post-cure, rules 1-4 / 18-20.
- Part geometry: a thin, long flat slab is the worst case; adding stiffening features (ribs, bosses, walls) on or near it reduces distortion (rule 38). Test: print the back with ribs or print it as a thicker slab and compare.
- Resin is a compliant/less stiff one (rule 33), or acrylate versus epoxy (rules 32, 47). Test: same part in a stiffer resin.
- Wash solvent swelling (rule 40): IPA absorbed into the green part and leaving during dry/cure could also bend a thin part asymmetrically; the pages show swelling only as a size change. They do not show bending from it. Test: shorten wash and dry fully before cure.
- Heat from post-cure lamps (rule 21): the text shows exotherm in hot lamps; test with lower irradiance or a cooler chamber and compare. The pages do not show MSLA parts bending from lamp heat.

### Edge warping, sagging (presumed under-support); visible layer lines on one print
- Unsupported length: curl scales with L^2, so more or closer supports at the edge (rules 27, 29). Test: add supports along the edge, shorten gaps, compare edge height.
- Large flat layers and orientation (rule 26, 39). Test: tilt the part so layers are not large flat cross-sections (the pages say orientation and limiting large flat layers help; they do not give an angle).
- Separation-stage bending accumulating layer on layer (rule 35). Test: slower lift or more tilt/peel reduction if available; the pages give no numbers.
- Excess overcure raising curl (rule 30). Test: lower exposure to the minimum that holds layers together; but not zero overcure (delamination).
- Layer lines: pages cover delamination from small overlap (rule 53) and dewetting in laser SLA (Jacobs1996 p.53), not MSLA layer-line causes. See gaps.

### One half came off the build plate with light supports
- Curl stresses can break the supports holding the part to the platform (rule 34); the more overcure the more curl (rule 30). Test: heavier/closer supports at the long edges, lower exposure, orient with fewer large flat layers.
- Separation forces on bottom-up printers (rule 35).
- The pages do not discuss first-layer adhesion, plate prep or bottom exposure for MSLA. See gaps.

### Thin walls and slivers breaking at support removal; brittle parts
- Low cross-link density, brittleness, insufficient toughness are inherent to photocured resin (rule 50); post-cure raises conversion but may add brittleness (the pages say post-cure raises strength, not toughness).
- Green strength: remove supports in a way that does not distort or damage the part (Jacobs1996 p.58, rule 38); supports can become impossible to remove without damaging the part if green strength is insufficient. The pages (QuickCast) suggest a hot knife for support removal and caution not to rupture surfaces (Jacobs1996 p.198) for epoxy patterns; transferability to your resin is untested. Test: remove supports at a stage when the part is stiffer (after post-cure vs before) and compare breakage; the pages do not say which is better for MSLA.
- Gradual relaxation: slivers bent by released stress after support removal (rules 12-13).

### Fits: snap-fit too tight, pocket too tight, boss with uncured resin; compensation raised 100.5 % to 100.9 %
- Shrinkage is feature-size dependent (rule 5): thin walls shrink less, medium walls most, large dimensions less again. A single XY scale cannot fit all features, so pocket and tongue may need separate offsets. Test: print a Nine-Box-style gauge (square boxes 50 mm with wall thicknesses 2.5-12.5 mm) and measure green vs post-cured at several feature sizes.
- Compensation should come from a measured test part, post-cured by your protocol (rules 7-9); X and Y shrink were equal in the pages' tests (rule 6), Z differs by design (not covered).
- Swelling from wash or resin contact changes dimensions (rules 40-42); measure after the same wash and dry time each time.
- Uncured resin trapped inside a boss: interior cure takes time that scales with the cube root of mass and surface cure is separate (rule 23); trapped liquid shrinks and distorts on post-cure (rule 3). The pages' remedy for trapped volumes in laser SLA is vent and drain holes (Jacobs1996 p.149, 197); a hole or drain in the boss is a candidate (the pages do not give sizes for 2 mm bosses; the 1-2 mm vent hole size on p.197 was for large castings).
- Part still shrinks after post-cure for days (rule 15): fit-test at post-cure and again later before changing compensation.

### Tackiness traced to a dirty wash bath
- Solvent or dissolved resin left on the surface inhibits cure (rule 43); surface cure is separate from interior cure (rule 23); oxygen inhibition at the surface is why tackiness remains after interior cure. Humidity can also inhibit surface cure (rule 44).
- Test: clean-wash then dry fully, post-cure; if tack remains, the pages suggest more irradiance/longer surface cure (rule 23) rather than a cure in air; the pages do not cover washing resin-loaded IPA.

## 3. Gaps (not covered in this bundle)
- Any MSLA-specific warp or post-cure numbers (exposure time, lift speed, tilt, layer-count effects, nFEP peel forces).
- Support layout, density, contact tip size, orientation angles for flat parts on LCD printers; how to prevent plate release.
- Safe IPA wash duration/purity for ABS-like acrylate resins; how long to dry before post-cure; chamber temperature, power and time for post-cure of ABS-like resins.
- Whether post-cure before or after support removal is better for slivers; brittleness versus post-cure time.
- Layer-line causes and cures on MSLA (z-wobble, lift settings, resin temperature).
- Boss/hole design with trapped resin (drain holes for small bosses), and compensation values per feature type, Z compensation.
- How the Jacobs-era resin data maps to modern ABS-like resins (all numeric laser-era values are acrylate/epoxy SL resins from 1989-1995; MSLA resins are not covered).
- Page truncation: Handbook p.185 ends mid-sentence ("Assembly of"); Jacobs1996 p.93 ends mid-passage; OCR damaged many table cells (Jacobs1992 Table 10-6, 10-8 missing, Table 2-2 curl cells for SL 5170/5180 read "1e 2" and "6% 3.5", unreliable).
