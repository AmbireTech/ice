"""Two-stage page filter. Stage 1: keep SLA pages. Stage 2: score them per failure mode,
write one bundle per mode (best pages first, capped), each page labelled [source p.N]."""
import sys, re, glob, os, json
src, dst, CAP = sys.argv[1], sys.argv[2], int(sys.argv[3])
SHORT = {'Rapid_prototyping_manufacturing_fun': 'Jacobs1992', 'Stereolithography_and_other_RPM_Techn': 'Jacobs1996',
         'epdf.pub_stereolithography': 'Bartolo', 'resin_3d_printing_guide': 'SLAguide', '1992-23-Jacobs': 'Jacobs1992paper',
         'The_3D_Printing_Handbook': 'Handbook', '53.03_12': 'Suryatal2020'}
NATIVE = {'Jacobs1992', 'Jacobs1996', 'Bartolo', 'SLAguide', 'Jacobs1992paper', 'Suryatal2020'}   # every page is SLA
SKIP = ('Rapid_Prototyping_Manufacturing_Fund', '3D Printing Failures 2022 Edition')            # duplicates
RES = re.compile(r'stereolithograph|\bSLA\b|\bDLP\b|\bMSLA\b|\bLCD\b|photopolym|\bresins?\b|\bvat\b|\bFEP\b|UV[- ]cur', re.I)
MODES = {
 '1_warp_postcure':  r'\bwarp|\bcurl|distort|shrink|creep|residual stress|internal stress|green (part|strength|state)|post[- ]?cur|\bbow(ed|ing)?\b|\bbend(s|ing)?\b|swell',
 '2_supports_sag':   r'support(s|ed|ing)?\b|overhang|cantilever|\bsag|unsupported|island|bridg|\braft',
 '3_adhesion_peel':  r'adhesion|adhere|platform|build plate|\bpeel|separation force|suction|cupping|bottom (layer|exposure)|first layers?|base layers?|release (film|layer)|\bFEP\b|delaminat|lift (speed|height)',
 '4_thin_walls':     r'wall thickness|thin[- ]wall|minimum (wall|feature)|brittle|fractur|crack|support removal|remov\w+ (the )?supports|elongation|impact strength|toughness|fragile',
 '5_fits_accuracy':  r'toleranc|accuracy|dimensional|shrinkage (factor|compensation)|scal(e|ing) factor|snap[- ]?fit|clearance|press[- ]?fit|interference|\bboss(es)?\b|screw|thread|insert|overcur|line ?width compensation|\bholes?\b',
 '6_orient_surface': r'orientation|build angle|\btilt|stair[- ]?step|layer lines?|surface (finish|quality|roughness)|anti[- ]?alias|layer thickness|layer height',
 '7_wash_trapped':   r'\bwash|isopropyl|\bIPA\b|tacky|sticky|uncured|trapped|drain|vent hole|hollow|\bclean|solvent|oxygen inhibit',
}
MODES = {k: re.compile(v, re.I) for k, v in MODES.items()}
cand = {k: [] for k in MODES}; stats = {}
for f in sorted(glob.glob(os.path.join(src, '*.txt'))):
    base = os.path.basename(f)[:-4]
    if base.startswith(SKIP): continue
    name = next((v for k, v in SHORT.items() if base.startswith(k)), re.sub(r'\W+', '', base.split('(')[-1].split(')')[0] if '(' in base else base)[:22])
    pages = open(f, errors='replace').read().split('\f')
    chunks = []                                   # epub 'pages' are whole chapters: cut them to ~450 words
    for n, p in enumerate(pages):
        ws = p.split(' ')
        if len(p.split()) <= 900: chunks.append((str(n + 1), p)); continue
        paras, cur, c = p.split('\n'), [], 0
        for para in paras:
            cur.append(para)
            if sum(len(x.split()) for x in cur) >= 450:
                c += 1; chunks.append((f'{n + 1}.{c}', '\n'.join(cur))); cur = []
        if cur: chunks.append((f'{n + 1}.{c + 1}', '\n'.join(cur)))
    labels = [c[0] for c in chunks]; pages = [c[1] for c in chunks]
    r = [len(RES.findall(p)) for p in pages]
    kept = 0
    for i, p in enumerate(pages):
        w = len(p.split())
        if w < 80: continue
        if len(re.findall(r'\b(19|20)\d\d\b', p)) > 14 or len(re.findall(r'\.{5,}', p)) > 8: continue   # references, contents, index
        near = max(r[max(0, i-1):i+2])
        if not (name in NATIVE or r[i] >= 3 or (r[i] >= 1 and near >= 4)): continue                     # stage 1: SLA only
        kept += 1
        for k, rx in MODES.items():                                                                     # stage 2: failure modes
            h = len(rx.findall(p))
            if h >= 4 and h * 1000 / w >= 8:
                cand[k].append((h * 1000 / w + h, name, labels[i], w, p))
    stats[name] = (len(pages), kept)
print('stage 1 (SLA pages kept / pages):', ', '.join(f'{n} {k}/{t}' for n, (t, k) in stats.items() if k))
for k, L in cand.items():
    L.sort(reverse=True); out, words, per = [], 0, {}
    for s, name, pg, w, p in L:
        if words + w > CAP: continue
        if per.get(name, 0) + w > CAP * 0.45: continue          # no single book takes over a bundle
        out.append((name, pg, p)); words += w; per[name] = per.get(name, 0) + w
    out.sort(key=lambda x: (x[0], [int(v) for v in x[1].split('.')]))
    with open(os.path.join(dst, k + '.txt'), 'w') as o:
        for name, pg, p in out:
            o.write(f'\n\n===== [{name} p.{pg}] =====\n' + re.sub(r'[ \t]{2,}', ' ', re.sub(r'\n{2,}', '\n', p)).strip())
    print(f'{k}: {len(L)} candidate pages -> {len(out)} kept, {words} words; ' + ', '.join(f'{n} {w//1000}k' for n, w in sorted(per.items(), key=lambda x: -x[1])))
