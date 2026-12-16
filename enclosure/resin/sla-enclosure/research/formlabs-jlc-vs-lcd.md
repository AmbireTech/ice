# Why a two-part case prints right on Formlabs and at JLC3DP, and distorted on desktop LCD printers

> Owner, 2026-12-16, after this was written: the long edges of the prints are straight (a bend only at the very
> end, before the 90 degree corners), and the Formlabs print was in Clear resin. The reading of the caliper table
> as long walls bowing (beam formula) is therefore contradicted; the Formlabs figures below are for Grey. See SKILL.md.

Research run 2026-12-16. Every source cited was opened in this run (source table at the end; tags
M = manufacturer or vendor claim, P = peer-reviewed or measured study, U = user report, R = reviewer test).
"Uniform" = an error a scale factor or offset removes. "Non-uniform" = a shape change that no scale removes.

## 0. What the owner's numbers already say (my arithmetic, not a source)

Deviation from the model (53.8 wide, 92.8 long), mm:

| Printer | Half | W1 | W2 | W3 | L1 | L2 | L3 | spread W | spread L |
|---|---|---|---|---|---|---|---|---|---|
| Anycubic | back | -0.9 | -0.8 | +0.1 | 0.0 | 0.0 | -0.2 | 1.0 | 0.2 |
| Anycubic | front | -0.7 | -0.9 | 0.0 | +0.6 | +0.8 | +0.4 | 0.9 | 0.4 |
| Elegoo | back | -0.6 | +0.1 | +0.2 | +0.1 | -0.7 | -1.3 | 0.8 | 1.4 |
| Elegoo | front | +0.1 | +0.2 | -0.2 | +0.1 | +0.1 | +0.1 | 0.4 | 0.0 |

- The error is non-uniform: width changes by up to 1.0 mm (1.9 %) along one part, length by up to 1.4 mm (1.5 %)
  across one part. No scale factor fixes that.
- One of the four parts (Elegoo, front) is within +-0.2 mm everywhere. Same resin, printer class, settings,
  wash and cure produced one good part, so this resin on an LCD printer can hit size; what fails is not the
  average shrinkage.
- Anycubic states 3.9-4.9 % volume shrinkage for this resin [S39]. With Sl = 1 - (1 - Sv)^(1/3) (formula as
  used in [S45]) that is 1.3-1.7 % linear if all of it were free, i.e. 0.7-0.9 mm on 53.8 mm. The 1.0 mm width
  spread inside one part is as large as the resin's entire free shrinkage, so the walls are bending, not just
  shrinking.
- Lever arm of a thin wall: a wall of thickness t that is strained differently on its two faces by d bends with
  curvature d/t; over a span L pinned at both ends the bow is d*L^2/(8t). For t = 2.6 mm, L = 92.8 mm, a face-to-face
  strain difference of only 0.1 % bows a long wall 0.4 mm (0.8 mm on the width, two walls). This is the beam
  model the post-cure distortion paper uses [S49]. It means the distortion scales linearly with how much the
  resin still shrinks after it has gelled, and with how unevenly that shrinkage is delivered.
- Where the parts are not distorted they tend to be oversize (+0.1 to +0.8 mm). A study on an Anycubic
  Photon M3 Premium with Anycubic ABS-Like Resin Pro 2.0 (the sibling of the resin used here), 0.05 mm layers,
  3 s exposure, measured 0.36-0.44 % in-plane linear shrinkage on flat coupons [S45], about half of the
  100.9 % in use. The scale factors may have been fitted to distorted dimensions. This is a uniform error
  on top of the distortion and it confuses the reading of it.

## 1. Resin chemistry and shrinkage

### JLC3DP's SLA resins
- JLC does not state the chemistry of any of its resins on the pages opened [S1-S7]. What it states:
  tolerance "+-0.2 mm (<100 mm), +-0.3 % (>100 mm)" (capability page, 9000HE, 9600) or "+-0.2 mm or within
  0.3 %" (8228, Black, LEDO 6060); layer 0.08-0.1 mm; max build 780 x 780 x 530 mm; a UV laser; "the build
  platform lowers by the set layer height" after each layer; parts are washed and UV post-cured; "large flat
  parts may warp" [S1-S6]. 8228 and Black are described as "high dimensional stability, low shrinkage"; no
  shrinkage number is given for any resin [S3, S5].
- LEDO 6060 is named as a DSM (Somos) resin [S6]; its data sheet (via Xometry) gives 380 cps at 30 C, Ec 12.3
  mJ/cm2, Dp 4.7 mil, no shrinkage figure [S8]. A 9400E data sheet of the same resin family as JLC's white
  resins gives 320 cps, Dp 0.12 mm, Ec 10.3 mJ/cm2, "excellent dimensional accuracy", no shrinkage figure [S9].
- Evidence that this class of resin is an epoxy/acrylate hybrid (inference for JLC, direct for the class):
  two Somos safety data sheets list "Epoxy 30-70 %, acrylates 1-30 %" and "multifunctional acrylate 25-50 % +
  10-25 %, epoxy 10-25 %" [S10, S11]; a resin maker states that the 355-365 nm laser machines use
  epoxy/acrylate resins from Somos and 3D Systems, which "can only be used on 355-365 nm printers and are not
  compatible on either 385 or 405 nm" [S12]; the Chemical Reviews survey says radical/cationic hybrids "have
  become standard ever since" the early 1990s, with a representative formulation of 53.7 wt % cycloaliphatic
  epoxide, 14.9 % epoxy diacrylate, 9 % tetra-acrylate, 9 % oxetane [S13].
- Not established: the actual composition or shrinkage of 9000R/9000HE, 8228, 8001, 9600, CBY, Black, JLC Black,
  Imagine Black, X Resin; which machines JLC runs.

### What the chemistry does to shrinkage (literature)
- Epoxides shrink "2-3 % volumetric", "significantly less" than acrylates, because the ring opens [S13].
  Acrylates: typical 6-13 % by volume, up to 20 %; cycloaliphatic epoxides 3-4 % [S14]. Individual
  methacrylates: bis-GMA 5 %, TEGDMA 12 % [S13]. Uniform or non-uniform: these are totals (uniform if free).
- The classic head-to-head, measured by 3D Systems on its own diagnostic parts [S15]:

  | | acrylate XB 5081-1 | urethane acrylate XB 5149 | epoxy XB 5170 |
  |---|---|---|---|
  | linear shrinkage | 0.7 % | 0.6 % | 0.06 % |
  | cantilever curl | 10 % | 10 % | 1 % |
  | flat slab distortion | 71 mil | 70 mil | 20 mil |
  | part accuracy, RMS error | 5.3 mil | 6.1 mil | 2.8 mil |
  | green flexural modulus | 620 MPa | 310 MPa | 1700 MPa |
  | green creep rate | 3.7 mil/log t | 11.5 mil/log t | 0.5 mil/log t |

  Linear shrinkage is the uniform part; curl, slab distortion and creep are the non-uniform part, and they
  fall by 3.5-20x with the epoxy. The urethane acrylate (the chemistry family of today's tough "ABS-like"
  consumer resins) has the lowest green modulus and the worst green creep of the three.
- Why low shrinkage distorts less: "polymerization shrinkage and associated stress cause particular problems
  in layer by layer fabrication where inhomogeneous stress results in curling"; pure fast monomers gave
  "catastrophic curl distortions due to rapid and inhomogeneous shrinkage"; in a hybrid the acrylate sets the
  shape quickly while the epoxy continues by "dark cure" with little shrinkage [S13]. Delaying gelation to
  higher conversion lowers residual stress and deformation [S47]. A green part has completed only about 65 %
  of its shrinkage, "retaining considerable potential for shrinkage during post-cure" [S16]; differing cure
  states inside a green part "cause a disproportional shrinkage resulting in internal stress, the reason for
  distortion" [S17]. Laser-built epoxy-hybrid parts hatched densely were "in advanced states of cure showing
  no post-cure shrinkage" [S17].
- Across nine methacrylate model resins on one DLP printer, volumetric shrinkage (7.28-11.2 %) correlated with
  the scan deviation, R = 0.75; but all deviations were under 50 um on a dental arch [S50]. That is a measured
  resin effect on accuracy with the process held constant, at a magnitude 20x below the owner's errors.

### Consumer "ABS-like" resin
- Anycubic ABS-Like Resin 2.0: volume shrinkage 3.9-4.9 %, viscosity 280 mPa.s, Young's modulus 1800-2200
  MPa, elongation 20-25 %, hardness 83-85 D; recommended exposure on the M7 Pro 2 s at 0.05 mm layers;
  post-cure 3-5 min at 18-30 C, 405 nm [S39]. Composition is not stated on the page; it is not established
  here whether it is an acrylate or urethane-acrylate. The owner prints 0.1 mm layers at 2.5 s, i.e. twice the
  layer for 25 % more time than the maker's 0.05 mm figure; the calibration study on the sibling resin settled
  on 3 s for 0.05 mm layers on a 7.8 mW/cm2 printer [S45]. Under-exposure is therefore possible and would
  lower green conversion and green stiffness (my inference: Anycubic gives no 0.1 mm figure, and the M7 Pro's
  irradiance is not established here).
- Another consumer maker: its resins "have about 6 % shrinkage per volume (1.5-2 % per axis) when fully cured";
  its filled resin about 2.5 % [S59].

### Formlabs
- Formlabs Grey is a urethane dimethacrylate plus methacrylate monomers [S50], and sits in a group of
  commercial resins measured at 7.66-11.2 % volume shrinkage [S50] (the per-resin value is in a figure I could
  not read). So Formlabs reaches its accuracy with a resin that shrinks as much as, or more than, the consumer
  resin claims to. Low-shrink chemistry is therefore not what makes the Formlabs prints right.
- Formlabs' own accuracy data:
  - Form 3, Grey V4, four printers, 160 prints, CMM, washed 2 x 10 min in used IPA, cured 30 min at 60 C:
    mean deviation and standard deviation 50 mm: 0.00 / 0.07; 60 mm: +0.03 / 0.04; 90 mm: -0.01 / 0.07;
    100 mm: -0.05 / 0.09; 130 mm: -0.1 / 0.1 mm [S18]. The report warns that "degrees of freedom that cause
    distortions and anisotropic shrinking" can dominate, depending on geometry.
  - Form 4, Grey V5, 100 um layers, three printers, post-cured 5 min at room temperature: +-0.15 % (min +-0.02
    mm) for 1-30 mm, +-0.2 % (min +-0.06) for 31-80 mm, +-0.3 % (min +-0.15) for 81-150 mm; minimum clearance
    between mating parts 0.4 mm [S20, S21]. On this case that is +-0.11 mm on the width and +-0.28 mm on the
    length: even the good processes only promise about what a snap fit needs.
  - "Post-curing causes shrinkage ... PreForm automatically compensates for this shrinkage"; "materials with a
    high green modulus" allow thin parts to be printed precisely [S19]. "Stiffer resins tend to hold their
    shape better during printing" [S29].

## 2. Process differences

| Aspect | JLC industrial SLA | Formlabs | The two desktop LCD printers |
|---|---|---|---|
| Light | UV laser [S1]; this class is 355-365 nm [S12] | Form 3: laser, 85 um spot, one calibrated optics unit [S18, S22, S27]. Form 4: 60 LEDs, lens array, 50 um LCD, 16 mW/cm2, "pre-tuned anti-aliasing" [S21, S23] | LCD. M7 Pro: COB + Fresnel, ">=90 % light uniformity", beam <=3 deg [S40]. Saturn 4 Ultra 16K: no uniformity figure found |
| Build direction, peel | Platform lowers into the vat: free surface, no peel [S1, S48]. Top-down parts "often printed flat"; scale up "without a big loss in accuracy" [S35] | Bottom-up. Form 3: flexible tank, "up to a ten times reduction in peel forces compared to the Form 2" [S27]. Form 4: flexible film, release texture, Z force sensor [S21, S23] | Bottom-up. Saturn: tilt release, PFA film [S43, S44]. M7 Pro: lift peel (owner: nFEP) |
| Resin temperature | not stated | Form 3 about 35 C (heated air); Form 4 25-45 C by material, heaters under the tank, IR sensor [S21, S25] | M7 Pro holds 25 C [S41]; Saturn 30 C [S43, S44]. Both are heated, so "unheated vat" does not apply to these two |
| Exposure and scale | operator's | per-resin validated settings; shrink compensation built in; X/Y/Z correction factors and an XY offset available [S19, S22, S26] | user's own: 2.5 s, 100.9 / 100.5 % |
| Layer | 0.08-0.1 mm [S1] | 25-200 um; accuracy tests at 100 um [S20, S21] | 0.1 mm. Not a difference |
| Post-cure | "UV post-cured" [S1]; densely hatched laser parts can leave nothing to shrink [S17] | Form Cure: turntable, light from all sides, heat. V4 30 min 60 C; V5 5 min no heat (15 min 60 C optional); Tough 2000 and 1500 60 min 70 C; Rigid 4000 15 min 80 C; Rigid 10K 60 min 70 C [S28, S31] | about 4 min, unheated station; maker says 3-5 min at 18-30 C [S39] |
| Orientation | unknown for this order; flat is usual top-down [S35] | unknown for this order; guidance is 45 deg, gradual change of cross-section, dense even supports [S30] | on end, length along Z, on supports |

Notes on single rows:
- Peel force is real and measurable: 0.7-2.4 N on small test areas rising with speed, 2 to 20 N over a build
  with an ordinary constrained surface [S48]. "The pulling force during the peeling process can cause the soft
  print to bend", accumulating with layers and worse on taller parts [S36]; "the forces applied to the part
  during the peeling step might cause the print to fail" [S35]. No source measures the resulting dimensional
  error on a part like this one.
- Light uniformity: on an Anycubic Photon M3 Premium (nominal 7.8 mW/cm2, quoted 90 % uniformity) the measured
  standard deviation was 0.26 mW/cm2, cut to 0.17 by a grey-scale mask; scale plus offset then took the
  internal-dimension error from 0.159 to 0.017 mm [S45]. NIST found position-dependent irradiance, spectrum
  and divergence on an LCD engine "significant enough to affect part fidelity" (abstract only; no numbers) [S46].
  Formlabs says resin and optics variation "can cause up to hundreds of micrometers of deviation" [S22].
  These are 0.05-0.2 mm effects, mostly uniform (offset or bleed), not 1 mm bends.
- Temperature: printing a methacrylate mixture at 25, 40, 55 C raised green conversion from 36 % to 36 % to 57 %
  and green strength with it; shrinkage on the platform increased with temperature (uniform, "can be
  compensated for by scaling"), warpage on release was lower at 55 C but higher at 40 C than at 25 C, and
  7-day stability improved with temperature [S47]. Cure depth with pigment rose about 10 % from 25 to 40 C
  [S47]. So heat helps only when it buys enough conversion and stiffness, and it is resin-specific.
- Post-cure: a model that couples cure kinetics to beam bending reproduces the bending of thin printed strips
  lit from one side; it depends on print parameters, post-cure intensity and thickness [S49, abstract only].
  Longer post-cure gave larger immediate dimensional change, shorter post-cure gave larger change over 28 days
  of ageing, on printed denture bases cured on their supports [S52]. Post-cure light intensity made no
  significant difference to accuracy on a small bridge (all within 100 um) [S53]. "A poorly chosen post-curing
  time can also lead to deformation ... due to the shrinkage caused by the resin crosslinking" [S54]. Heavy or
  soft parts sag in a cure chamber, more with long cycles [S30]. Users report walls and thin parts bending in
  the cure box and advise curing on supports, on a turntable, with little heat [S34]; a vendor says uneven UV
  on small features gives "uneven curing and then bowing" [S37].

## 3. Desktop-LCD-specific mechanisms for size that varies along the build and between tray and frame

| Mechanism | Evidence | Uniform or not | Test that isolates it |
|---|---|---|---|
| a. Shrinkage of each new layer pulling on a soft green part: "H-bar shrinkage" across spans, edge curl; "boxy or C-shaped parts" are named as prone | Formlabs describes it for its own printers and fixes it by orientation at 45 deg and a gradual change of cross-section [S30]; stress released on cure [S38]; Pang's curl and slab numbers [S15] | non-uniform | Measure the green part on the plate, then off supports. Reprint at 45 deg |
| b. Green creep and sag of a tall part on supports | green creep 3.7-11.5 mil/log t for acrylates vs 0.5 for epoxy [S15]; "large spans between touchpoints" let print forces deform the part ("bat-winging") [S30]; unsupported areas droop, worse on taller parts [S36] | non-uniform | Measure the same stations at 0, 1, 24 h in the green state, kept dark; reprint with denser, even supports |
| c. Peel force bending the part each layer | [S48, S36, S35, S27]; no dimensional data for thin on-end parts. On end the cross-section is small, which lowers the force; height raises the leverage | non-uniform | Same file with slower lift or longer rest; on the Saturn compare with the Anycubic (tilt vs lift): the owner's data show distortion on both |
| d. Uneven or incomplete post-cure of an under-converted part: one face cures and shrinks first, the wall bends. A tray's floor shades its inside faces, a frame is lit from both sides | [S49, S52, S54, S16, S34, S37] | non-uniform | Measure before and after cure. Cure one half on its supports, rotated, light from both sides, in several short doses |
| e. Vat temperature drift during a long print | mechanism: [S47]; consumer heater control is coarse on another Anycubic model (heater on below 20 C, off above 30 C, sensor near the vat) [S42]; exotherm exists [S60]. No measurement of drift or of its dimensional effect on these printers | would give a gradient along Z | Log vat temperature through a print; print in a warmed enclosure |
| f. LCD light non-uniformity across the plate | [S45, S46]; 0.05-0.2 mm scale | mostly uniform per position | Print the same half at two plate positions; a grid of test squares |
| g. Over-exposure bleed | outer dimensions grow and holes shrink with exposure time; fixed by offset after scale [S45] | uniform offset | Exposure ladder with a hole-and-post coupon |
| h. Resin settling | nothing found | - | Stir before the print; compare |
| i. Wash: IPA uptake, warm IPA, dirty IPA | thin (<2 mm) parts warp in IPA above 30 C; parts deform after more than 60 min in IPA when not fully cured [S56]; accuracy degrades at 20-30 wt % resin in the IPA, by tens of um [S55]. Formlabs' accuracy report used 2 x 10 min in used IPA [S18] | non-uniform if it happens | Measure before and after the wash and again when dry |
| j. Residual liquid resin curing on the surface | qualitative only [S31] | local | Inspect; second clean rinse |
| k. Wrong scale factors | [S45] and section 0 | uniform | Refit scale and offset on a flat coupon, not on the case |

What the tray-versus-frame and along-the-build pattern points to: a, b and d each predict it (a tray has a
floor that restrains one edge of each wall and shades the inside in the cure; a frame has free long beams).
c, e predict a gradient along Z but not a tray/frame difference. f, g, k cannot produce it.

## 4. What transfers to the desktop printers

| Option | Exists? | Evidence that it closes the gap |
|---|---|---|
| JLC's resin chemistry (355 nm epoxy/acrylate hybrid) | No. Those resins work only at 355-365 nm, and LCD panels absorb light below 400 nm and degrade [S12]. I found no commercial epoxy-hybrid resin for 405 nm LCD printers (search results pointed only to research formulations, not opened) | none |
| Top-down, no peel | No | - |
| Formlabs resin on an LCD printer | Yes: General Purpose V5 and Tough 2000 V1.1, settings validated on Elegoo Mars 4, Phrozen Sonic Mighty 8K, Anycubic Photon M2 (not these two printers), in Chitubox and Lychee [S32] | Formlabs promises only that properties match the data sheet "within +/- 20 %", closer with a light-and-heat cure unit; says results "can't match" the Form 4; no dimensional claim [S32]. No test found |
| Loctite engineering resins | Yes: validated on Anycubic Photon M3 Premium 8K, Elegoo Saturn 2 8K, Phrozen and others (not these two printers) [S58] | page makes no accuracy statement. No test found |
| Lower-shrink or filled LCD resin | Yes: e.g. about 2.5 % volume for a filled resin vs about 6 % typical [S59]; Liqcreate publishes shrinkage-compensation settings per resin and printer [S57] | shrinkage correlates with accuracy on one printer, R = 0.75, at the 10-40 um level [S50]. Nothing at the 1 mm distortion level. Note the current resin already claims 3.9-4.9 % |
| Stiffer (higher green modulus) resin | Yes (rigid rather than tough/ABS-like grades) | Formlabs: stiffer resins hold shape better [S29, S19]; less stiff resins warp more [S36]; green modulus and creep in [S15]. No controlled LCD test found |
| Vat heating | Already on both printers (25 C, 30 C) [S41, S43] | resin-specific and non-monotonic [S47] |
| Heated post-cure | consumer heated stations exist (not researched here); Form Cure settings are per resin [S28] | for accuracy: none found. Formlabs' own Form 4 accuracy figures were made with 5 min at room temperature [S20]; heat softens and sags parts [S30]. Heat is for properties |
| Even, staged post-cure on supports | Free | user reports and vendor advice only [S34, S37]; mechanism in [S49] |
| Orientation and supports the Formlabs way (45 deg, gradual cross-section, dense even supports) | Free | Formlabs' own remedy for the same defects on its printers [S30]; flat orientation is usual in top-down bureaus [S35] |
| Calibration: uniformity mask, exposure ladder, scale then offset | Free | 0.159 to 0.017 mm on an Anycubic LCD printer [S45]. Removes uniform errors only |

## 5. Ranked explanations

Ranking is by strength of evidence for the mechanism together with fit to the owner's pattern. No source
tests this geometry; nothing below is proven for this case. The good prints differ from the bad ones in every
item at once, so the ranking cannot be confirmed from the existing prints.

1. **How much the part still shrinks after it has gelled, and how stiff it is while it does** (resin chemistry
   and green cure state). Strongest literature: epoxy hybrids 0.06 % vs 0.6-0.7 % linear, curl 1 % vs 10 %,
   green modulus 1700 vs 310-620 MPa, green creep 0.5 vs 3.7-11.5 [S15]; 2-3 % vs 6-13 % volume [S13, S14];
   35 % of shrinkage left for post-cure in a green acrylate [S16]; none left in a densely hatched laser part
   [S17]. Explains JLC. Does not by itself explain Formlabs, whose resin is a methacrylate in the 7.7-11.2 %
   group [S50]. Test: same printer, file, supports, wash and cure; change only the resin.
2. **Post-cure delivering the remaining shrinkage unevenly to a soft part** (4 min, unheated, light not even,
   tray floor shading the inside). Mechanism modelled and measured on thin strips [S49]; post-cure time changes
   dimensions [S52, S54]; user and vendor reports [S34, S37]. Fits the tray/frame difference. Test: measure
   before and after cure; cure on supports, rotated, in short doses.
3. **Orientation and supports: on end, tall, on supports** (layer-by-layer shrinkage pulling across a boxy or
   C-shaped section, green creep, sag). Formlabs documents these defects and their orientation fix for its own
   machines [S30]; taller parts worse [S36]. Fits the variation along the build. Test: measure the green part;
   reprint at 45 deg with dense even supports.
4. **Peel forces on a bottom-up LCD printer versus none (JLC) or reduced (Formlabs)**. Forces measured [S48],
   10x reduction claimed [S27], bending described [S36]. Plausible but unsupported for a thin part on end; the
   tilt-release printer distorted too.
5. **Under-exposure and uncalibrated compensation versus validated settings**. Supported at the 0.05-0.2 mm
   level [S45, S22]; it is also a route into 1 (lower green conversion). Scale factors probably too high (section 0).
6. **Light non-uniformity** [S45, S46]: real, 0.05-0.2 mm, cannot make a 1 mm bend.
7. **Vat temperature**: the premise fails for these two printers (both heated); drift is plausible but unsupported.
8. **Wash (IPA)**: supported only for long, warm or dirty washes [S56, S55]; unsupported as the main cause.
9. **Resin settling, residual resin**: plausible, no evidence found.

### Cheapest tests
- Free, and first: caliper the same six stations (i) on the plate before removal, (ii) off the plate on
  supports, (iii) after wash and dry, (iv) after cure, (v) a day later. It tells in which step the 1 mm appears
  (print: 3, 4, 5; wash: 8; cure: 2). It does not separate resin from process.
- Resin versus process, one print: on one of the LCD printers, same file, orientation, supports, wash and cure,
  with a resin from a "good" ecosystem (Formlabs General Purpose V5 or Tough 2000 V1.1 are sold with
  third-party settings [S32]). Distorted again means process; right means resin. This moves exactly one
  variable across. The settings are validated for other printers of the same class, so an exposure ladder is
  needed first.
- Process versus resin, the other way, free: the current resin, reoriented to 45 deg with dense even supports
  and cured on the supports, rotated, in short doses.

## 6. Could not establish
- Which Formlabs printer and resin, which JLC resin, and how either oriented and supported the part.
- Composition and shrinkage of JLC's resins (class inference only) and of Anycubic ABS-Like Resin 2.0.
- Which machines JLC runs. Top-down is inferred from JLC's "the build platform lowers" and the 780 mm build size.
- Any measurement of peel-induced or temperature-drift-induced dimensional error on a thin part printed on end.
- Any test showing that a Formlabs, Loctite or other third-party resin on a consumer LCD printer reaches
  Formlabs-printer accuracy, or that a heated post-cure improves accuracy.
- Light uniformity of the Saturn 4 Ultra 16K; the M7 Pro's irradiance; independent dimensional tests of either
  printer (the one review opened reports none [S44]).
- A commercial epoxy-hybrid resin for 405 nm LCD printers.
- Formlabs Form 3L / 4L specifics; BASF resins (not searched).

## 7. Sources opened in this run

| id | URL | tag | what it gives |
|---|---|---|---|
| S1 | https://jlc3dp.com/capabilities/3d-printing-service/stereolithography | M | UV laser, platform lowers, wash + UV post-cure, 0.08-0.1 mm, 780x780x530, +-0.2 mm / +-0.3 %, resin list, warp notes |
| S2 | https://jlc3dp.com/help/article/9000he-resin | M | 9000HE tolerance, properties, CTE 90-103e-6/C, Tg 61-68 C |
| S3 | https://jlc3dp.com/help/article/photosensitive-8228-resin | M | 8228: "low shrinkage", tolerance, properties |
| S4 | https://jlc3dp.com/help/article/photosensitive-9600-resin | M | 9600 tolerance, properties |
| S5 | https://jlc3dp.com/help/article/Black-Resin--Photosensitive-Resin | M | Black: "low shrinkage", tolerance |
| S6 | https://jlc3dp.com/help/article/Ledo-6060---Photosensitive-Resin | M | LEDO 6060 is a DSM resin; tolerance |
| S7 | https://jlc3dp.com/ | M | "tolerance down to +-0.2 mm", resin list, "1,300+" printers |
| S8 | https://xometry.asia/wp-content/uploads/2025/07/1773851486-Ledo-6060-SLA-Datasheet.pdf | M | Somos Ledo 6060 viscosity, Ec, Dp |
| S9 | https://xometry.asia/wp-content/uploads/2025/07/1773918825-9400E-SLA-Datasheet.pdf | M | 9400E viscosity, Dp, Ec |
| S10 | https://engineering.purdue.edu/Intranet/Groups/Schools/ECE/Admin/Safety/SDS/ECE00068_MSDS_Nanoform.pdf | M | Somos SDS: epoxy 30-70 %, acrylates 1-30 % |
| S11 | https://prototek.com/wp-content/uploads/2024/04/SDS-ProtoTherm-12120.pdf | M | Somos SDS: acrylates + epoxy 10-25 % |
| S12 | https://liqcreate.com/?p=9734 (and https://liqcreate.com/?p=11055) | M | 355-365 nm machines use epoxy/acrylate resins, incompatible with 385/405 nm; LCDs absorb <400 nm |
| S13 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5553103/fullTextXML (Ligon et al., Chem. Rev. 2017, 117, 10212) | P | epoxide 2-3 % vol; hybrids standard; curl from inhomogeneous shrinkage; dark cure; green strength |
| S14 | https://radtech.org/proceedings/2018/3D Printing Materials II/Plenderleith-Richard_The-benefits-of-cationic-and-cationic--free-radical-hybrid-curing-for-3D-applications.pdf | M | acrylates 6-13 % (up to 20 %), cycloaliphatic epoxides 3-4 % |
| S15 | https://utw10945.utweb.utexas.edu/Manuscripts/1993/1993-02-Pang.pdf (Pang, 3D Systems, SFF 1993) | P, vendor-authored | acrylate vs urethane acrylate vs epoxy table |
| S16 | https://utw10945.utweb.utexas.edu/Manuscripts/1993/1993-28-Chartoff.pdf | P | green resin at about 65 % of its shrinkage |
| S17 | https://abcm.org.br/anais/cobem/2003/html/pdf/COB03-1816.pdf (Salmoria et al., COBEM 2003) | P | Somos 7110: dense hatch, no post-cure shrinkage; green 50-80 % cure |
| S18 | https://wiki.bitraf.no/w/images/2/25/WP-EN-Form-3-Dimensional-Accuracy-Report.pdf (mirror of Formlabs' gated report) | M, measured | Form 3 deviations by size, wash and cure used |
| S19 | https://formlabs.com/blog/understanding-accuracy-precision-tolerance-in-3d-printing/ | M | tolerance bands; PreForm compensates post-cure shrinkage; green modulus |
| S20 | https://formlabs.com/jp/support/Design-specifications-for-3D-models-Form-4-generation/ | M | Form 4 tolerance table and test conditions; 0.4 mm clearance |
| S21 | https://formlabs.com/3d-printers/resin/tech-specs/ | M | Form 4 specs: 60 LEDs, 16 mW/cm2, 50 um, 25-45 C, film tank |
| S22 | https://formlabs.com/blog/resin-3d-printer-comparison-sla-vs-dlp/ | M | laser vs DLP vs MSLA; "hundreds of micrometers"; validated settings |
| S23 | https://formlabs.com/blog/technology-behind-form-4/ | M | backlight, LPU 4, release texture, film tank, heaters |
| S24 | https://formlabs.com/blog/introducing-form-4/ | M | settings tuned per material |
| S25 | https://formlabs.com/support/Maintaining-Resin-Temperature/ | M | heating method per printer; about 35 C target |
| S26 | https://formlabs.com/support/Improving-dimensional-accuracy-with-the-Print-Settings-Editor/ | M | X/Y/Z correction factors, outer boundary offset |
| S27 | https://formlabs.com/blog/benefits-of-lfs-3d-printing/ | M | "up to ten times" lower peel force than Form 2 |
| S28 | https://formlabs.com/support/Form-Cure-Time-and-Temperature-Settings/ | M | per-resin cure time and temperature |
| S29 | https://formlabs.com/support/Dimensional-inaccuracy-SLA/ | M | causes list; stiffer resins hold shape |
| S30 | https://formlabs.com/support/Best-practices-for-printing-with-Form-4-generation-printers/ | M | H-bar shrinkage, curling, bat-winging, sag in cure, 45 deg |
| S31 | https://formlabs.com/support/Using-Form-Cure/ | M | turntable, light from all sides, dry before cure |
| S32 | https://formlabs.com/materials/formlabs-resin-print-settings/ | M | Formlabs resins on third-party LCD printers, +-20 % |
| S33 | https://forum.formlabs.com/t/current-state-of-form-4-dimensional-accuracy-performance/46155 | U | Form 4 users: orientation and supports are what they tune |
| S34 | https://forum.formlabs.com/t/resin-bends-during-post-curing/13500 | U | bending in the cure box; cure on supports, turntable, low heat |
| S35 | https://www.hubs.com/knowledge-base/what-is-sla-3d-printing/ | M | top-down vs bottom-up, flat vs angled, +-0.5 % vs +-0.15 % |
| S36 | https://www.hubs.com/knowledge-base/dimensional-accuracy-3d-printed-parts/ | M | peel bends soft print, taller parts worse, less stiff resins warp |
| S37 | https://www.xometry.com/resources/3d-printing/how-to-avoid-out-of-spec-flatness-due-to-part-bowing-in-3d-printing/ | M | uneven UV cure gives bowing; turntable; 15-20 deg |
| S38 | https://learn.carbon3d.com/troubleshooting/warping-print-stress | M | print stress in large cross-sections released on cure |
| S39 | https://store.anycubic.com/products/abs-like-resin-2-0 | M | resin data, exposure, post-cure |
| S40 | https://store.anycubic.com/products/photon-mono-m7-pro | M | >=90 % uniformity, <=3 deg, heated vat |
| S41 | https://wiki.anycubic.com/en/resin-3d-printer/photon-mono-m7-pro | M | resin heating holds 25 C |
| S42 | https://wiki.anycubic.com/en/resin-3d-printer/anycubic-photon-p1/p1-series-resin-vat-heating-function-guide | M | another Anycubic model: heater on <20 C, off >30 C, 2-3 C swings |
| S43 | https://www.elegoo.com/products/saturn-4-ultra-16k-10inch-monochrome-lcd-resin-3d-printer | M | tilt release, tank heating 30 C |
| S44 | https://www.cnx-software.com/2025/02/22/elegoo-saturn-4-ultra-16k-review-a-resin-3d-printer-tested-with-mercury-plus-3-0/ | R | 30 C, PFA film; no dimensional measurement |
| S45 | https://mdpi-res.com/d_attachment/applsci/applsci-15-07412/article_deploy/applsci-15-07412.pdf (Turek et al., Appl. Sci. 2025, 15, 7412) | P | Anycubic M3 Premium + ABS-Like Resin Pro 2.0: uniformity map, bleed, linear shrinkage 0.36-0.44 %, scale then offset |
| S46 | https://www.nist.gov/publications/characterizing-light-engine-uniformity-and-its-influence-lcd-based-vat | P, abstract only | LCD engine heterogeneity affects fidelity |
| S47 | https://www.mdpi.com/2073-4360/14/15/2988/htm (Sameni et al., Polymers 2022, 14, 2988) | P | vat temperature vs conversion, shrinkage, warpage, stability |
| S48 | https://yayuepan.lab.uic.edu/wp-content/uploads/sites/779/2021/01/8edafea83b2e3d9d65896da53bcf9ab108dc.pdf (Pan et al., Rapid Prototyping J. 2017) | P | separation forces; free vs constrained surface |
| S49 | https://pure.bit.edu.cn/en/publications/mechanics-of-shape-distortion-of-dlp-3d-printed-structures-during/ (Wu et al., Soft Matter 2019) | P, abstract only | post-cure bending of thin printed parts, beam model |
| S50 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11902753/fullTextXML (Polymers 2025, 17, 610) | P | shrinkage 7.28-11.2 % vs accuracy, R = 0.75; Formlabs Grey composition |
| S51 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8003058/fullTextXML | P | LCD restorations shrank more than DLP ones (not used in the ranking) |
| S52 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8539717/fullTextXML | P | post-cure time vs dimensional change and ageing |
| S53 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9570601/fullTextXML | P | post-cure intensity: no significant accuracy effect |
| S54 | https://mdpi-res.com/d_attachment/materials/materials-14-04856/article_deploy/materials-14-04856.pdf (Nowacki et al., Materials 2021) | P | post-cure time and deformation (statement, no dimensional data) |
| S55 | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11933701/fullTextXML (Sci. Rep. 2025) | P | resin-contaminated IPA vs accuracy |
| S56 | https://liqcreate.com/?p=18672 | M | thin parts warp in warm IPA; deform after >60 min in IPA uncured |
| S57 | https://liqcreate.com/supportarticles/3d-resin-shrinkage-compensation-database | M | compensation is an average over the part; scale plus offset |
| S58 | https://www.loctiteam.com/printer-validation-settings | M | Loctite resins validated per LCD printer |
| S59 | https://siraya.tech/blogs/news/understanding-resin-shrinkage-volume-shrinkage-and-axial-shrinkage | M | about 6 % vol typical, 2.5 % filled |
| S60 | https://par.nsf.gov/servlets/purl/10359213 (Zhang and Zhao, Mater. Today Proc.) | P | cure exotherm changes process temperature (no dimensional data) |

## 8. Could not open (not used)
- https://jlc3dp.com/help/article/195-9000R-Photosensitive-Resin : 404 (9000R; the 9000HE page was used instead).
- https://www.magforms.com/694119-697216.html : 404.
- https://formlabs.com/3d-printers/form-4/tech-specs/ : 404 (the general tech-specs page was used).
- https://pubs.rsc.org/en/content/articlehtml/2019/sm/c9sm00725c : 403 (only the abstract, via the university page).
- Caplins et al., Additive Manufacturing 62 (2022), full text: Europe PMC returned 500 (only NIST's abstract page).
- https://iris.polito.it/retrieve/handle/11583/2725017/232612 : 403.
- https://support.nexa3d.com/hc/en-us/articles/4412843390363-Cupping : 403.
- pmc.ncbi.nlm.nih.gov pages: reCAPTCHA; the same articles were read through Europe PMC's full-text service.
- Formlabs' Form 3 accuracy report on formlabs.com is behind a form; the mirror at S18 was read.
- Seen only as search snippets and therefore not used: Loughborough/Yonsei vat-temperature theses, print-angle
  studies on aligners and dental models, a crown post-cure temperature abstract, research papers on 405 nm
  epoxy hybrids, Liqcreate's numeric scale/offset example.
