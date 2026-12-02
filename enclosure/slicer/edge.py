#!/usr/bin/env python3
"""Supports this slicer generates itself, on top of the ones carried over from the reference.

Sizes are measured from the reference's supports (tip thickness at the model, pillar taper, brace
thickness, base pad), not chosen here. Two uses:

  support_points   a tip and pillar under given points (a changed model's new lowest points)
  starting_edge    variant B: more tips along the part's starting edge, and braces between the
                   pillars under it

The starting edge is the strip of the part that exists first: for each position along the part's
lowest side, its lowest surface point, as far to either side as that line stays flatter than 45 deg.
Curl of an edge grows with the square of the unsupported length between tips, so every gap between
neighbouring tips on that edge that is wide enough to take another tip gets one in the middle, a
tip goes next to each end of the edge, and neighbouring pillars under the edge are tied with a
diagonal brace where the reference has none.
"""
import numpy as np
import trimesh

import pwsz

TOUCH = 0.3
INSET = 0.25           # a contact's rim stays this far in from the part's edge, mm


class Generated:
    def __init__(self, mesh, base_top, sup, window, lift_layers, base_layers, contacts, pillars):
        self.mesh, self.base_top = mesh, base_top
        self.vox, self.win = pwsz.load_vox(sup), [int(v) for v in window]
        self.lift_layers, self.base_layers = lift_layers, base_layers
        self.carried = [c for c in contacts if c["state"] != "lost"]
        self.pillars = pillars
        self.segs, self.pads, self.contacts, self.notes = [], [], [], []
        d = np.array([c["d"] for c in contacts]) if contacts else np.array([0.4])
        self.d_tip = float(np.clip(np.median(d), 0.3, 0.8))
        feet = np.array([p[0, 3] for p in pillars]) if pillars else np.array([2.0])
        self.d_base = float(np.median(feet))
        self.taper = float(np.median(np.concatenate([(p[:, 7] - p[:, 3]) / (p[:, 6] - p[:, 2]) for p in pillars]))) if pillars else -0.15
        s = sup["segments"]
        if len(s):
            run = np.linalg.norm(s[:, 4:6] - s[:, 0:2], axis=1) / np.linalg.norm(s[:, 4:7] - s[:, 0:3], axis=1)
            lean = s[(run > 0.5) & (np.linalg.norm(s[:, 4:7] - s[:, 0:3], axis=1) > 1.0)]
            self.d_brace = float(np.median(lean[:, [3, 7]])) if len(lean) else 0.8
            up = s[(run < 0.05) & (s[:, 3] > 1.0)]
            self.d_floor = float(np.percentile(up[:, [3, 7]], 25)) if len(up) else 1.2
        else:
            self.d_brace, self.d_floor = 0.8, 1.2
        self.pad_rule = self._pad_rule()

    # ── the reference's support pixels

    def has_support(self, p):
        k = int(p[2] / pwsz.LH)
        kv = k if k < self.base_layers else max(k - self.lift_layers, self.base_layers)
        ix, iy = int(p[0] / pwsz.PX) - self.win[0], int(p[1] / pwsz.PY) - self.win[1]
        if not (0 <= kv < len(self.vox) and 0 <= iy < self.vox.shape[1] and 0 <= ix < self.vox.shape[2] * 8):
            return False
        return bool((self.vox[kv, iy, ix >> 3] >> (7 - (ix & 7))) & 1)

    def _run(self, k, x, y, axis):
        """Length (mm) of the run of support pixels through (x, y) in layer k along an axis."""
        row = np.unpackbits(self.vox[k], axis=1)
        ix, iy = int(x / pwsz.PX) - self.win[0], int(y / pwsz.PY) - self.win[1]
        line = row[iy, :] if axis == 0 else row[:, ix]
        i = ix if axis == 0 else iy
        if not (0 <= i < len(line)) or not line[i]:
            return np.inf
        off = np.nonzero(line == 0)[0]
        lo, hi = off[off < i], off[off > i]
        a = lo.max() if len(lo) else -1
        b = hi.min() if len(hi) else len(line)
        return (b - a - 1) * (pwsz.PX if axis == 0 else pwsz.PY)

    def _pad_rule(self):
        """The base pad under a pillar, measured on the reference: the narrowest square found under
        any pillar foot, at the plate and at the base's top."""
        if not self.pillars or self.base_layers < 4:
            return {"top": self.base_top, "side0": 6.0, "grow": 2.4}
        k1 = self.base_layers // 3              # low layers: pads have not merged with their neighbours yet
        s0, s1 = (float(np.min([self._run(k, p[0, 0], p[0, 1], ax) for p in self.pillars for ax in (0, 1)])) for k in (0, k1))
        return {"top": self.base_top, "side0": s0, "grow": (s1 - s0) / (k1 * pwsz.LH)}

    def pillar_top(self, p):
        """How high a traced pillar really goes: on up its line while the reference has pixels there."""
        x, y, z = p[-1, 4], p[-1, 5], p[-1, 6]
        g = (p[-1, 4:6] - p[-1, 0:2]) / (p[-1, 6] - p[-1, 2])
        while self.has_support((x, y, z + pwsz.LH)):
            z += pwsz.LH
            x, y = x + g[0] * pwsz.LH, y + g[1] * pwsz.LH
        return z

    @staticmethod
    def axis_at(p, z):
        i = int(np.clip(np.searchsorted(p[:, 6], z), 0, len(p) - 1))
        s = p[i]
        t = (z - s[2]) / (s[6] - s[2])
        return s[0:2] + t * (s[4:6] - s[0:2]), s[3] + np.clip(t, 0, 1) * (s[7] - s[3])

    def _clear(self, a, b, skip=0.5):
        """No model along the line a (at the contact) -> b, past the first `skip` mm."""
        ln = np.linalg.norm(b - a)
        if ln <= skip:
            return True
        t = np.linspace(skip / ln, 1.0, max(int(ln / 0.15), 3))
        return not self.mesh.contains(a + t[:, None] * (b - a)).any()

    def _seg(self, lo, d_lo, hi, d_hi):
        if lo[2] > hi[2]:
            lo, d_lo, hi, d_hi = hi, d_hi, lo, d_lo
        if hi[2] - lo[2] > 1e-3:
            self.segs.append([*lo, d_lo, *hi, d_hi])

    # ── one support under a point

    def add_support(self, p, why, pillars_near=()):
        """A tip at p (on the model's underside). Lands on a nearby pillar if one is in reach,
        else on a pillar and pad of its own. Returns how it was held, or None."""
        p = np.asarray(p, float)
        up = np.array([0, 0, 1.0])
        best = None
        for i in pillars_near:
            pl = self.pillars[i]
            top = self.tops[i]
            for drop in (1.5, 2.5, 4.0):
                zj = p[2] - drop
                if zj < self.base_top + 0.5 or zj > top - 0.2:
                    continue
                xy, d = self.axis_at(pl, zj)
                h = np.linalg.norm(xy - p[:2])
                if h > drop / 0.7:              # flatter than ~35 deg off level: too lazy a branch
                    continue
                j = np.array([*xy, zj])
                if self._clear(p, j) and (best is None or h < best[0]):
                    best = (h, j)
                break
        if best is not None:
            j = best[1]
            u = (j - p) / np.linalg.norm(j - p)
            k = p + u * min(1.2, 0.5 * np.linalg.norm(j - p))
            self._seg(p - u * TOUCH, self.d_tip, k, self.d_brace)
            self._seg(k, self.d_brace, j, self.d_brace)
            held = "branch to a reference pillar"
        else:
            foot = np.array([p[0], p[1], self.base_top])
            if not self._clear(p, foot):
                self.notes.append({"at": np.round(p, 2).tolist(), "why": why, "result": "not supported: the model is in the way of a pillar"})
                return None
            if self.has_support(foot + [0, 0, 0.5]):
                held = "pillar of its own (merges with reference supports)"
            else:
                held = "pillar of its own"
            neck = p - up * min(2.0, 0.6 * (p[2] - self.base_top))
            d_neck = max(self.d_floor, self.d_base + self.taper * (neck[2] - self.base_top))
            self._seg(p + up * TOUCH, self.d_tip, neck, d_neck)
            self._seg(neck, d_neck, foot, self.d_base)
            self.pads.append(foot[:2].tolist())
            self.own.append(np.array([[*foot, self.d_base, *neck, d_neck]]))
        self.contacts.append({"at": p.tolist(), "d": self.d_tip, "why": why, "held": held})
        return held

    def _prepare(self):
        if not hasattr(self, "tops"):
            self.tops = [self.pillar_top(p) for p in self.pillars]
            self.own = []

    def support_points(self, pts, why):
        self._prepare()
        out = []
        have = np.array([c["at"] for c in self.carried]).reshape(-1, 3)
        feet = np.array([p[0, 0:2] for p in self.pillars]).reshape(-1, 2)
        for p in pts:
            if len(have) and np.linalg.norm(have - p, axis=1).min() < 1.0:
                out.append({"at": np.round(p, 2).tolist(), "result": "held by a reference contact within 1 mm"})
                continue
            near = np.argsort(np.linalg.norm(feet - p[:2], axis=1))[:4] if len(feet) else []
            held = self.add_support(p, why, near)
            out.append({"at": np.round(p, 2).tolist(), "result": held or "NOT SUPPORTED: the model is in the way of a pillar"})
        return out

    # ── variant B

    def ridge(self, band=8.0, step=0.25):
        """The starting edge: (points along it, its level direction, the level direction across it)."""
        m = self.mesh
        zmin = m.bounds[0][2]
        faces = np.nonzero(m.triangles[:, :, 2].min(1) < zmin + band)[0]
        sub = m.submesh([faces], append=True)
        pts = np.vstack([trimesh.sample.sample_surface(sub, 300000, seed=2)[0], sub.vertices])
        low = pts[pts[:, 2] < zmin + 3.0][:, :2]
        w, v = np.linalg.eigh(np.cov((low - low.mean(0)).T))
        e = v[:, 1]
        org = low.mean(0)
        s = (pts[:, :2] - org) @ e
        b = np.floor(s / step).astype(int)
        order = np.lexsort((pts[:, 2], b))
        first = np.r_[True, b[order][1:] != b[order][:-1]]
        bins, lowest = b[order][first], pts[order][first]
        i0 = int(np.argmin(lowest[:, 2]))
        span = max(int(1.0 / step), 1)

        def grow(i, d):
            while 0 <= i + d < len(bins) and bins[i + d] == bins[i] + d:
                j = i + d
                k = int(np.clip(j - d * span, 0, len(bins) - 1))
                if abs(lowest[j, 2] - lowest[k, 2]) > abs(bins[j] - bins[k]) * step or lowest[j, 2] > zmin + band:
                    break
                i = j
            return i
        a, c = grow(i0, -1), grow(i0, +1)
        return lowest[a:c + 1], e, np.array([-e[1], e[0]]), org

    def starting_edge(self, min_gap_tips=3.5):
        self._prepare()
        E, e, perp, org = self.ridge()
        s_of = lambda p: (np.asarray(p)[..., :2] - org) @ e
        sE = (E[:, :2] - org) @ e
        centre_in = INSET + self.d_tip / 2
        have = np.array([c["at"] for c in self.carried]).reshape(-1, 3)
        on_edge = np.array([np.linalg.norm(E - p, axis=1).min() < 0.6 for p in have]) if len(have) else np.zeros(0, bool)
        s_have = np.sort(s_of(have[on_edge])) if on_edge.any() else np.zeros(0)
        rep = {"edge_length_mm": round(float(sE[-1] - sE[0]), 2), "edge_height_mm": [round(float(E[:, 2].min()), 2), round(float(E[:, 2].max()), 2)],
               "reference_tips_on_edge": int(on_edge.sum()), "tip_centre_in_from_edge_mm": round(centre_in, 2)}
        if len(s_have) > 1:
            g = np.diff(s_have)
            rep["reference_gap_mm"] = {"median": round(float(np.median(g)), 2), "max": round(float(g.max()), 2)}
        rep["reference_end_gaps_mm"] = [round(float(s_have[0] - sE[0]), 2), round(float(sE[-1] - s_have[-1]), 2)] if len(s_have) else None
        # where new tips go: next to both ends, then the middle of every gap wide enough for one more
        want = []
        for s_end in (sE[0] + centre_in, sE[-1] - centre_in):      # unless a tip already sits within a tip's width of it
            if not len(s_have) or np.abs(s_have - s_end).min() > self.d_tip:
                want.append(float(s_end))
        rep["gap_split_from_mm"] = round(min_gap_tips * self.d_tip, 2)
        allS = np.sort(np.r_[s_have, want])
        for a, b in zip(allS[:-1], allS[1:]):
            if b - a >= min_gap_tips * self.d_tip:
                want.append(float((a + b) / 2))
        feet = np.array([p[0, 0:2] for p in self.pillars]).reshape(-1, 2)
        placed_s = []
        for s in sorted(want):
            r = E[int(np.argmin(np.abs(sE - s)))]
            best = None
            for sign in (1, -1):               # in from the edge, on whichever face is lower there
                q = r[:2] + sign * perp * centre_in
                loc, _, _ = self.mesh.ray.intersects_location([[q[0], q[1], r[2] - 2.0]], [[0, 0, 1.0]], multiple_hits=False)
                if len(loc) and loc[0][2] - r[2] < 1.0 and (best is None or loc[0][2] < best[2]):
                    best = loc[0]
            if best is None:
                self.notes.append({"at": np.round(r, 2).tolist(), "why": "starting edge", "result": "no surface found just in from the edge"})
                continue
            near = np.argsort(np.linalg.norm(feet - best[:2], axis=1))[:4] if len(feet) else []
            if self.add_support(best, "starting edge", near):
                placed_s.append(s)
        allS = np.sort(np.r_[s_have, placed_s])
        if len(allS) > 1:
            g = np.diff(allS)
            rep["gap_mm"] = {"median": round(float(np.median(g)), 2), "max": round(float(g.max()), 2)}
            rep["end_gaps_mm"] = [round(float(allS[0] - sE[0]), 2), round(float(sE[-1] - allS[-1]), 2)]
        rep["tips_added"] = len(placed_s)
        rep["braces_added"], rep["columns_under_edge"], rep["neighbours_already_joined"] = self._brace(E)
        return rep

    def _brace(self, E, reach=4.0):
        """Tie neighbouring columns under the edge with a diagonal bar. Columns are read off the
        reference's support pixels 1.5 mm above the base, within `reach` of the edge (plus this
        run's own pillars); two that already share material between them are left alone."""
        import cv2
        k = self.base_layers + int(1.5 / pwsz.LH)
        if k >= len(self.vox):
            return 0, 0, 0
        layer = np.unpackbits(self.vox[k], axis=1)
        x0, y0 = self.win[0], self.win[1]
        near = np.zeros_like(layer)
        for q in E[::2]:
            cv2.ellipse(near, (int(q[0] / pwsz.PX) - x0, int(q[1] / pwsz.PY) - y0), (int(reach / pwsz.PX), int(reach / pwsz.PY)), 0, 0, 360, 1, -1)
        n, lab, st, cen = cv2.connectedComponentsWithStats(layer & near, connectivity=8)
        cols = []
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] * pwsz.PX * pwsz.PY < 0.3:
                continue
            ys, xs = np.nonzero(lab == i)
            j = int(np.argmin((xs - cen[i][0]) ** 2 + ((ys - cen[i][1]) * pwsz.PY / pwsz.PX) ** 2))
            xy = np.array([(xs[j] + x0 + 0.5) * pwsz.PX, (ys[j] + y0 + 0.5) * pwsz.PY])
            top = k * pwsz.LH
            while self.has_support((xy[0], xy[1], top + pwsz.LH)):
                top += pwsz.LH
            cols.append((xy, top, i))
        cols += [(p[0, 0:2], p[-1, 6], -1) for p in self.own]
        d0 = E[-1, :2] - E[0, :2]
        cols.sort(key=lambda c: float(c[0] @ d0))
        added = already = 0
        for m, ((a, ta, _), (b, tb, _)) in enumerate(zip(cols[:-1], cols[1:])):
            zlo, zhi = self.base_top + 0.6, min(ta, tb) - 0.4
            h = np.linalg.norm(a - b)
            if not (2.5 <= h <= 12.0) or zhi - zlo < 1.5:      # closer columns all but touch; shorter ones cannot flex
                continue
            if any(self.has_support((*(a + t * (b - a)), z))
                   for z in np.arange(zlo + 0.4, zhi, 0.2) for t in np.linspace(0.2, 0.8, 13)
                   if h * min(t, 1 - t) > 1.2):
                already += 1
                continue
            rise = min(zhi - zlo, h)
            za, zb = (zlo, zlo + rise) if m % 2 == 0 else (zlo + rise, zlo)
            pa, pb = np.array([*a, za]), np.array([*b, zb])
            if self._clear(pa, pb, skip=0.0):
                self._seg(pa, self.d_brace, pb, self.d_brace)
                added += 1
        return added, len(cols), already

    def summary(self):
        return {"tips": len(self.contacts), "segments": len(self.segs), "own_pillars_with_pad": len(self.pads),
                "sizes_measured_on_reference_mm": {"tip_at_model": round(self.d_tip, 2), "pillar_base": round(self.d_base, 2),
                                                    "pillar_taper_per_mm": round(self.taper, 3), "pillar_thinnest": round(self.d_floor, 2),
                                                    "brace": round(self.d_brace, 2), "pad_side_at_plate": round(self.pad_rule["side0"], 2),
                                                    "pad_side_growth_per_mm": round(self.pad_rule["grow"], 2),
                                                    "base_height": round(self.base_top, 2)},
                "notes": self.notes}
