# Alternative 405 nm resins for dimensionally stable mating parts on desktop LCD (MSLA)

Read 2026-12-16. Every cell comes from a page opened in this run; the source id in brackets points to the table at the end.
Tags: **M** maker claim, **P** peer-reviewed/measured, **R** reviewer test, **U** user report, **S** seller listing, **D** derived by me from the maker's own numbers (arithmetic only, not a maker claim).

Conventions

- "Shrinkage" = uniform, fixable by scaling. "Warp/distortion" = non-uniform. They are kept apart below.
- **D values**: volumetric cure shrinkage estimated as (solid density - liquid density) / solid density from the maker's TDS. It is the total liquid-to-solid change; it is not the dimensional error of a print and says nothing about warp. Siraya's densities are rounded to 0.1 and give unusable results (Sculpt Ultra would be 24 %), so no D value is given for Siraya.
- Prices are as listed on the day; VAT basis stated where the page stated it.
- Requests made: about 95 (fetches, searches, direct downloads), over the 60 aimed for; the overrun went into TDS PDFs and store data files.

## Overview

| Resin | Shrinkage quoted by maker | Independent measurement | Price per kg | EU buyable now | Profile M7 Pro / Saturn 4 Ultra 16K |
|---|---|---|---|---|---|
| Siraya Build | none on TDS | R: enclosure test, not split per resin [S9] | USD 32.24 (EU-warehouse variant, store currency USD) | yes, variant in stock | yes / yes (generic files) |
| Siraya Blu | none on TDS | R: same test [S9] | USD 34.97 (Clear V2, Obsidian Black) | yes | yes / yes |
| Siraya Blu Lava | TDS not opened | none found | USD 33.99-34.99 | yes | yes / yes |
| Siraya Fast ABS-like | none on TDS | none found | USD 27.99-30.23 | yes (Smoky Black out) | yes / yes (incl. high-speed) |
| Siraya Sculpt Ultra White | none on TDS | none found | USD 60.00 | yes | yes / yes (not named) |
| Phrozen TR250LV | not quoted | none found | EUR 44.99 (3DJake); 47.60 maker EU store | 3DJake yes; maker EU store sold out | not found / page exists, rows unreadable |
| Phrozen TR300 | "low shrinkage rate", no number | none found | EUR 69.99 (3DJake); 70.21 maker EU store | 3DJake yes; maker EU store sold out | same |
| Phrozen Onyx Rigid Pro410 | not quoted | none found | EUR 99.96 maker EU store | sold out there | same; Loctite lists it for Sonic Mini/Mighty 4K only |
| Liqcreate Premium Model | LINEAR 0.5 % printing + 0.5 % UV cure, internal method | none independent; maker's per-printer compensation | EUR 74.37 (shop shows ex VAT) | yes | yes / 12K yes, 16K not found |
| Liqcreate Premium Black | LINEAR about 0.4 + 0.6 % (chart) | none | EUR 65.57 | yes | yes / 12K yes |
| Liqcreate Strong-X | LINEAR about 0.75 + 0.7 % (chart); highest of the range | none opened (a TU Freiberg warp study is cited by a reseller, page 403) | EUR 159.95 | yes | yes / 12K yes |
| Liqcreate Composite-X | LINEAR <0.1 % printing, 0.5 % UV cure, 0.1 % thermal cure, internal method | none | EUR 113.30 (169.95 per 1.5 kg) | yes | yes (100 um only) / separate article |
| Liqcreate Tough-X | LINEAR about 0.05 + 0.15 % (chart) | none | EUR 139.95 | yes | yes / 12K yes |
| Loctite 3D 3843 | not quoted (word absent from 20-page TDS) | none found | EUR 180 ex VAT / 216 incl. | yes, 5 in stock (filament2print) | no / no |
| Loctite 3D IND405 | not quoted | none found | no EU listing opened | unknown | no / no |
| BASF Ultracur3D RG 35 | not quoted ("low shrinkage") | none found | EUR 80.80 ex VAT (5 kg at 404) | yes, 2 in stock | none found |
| Resione K+ / M68 / M70 / TH72 | not quoted | none found | USD 49 / 49 / 47 / 35-37 maker store; TH72 EUR 43 ex VAT in EU | maker store yes; EU seller TH72 only, 7-10 days | no / yes (Satellite file) |
| Ameralabs TGM-7 | not quoted | none found | EUR 67 (1 kg), 59.80 (5 kg) | yes | yes / yes (full rows) |
| Ameralabs AMD-3 | not quoted ("low shrinkage") | none found | EUR 58 (1 kg), 52.40 (5 kg) | yes | yes / yes (full rows) |
| Elegoo ABS-Like 3.0 / 3.0+ | "lower volume shrinkage", no number | none found | EUR 18.99 / 17.99 | yes | not found in this run |
| Sunlu ABS-Like | VOLUMETRIC 6-8 %, no standard named | none found | EU price not opened | unknown | generic ranges only |
| eSun Hard-Tough | not quoted | none found | none (3DJake: sold out, delisted) | not at 3DJake | none; TDS says "Not recommended" on mono LCD |
| Formlabs (open printers) | not quoted | P: Grey resin among 8 in a DLP study, range only [X1] | not opened | not checked | no / no |

---

## 1. Siraya Tech

Not re-opened, as instructed: the FAQ (about 6 % volumetric, 1.5-2 % per axis; Sculpt Ultra about 2.5 %; Build "shrinks more evenly"). It is the caller's source, not one of mine.

### Siraya Tech Build

- (a) **Not quoted.** TDS page says "ultra-low shrinkage" with no number, basis or standard [S6]. Product text: "Low shrinkage and warping compared to common model resins" [S2] (M).
- (b) HDT 68 at 0.455 MPa (ASTM D648), Shore 77D, elongation 8, viscosity 110 at 25 C (ASTM D7867; the page gives no units) [S6] (M).
- (c) R: Avnet enclosure test, see below [S9]. Nothing per resin.
- (d) Maker store, EU-warehouse variant: 1 kg Sonic Grey or Smoky Black **32.24**, 2 kg 62.39, all `available: true`. The store's currency is **USD** [S2]. A EUR price was not obtained (see "could not open").
- (e) Yes. Profile files for the Anycubic Photon Mono M7 Pro (Chitubox 50 um, Lychee 50 um, Photon Workshop 50 um) and the Elegoo Saturn 4 Ultra 16K (Chitubox 50 um, Chitubox high-speed 50/100 um, Elegoo Satellite 50 um), plus Saturn 4 Ultra 12K (Satellite 50 um): https://siraya.tech/pages/print-settings-download [S8]. The page does not say which resins each file contains; Build is not named beside any file.

### Siraya Tech Blu (Blu-Tough) and Blu Lava

- Distinct products in the store: "Siraya Tech Blu - Tough Resin" (Easy Grey, Clear V2, Emerald Blue, Obsidian Black, Nylon Black, Nylon Mecha) and "Blu Lava - PC-Like strength Tough Resin" (Lava Black, Lava Grey) [S2]. Separate TDS pages exist for Blu, Blu Lava, Blu Nylon, Blu Easy [S3].
- (a) **Not quoted** on the Blu TDS [S4]. Blu Lava TDS not opened.
- (b) Blu (TDS states it covers Emerald Blue, Clear V2 and Obsidian Black only): HDT 70 at 0.455 MPa, Shore 80D, elongation 32, viscosity 800 at 25 C, liquid density 1.1, solid 1.15 [S4] (M). Blu Lava: not opened.
- (c) R: Avnet enclosure test [S9].
- (d) Blu, EU-warehouse variant, 1 kg: Clear V2 and Obsidian Black 34.97 (in stock), Emerald Blue 34.97 (out), Easy Grey 37.99, Nylon Black 41.99. Blu Lava 1 kg: Lava Black 34.99, Lava Grey 33.99, both in stock. USD [S2].
- (e) Same generic files as Build [S8]; Blu not named beside any file.

### Siraya Tech Fast ABS-like

- (a) **Not quoted** [S5].
- (b) HDT 65 at 0.455 MPa, Shore 75D, elongation 18 %, viscosity 110 at 25 C, solid density 1.2 [S5] (M).
- (c) None found.
- (d) EU-warehouse variant 1 kg: White 27.99, Grey 28.79, Navy Grey 30.23 (in stock), Smoky Black 27.99 (out). USD [S2].
- (e) Yes, and the only Siraya resin named on the settings page: Saturn 4 Ultra high-speed Chitubox profiles "Fast Grey/Fast White/Fast Smoky Black/Fast Metal Grey/Fast Creamy" [S8].

### Siraya Tech Sculpt Ultra (White)

- Sold as the "Ultra White" variant of "Sculpt - High Temperature Resistant Resin" [S2].
- (a) **Not quoted** on its TDS [S7]. Store text for Sculpt: "low shrinkage" [S2].
- (b) HDT 250 at 0.455 MPa, Shore 99D, elongation 1, viscosity 650, Young's modulus 8000, liquid density 1.22, solid 1.6 [S7] (M). Ceramic-filled per the store text [S2].
- (c) None found.
- (d) EU-warehouse variant 1 kg Ultra White 60.00, in stock. USD [S2].
- (e) Generic files only; "Sculpt Ultra" does not appear on the settings page [S8].

### Independent test covering Blu and Build [S9] (R)

Avnet, "Are consumer MSLA resin 3D printers good for prototyping enclosures?", Cameron Coward (a 2022-05-03 timestamp is in the page source). Two-part Nucleo-64 enclosure with drafted walls, printed on an Anycubic Photon Mono X 6K, Elegoo Mars 3, Phrozen Sonic Mini 8K and Anycubic Photon M3, in Anycubic Basic, Elegoo Standard, Siraya Blu and Siraya Build, 0.02-0.05 mm layers.

- Shrinkage: "Dimensional accuracy was good, particularly with the engineering resins. Those have predictable shrinkage rates, which is easy to compensate for within the slicing software. Warping aside, tolerances fell within +/- 0.05 mm." FFF reference in the same test: +/- 0.2 mm.
- Warp: "not one of the dozens of resin test parts printed without failure. Some parts had noticeably warped surfaces. Others had gaps, holes and cracks." Large flat faces made the warp obvious.
- No number is given per resin, and no warp magnitude is given at all.

---

## 2. Phrozen

### TR250LV

- (a) **Not quoted** (maker product page and EU store text) [P1][P2].
- (b) HDT 62.8 C at 0.45 MPa, elongation 7.4 %, viscosity 200-250 cP, tensile 50.8 MPa, modulus 2784.5 MPa; Shore D not given [P1] (M).
- (c) None found.
- (d) 3DJake: EUR 44.99 per 1 kg (was 49.99), "Delivery by January 04" [P5] (S). Maker EU store (EUR): 1 kg 47.60, 5 kg 211.82, both `available: false` [P2].
- (e) Phrozen has a third-party-printer profile page for the Saturn 4 Ultra 16K (https://info.phrozen3d.com/pages/resin-elegoo-saturn-4-ultra-16k) but its table is filled by script: no rows could be read, and the page source contains only Speed and Aqua resin names, not TR250LV, TR300 or Pro410 [P4]. M7 Pro: not found.

### TR300

- (a) "Low shrinkage rate" in the store text, **no number** [P2].
- (b) HDT 160 C at 0.45 MPa (with a 200 C, 1 h bake), Shore 80D, elongation 3.9 %, viscosity 123.6 cP [P2]; the maker's other page gives elongation 2.2 %, viscosity 110-160 cP, tensile 87.7 MPa [P1] (M, the two pages disagree).
- (c) None found.
- (d) 3DJake EUR 69.99 per 1 kg, "Delivery by January 04" [P5]. Maker EU store 70.21, `available: false` [P2].
- (e) As TR250LV.

### Onyx Rigid Pro410 (made with Henkel)

- (a) **Not quoted.** Marketing only: "will not deform in shape" [P2].
- (b) HDT 66 C at 0.45 MPa, Shore 71D, elongation 5 %, viscosity 400-600 cP, modulus 1890 MPa [P2] (M).
- (c) None found.
- (d) Maker EU store EUR 99.96 per 1 kg, `available: false` [P2]. Not in the visible part of 3DJake's Phrozen list [P5].
- (e) As TR250LV. Loctite's validation page lists Phrozen's Onyx Rigid Pro410 for the Phrozen Sonic Mini 4K and Sonic Mighty 4K only [H3].

---

## 3. Liqcreate

The only maker in this set that quotes linear shrinkage with a stated method and publishes scaling values for the two target printers.

**Method** [L3] (M): 50 x 5 x 5 mm bar on thin supports (free to shrink), Asiga Max UV 385 nm, 65 um pixel, stated measurement resolution 0.13 %; washed and cured per Liqcreate's instructions. The article says a part printed flat on the plate would behave differently (held, residual stress), that "most resins" land at 0.8-1.1 % linear, and that linear and three-dimensional shrinkage are not the same thing. It names Dental Model Pro, Composite-X and Tough-X as the ones to pick "when dimensional accuracy is crucial" and Strong-X as "a bit higher". Warp is not discussed.

**Chart "Comparison of linear shrinkage of different Liqcreate resins"** [L2]: the values exist only as an image. I downloaded it and read the bars with the Read tool; they are bar readings, good to about +/- 0.05 points, not logged numbers. Where the product page or TDS gives the number in text, it agrees.

| Resin | Linear, during printing | Linear, after post-cure (added) | Total | In text elsewhere |
|---|---|---|---|---|
| Premium Model | 0.50 % | 0.50 % | 1.00 % | 0.5 % + 0.5 % [L10] |
| Dental Model Pro | 0.30 | 0.40 | 0.70 | |
| Strong-X | 0.75 | 0.70 | 1.45 | none |
| Composite-X | 0.05 | 0.50 | 0.55 | <0.1 % + 0.5 % (+0.1 % thermal) [L11][L14] |
| Tough-X | 0.05 | 0.15 | 0.20 | none |
| Flexible-X | 0.20 | 0.65 | 0.85 | |
| Clear Impact | 0.80 | 0.25 | 1.05 | |
| Premium White | 0.45 | 0.40 | 0.85 | |
| Premium Black | 0.40 | 0.60 | 1.00 | none |
| Premium Flex | 0.65 | 0.30 | 0.95 | |
| Premium Tough | 0.65 | 0.40 | 1.05 | |
| Deep Blue | 0.65 | 0.30 | 0.95 | |
| Stone Coal Black | 0.50 | 0.35 | 0.85 | |
| Wax Castable | 0.60 | 0.40 | 1.00 | |

**Printer-specific compensation** (values are screenshots of slicer dialogs; downloaded and read with the Read tool) (M):

| Printer | Resin | X | Y | Z | Tolerance a / b (mm) |
|---|---|---|---|---|---|
| Anycubic Photon Mono M7 Pro [L4] | Premium Model, 0.05 mm | 100.850 % | 100.850 % | 100.100 % | 0.000 / 0.035 |
| Anycubic Photon Mono M7 Pro [L4] | Dental Model Pro Grey | 100.600 | 100.400 | 100.100 | 0.000 / -0.020 |
| Elegoo Saturn 4 Ultra (12K) [L5] | Premium Model | 101.000 | 101.000 | 100.100 | -0.020 / 0.010 |
| Elegoo Saturn 4 Ultra (12K) [L5] | Strong-X (profile titled "0,01mm") | 101.100 | 101.100 | 100.100 | -0.020 / 0.030 |

Liqcreate's text on the M7 Pro page: without these values "models can deviate upto 0,2mm from the original file" [L4]. Further images on those pages (Wax Castable, Dental Model Pro Beige, Bio-Med Clear) were not read. The Saturn 4 Ultra articles describe the 12K machine; no 16K article was found.

### Premium Model (opaque peach)

- (a) **LINEAR 0.5 % during printing + 0.5 % during UV curing, "Internal method"** [L10] (M). No volumetric figure. Label: "High accuracy".
- (b) HDT not listed; Shore 83D; elongation 4.1 %; viscosity 700 cps; flexural modulus 2.1 GPa [L10].
- (c) None independent. Maker's per-printer compensation above.
- (d) Maker shop: 1 kg EUR 74.37, 250 g 31.74, 5 kg 352.50 (70.50/kg); in stock [L10]. The shop labels prices "ex. VAT".
- (e) Yes. M7 Pro: 50 um 2.0 s (base 40 s, 2 layers), 100 um 3.0 s [L6]. Saturn 4 Ultra 12K: 50 um 3.5 s, 100 um 4.5 s [L7].

### Premium Black

- (a) Chart only: about 0.4 % + 0.6 % linear [L2]. TDS says "low shrinkage" without a number [L14].
- (b) HDT not found in the TDS text; Shore 83D; elongation 8 %; viscosity 500 cps; flexural modulus 1.9 GPa [L14].
- (c) None.
- (d) 1 kg EUR 65.57, 250 g 26.95; in stock [L12].
- (e) Yes. M7 Pro 50 um 3.0 s, 100 um 4.0 s [L6]; Saturn 4 Ultra 12K 50 um 3.5 s, 100 um 5.0 s [L7].

### Strong-X (opaque grey)

- (a) No number on the product page or TDS ("Low shrinkage") [L8][L14]. Chart: about 0.75 % + 0.70 % = 1.45 % linear, the highest of the range [L2]; Liqcreate's own article calls it "a bit higher" [L3].
- (b) HDT-B 66 C (30 min cure) / 73 C (120 min), Shore 87D / 90D, elongation 4-8 % / 3-6 %, flexural modulus 3.1-3.5 GPa, Tg 128 C [L8]. Viscosity: **550 cps** on the product page [L8] but **300 cps** in the TDS V4 June 2021 [L14]; the two disagree.
- (c) None opened. A reseller is said to cite a TU Freiberg study in which Strong-X had the lowest warpage of four resins; that page returned 403, so this is unverified and not used.
- (d) 1 kg EUR 159.95, 250 g 57.95; in stock [L8].
- (e) Yes. M7 Pro 50 um 4.5 s (base 50 s), 100 um 6.0 s [L6]; Saturn 4 Ultra 12K 50 um 7.5 s, 100 um 9.0 s [L7].

### Composite-X (filled)

- (a) **LINEAR <0.1 % during printing, 0.5 % during UV curing, 0.1 % during thermal cure, "Internal method"** [L11][L14] (M). No volumetric figure.
- (b) HDT-B 77 C (UV) / 86 C (UV + thermal), Shore 93D / 94D, elongation 1 %, viscosity 1400 cps, flexural modulus 7.5-9.5 GPa, density 1.52 [L11].
- (c) None.
- (d) 1.5 kg EUR 169.95 (113.30/kg), 375 g 60.95; in stock [L11].
- (e) M7 Pro: 100 um 7.0 s only [L6]. Saturn 4 Ultra: the settings page points to a separate article, not opened [L7].

### Tough-X (not rigid: Shore 60D, HDT 41 C)

- (a) Chart only: about 0.05 % + 0.15 % linear [L2]. Nothing on product page or TDS [L9][L14].
- (b) HDT-B 41 C, Shore 60D, elongation 100-150 %, viscosity 900 cps [L9].
- (c) None.
- (d) 1 kg EUR 139.95; in stock [L9].
- (e) Yes, with the note "requires heavy supports". M7 Pro 50 um 10.0 s; Saturn 4 Ultra 12K 50 um 11.0 s [L6][L7].

---

## 4. Loctite (Henkel)

### Loctite 3D 3843 HDT60 High Toughness

- (a) **Not quoted.** The word "shrink" does not occur in the Henkel TDS, version 2025/07/28 [H1]. D: liquid 1.07, solid 1.18 g/cm3 (ASTM D1475) gives about 9.3 % volumetric.
- (b) Black, post-processed: HDT 63 C at 0.455 MPa / 54 C at 1.82 MPa (ASTM D648), Shore 67D, elongation at break 43 +/- 10 %, viscosity 740-880 cP at 25 C [H1] (M).
- (c) None found.
- (d) filament2print (EU): 1 kg matte black EUR 180.00 ex VAT / 216.00 incl., 5 units for immediate shipping [H4] (S).
- (e) **No.** Neither printer is on Henkel's validation page. The TDS says it "is formulated to print optimally on industrial DLP printer" and its settings are given at 385 nm [H1]. Validated machines for 3843 include the Prusa SL1S Speed, Zortrax Inkspire 2 and Photocentric LC Opus (LCD machines by my classification; the page does not state process types) besides Asiga, ETEC, RapidShape, Stratasys Origin One and Formlabs Form 4. The desktop entries nearest to ours (Anycubic Photon M3 Premium 8K, Elegoo Saturn 2 8K, Creality Halot-One Pro) are for PRO410/PRO417/PRO476/PRO9274, not 3843 [H3]. https://www.loctiteam.com/printer-validation-settings

### Loctite 3D IND405 HDT50 High Elongation

- (a) **Not quoted** (TDS version 2025/03/27, marked DRAFT) [H2]. D: black 1.046 to 1.121 gives about 6.7 %; clear 1.050 to 1.134 gives about 7.4 % volumetric.
- (b) Black: HDT 52.8 C at 0.455 MPa, Shore 76D, elongation 101 +/- 11 %, viscosity 2,100-2,800 cP at 25 C. Clear: HDT 53 C, Shore 76D, elongation 96 %, viscosity 2,000-2,600 cP [H2] (M). That viscosity is four to twenty times the others here.
- (c) None found.
- (d) No EU listing opened; absent from the filament2print page [H4].
- (e) **No.** Validated on industrial DLP plus Photocentric LC Opus, Raise3D DF2/DF2+, Formlabs Form 4 [H3]. TDS: "formulated to print optimally on industrial DLP printer" [H2].

---

## 5. BASF / Forward AM Ultracur3D

### RG 35

- (a) **Not quoted.** "High accuracy and low shrinkage" without a number [B4]; the word is absent from the TDS V4.0 [B1]. D: liquid 1.12 (ASTM D4052), printed 1.2 (ASTM D792) gives about 6.7 % volumetric.
- (b) HDT 83 C at 0.45 MPa / 64 C at 1.82 MPa (ASTM D648), Shore 85D (87D in V3.0), elongation 6 %, viscosity 600 mPas at 30 C and 150 at 50 C [B1][B2]; 900 mPas at 25 C per the seller [B3] (M/S).
- (c) None found.
- (d) filament2print (EU): 5 kg natural EUR 404.00 ex VAT / 484.80 incl. (list 505 / 606), 80.80/kg ex VAT; 2 units for immediate shipping, more in 10-14 days; no 1 kg price shown [B3] (S).
- (e) **None found.** The seller lists SLA / LED-LCD / DLP at 385 and 405 nm but leaves every LCD setting blank and points to Forward AM's navigator [B3]. Forward AM links a "Printing Workflow Navigator" (https://forward-am.com/3d-printing-and-post-processing-settings-navigator/); its contents were not opened [B4].

### ST 45, RG 1100

Not researched beyond one line: ST 45 appears as a related product at filament2print at EUR 96.00 ex VAT / 115.20 incl., size not stated [B3]. No TDS opened for either.

---

## 6. Resione

Resione's rigid, accuracy-positioned resins are **M70** ("high-precision rigid resin", inorganic filler) and **K+ / K** ("extremely high dimensional and detail accuracy", functional parts). M68 is the white tough ABS-like. TH72 is a toughener: flexural modulus 5xx MPa, and the maker says thin, lightly supported models that print in rigid resins may fail in it [R1].

- (a) **Not quoted** for any. M70: "the shrinkage of the prints very low" from nano-filler, no number [R1] (M). D from the maker's densities (ASTM D4052 / D792): K+ 1.105 to 1.182 = 6.5 %; M70 1.145 to 1.233 = 7.1 %; M68 1.125 to 1.192 = 5.6 %; TH72 1.112 to 1.198 = 7.2 % volumetric.
- (b) [R1] (M); no HDT is listed for any of them:
  - K+: Shore 85D, elongation 25.70 %, viscosity 316 mPa.s, tensile modulus 1444 MPa
  - M70: Shore 90D, elongation 5 %, viscosity 816, flexural modulus 2170 MPa
  - M68: Shore 87D, elongation 19.16 %, viscosity 301, tensile modulus 1862 MPa
  - TH72: Shore 75D, elongation 29.35 %, viscosity 516, tensile modulus 541 MPa
- (c) None found. The store pages link reviewer videos and one written review; not opened.
- (d) Maker store (USD): K+ 49.00, M68 49.00, M70 47.00, TH72 35.00-37.00 per 1 kg, all `available: true` [R1]. EU seller filament2print: TH72 EUR 43.00 ex VAT / 51.60 incl., 0 units for immediate shipping, 7-10 days; K, K+, M68, M70 not sold there [R4] (S).
- (e) Saturn 4 Ultra 16K: **yes**, an Elegoo Satellite file "Saturn_4_Ultra_16K-RESIONE_resin_Print_settings.satres" (resins inside not listed on the page). M7 Pro: **no**. Also generic Chitubox V2 files "All resin except CL-TH" and a Google sheet of setting rules per resin, not per printer [R2][R3]. https://www.resione.com/pages/settings

---

## 7. Ameralabs

### TGM-7

- (a) **Not quoted.** TDS: "dimensionally accurate and stable ... do not crack or deform because of shrinkage", no number [A3]. D: liquid 1.105 (ISO 2811-1), solid 1.21 (ISO 1183-1) gives about 8.7 % volumetric.
- (b) HDT 58.3 C at 0.45 MPa (ISO 75), Shore 78D (ASTM D2240), strain at break 61.6 % (ISO 527-5A), viscosity 540 mPa.s (ISO 2555), flexural modulus 1.54 GPa (ISO 178) [A3][A1] (M). Specimens were printed on a DLP printer at 406.3 nm.
- (c) None found.
- (d) Maker shop (EU, Lithuania): 0.5 kg EUR 36, 1 kg 67, 5 kg 299 (59.80/kg); in stock; VAT basis not stated [A1].
- (e) **Yes, both.** Rows for the Anycubic Photon Mono M7 Pro and the Elegoo Saturn 4 Ultra 16K (also M7, M7 Max, Saturn 4, Saturn 4 Ultra) at 30/50/100 um, for Grey, Clear and the colours [A5]. Examples: M7 Pro Grey 50 um 1.3 s, bottom 60 s; Saturn 4 Ultra 16K Grey 50 um 2.0 s, bottom 40 s. Every row carries shrinkage compensation 100.5 % and tolerance compensation -0.02 mm. https://ameralabs.com/3d-printing-settings/?resin=TGM-7

### AMD-3

- (a) **Not quoted.** "LOW SHRINKAGE. Printed models do not crack or deform because of shrinkage" and "low warping", no number [A4][A2]. D: 1.119 to 1.243 gives about 10.0 % volumetric.
- (b) HDT 128.42 C (ISO 75), Shore 85D, strain at break 3.3 %, viscosity 390 mPa.s, flexural modulus 2.74 GPa, water absorption 0.392 % [A4] (M).
- (c) None found.
- (d) Maker shop: 0.5 kg EUR 34, 1 kg 58, 5 kg 262 (52.40/kg); black and grey; in stock [A2].
- (e) **Yes, both.** M7 Pro Grey 50 um 2.0 s / Black 1.4 s, bottom 60 s; Saturn 4 Ultra 16K Grey 50 um 2.1 s / Black 1.7 s [A5].

The 100.5 % / -0.02 mm compensation is the same on 587 of 608 AMD-3 rows and 885 of 917 TGM-7 rows across all printers. It is a house default, not a per-resin or per-printer measurement [A5].

---

## 8. Elegoo, Sunlu, eSun

### Elegoo ABS-Like 3.0 / 3.0+

- (a) **Not quoted.** "lower volume shrinkage" (3.0) and "ultra-low shrinkage" (3.0+), no number [E1] (M).
- (b) No numbers in the store text: viscosity "25-47 % lower than ABS-like 1.0 and 2.0" (3.0); "25 % viscosity reduction compared to 3.0" (3.0+) [E1]. No TDS found.
- (c) None found.
- (d) Elegoo EU store (EUR): ABS-Like V3.0 1 kg 18.99, 2 kg 34.99; V3.0+ 1 kg 17.99, 2 kg 34.99, 5 kg 79.99 (16.00/kg); V3.0 Pro 1 kg 20.99; most colours in stock [E1].
- (e) Not found in this run. A search for an official Saturn 4 Ultra 16K table returned none; Elegoo's own slicer profiles were not opened. M7 Pro: not found.

### Sunlu ABS-Like

- (a) **VOLUMETRIC 6-8 %**, no test standard named [U1] (M). The PDF carries a template placeholder ("XXX company name" in Chinese) in its header.
- (b) HDT 50 C (ISO 75 at 0.45 MPa), Shore 75-80D, elongation 20 % (ISO 527), viscosity 200-400 mPa.s at 25 C, Tg 44 C, CTE 95e-6/K, densities 1.04-1.14 liquid and 1.16-1.22 solid [U1].
- (c) None found.
- (d) No EU price opened (EU store hostnames did not resolve).
- (e) Generic ranges only, in the TDS: monochrome 1.5-4 s per layer, 10-60 s bottom [U1]. No printer-specific profile found.

### eSun Hard-Tough (eResin)

- (a) **Not quoted** (TDS V4.0, Nov 2021) [N1].
- (b) HDT "N/A", Shore 75-81D, elongation 35-52 %, viscosity 200-300 mPa.s, tensile 30-60 MPa [N1] (M; wide ranges).
- (c) None found.
- (d) 3DJake: "Sold out", "Our shop no longer sells this product" [N2]. No other EU listing opened.
- (e) None. The TDS setting table marks the monochrome-LCD class (Anycubic Mono X, Elegoo Saturn, Phrozen Sonic Mini) **"Not recommended"** for exposure, bottom exposure and lift speed [N1].

---

## 9. Formlabs resins on open printers

- Practical? Only narrowly. Formlabs publishes validated third-party settings for **General Purpose V5 and Tough 2000 V1.1** on three printers: Elegoo Mars 4, Phrozen Sonic Mighty 8K, Anycubic Photon M2 (built into Chitubox and Lychee). Neither the M7 Pro nor the Saturn 4 Ultra/16K is listed. Formlabs sends users of other printers to the printer maker for support and says its resins "perform most reliably" on the Form 4 [F1] (M).
- Quoted accuracy: none dimensional. The only numeric claim is "All final properties match the values stated on the TDS within +/- 20%" [F1].
- (c) P: Ling et al., Polymers 2025, doi 10.3390/polym17050610 [X1]. Formlabs "Grey resin" was one of eight commercial model resins printed as full-arch dental models on an Asiga Pro 4K UV385 (DLP, 75 um layers). Across the eight: volumetric shrinkage 7.66-11.2 % (AcuVol video imaging); mean 3D deviation from CAD 14.03-41.14 um from day 0 to four weeks, all below 50 um; Pearson R = 0.7485 between volumetric shrinkage and deviation. The per-resin values are in figures only, so no number can be attributed to the Formlabs resin. DLP at 385 nm, not LCD.
- Price, EU stock: not opened.

---

## Sources

| id | URL | tag | what it gives |
|---|---|---|---|
| S2 | https://siraya.tech/products.json?limit=250 (and /meta.json: currency USD) | M | Variants, prices (USD), availability incl. EU-warehouse variants, product text |
| S3 | https://siraya.tech/pages/tds | M | Index of TDS pages |
| S4 | https://siraya.tech/pages/blu-tough-resin-tds-for-regular-blu | M | Blu properties; no shrinkage |
| S5 | https://siraya.tech/pages/abs-like-fast-resin-tds-for-basic-fast | M | Fast properties; no shrinkage |
| S6 | https://siraya.tech/pages/build-resin-tds | M | Build properties; "ultra-low shrinkage", no number |
| S7 | https://siraya.tech/pages/high-temperature-resistant-sculpt-ultra-white-tds | M | Sculpt Ultra properties; no shrinkage |
| S8 | https://siraya.tech/pages/print-settings-download | M | Profile files incl. M7 Pro, Saturn 4 Ultra 12K/16K |
| S9 | https://web.archive.org/web/20260612090351/https://www.avnet.com/americas/resources/article/are-consumer-msla-resin-3d-printers-good-for-prototyping-enclosures/ | R | Enclosure test with Blu and Build: +/-0.05 mm apart from warp; every part flawed |
| P1 | https://phrozen3d.com/products/tr250lv-high-temp-resin | M | TR250LV and TR300 properties |
| P2 | https://eu.phrozen3d.com/products.json?limit=250 (and /meta.json: currency EUR) | M | EUR prices, availability, spec text for TR250LV, TR300, Onyx Rigid Pro410 |
| P3 | https://phrozen3d.com/products/onyx-rigid-pro410 | M | Marketing text only |
| P4 | https://info.phrozen3d.com/pages/resin-elegoo-saturn-4-ultra-16k | M | Profile page exists; rows script-loaded, unreadable |
| P5 | https://www.3djake.com/phrozen | S | TR250LV EUR 44.99, TR300 EUR 69.99, delivery dates |
| L1 | https://liqcreate.com/supportarticles/3d-resin-shrinkage-compensation-database | M | Index of per-printer compensation articles |
| L2 | https://www.liqcreate.com/wp-content/uploads/2021/08/shrinkage-of-different-3d-resins.png | M | Linear shrinkage chart (image, read by eye) |
| L3 | https://www.liqcreate.com/supportarticles/linear-shrinkage-of-3d-printing-resins/ | M | Measurement method; 0.8-1.1 % typical; ranking |
| L4 | https://www.liqcreate.com/supportarticles/accurate-dental-model-anycubic-m7-pro-resin/ plus images .../2024/12/Anycubic-Photon-Mono-M7-Pro-PM-scaling.jpg and ...-DMP-G-scaling.jpg | M | M7 Pro scaling values; "upto 0,2mm" |
| L5 | https://www.liqcreate.com/supportarticles/elegoo-saturn4-ultra-dental-model/ plus images .../2024/08/Elegoo-Saturn-4-Ultra-PM-accuracy-shrinkage.jpg and .../2024/10/Elegoo-Saturn-4-Ultra-SX.jpg | M | Saturn 4 Ultra (12K) scaling values |
| L6 | https://liqcreate.com/?p=19716 | M | M7 Pro exposure table |
| L7 | https://www.liqcreate.com/supportarticles/elegoo-saturn4-ultra-resin/ | M | Saturn 4 Ultra (12K) exposure table |
| L8 | https://www.liqcreate.com/product/strong-x/ | M | Properties, price, stock |
| L9 | https://www.liqcreate.com/product/tough-x/ | M | Properties, price, stock |
| L10 | https://www.liqcreate.com/product/premium-model/ | M | Linear shrinkage in text, properties, price |
| L11 | https://www.liqcreate.com/product/composite-x/ | M | Linear shrinkage in text, properties, price |
| L12 | https://www.liqcreate.com/product/premium-black/ | M | Price, stock |
| L13 | https://www.liqcreate.com/supportarticles/liqcreate-resin-technical-data-sheets-tds/ | M | TDS PDF links |
| L14 | https://www.liqcreate.com/downloads/tds/ (Strong-X V4 June 2021, Tough-X V1, Premium Black V2, Composite-X V1 PDFs) | M | TDS values |
| H1 | https://dm.henkel-dam.com/is/content/henkel/Loctite-3D-3843-HDT60-High-Tough | M | 3843 TDS 2025/07/28: no shrinkage; properties; densities |
| H2 | https://dm.henkel-dam.com/is/content/henkel/Loctite-3D-IND405-HDT50-High-Elongation | M | IND405 TDS 2025/03/27 (draft) |
| H3 | https://www.loctiteam.com/printer-validation-settings | M | Validated printers per resin |
| H4 | https://filament2print.com/en/engineering/2221-3843hdt60-hightoughness-resin-loctite3d.html | S | 3843 EUR price and stock |
| B1 | https://info.sculpteo.com/hubfs/Material%20documentation/Ultracur%20RG35/Ultracur3D-RG35_V-4.0.pdf | M | RG 35 TDS V4.0 |
| B2 | https://cdn.shopify.com/s/files/1/0264/8791/4555/files/Ultracur3D_RG_35_V3.0.pdf | M | RG 35 TDS V3.0 |
| B3 | https://filament2print.com/gb/engineering/1166-rigid-basf-ultracur3d.html | S | RG 35 price, stock, technologies; LCD settings blank |
| B4 | https://forward-am.com/?p=892 | M | RG 35 page; navigator link |
| R1 | https://www.resione.com/products.json?limit=250 (and /meta.json: currency USD) | M | Properties, densities, prices, availability |
| R2 | https://www.resione.com/pages/settings | M | Settings files incl. Saturn 4 Ultra 16K |
| R3 | https://docs.google.com/spreadsheets/d/1hMbbtbjoZooC9R1g0jIkHIcAjbFNQ7aBoUiSoqjDvxs (CSV export) | M | Setting rules per resin, not per printer |
| R4 | https://filament2print.com/en/jewellery-modelling/4388-resin-th72-resione.html | S | TH72 EUR price, stock |
| A1 | https://ameralabs.com/shop/tgm-7/ | M | Properties, prices, stock |
| A2 | https://ameralabs.com/shop/amd-3-led/ | M | Claims, prices, stock |
| A3 | https://ameralabs.com/docs/datasheets/TGM-7-TDS.pdf | M | TGM-7 TDS |
| A4 | https://ameralabs.com/docs/datasheets/AMD-3-TDS.pdf | M | AMD-3 TDS |
| A5 | https://ameralabs.com/wp-content/uploads/3d-printing-settings/settings.csv (data behind https://ameralabs.com/3d-printing-settings/) | M | Per-printer settings incl. M7 Pro, Saturn 4 Ultra 16K |
| E1 | https://eu.elegoo.com/products.json?limit=250 and &page=2 (and /meta.json: currency EUR) | M | ABS-Like 3.0 / 3.0+ prices, stock, text |
| U1 | https://cdn.shopify.com/s/files/1/0152/6507/1190/files/SUNLU_ABS-Like_UV_Resin_Data_Sheet.pdf | M | Volumetric 6-8 %, properties |
| N1 | https://3d.nice-cdn.com/upload/file/eSUN_Hard-Tough-Resin_TDS_V4.0.pdf | M | eSun TDS V4.0 |
| N2 | https://www.3djake.com/esun/hard-tough-resin-white | S | Sold out, delisted |
| F1 | https://formlabs.com/eu/materials/formlabs-resin-print-settings | M | Third-party printer support, +/-20 % claim |
| X1 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11902753/fullTextXML (Polymers 2025, doi 10.3390/polym17050610) | P | Eight commercial model resins incl. Formlabs Grey: shrinkage and accuracy ranges |


## Could not open (not used)

| What | Result | Consequence |
|---|---|---|
| Siraya product pages (guessed URLs) and https://siraya.tech/products/...js with a EUR market cookie | 404, then 429 "local_rate_limited" | No EUR price for Siraya; store JSON (USD) used |
| eu.siraya.tech, eu.sunlu.com, eu.store.sunlu.com | host does not resolve | No Sunlu EU price |
| https://www.3djake.com/siraya-tech, /ameralabs | 404 | No 3DJake price for Siraya |
| https://www.3djake.com/search?keyword=siraya%20tech%20build | opened; no Siraya rows in the 36 of 89 results shown | Same |
| https://phrozen3d.com/products/phrozen-tr300-ultra-high-temp-resin | 404 (guessed URL) | TR300 taken from P1, P2 |
| https://eu.phrozen3d.com/products/tr250lv-high-temp-resin (HTML) | 429 | Store JSON used |
| Phrozen profile rows for the Saturn 4 Ultra 16K | script-rendered | Cannot say whether TR250LV/TR300/Pro410 have rows |
| https://beyond3d.co.il/en/product/liqcreate-strong-x/ | 403 | TU Freiberg warp claim for Strong-X unverified |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC11902753/ | reCAPTCHA | Read through Europe PMC instead |
| https://www.avnet.com/americas/resources/article/... | 400 (WAF) | Read through the Wayback Machine instead |
| https://polyalkemi.no/.../eSUN_Hard-Tough-Resin_TDS_V4.0.pdf; esun3d.com/uploads guesses; esun3dstore.com | 404 | TDS read from 3DJake's CDN |
| https://creator.formlabs.com/pages/print-settings | empty template page | No Creator-series data |
| https://ameralabs.com/3d-printing-settings/ through the page reader | script-rendered | CSV behind it used |

## Not checked

- Blu Lava TDS; Ultracur3D ST 45 and RG 1100 TDS; Forward AM navigator contents.
- EU prices for Loctite IND405, Sunlu ABS-Like, Formlabs resins; Amazon.de, iGo3D, 3DPrima for any resin.
- Elegoo's own slicer profiles for ABS-Like 3.0 on the Saturn 4 Ultra 16K.
- Liqcreate Saturn 4 Ultra 16K page; Composite-X settings article for the Saturn 4 Ultra.
- Contents of the Siraya and Resione profile files (which resins are inside).
- Reviewer videos and the written review linked from Resione's store pages.
