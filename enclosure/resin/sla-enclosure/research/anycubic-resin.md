# Anycubic ABS-Like Resin 2.0: dimensional behaviour, and whether it explains the case distortion

> Owner, 2026-12-16, after this was written: the long edges of the prints are straight (a bend only at the very
> end, before the 90 degree corners), and the Formlabs print was in Clear resin. The reading of the caliper table
> as long walls bowing (beam formula) is therefore contradicted; the Formlabs figures below are for Grey. See SKILL.md.

Research run 2026-12-16. Tags: **M** manufacturer claim, **P** peer-reviewed / measured, **R** reviewer test,
**U** user report, **S** seller listing. Source ids (e.g. [A1]) are in the source table at the end. Every source
listed was opened in this run; what would not open is under "Could not open". Section 5 was researched by a
delegated agent in the same run; its full table and its own source list are in
`resin-alternatives.md`.

"Shrinkage" below means a uniform size change that a scale factor fixes. "Distortion / warp" means a change that
differs from place to place and that no scale factor fixes. Volumetric and linear figures are kept apart.

## Verdict in short

- **No independent measurement of ABS-Like Resin 2.0 itself was found.** Not one paper, reviewer or user post with
  measured dimensions of this exact resin. Everything measured is on its sister ABS-Like Resin Pro 2 or on other
  consumer resins.
- **The evidence does not single this resin out.** On the maker's own basis it has the lowest quoted shrinkage of
  Anycubic's line and lower than what Siraya and Sunlu quote for theirs. The measured in-plane shrinkage of the
  sister resin is 0.36-0.44 % linear. The size variation inside each of your parts (up to 1.9 % of the width,
  1.5 % of the length) is three to five times that, so it cannot be this resin's uniform shrinkage; it is
  distortion.
- **The same distortion is reported with other resins on desktop LCD printers**, including the ones people
  recommend as the cure (Siraya Blu and Build, Sunlu ABS-Like, Elegoo ABS-Like 3.0), and by a user who prints on
  Formlabs without trouble and got warped parts on an Anycubic M7 in ABS-Like 3.0.
- **What the evidence does support:** any acrylate resin of this class bends thin walls when the two faces of a
  wall cure or shrink by different amounts, keeps moving for days after a short post-cure, and (Pro 2, measured)
  takes up isopropanol. Those are real resin properties and they contribute. They are properties of the class,
  not a defect of this product.
- Strength of the evidence: moderate for "the resin is not a special cause", weak to absent for "this resin is
  as good as resin X on a two-part case", because nobody has measured that.

---

## 1. Manufacturer data

### Naming (matters for reading user reports)

- **ABS-Like Resin 2.0** is the alcohol-wash resin with the TDS below [A1][A2]. It has been on sale since at
  least July 2025 (earliest user post found) [U-scan].
- **"ABS-Like Resin V2"** was an earlier product that Anycubic's own guide describes as "supports water washing"
  [A8], and users call "water washable" [U2]. Its product page now returns 404. Reports about "ABS-like V2"
  washed in water (e.g. [U1][U2]) are about a different, water-washable formula.
- Separate current products: ABS-Like Resin Pro 2, ABS-Like Resin 3.0, Water-Wash ABS-Like 3.0, Tough Resin 2.0,
  Standard Resin V2. No data was found in this run for "Standard Resin+", "ABS-Like Resin+" or the first
  "ABS-Like Resin Pro".

### ABS-Like Resin 2.0 (TDS [A2], product page [A1], EU page [A3]) (M)

| Property | Value | Method given |
|---|---|---|
| Volume shrinkage rate | **3.9-4.9 %** (volumetric) | GB/T 15223-2008 |
| Viscosity | 270-290 mPa.s at 25 C (page: 280 / 283) | ASTM D2196 |
| Density | 1.06-1.09 g/cm3 | ASTM D792 |
| Hardness | Shore D 83-85 | ASTM D2240 |
| Tensile strength | 34-42 MPa | ASTM D638 |
| Elongation at break | 20-25 % | ASTM D638 |
| "Bending modulus" 45-55 MPa, "bending strength" 1400-1800 MPa | labels evidently swapped in the TDS | ASTM D790 |
| Young's modulus | 1800-2200 MPa (page only) | |
| Izod impact | 109 J/m | GB/T 1843 |
| Heat deflection temperature | **not published** (TDS and pages) | |
| Linear shrinkage | **not published** | |

- The "3.9-4.9 %" figure is confirmed on the TDS, the global page and the EU page, always as **volume** shrinkage.
- GB/T 15223-2008 is a density method for liquid resins (pycnometer) [A9]. So the figure is the density change
  from liquid to cured, i.e. total free volumetric shrinkage, not a measurement on a printed part. Converted with
  Sl = 1 - (1 - Sv)^(1/3) (formula as in [P1]) it is **1.3-1.7 % linear if the resin shrank freely**. Printed
  parts realise far less in XY (see section 2), because each layer shrinks while it is still being fed liquid.
- Exposure: TDS 1.5-2.3 s normal, 28-35 s first layers, layer heights 0.03 / 0.05 / 0.1 mm. Per-printer table on
  the product page, all at 0.05 mm: Photon Mono M7 Pro 2 s, light-off 0.5 s, bottom 30 s, 4 bottom layers, lift
  8 mm at 6 mm/s [A1]. No maker value for 0.1 mm layers on the M7 Pro and none for the Saturn 4 Ultra. A user
  reports Lychee recommending 2.5 s on the Saturn 4 Ultra [U-scan, post 1xdj6un].
- Wash: ethanol or IPA 95 %+, "at least 3 min" (TDS) / "about 10 minutes" (page instructions). "Do not leave the
  uncured prints in the cleaning agent for a prolonged period" (TDS). "Remove models promptly after washing"
  (page).
- Post-cure: 3 min (TDS), 3-5 min (page), 405 nm, 25-30 mW/cm2, 18-30 C. Your ~4 min is inside the maker's range.
- Temperature: print above 20 C, recommended 20-35 C; storage 20-50 C per TDS ("room temperature" per page);
  shelf life 18 months.
- Price: EUR 22.99 / kg at Anycubic's EU store, USD 22.99 at the global store [A1][A3]. A user reports EUR 11 /
  kg in a clearance, suggesting 2.0 is being run out in favour of 3.0 [U11].

### Sister resins, same basis (all M, Anycubic pages and TDS)

| Resin | Volume shrinkage | Viscosity mPa.s | Shore D | Elongation | HDT | Source |
|---|---|---|---|---|---|---|
| ABS-Like Resin 2.0 | 3.9-4.9 % | 270-290 | 83-85 | 20-25 % | not published | [A1][A2] |
| ABS-Like Resin 3.0 | 3.9-4.9 % | 280-300 | 83-86 | 25-30 % | not published | [A6] |
| ABS-Like Resin Pro 2 | 4.3-5.6 % | 300-400 | 82-84 | 35-40 % | 60-65 C at 0.45 MPa (maker value as quoted in [P2]) | [A4][A1] |
| Water-Wash ABS-Like 3.0 | 4-5 % | 400-500 | 83-86 | 35-45 % | not published | [A1] comparison table |
| Standard Resin V2 | 4.3-5.6 % | 250-350 | 80-83 | 25-30 % | not published | [A7] |
| Tough Resin 2.0 | 5.1-6.2 % | 450-500 | 82-84 | 60-72 % | not on the page | [A5] |

ABS-Like 2.0 and 3.0 quote the lowest shrinkage in the line. M7 Pro exposure at 0.05 mm: ABS-Like 3.0 2 s,
Tough 2.0 1.8 s [A5][A6].

### Competitors, on the basis each maker uses (M; details in section 5)

| Maker | What it quotes |
|---|---|
| Siraya Tech (all resins except one) | "about 6 % shrinkage per volume (1.5-2 % per axis) when fully cured"; Sculpt Ultra "about 2.5 % volume"; warns that "some brands quote uncured numbers" [C1] |
| Sunlu ABS-Like | 6-8 % volumetric, no standard named (alt file, U1) |
| Liqcreate | linear, measured on a free bar: 0.2-1.45 % in total, split into print and post-cure parts (alt file, L2/L3/L10) |
| Elegoo ABS-Like 3.0, Phrozen TR250LV/TR300/Pro410, Loctite 3843/IND405, BASF RG 35, Resione, Ameralabs, eSun | no shrinkage figure published |

On quoted numbers, ABS-Like 2.0 is at the low end of the consumer resins that publish one. The bases differ
(density method vs unstated), so this shows only that it is not an outlier.

---

## 2. Independent measurements

**None for ABS-Like Resin 2.0.** For the sister resin and comparable consumer resins:

| Source | Resin / printer | What was measured | Result | Kind |
|---|---|---|---|---|
| Turek et al., Appl. Sci. 15 (2025) 7412 [P1] | ABS-Like Resin Pro 2, Anycubic M3 Premium, 0.05 mm, 2.25-4 s, 28 C chamber | marker positions on 25 x 25 mm plates (vision system), on supports | **linear in-plane shrinkage 0.36 % (solid plate), 0.44 % (plate with a 7 mm hole)**; shrinkage grows with exposure time; markers near a hole move more ("displacement ... significantly varies depending on the geometry") | shrinkage, plus a geometry effect |
| same [P1] | same | 7 mm hole and 25 mm outer size | residual internal error 0.159 mm before, 0.017 mm after scale + offset; light bleed is a constant offset that scaling cannot remove | shrinkage vs bleed |
| Popescu and Popescu, IJOMAM 2024 no. 18 [P2] | ABS-Like Resin Pro 2, Photon Mono X 6Ks, 0.05 mm, 2.5 s, solid blocks up to 10 x 20 x 25 mm flat on the plate, IPA wash | micrometer, 513 readings, after 0 / 15 / 30 / 60 / 120 s of UV post-cure | most dimensions stay within +/-0.015 mm from wash to 120 s of post-cure; some parts change by more than 0.05 mm; Z about -0.2 mm (bottom-layer compression) | post-cure effect on small solid blocks |
| Radziunas-Salinas et al., ACS Omega 11 (2026) 49310 [P3] | five Anycubic resins incl. ABS-Like Resin Pro 2, **Photon Mono M7 Pro**, IPA 10 min, 8 min UV | micro-features; mass gain of cured discs in liquids | high-aspect 150 um lines bend in Pro 2 and Water-Wash+; **cured Pro 2 gains 4.29 % mass in 95 % IPA (immersion of 1 h to 5 days; the time point is not stated in the text) and over 15 % in ethanol after 5 days; Standard V2 swells little** | micro-distortion, solvent uptake |
| Mrazek, blog 2022 [R2] | Siraya Fast (three colours), Fast Mecha, QTS Model, QTS Strong; printer not named | 100 mm piece with features at 20 / 50 / 100 mm, regression | **linear shrinkage 0.21-0.90 %** (most resins 0.3-0.6 %), bleed 10-110 um; 80 mm parts within 70 um after compensation; uncompensated, a 100 x 100 mm PCB enclosure comes out about 0.5 mm small | shrinkage |
| Coward, Avnet 2022 [R1] | a two-half board enclosure on four LCD printers (incl. Anycubic Mono X 6K and Photon M3) in Anycubic Basic, Elegoo Standard, Siraya Blu, Siraya Build | fit and visual | "not one of the dozens of resin test parts printed without failure. Some parts had noticeably warped surfaces"; "warping aside, tolerances fell within +/- 0.05 mm", best with the engineering resins; advice: "a commercial laser SLA 3D printer will produce good results and will be more reliable than MSLA" | **distortion on exactly this kind of part, across resins** |
| Szivos and Nemes, Eng. Proc. 157 (2026) 25 [P6] | Elegoo Standard, Mars 5 Ultra | pegs, bores, flanges; post-cure 1-15 min | diameters within 0.07 mm, flange +0.30 to +0.54 mm and different in the two directions, heights -0.5 to -1.2 mm: "a feature-specific, anisotropic compensation is needed" rather than one scale factor | non-uniform error on a standard resin |
| Menargues et al., IJAMT 145 (2026) 1283 [P5] | five commercial resins incl. one rigid ABS-like (brand not in the text I could extract) | mean absolute deviation, as built and after UV post-cure at 60 C | ABS-like and eco resins have the **lowest** deviation as built; rigid resins **gain** deviation with UV post-cure ("secondary shrinkage"); numbers are in a figure only | post-cure distortion, by resin class |
| Bor and Oguz, Polymers 17 (2025) 2724 [P7] | four resins on a Photon Mono M7 Pro, 50 and 100 um | scan vs CAD of dental models | RMS trueness 0.094-0.149 mm on all four; the Anycubic one (a general-purpose resin, not ABS-like) 0.094-0.137 mm | the M7 Pro prints ~0.1 mm trueness on arch-sized parts |

Reading these together:

- The realised in-plane shrinkage of an Anycubic ABS-like resin on an Anycubic printer is about 0.4 % linear, in
  line with 0.2-0.9 % for other consumer resins, and about a quarter of what the volumetric TDS figure would
  give. Sister resin, not 2.0: the transfer is an assumption.
- Where anyone printed a real two-part enclosure on consumer LCD printers, the parts warped whatever the resin,
  including the two "engineering" Siraya resins [R1].
- Not found: any measurement of warp, bow or mating error for an Anycubic ABS-like resin on a thin-walled part.

### What your own table says, against these numbers (my arithmetic from your figures)

| Part | Width spread along the part | Length spread across the part |
|---|---|---|
| Anycubic back | 1.0 mm (52.9 to 53.9), 1.9 % of 53.8 | 0.2 mm |
| Anycubic front | 0.9 mm (52.9 to 53.8), 1.7 % | 0.4 mm; mean +0.6 mm over the model |
| Elegoo back | 0.8 mm (53.2 to 54.0), 1.5 % | 1.4 mm (91.5 to 92.9), 1.5 % of 92.8 |
| Elegoo front | 0.4 mm (53.6 to 54.0), 0.7 % | 0.0 mm (92.9 everywhere) |

- A spread of 1.5-1.9 % inside one part equals the resin's whole free linear shrinkage (1.3-1.7 %) and is 3-5
  times the measured in-plane shrinkage of the sister resin (0.36-0.44 %). Uniform shrinkage cannot produce it at
  any magnitude: one end would have to shrink fully and the other not at all.
- The widest readings (53.8-54.0) sit at or above the model, which is what 100.9 % XY compensation on a resin
  that shrinks about 0.4 % would give (53.8 x 1.009 x 0.996 = 54.07). The narrow readings (52.9-53.2) are then a
  local loss of about 1 mm, i.e. walls bowed inward or a section pulled in, not shrinkage.
- The Elegoo front came out within 0.4 mm in width and dead uniform in length in the same resin. The Anycubic
  front and back, same resin, same printer, same scale, differ by 0.6-0.8 mm in length. Same resin, different
  result by geometry and by print: that points at what differs between them, not at what they share.
- Caveat: calipers across an open frame with 2.6 mm walls measure wall bow and their own closing force too.

---

## 3. User and reviewer reports

How these were found: reddit.com cannot be fetched or searched from here. I read threads through the Arctic Shift
archive, and found them by walking the archive of r/AnycubicPhoton (2025-01-01 to 2026-12-12) and
r/resinprinting (2025-09-22 to 2026-12-16) and filtering locally, plus four older threads from an earlier search.
Full-text search of Reddit was not available, so older posts and other subreddits are not covered.

### Counts (keyword level, from the walked posts)

- Posts naming an Anycubic ABS-like resin of any version: **413**. Of these, **46** also contain a warp / bend /
  deform / fit / shrink / tolerance / dimension word.
- Naming ABS-Like 2.0 or V2 (not Pro): **49** posts, **8** with such a word. Read one by one, 4 are real warp
  complaints about 2.0 (below); the rest are print failures (adhesion, film, supports) or the water-wash V2.
- Naming ABS-Like Pro 2: **109** posts, **12** with such a word.
- For scale: ABS-like posts of any brand with such a word: 110, naming Elegoo 46, Anycubic 46, Sunlu 26,
  Siraya 11 (a post can name several).
- These are counts of posts, mostly help requests. They have no denominator of satisfied users and say nothing
  about rates.

### Reports of warp, non-mating parts or size drift with Anycubic ABS-like resins

| Post | Resin / printer | What was reported |
|---|---|---|
| [U3] 2026-05 | ABS-Like 2.0, Elegoo Mars 3 Pro, at 45 degrees on supports | a flat gaming base, cured and primed on one side, "started to warp badly" over about 6 months indoors; the 60 mm one too, the 50 and 40 mm not; a reprint cured under water and primed on both sides showed "a slight warp already". No measurement |
| [U-scan] 1w5iyw4, 2026-09 | ABS-Like 2.0, Photon Mono X2 | "problems with things warping during printing" after moving from Anycubic water-washable; exposure, lift speed and supports tried. No measurement |
| [U-scan] 1unhxz3, 2026-07 | ABS-Like 2.0 clear with dye, Saturn 4 Ultra 12K | new user, prints "curling / warping". No measurement |
| [U-scan] 1wxlm8y, 2026-10 | ABS-Like 2.0, M5s Pro | miniature: first print "had warping", second "almost perfectly" |
| [U-scan] 1u1z0wi, 2026-06 | ABS-Like Pro 2, Photon M3 | "high tendency to deform after the parts were cured and after they sit for a while"; a car-model hood stored in a box "after a few weeks ... is now flat, no curvature"; also deforms at supports, which the user's Anycubic plant-based resin does not. No measurement |
| [U6] 2026-10 | ABS-Like Pro 2 (two bottles) **and Anycubic Standard**, Photon P1, maker defaults | car body walls bend inward between cross-members with both resins; fixed by adding cross braces, "finally got a usable print" |
| [U7] 2026-08 | ABS-Like Pro 2 | straight 90-degree corners and flat faces of furniture models come out bent; answers: under-supported corners |
| [U8] 2026-06 | ABS-Like Pro 2, **Photon Mono M7 Pro** | 2 of 4 small tables with warped sides, "all other prints of this combo are fine"; answer: large cross-section orientation |
| [U4] 2026-04 | ABS-Like Pro 2, then Siraya Sculpt Ultra White, Photon Mono M7 Max, maker profiles | need +/-0.05 mm. "In X and Y ... dead on or at most 0.002 in out. But in Z I'm getting varying results depending on where you measure on the print. Sometimes as much as 0.04 in." A 20 x 20 x 150 mm box measured 19.96 x 19.97 x 148.7 (Z -0.87 %); after a Z scale the box was right but the next real part "was again off by varying amounts". The post does not say which resin the box was in |
| [U5] 2026-05 | ABS-Like Pro 2, Creality Halot R6 | "functional prints ... with major success", but every surface grows about 0.2 mm; answers: over-exposure (bleed) |
| [U10] 2025-12 | **ABS-Like 3.0**, Photon Mono M7, maker settings, Photon Workshop auto supports | "Parts seem ok after removing them from the build plate, but after washing and curing, pretty much all of them are warped", cured with and without heat; the writer prints "with Formlabs and many other printers without any trouble" in the same workshop |
| [U1] 2024-04 | "ABS like v2", washed with water, M5s Pro, 2 mm hollow walls | base flat after washing, bulged after the cure station and sunlight, twice; also when printed flat on the plate |
| [U2] 2024-03 | "ABS like Resin V2" (water washable), Mars 3 Pro | thin prints crack and warp after curing; two other users of the same resin report no trouble |

### Reports that it prints accurate functional parts

| Post | Resin / printer | What was reported |
|---|---|---|
| [U9] 2026-11 | ABS-Like Pro 2, Photon Mono 4 Ultra, 0.03 mm layers | a bore gauge in 25 um steps (1.200-1.450 mm); 1.250 mm gives "a crisp, concentric press-fit" on a motor shaft; 15 propellers of 25-65 mm built on it. The writer dries parts fully after IPA "to avoid solvent-swell false readings" |
| [U4] | Pro 2 or Sculpt Ultra, M7 Max | XY within 0.05 mm (see above) |
| [U5] | Pro 2 | functional prints "with major success" apart from the 0.2 mm growth |
| [U2] comments | ABS-like V2 | "I use this resin and haven't had any issues", twice |

**No report of any kind was found for mating enclosure halves in ABS-Like 2.0**, good or bad, and none with
measurements of 2.0.

### The same symptom with other resins (same sources)

- Sunlu ABS-Like, Photon M3 Max: "two halves of a square container that should snap together but the corners
  are warped" [U12]. A large Sunlu ABS-Like figure bent at the ankle after four months on a shelf
  [U-scan, 1ub81y8].
- Elegoo ABS-Like 3.0: "serious warpage, like 0.6 mm over 100 mm. Parts hardly fit together", reduced but not
  removed by long layer exposure; Elegoo Standard "and a few others ... didn't seem any better" [U13].
- Elegoo ABS-like: "bends with time ... swords / thin legs are all distorted" after 10 min of curing
  (comment in [U14]).
- Siraya Blu and Build on a two-half enclosure: warped [R1].
- Commenters in [U1]: "a 2-3 mm wall will warp (Sunlu ABS, Siraya Fast, Anycubic, all do)"; opinions on Sunlu
  ABS-Like contradict each other in the same thread ("next to no warping" vs "the resin that warps the most of
  all resins that I have used").

Reviewers who measure this resin: none found. One retailer blog claims 0.5-1 % shrinkage and "warping nowhere to
be seen" for the water-wash V2, with no method [R3]; I give it no weight.

---

## 4. Does it keep moving after printing, and how sensitive is it to post-cure and wash?

Direct data for ABS-Like 2.0: **none**. What exists:

**Movement after printing**
- User reports of slow change over weeks to months for ABS-Like 2.0 [U3] and Pro 2 [U-scan 1u1z0wi], and the
  same for Elegoo and Sunlu ABS-like resins [U14][U-scan 1ub81y8]. Unmeasured, single cases.
- Measured on other resins: Siraya Fast "keeps shrinking for about three months", fading exponentially; curing
  at 50 C reaches the final size in about an hour [R2]. On an LCD printer with a dental base resin, error against
  CAD grew most in the first day after printing and went on to 14-28 days; with 5 min of post-cure it roughly
  doubled (95 to 207 um), with 60 min it grew much less (89 to 126 um) [P8]. Of eight commercial model resins,
  four drifted for one to two weeks after post-cure and four did not [P9].
- So a short post-cure (the maker's own 3 min) plausibly leaves the part moving for days. That would explain
  halves that matched and then did not; it is a class behaviour, shown on other resins.

**Post-cure**
- Small solid blocks of Pro 2 change by 0.015 mm or less over 0-120 s of UV [P2]. That says post-cure adds
  little uniform shrinkage on a compact part. It says nothing about thin walls.
- Rigid resins gain deviation with UV post-cure; elastomers lose it [P5].
- Mechanism (review [P4]): if one face of a wall converts or shrinks more than the other, the wall bends. Its
  worked illustration: a strain difference of 0.1 percentage point across a 1 mm section gives about 0.20 mm of
  bow over 40 mm. Scaled with the same formula to a 2.6 mm wall 90 mm long (my arithmetic): about 0.4 mm of bow
  per wall, so about 0.8 mm across two opposite walls. That is the size of your width variation, from a
  face-to-face difference far below the resin's total shrinkage. Any acrylate resin can do this; one-sided or
  uneven curing of an open tray or frame sets it up.
- A user of Elegoo ABS-Like 3.0 found longer layer exposure reduces post-cure warp (less left to cure later)
  at the cost of the film [U13]; [P4] describes the same trade-off.

**Wash solvent**
- Cured Pro 2 takes up 4.29 % of its mass in 95 % IPA (time point between 1 h and 5 days, not stated) and more
  than 15 % in ethanol after 5 days; Standard V2 takes up little [P3]. The ABS-like family is therefore more alcohol-sensitive than the standard resin. No data for
  a wash of minutes, and none for uncured (green) parts, which take up solvent faster.
- The maker says at least 3 min in one place and about 10 min in another, and warns against prolonged soaking
  [A1][A2]. Siraya tells users of its own resins not to leave parts in alcohol more than 5 min, to have no
  alcohol left on the part before curing, and to keep the part on the build plate through washing and curing so
  that shrinkage stays even [C1][C2]. A user doing press fits in Pro 2 dries parts fully before measuring [U9].
- Contaminated IPA (20 % resin or more) measurably degrades accuracy on dental parts (cited in [P4]).

**Moisture, daylight**: nothing measured for this resin. Users attribute slow warp of one-side-painted parts to
uneven moisture exchange or continued cure [U3]; unverified.

**Temperature**: the maker wants printing above 20 C [A2]. Warmer printing shifts shrinkage by about 0.1
percentage point and increases bleed [R2]. A resin that warms during a long print is named as a warp cause for
enclosures in [R1].

---

## 5. What people move to for mating parts, and what evidence each has

Full per-resin fields (shrinkage basis, properties, price, EU stock, profiles) are in
`resin-alternatives.md`. Summary:

| Resin | Quoted shrinkage | Independent dimensional evidence | Price | EU now | Profile: M7 Pro / Saturn 4 Ultra 16K |
|---|---|---|---|---|---|
| Liqcreate Composite-X (filled) | **linear** <0.1 % printing + 0.5 % UV cure (+0.1 % thermal), maker's method | none | EUR 113.30 / kg | in stock | 100 um only / not found |
| Liqcreate Premium Model | **linear** 0.5 % + 0.5 % | maker's scaling only: M7 Pro X/Y 100.85 %, Z 100.10 %; Saturn 4 Ultra 12K 101.0 / 100.1 % | EUR 74.37 (ex VAT) | in stock | yes / 12K yes, 16K not found |
| Liqcreate Strong-X | **linear** about 0.75 + 0.70 %, highest of their range | none opened | EUR 159.95 | in stock | yes / 12K yes |
| Liqcreate Tough-X | **linear** about 0.05 + 0.15 %, but Shore 60D, HDT 41 C | none | EUR 139.95 | in stock | yes / 12K yes |
| Siraya Build | none on the TDS; maker FAQ: about 6 % volume like the rest, "shrinks more evenly" | Avnet enclosure test (not split per resin): +/-0.05 mm warp aside, parts warped [R1] | USD 32 | in stock (EU warehouse) | yes / yes |
| Siraya Blu | none on the TDS | same test [R1] | USD 35 | in stock | yes / yes |
| Siraya Fast ABS-like | none on the TDS | linear 0.34-0.48 % measured [R2]; keeps shrinking about three months [R2] | USD 28-30 | in stock | yes / yes |
| Siraya Sculpt Ultra | about 2.5 % volume (maker FAQ) [C1] | "shrinks very little" [R2]; one user moved to it from Pro 2 and still reports position-dependent Z error [U4] | USD 60 | in stock | generic files only |
| Ameralabs TGM-7 / AMD-3 | none | none | EUR 67 / 58 | in stock | yes / yes |
| Phrozen TR250LV / TR300 / Onyx Rigid Pro410 | none ("low shrinkage rate" for TR300) | none | EUR 45 / 70 / 100 | maker EU store sold out; 3DJake lists the first two | not confirmed |
| Loctite 3843 / IND405 | none | none | 3843 EUR 180 ex VAT | 3843 few in stock | none; TDS says industrial DLP |
| BASF Ultracur3D RG 35 | none | none | EUR 80.80 ex VAT, 5 kg only | in stock | none found |
| Resione K+ / M68 / M70 / TH72 | none | none | USD 35-49; TH72 EUR 43 ex VAT in the EU | TH72 yes | no / yes |
| Elegoo ABS-Like 3.0 / 3.0+ | "lower volume shrinkage", no number | user: 0.6 mm warp over 100 mm, parts hardly fit [U13] | EUR 19 / 18 | in stock | not found |
| Sunlu ABS-Like | 6-8 % volumetric | user: container halves with warped corners [U12]; opinions split [U1] | not obtained | unknown | generic ranges |
| eSun Hard-Tough | none | none | none | delisted at 3DJake | TDS marks mono-LCD "not recommended" |
| Formlabs resins on open printers | no accuracy quoted for third-party printers | Grey resin in a DLP study, range only [P9] | not obtained | not checked | no / no (validated only for Mars 4, Sonic Mighty 8K, Photon M2) |

Liqcreate's un-texted figures were read off a chart image and off slicer screenshots, so they are readings to
about +/-0.05 point, not logged numbers.

**Ranking on dimensional-stability evidence only**

1. **Liqcreate Composite-X, then Premium Model.** The only maker that states linear shrinkage, splits it into
   print and post-cure, gives the method (50 x 5 x 5 mm bar free on supports, Asiga Max UV), and publishes
   scaling for the M7 Pro and the Saturn 4 Ultra (12K). All maker data, on a bar, and it says nothing about
   warp. Composite-X is filled, 1 % elongation, 1400 cps: brittle and thick.
2. **Siraya Build / Blu.** The only candidates with an independent test on a real two-part enclosure [R1]. That
   test supports predictable shrinkage and is evidence *against* flat, mating walls coming for free: the parts
   warped.
3. **Siraya Sculpt Ultra** (or Fast Mecha): lowest quoted volume shrinkage in a consumer line and a measured low
   linear figure for the composite family [R2]; white, filled, harder to print, and one user's
   position-dependent Z error survived the switch [U4].

No candidate has an independent warp or mating-fit number. On the evidence found, a resin change lowers the
uniform shrinkage and possibly the drift after printing; nothing shows it removes non-uniform distortion of a
thin-walled open part on a desktop LCD printer. The one source that tested it says it does not [R1].

---

## What could not be established

- Any measured dimension, warp or drift of ABS-Like Resin 2.0. Its linear shrinkage, HDT, green-state stiffness
  and solvent uptake are unpublished and unmeasured in what I found.
- Whether 2.0 behaves like Pro 2 (the measured sister). Different TDS values (elongation 20-25 vs 35-40 %).
- Whether the resin warps more or less than another resin on the same thin-walled part: no controlled
  comparison exists for any consumer resin except the Avnet test, which gives no magnitudes and predates 2.0.
- Why the Formlabs and JLC prints came out right: nothing found compares them with a desktop LCD print of the
  same part. They differ from the bad prints in printer, process, resin, orientation, supports and post-cure at
  once, so "the resin is the one shared thing" is not the only reading of that comparison: the bad prints also
  share the release-film process, the orientation and supports, the slicing and the wash and post-cure.
- Short IPA wash effects on green parts of this family; moisture and daylight ageing.
- Reviewer videos that measure this resin: none found (video search was not possible from here).
- User reports before 2025-09 on r/resinprinting, before 2025-01 on r/AnycubicPhoton, and on all other
  subreddits, forums, Facebook groups and Anycubic's own channels.

---

## Sources

| id | URL | tag | what it gives |
|---|---|---|---|
| A1 | https://store.anycubic.com/products/abs-like-resin-2-0 | M | ABS-Like 2.0 spec table, comparison table with 3.0 / Pro 2 / Water-Wash 3.0, per-printer settings (M7 Pro 2 s at 0.05 mm), wash and cure instructions, USD price, TDS link |
| A2 | https://cdn.shopify.com/s/files/1/0245/5519/2380/files/ABS-Like_Resin_2.0-TDS.pdf?v=1783911474 | M | ABS-Like 2.0 TDS: volume shrinkage 3.9-4.9 % (GB/T 15223-2008), all properties, exposure range, wash, cure, storage, shelf life |
| A3 | https://eu.anycubic3d.com/products/abs-like-resin-2 | M | EU page: same spec, "volume shrinkage rate", EUR 22.99 / kg, shipping windows |
| A4 | https://cdn.shopify.com/s/files/1/0698/1235/5357/files/ANYCUBIC-TDS-ABS-Like_Resin_Pro_2.pdf?v=1757576606 (linked from https://store.anycubic.com/products/abs-like-resin-pro-2) | M | Pro 2 TDS: volume shrinkage 4.3-5.6 %, properties, exposure 1.5-3 s |
| A5 | https://store.anycubic.com/products/tough-resin-2 | M | Tough 2.0 spec (5.1-6.2 % volume), per-printer settings |
| A6 | https://store.anycubic.com/products/abs-like-resin-3-0 | M | ABS-Like 3.0 spec (3.9-4.9 % volume), per-printer settings |
| A7 | https://store.anycubic.com/products/standard-resin-v2 | M | Standard V2 spec (4.3-5.6 % volume) |
| A8 | https://store.anycubic.com/blogs/3d-printing-guides/printing-parameters-of-anycubic-abs-like-resin-v2 | M | "ABS-Like Resin V2" guide: supports water washing; per-printer exposure |
| A9 | https://www.nbclab.com/s/1980 | S | GB/T 15223-2008 is a pycnometer density method for liquid resins (third-party summary of the standard) |
| C1 | https://siraya.tech/pages/faqs | M | Siraya: about 6 % volume (1.5-2 % per axis) for all but Sculpt Ultra (about 2.5 %); Build "shrinks more evenly"; keep parts on the plate until cured |
| C2 | https://siraya.tech/pages/build-resin-tds | M | Build TDS: no shrinkage number; wash at most 5 min, dry before cure |
| C3 | https://liqcreate.com/supportarticles/3d-resin-shrinkage-compensation-database | M | index of Liqcreate compensation articles (values are in linked pages; see alt file) |
| P1 | https://mdpi-res.com/d_attachment/applsci/applsci-15-07412/article_deploy/applsci-15-07412.pdf (Turek, Bazan, Kubik, Chlost, Appl. Sci. 2025, 15, 7412) | P | Pro 2 on M3 Premium: linear shrinkage 0.36 / 0.44 %, bleed, calibration result |
| P2 | https://ijomam.com/wp-content/uploads/2024/12/pag.-86-92_IMPACT-OF-UV-POST-PROCESSING-ON-SIMPLE-3D-PRINTED-PARTS-USING-MASKED-STEREOLITHOGRAPHY.pdf (Popescu and Popescu, IJOMAM 2024, 18, 86-92) | P | Pro 2 blocks vs UV post-cure time; maker's Pro 2 table incl. HDT 60-65 C |
| P3 | https://pmc.ncbi.nlm.nih.gov/articles/PMC13520512/ (Radziunas-Salinas et al., ACS Omega 2026, 11(33), 49310) | P | five Anycubic resins on the M7 Pro: micro-features, swelling in water / PBS / IPA / ethanol |
| P4 | https://www.mdpi.com/2073-4360/18/24/3151 (Du et al., Polymers 2026, 18, 3151; first 100 000 characters read) | P | review: how conversion gradients bend parts after post-cure; wash, dark cure, geometry |
| P5 | https://link.springer.com/article/10.1007/s00170-026-18359-0 (Menargues et al., Int J Adv Manuf Technol 145, 1283-1292, 2026) | P | UV post-cure raises deviation in rigid resins; ABS-like lowest as built |
| P6 | https://www.mdpi.com/2673-4591/157/1/25 (Szivos and Nemes, Eng. Proc. 2026, 157, 25) | P | Elegoo Standard on Mars 5 Ultra: feature-dependent, anisotropic error |
| P7 | https://pmc.ncbi.nlm.nih.gov/articles/PMC12567348/ (Bor and Oguz, Polymers 2025, 17, 2724) | P | four resins on the M7 Pro: trueness about 0.1 mm RMS |
| P8 | https://pmc.ncbi.nlm.nih.gov/articles/PMC8539717 (Shin et al., Materials 2021, 14, 6185) | P | LCD-printed base resin: error vs days after printing for 0-60 min post-cure |
| P9 | https://www.mdpi.com/2073-4360/17/5/610 (Ling et al., Polymers 2025, 17, 610) | P | eight commercial model resins: 7.66-11.2 % volumetric, drift over four weeks; authors work for the maker of the ninth |
| P10 | https://www.mdpi.com/1996-1944/18/9/2082 (Harmatys et al., Materials 2025, 18, 2082) | P | IPA rinse time vs roughness on Formlabs resins; cracks on Grey after 20 min; no dimensional data |
| R1 | https://www.avnet.com/americas/resources/article/are-consumer-msla-resin-3d-printers-good-for-prototyping-enclosures/ (C. Coward, 2022-05-03; opened in a browser window) | R | two-half enclosure on four LCD printers in four resins: all flawed, some warped; +/-0.05 mm warp aside |
| R2 | https://blog.honzamrazek.cz/2022/06/getting-perfectly-crisp-and-dimensionally-accurate-3d-prints-on-a-resin-printer-fighting-resin-shrinkage-and-exposure-bleeding/ (J. Mrazek, 2022-06-24) | R | measured linear shrinkage and bleed of six resins; shrinkage continues for days to months |
| R3 | https://mrresin.es/en/blogs/mr-resin-3d-blog/water-washable-resin-anycubic-abs-like-v-2-complete-review | S | retailer blog, unmeasured claims; not used as evidence |
| R4 | https://makers101.com/difference-between-abs-like-and-standard-resin/ | R | secondhand summary of video tests; no dimensional data; not used as evidence |
| U1 | https://www.reddit.com/r/resinprinting/comments/1bztyi3/warping_problem_at_curing/ | U | water-washed "ABS like v2": base bulges in post-cure; comments on other resins |
| U2 | https://www.reddit.com/r/resinprinting/comments/1bc2qr7/thin_resin_prints_cracking/ | U | water-washable "ABS like Resin V2": cracking and warping of thin parts; two users without trouble |
| U3 | https://www.reddit.com/r/resinprinting/comments/1t1jmdo/warping_over_time/ | U | ABS-Like 2.0 base warping over six months |
| U4 | https://www.reddit.com/r/resinprinting/comments/1syfoxb/zaxis_accuracy_issues_with_photon_mono_m7_max/ | U | measured: XY within 0.05 mm, Z error varying with position up to 1 mm; box 19.96 x 19.97 x 148.7 |
| U5 | https://www.reddit.com/r/resinprinting/comments/1t3e3xx/tolerances_with_resin/ | U | Pro 2: surfaces grow 0.2 mm; functional use |
| U6 | https://www.reddit.com/r/resinprinting/comments/1x3gv3a/can_anyone_help_me_with_this_warping_on_car_bodies/ | U | walls bending with Pro 2 and with Anycubic Standard; fixed by cross braces |
| U7 | https://www.reddit.com/r/resinprinting/comments/1w0kuwl/bent_corners/ | U | Pro 2: bent straight corners |
| U8 | https://www.reddit.com/r/resinprinting/comments/1u4o29s/prints_warping/ | U | Pro 2 on the M7 Pro: 2 of 4 tables warped |
| U9 | https://www.reddit.com/r/resinprinting/comments/1y68aqr/update_on_the_submillimeter_shaftbore_gauge/ | U | Pro 2: press-fit bores in 25 um steps |
| U10 | https://www.reddit.com/r/AnycubicPhoton/comments/1pk6rjr/heavy_warping_after_print/ | U | ABS-Like 3.0 on an M7: all parts warped after wash and cure; writer uses Formlabs without trouble |
| U11 | https://www.reddit.com/r/resinprinting/comments/1yacaxe/is_11_eur_per_bottle_1kg_a_good_deal_for_anycubic/ | U | 2.0 on clearance; "changed to 3.0 from 2.0, haven't noticed any significant difference" |
| U12 | https://www.reddit.com/r/AnycubicPhoton/comments/1mnet9p/warping/ | U | Sunlu ABS-Like: snap-together container halves with warped corners |
| U13 | https://www.reddit.com/r/resinprinting/comments/1y1rftr/warpage_worse_than_i_expected_better_resin/ | U | Elegoo ABS-Like 3.0: 0.6 mm warp over 100 mm |
| U14 | https://www.reddit.com/r/resinprinting/comments/1ky4w60/warping_long_after_curing/ | U | slow bending after curing; Elegoo ABS-like comment |
| U-scan | Arctic Shift archive, https://arctic-shift.photon-reddit.com/api/posts/search?subreddit=... (r/AnycubicPhoton 2025-01-01 to 2026-12-12; r/resinprinting 2025-09-22 to 2026-12-16; title and body of each post) | U | the counts, and the posts cited by id only (1w5iyw4, 1unhxz3, 1wxlm8y, 1u1z0wi, 1ub81y8, 1xdj6un): post text read, comments not read |

All Reddit threads U1-U14 were read as archived copies through
`https://arctic-shift.photon-reddit.com/api/posts/ids` and `/api/comments/tree`, not on reddit.com.
Section 5 sources: the source table of `alt/alternatives.md` (ids S, P, L, H, B, R, A, E, U, N, F, X there).

## Could not open

| What | Result | Consequence |
|---|---|---|
| reddit.com and old.reddit.com (fetch tool, search tool, curl, headless browser) | blocked / login wall / "prove your humanity" | threads read through the Arctic Shift archive instead |
| Reddit full-text search (Arctic Shift search endpoints; Brave Search after the first two queries) | timeouts; HTTP 429 with a bot check | discovery limited to walking two subreddits and filtering locally; r/ElegooSaturn not walked |
| https://store.anycubic.com/products/anycubic-abs-like-resin-v2 | 404 | the old V2 product's own spec not read; its identity taken from [A8] and [U2] |
| https://anycubic.biz/anycubic-abs-like-resin-20-in-depth-guide | 429 | not used |
| https://www.rmweb.co.uk/topic/186232-warping/ | 403 | forum thread on ABS-like warping not used |
| https://www.researchgate.net/publication/389621927 (tough resin on low-cost printers, Anycubic vs Formlabs accuracy) | 403 | not used |
| https://angle-orthodontist.kglmeridian.com/view/journals/angl/94/3/article-p346.xml (model shrinkage over 21 weeks) | 403 | not used |
| Table 1 and Fig. 3 of [P5]; Tables S2-S4 of [P3]; per-resin figures of [P9] | not in the extracted text | resin brands in [P5], time point of the 4.29 % IPA figure in [P3], and per-resin values in [P9] not confirmed |
| Phrozen user guides (image-only PDFs) | no text | see alt file |
| YouTube reviewer tests, Facebook groups, Anycubic's forum | not reachable with the tools here | no reviewer measurement of this resin found |
