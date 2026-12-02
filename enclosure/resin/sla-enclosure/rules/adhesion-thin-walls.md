# Bundle 34: (a) adhesion / peel / first layers, (b) thin walls / brittleness / support removal

Source note: the pages are thin on MSLA specifics. Most MSLA content is a short passage from consumer books (Failures_2, Liza, Horvath). The numeric material is mostly Jacobs 1992/1996 (laser SLA, 1990s resins). Numbers are quoted as printed. OCR-damaged items are marked.

---------------------------------------------------------------------
## SECTION A: Build-plate adhesion, peel/separation forces, suction, first layers, release film
---------------------------------------------------------------------

A1. Reduce the cross-section of each layer: a thicker layer cross-section "rips off of the plate with more force, and can introduce print irregularities". Tilting (e.g. 45 degrees) is the usual way, but "very dependent on the model". Mechanism: peel force scales with the area of cured layer sticking to the vat floor. [LizaWallachKloskiNickK p.114] Tag: MSLA

A2. Do not lay a big flat face on the build plate. Angle the part so only a small surface touches the plate, or lift it off the plate with a "Z Lift Height" (author uses 5mm) and put heavy supports under the floating undersides. A very large plate-contact area is "very hard to remove". [3D_Printing_Failures_2 p.210] Tag: MSLA

A3. For bottom-up printers, large horizontal surfaces (build layers) cause large forces at the peeling stage. If peeling cannot separate the layer from the vat, the print fails. So parts are printed at an angle and reducing support is "not a primary concern". [Handbook p.79] Tag: general

A4. Reducing the force on newly printed layers during separation is "critical". Separation puts high stress along a "potentially razor thin edge", which can cause part failure and warping "when the part can stick to the bottom of the vat rather than the build plate". [Handbook p.78] Tag: general

A5. Treat the release film as a wear item and replace it regularly. The non-stick coating (PDMS/FEP) "does need to be replaced regularly to ensure it performs adequately". FEP films "will get damaged and will inevitably need replacing", sometimes faster than expected. Keep spares sized for the printer. [Handbook p.78; 3D_Printing_Failures_2 p.207] Tag: general (Failures_2 passage is MSLA)

A6. Long/large hollows with thin walls: peel creates "suction force" that stresses the thin walls as the hollow grows (the author compares it to drinking a milkshake through a straw, walls collapse inward). Add drain holes near, and perpendicular to, the build plate so an "air gap" exists and suction pressure is removed. [LizaWallachKloskiNickK p.114] Tag: MSLA

A7. Hollow a very thick model both to save resin and to reduce the cross-section. [LizaWallachKloskiNickK p.114] Tag: MSLA

A8. In a hollow print the walls must be thick enough: "too thin can actually warp the walls". Add holes so resin can escape, because hollow prints are more likely to trap resin. [3D_Printing_Failures_2 p.210] Tag: MSLA

A9. Supports in bottom-up printing must do three jobs: attach overhangs to the plate, prevent deflection due to gravity, and retain newly created sections during the peel. Peel forces also mean "larger support structures are required to keep the part attached to the build platform". [SLAguide p.6] Tag: general (inverted SLA)

A10. Supports must keep pieces from falling off and also withstand the force of peeling the print off the bottom of the tank. [JoanHorvath_RichCamero p.8.19; p.6.22] Tag: general

A11. Resin curing "essentially glues the print to the print platform", often much stronger than wanted. Removal by prying/scraping can damage the base of the print. So the software prints on a base layer that widens to a lip a tool can get under; these structures are broken or cut away afterwards. [JoanHorvath_RichCamero p.8.19] Tag: general

A12. Initial layers are overcured to ensure adhesion because with thin layers an accurate base is hard to print. The first layer is tricky because there is very little room between platform and window. A common approach is a sacrificial solid layer on the platform with a bed of thin supports, with the print upside-down on top. [JoanHorvath_RichCamero p.8.19; p.6.22] Tag: general

A13. Auto supports are not trusted by one author: they "have often either damaged the undersides of my prints, or they don't offer enough support". Add supports manually and check the underside. [3D_Printing_Failures_2 p.210] Tag: MSLA (single user's opinion)

A14. "Vroom" settings (forum claim): set all three lift speeds in CHITUBOX to 240mm/min so each layer is supposed to "pop" off the FEP rather than wait to peel; claimed to cut print time and failures on large Saturns. It "goes against the conventional wisdom" of very slow lift speeds. Anecdote, no data, no test shown. [ChristopherWinnan p.11] Tag: MSLA (unverified)

A15. Resin should ideally be about 80 degrees Fahrenheit so viscosity is not affected. Thicker/colder resin needs more time to flow back under the build plate between layers. [LizaWallachKloskiNickK p.102] Tag: MSLA

A16. If a print fails and floats in the tank, clean the platform and strain loose bits out of the resin before retrying. [JoanHorvath_RichCamero p.8.19] Tag: general

A17. Bottom-up exerts greater mechanical forces on the part because each layer must be separated from the base plate (usually glass). Advantage: smaller resin volume and no oxygen inhibition at the curing face. [PuXiao_JingZhang p.171] Tag: general

A18. A bottom-up window with weak adhesion lets the layer separate easily when the platform rises, but the manufacturer notes possible restrictions on part cross-section because "sufficient structural strength is needed" for integrity. [Jacobs1992 p.424] Tag: laser-era (Mitsui window system); transfers as a reminder that cross-section and part strength trade against peel.

A19. Cure depth must exceed the layer thickness for adhesion: in a worked example, a measured gel thickness of 1 mm gets a first layer of about 700 (units OCR'd as "mm", clearly micrometres), so ~300 of overcure secures the gel to the platform. For later layers about 300 of overlap gives good interlayer bonding; the example overlap is ~280. Adding too much volume (>300 mL as printed) gives a weak structure that delaminates. [Bartolo p.325] Tag: general (physics) but laser/mini-vat PEG hydrogel; the numbers do not transfer to MSLA.

A20. Laser-era base: the first layer is attached to the platform and "is always a support". Every part needs a base support that bridges the first layers from platform to part, follows the periphery of the part's bottom layer including its corners, and restricts the tendency to curl as layers build. [Jacobs1992 p.182] Tag: laser-era; transfer: a raft/base that follows the footprint and corners is what keeps corners from lifting.

A21. Laser-era supports are thin webs, "usually a single cured line width (0.007" to 0.012" thick or 0.18 mm to 0.3 mm thick)". Every support type must overlap into the part layers by at least .02" (0.5 mm) or two to three layer thicknesses so it physically connects to the part. [Jacobs1992 p.182] Tag: laser-era; transfer: tip penetration into the part of 2-3 layers is a useful sanity check, but MSLA tip sizes are not given here.

A22. Start the first layers of the part "well above the platform": this improves uniformity of layer thickness regardless of platform warpage; the supports absorb the non-uniformity. [Jacobs1992 p.179] Tag: laser-era; transfer: same idea as the "Z lift" raft in A2.

A23. Several scanned passes of support layers were used to give "a secure bond between the supports and the platform" (/zoff command: laser scans with no recoat). [Jacobs1992 p.206] Tag: laser-era; MSLA analog is extra/longer bottom exposure layers (the page does not say this).

A24. Islands (layers unconnected to any other section) must be anchored to the platform or to the part. [Jacobs1992 p.182] Tag: general (page cut off after this).

A25. Plate warpage or edge sagging fixes in laser-era text: "Areas that overhang the prior layer must be supported to prevent their deformation, known as curl." [Jacobs1992 p.182] Tag: laser-era/general (see B1 for mechanism).

A26. Trapped volumes (cup-shaped regions) are a recoat problem; a change of orientation can often eliminate them, e.g. a cup upside-down has none. Otherwise add drain holes and plug later. The sentence giving the hole diameter is cut off ("approximately 10% of the", end of page), so the value is unreadable. [Jacobs1992 p.179] Tag: laser-era (recoating concern); MSLA analog is trapped air/suction cups under peel.

A27. Hollow prints: air trapped in a bowl-shaped area during the peel step displaces resin needed for the next layer, causing voids. Orient so no air is trapped; add holes for air during print and drainage afterward. [JoanHorvath_RichCamero p.8.19; p.6.22] Tag: general

A28. Printing with bubbles of air in a cup "can displace the resin" and create holes; orient manually and add manual supports. [JoanHorvath_RichCamero p.6.22] Tag: general

---------------------------------------------------------------------
## SECTION B: Thin walls, brittleness, fracture, support removal, minimum features
---------------------------------------------------------------------

B1. Warping mechanism (curl): shrinkage of layer n+1 pulls on layer n, "similar to the bimetallic strip effect". "Unconstrained shrinkage results in curl". [Jacobs1992 p.182] Tag: general

B2. Volume shrinkage is not synchronized with the rapid polymerization rate, which builds internal stress. Chains move after polymerization to relieve it, leading to deformation and instability; "photo-cured objects easily warp while in use". [PuXiao_JingZhang p.244] Tag: general

B3. Postcure distortion rises with the fraction of uncured resin left inside the laser-cured part. Thinner layer thickness showed greater postcure distortion (tests on a 6x6 inch flat slab, 5 mil vs 10 mil layers). A build style that increased cure in the vat reduced postcure distortion "especially for 10 mil layer thickness". [Jacobs1992 p.279] Tag: laser-era; transfer: more complete cure in the printer (exposure) and thicker layers reduce post-cure movement of flat parts. Directly relevant to a long flat back that moved after post-cure.

B4. Worst-case test geometry for flatness: lay a flat slab in the post-cure unit and cure from the top side only. This "simulates the worst possible situation which can occur with real parts". Distortion was measured on-platform, off-platform (green), after postcure, and one day and one week later. [Jacobs1992 p.279] Tag: laser-era (procedure transfers as a diagnostic).

B5. Creep: flat slab distortion kept changing after post-cure. Defined as the change between the cured part and the post-cured part one week later, "due to relaxation of both the postcure-induced stresses and internal build stresses". [Jacobs1992 p.279] Tag: general

B6. Build distortion (green, off-platform minus on-platform) for the flat slab is "significantly reduced for thicker layers" (10 mil). Table 10-5 gives values in mils (e.g. XB 5081-1 with 50 Hatch 28.7, with 9 WEAVE 133.8, i.e. build styles differ by 4x). Column header alignment is OCR-damaged, so do not quote a column without checking the book. [Jacobs1992 p.279] Tag: laser-era; build styles do not transfer.

B7. Post-cure heat: resin cured in beakers reached as high as 189 deg C (372 deg F); even immersed in water about 148 deg C. Peak temperature came about 30 minutes after lamps on, more than 20 minutes after the lamps went off, because "exothermic polymerization reactions continue well after the actinic UV radiation has been terminated". The resin showed stress cracks, and the cured volume fractured in the air-cooled case after about two hours. The conclusion for parts: very high temperatures give thermal stress, post-cure distortion and, in extreme cases, fracture. The stated goal: lower spectral irradiance for slower polymerization and deeper, more uniform post-cure. [Jacobs1992 p.253] Tag: laser-era (mercury lamps, bulk resin); transfer: bulk/thick cured sections and high irradiance cause heat and cracks. Not stated for MSLA cure stations.

B8. Postcure is needed: green parts are only partly polymerized, much of an SL part's strength comes from exposure beyond the laser's, and postcuring completes polymerization and improves final strength. Parts are best postcured uniformly with minimal temperature rise. [Jacobs1992 p.35] Tag: general

B9. Low cross-link density from small molecules in the liquid resin gives "low hardness, brittleness and insufficient toughness"; postcuring increases conversion. [PuXiao_JingZhang p.244] Tag: general

B10. Brittleness grows with time: the author found all tested resins "more brittle over time" because UV exposure keeps curing them. A hard-tough resin took full hammer swings right after curing and cracked easily two weeks later. Hypothesised fix: coat/prime to block UV; the author does not recommend resin printing if mechanical strength is the main goal. One user report (untested by author): a blend of 20% Siraya Blu, 15% Tenacious and the rest ABS-like, plus clear spray, stays strong. This is an anecdote. [3D_Printing_Failures_2 p.213] Tag: MSLA (anecdotal)

B11. Resin choice matters for fracture while removing supports: with newer tough resins (XB 5143) support removal "is much less of a problem" because they "nicely slice or cut rather than undergoing brittle fracture". With brittle resins, supports break before being cut. Tools: sharp long-bladed knife for large parts, X-acto for small, fine sharp scissors for extremely delicate parts. [Jacobs1992 p.264] Tag: laser-era (resin) / general (tools)

B12. Offset the support border inward by 0.01" (0.25 mm) from the part edge, "strongly recommended to prevent the part edges from being broken during support removal". [Jacobs1992 p.182] Tag: laser-era; transfer: keeping a gap/offset between support tip contact and an edge is the same intent. MSLA tip sizes not given.

B13. Remove supports carefully; they can break delicate surfaces on the downfacing side. "Supports for certain objects with suspended structures ... can be easily damaged when removing the supports." [Jacobs1996 p.9 (text cut off mid-sentence); PuXiao_JingZhang p.244] Tag: general

B14. Minimum wall (laser): absolute minimum is a single cured line, 0.007" to 0.012" (0.178 to 0.305 mm), but "the fragile nature of such a thin section may be a limiting factor". Exception: proportionally larger walls supporting thin features. For mask systems the minimum feature relates to mask resolution (200 or 300 dpi, 0.005" or 0.003"), and features not aligned with the raster are stair-stepped. [Jacobs1992 p.178] Tag: laser-era; transfer: printable is not the same as robust; thin features survive when attached to thicker neighbours; features off the pixel grid alias.

B15. Resin choice for thin walls: an epoxy resin generation was listed with "strong, accurate, dimensionally stable thin walls", "greatly improved flatness", "very few build failures", "greatly reduced curl". The list starts above the page, items 1-3 missing. [Jacobs1996 p.78] Tag: laser-era (SL 5170/5180 epoxies); shows resin chemistry changes flatness/curl; not a recipe for ABS-like MSLA resin.

B16. Elongation to break: SL 5081-1 has a maximum of only 3%; epoxies as great as 16 and 19%. Impact strength: epoxies 0.5 to 0.8 ft-lb/inch (27 to 43 mJ/mm), "3 to 4 times" the acrylates at 0.1 to 0.2 ft-lb/inch (5 to 10 mJ/mm). [Jacobs1996 p.68, p.70] Tag: laser-era; shows brittle vs tough resin classes; the table on p.76 is too OCR-damaged to read columns.

B17. Thin samples give higher impact values due to flexing and multi-nodal bending, so thin-section impact data overstates material toughness. [Jacobs1996 p.70] Tag: general

B18. High modulus in the postcured state is also "a key to improved dimensional stability" (sentence begins on the previous page, truncated). [Jacobs1996 p.68] Tag: general

B19. Alcohol swelling: tests showed alcohol (methyl, isopropyl, denatured), Therm MS, and propylene carbonate all cause part distortion from swelling, "in excess of 25 mils on a 2.000" or 50.80 mm dimension within 24 hours and as much as 2 mils in one hour" (acrylate XB 5081-1 diagnostic part). A cleaning agent tested instead (TPM) gave negligible swelling for immersion under one hour. [Jacobs1992 p.241; p.246] Tag: laser-era (acrylate resin, 1990 chemistry); transfer: long IPA soaks can swell and distort a part; keep wash short. Not tested on modern resins here.

B20. Cured parts left in uncured resin can swell: "cured polymer actually absorbs uncured resin when left in the vat for long periods" for some resins. A cured part is "less than 6% more dense than the liquid resin", so resin helps support a green part while submerged, which can help a delicate part that would distort under its own weight. [Jacobs1992 p.207] Tag: laser-era (top-down vat, "nodrain" option); relevant to sag of green thin sections out of the vat.

B21. Residual liquid resin trapped in the part and exposed to many hours of low-level fluorescent or UV light partially cures, giving "tacky surfaces and inadequate drainage". Good practice: drain, wipe clean with paper towel, postcure as soon as possible. [Jacobs1996 p.197] Tag: general (from a QuickCast patterns context)

B22. Drainage practices for hollow patterns: drain holes of about 0.25 to 0.4 inch (6 to 10 mm) diameter spaced about 2 inches (50 mm) apart; vent holes as small as 0.040 to 0.080 inch (1 to 2 mm); longest dimension vertical to speed drainage; ideal draining temperature 82 to 95 deg F (28 to 35 deg C) for the epoxy resins. The text continues past the page, so the viscosity sentence is cut off. [Jacobs1996 p.197] Tag: laser-era (QuickCast casting patterns, epoxy resins); transfers loosely to venting an enclosed boss; the specific hole sizes are for large casting patterns.

B23. Wipe excess resin off the part before the solvent bath: this "extends the life of the cleaning solvent". Dry with a stream of low-pressure compressed air. [Jacobs1992 p.35] Tag: general

B24. Solvent bath loading: the 90-gallon TPM tank "will remain effective until about 11 gallons of resin are dissolved therein" (about 12% by volume). TPM left as a film "could impede surface postcure", so rinse with water. [Jacobs1992 p.246] Tag: laser-era (TPM, not IPA); transfer: a loaded bath loses effectiveness at a stated resin fraction, and solvent film left on a part can impede surface cure. No IPA number is given.

B25. Cleaning "is quite critical to the successful generation of accurate parts". [Jacobs1992 p.241] Tag: general

B26. Do not leave resin sitting in the vat for days or weeks; keep UV/sunlight off the vat (cover). Use plenty of IPA; also clean the vat and tools such as scrapers with IPA. [3D_Printing_Failures_2 p.207] Tag: MSLA

B27. Fresh prints are tacky and the surface may be marred if touched; wear nitrile gloves. [JoanHorvath_RichCamero p.8.19] Tag: general

B28. A tough resin can be machined: XB 5143 has been "milled, turned, drilled, bored, and tapped"; threaded inserts, screws and dowel pins may be used. [Jacobs1992 p.264] Tag: laser-era resin; relevant to M2 bosses only as a hint that tough resin tolerates tapping.

B29. Shrinkage compensation can be applied by scaling in the software; large scaling should be done in CAD to preserve facet accuracy. "Resins shrink. This can really screw things up and requires compensation." [Jacobs1992 p.178; ChristopherWinnan p.11] Tag: general

B30. Mechanical strength limits of the process: "Limited strength, stiffness, heat resistance and usually brittleness come from the materials"; "easy deformation of the printed objects and volume shrinkage". [PuXiao_JingZhang p.244] Tag: general

---------------------------------------------------------------------
## DIAGNOSIS (team failures this bundle bears on)
---------------------------------------------------------------------

**1. Long flat back straight off the printer, bent after post-cure**
- Candidate causes supported by text:
  - Post-cure-induced stress. The more uncured resin left in the part, the more post-cure distortion, and thinner layers showed more (B3). Post-curing a flat slab from one side is the worst case (B4).
  - Thermal stress from intense cure (B7).
  - Creep/relaxation continues for days to a week after cure (B5), so the bend may still be changing.
  - Bimetallic-strip behaviour: shrinkage differs between faces/layers (B1, B2).
- Tests the text suggests: measure flatness green (before post-cure), after post-cure, one day and one week later (B4). Post-cure from both sides or in a way that cures all faces uniformly versus one side only (B4 describes one-sided cure as worst). Lower irradiance, slower cure (B7). Try thicker layers or longer in-printer exposure (B3, B6; laser-era evidence). Keep alcohol wash short, since solvent swelling can also move a part (B19), then separate the effects by measuring before/after the wash.

**2. Edge warping / sagging, presumed under-supported; visible layer lines**
- Candidates: unsupported overhang curl (B1, A25); peel-induced stress on a large flat layer (A3, A4); resin viscosity too high at low temperature so layers do not recoat (A15); suction on a hollow/large flat region (A6).
- Tests: add or remove a base/periphery support that follows the footprint and corners (A20) and compare; tilt the part to cut cross-section (A1); check resin temperature near 80 deg F (A15). The pages give no number for layer-line cause or for MSLA support density.

**3. One half came off the build plate with light supports**
- Candidates: peel force greater than plate adhesion with large flat cross-section (A1, A3, A4); first layers under-cured or too few strong base layers (A12, A19, A23); worn/clouded release film raising separation force (A5); suction from a cavity (A6); weak lift/peel settings (A14, anecdotal).
- Tests: reduce plate contact area by tilt, or raise on 5 mm of support with heavy supports (A2); replace film (A5); add vent/drain holes near the plate (A6); fully check the first layers.

**4. Thin walls and slivers broken while removing supports; parts brittle**
- Candidates: brittle resin class (B11, B16); supports attached too close to or on an edge (B12); parts aged and embrittled by continued UV exposure (B10); over-cure/thermal stress or crack (B7); low conversion and low cross-link density (B9).
- Tests: remove supports with a sharp blade or fine scissors instead of snapping (B11); offset supports 0.25 mm from edges (B12); do the support removal soon after cure and test toughness at several ages (B10 is based on one user's hammer test); compare a tougher resin (B11).

**5. Fits (snap-fit and display pocket too tight, boss with uncured resin inside; compensation raised 100.5 to 100.9% XY)**
- Shrinkage needs compensation (B29). Swelling from solvent soaks can enlarge features temporarily (B19). Uncured resin inside the boss: trapped liquid keeps curing under light and stays tacky (B21); it needs a drain/vent path (A26, A27, B22; B22's hole sizes are for large casting patterns, 1 to 2 mm as the smallest vent). The pages give no MSLA tolerance numbers.

**6. Tackiness traced to a dirty wash bath**
- Supported: loaded solvent loses effectiveness at a stated resin fraction (B24: about 11 of 90 gallons in the laser-era example), wiping first extends the bath life (B23), residual solvent film can impede surface cure (B24), residual liquid resin partially cures and stays tacky (B21).
- Test: wash in fresh solvent and compare tack after the same post-cure; wipe first (B23).

---------------------------------------------------------------------
## GAPS
---------------------------------------------------------------------
- No MSLA numbers for bottom-layer count, bottom exposure, lift height/speed, retract speed, or peel force. Only the unverified "240mm/min" claim (A14).
- No minimum wall thickness, or minimum pin/boss/sliver size for desktop LCD printers; only laser line widths (B14) and mask resolution.
- No guidance on support tip size, density, or contact diameter for MSLA; only laser web thickness and offset (A21, B12).
- No quantified warpage-versus-orientation data for long flat parts on MSLA; the slab-distortion data (B3-B6) is 1990s laser SLA, and the key table values are OCR-damaged.
- No post-cure time, intensity, or temperature guidance for MSLA cure stations; no data on cooling after cure; no guidance on warm vs cold cure.
- No IPA wash time or contamination limit for IPA (only TPM data and an anecdotal IPA quantity).
- No number for how much brittleness aging occurs for ABS-like resins, only one hammer anecdote; no data on the effect of post-cure level on toughness.
- No data on snap-fit tongue/slot design, screw boss geometry, or tolerance allowances for MSLA; no XY shrinkage compensation guidance beyond "requires compensation".
- No coverage of drain/vent hole sizes for small enclosed bosses (only large casting pattern values).
- Release film (nFEP) specifics: film tension, replacement interval, haze effects on peel are not covered.
