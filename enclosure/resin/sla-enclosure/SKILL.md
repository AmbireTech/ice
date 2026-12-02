---
name: sla-enclosure
description: Resin (MSLA) printing of the Ambire case - diagnosing warp, bend after post-cure, sagging edges, plate release, broken thin walls, tight fits, trapped resin and tackiness, with rules extracted from the stereolithography literature. Use when a case print fails or is reported, when changing the case's walls, fits, bosses or holes, or when advising on orientation, supports, wash or post-cure.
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
- The owner slices in CHITUBOX. Never generate supports or print files from this.

## Diagnosis by failure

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

Each file ends with a Diagnosis and a Gaps section.

## What the books do not answer

Support tip size, spacing and density at 0.05-0.1 mm layers; tilt angle for a flat plate;
lift and exposure settings; nFEP peel; IPA wash and UV cure times for ABS-like resin; fit
clearances; minimum wall for clean support removal; layer-line causes on LCD printers. These
come from the print log and from one-change-at-a-time test prints.

## Rebuilding or extending

This folder is tracked at `enclosure/resin/sla-enclosure/`. `.claude/` is gitignored, so on a
fresh clone link it in for it to load as a skill:
`ln -s ../../enclosure/resin/sla-enclosure .claude/skills/sla-enclosure`

`pipeline/` holds the scripts: `epub2txt.py` and `pdftotext -layout` for text, `ocrpage.sh`
for scanned PDFs, `filter.py TEXTDIR OUTDIR 26000` for the two-stage page filter (resin pages
only, then scored per failure mode), `brief.md` for the reader agents. To add a failure mode,
add its pattern to `MODES` in `filter.py`. The books' text is copyrighted and stays out of git.
