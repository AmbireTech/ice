#!/usr/bin/env python3
"""Generate supports for a posed part from rules: mesh + pose + rules -> contacts -> tips,
pillars, braces, pads. Nothing is taken from another slicer's supports; every number is a rule
(RULES below, overridden by the profile's "support_rules" and by slice.py --set).

What needs holding, in the order it is served:

  minimum        every place where material starts in mid-air (the first layer of each island),
                 found by cutting the model layer by layer
  starting edge  the strip of the part that prints first: its lowest ridge, as far to either side
                 as it stays flatter than `edge_max_slope_deg`; a tip every `starting_edge_spacing`
  edge           every other down-facing edge (a convex ridge both of whose faces rise away from
                 it), a tip every `edge_spacing`
  face           down-facing faces within `overhang_angle_deg` of level, a tip every `face_spacing`

Edge and face tips sit `edge_inset` in from the part's edges (rim of the tip to the edge). A face
whose normal points along a part's cosmetic direction gets none.

Each contact gets a cone tip. Tips whose lower ends fall in the same `pillar_pitch` cell share a
pillar, reached by a branch no flatter than `branch_min_angle_deg`; a contact too low for that
gets a cone straight to the base. A pillar that cannot reach the plate (the part is in the way)
is moved within `branch_max_reach`, and failing that stands on the part: those are listed.
Neighbouring columns are tied with diagonal braces; every column stands on a square pad.
"""
import cv2
import numpy as np
import trimesh
from scipy import ndimage
from scipy.spatial import cKDTree

import pwsz

RULES = {
    # tips
    "tip_d": 0.62,                    # mm, diameter where the tip meets the model's surface
    "tip_depth": 0.3,                 # mm, how far the tip runs into the model
    "tip_length": 2.0,                # mm, from the surface to where the tip has widened to tip_d_base
    "tip_d_base": 1.2,                # mm
    "tip_max_tilt_deg": 50,           # a tip leans along the surface normal, at most this far off vertical
    # branches and pillars
    "branch_d": 1.2,                  # mm, bar from a tip's lower end to its pillar
    "branch_min_angle_deg": 45,       # off level
    "branch_max_reach": 4.0,          # mm, how far from under the tip a pillar may be moved to reach the plate
    "pillar_pitch": 6.0,              # mm, tips ending in one cell of this size share a pillar
    "pillar_d_base": 2.21,            # mm, at the base's top
    "pillar_d_top": 1.3,              # mm, at the pillar's top (linear taper between)
    "pillar_min_height": 1.5,         # mm above the base before a branch may join
    "model_clearance": 0.4,           # mm between the model and any bar that is not a tip
    # braces
    "brace_d": 0.82,                  # mm
    "brace_max_span": 9.0,            # mm between the two columns
    "brace_min_height": 3.0,          # mm of shared height before two columns are tied
    "brace_start": 0.6,               # mm above the base's top
    "brace_gap_z": 2.0,               # mm of bare column between one diagonal and the next
    # what needs a contact
    "overhang_angle_deg": 45,         # faces flatter than this (off level), facing down
    "edge_max_slope_deg": 45,         # a down-facing edge steeper than this holds itself
    "edge_min_dihedral_deg": 25,      # folds flatter than this are curvature, not an edge
    "face_spacing": 3.0,              # mm between tips on a face
    "edge_spacing": 3.0,              # mm between tips along a down-facing edge
    "starting_edge_spacing": 1.6,     # mm between tips along the starting edge
    "edge_inset": 0.25,               # mm from a part edge to the rim of a tip
    "min_face_area": 0.3,             # mm2, smaller down-facing patches are left to the island rule
    "min_island_area": 0.01,          # mm2
    # base
    "base_height": 1.0,               # mm
    "pad_side": 6.27,                 # mm, the square pad's side at the plate
    "pad_grow": 2.41,                 # mm of side per mm of height (wider at the top: a lip to pry under)
}

GRID = 0.05            # mm, the island pass's pixel
OCC = 0.2              # mm, the collision grid's voxel


def tip_direction(normal, max_tilt_deg):
    """Which way a tip leaves the surface (pointing away from the part, downward): along the outward
    normal, pulled toward straight down until it is within max_tilt of vertical."""
    n = np.asarray(normal, float)
    down = np.array([0, 0, -1.0])
    lim = np.cos(np.radians(max_tilt_deg))
    a = n / (np.linalg.norm(n) + 1e-12)
    if -a[2] >= lim:
        return a
    h = a[:2]
    hn = np.linalg.norm(h)
    if hn < 1e-9:
        return down
    s = np.sqrt(1 - lim * lim)
    return np.array([h[0] / hn * s, h[1] / hn * s, -lim])


class Space:
    """The placed model on two grids: per-layer pixels for finding islands, and a coarse distance
    field for keeping bars out of the part."""

    def __init__(self, mesh):
        LH = pwsz.LH
        self.mesh = mesh
        lo, hi = mesh.bounds
        self.lo = np.array([lo[0] - 8, lo[1] - 8, 0.0])
        self.nx, self.ny = int((hi[0] - lo[0] + 16) / GRID) + 1, int((hi[1] - lo[1] + 16) / GRID) + 1
        self.nz = int(np.ceil(hi[2] / LH - 0.5))
        heights = (np.arange(self.nz) + 0.5) * LH
        secs = mesh.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=list(heights))
        f = int(round(OCC / GRID))
        zf = int(round(OCC / LH))
        ox, oy, oz = self.nx // f + 1, self.ny // f + 1, self.nz // zf + 2
        occ = np.zeros((oz, oy, ox), bool)
        self.islands = []                              # (layer, x, y, area mm2)
        prev = None
        ker = np.ones((3, 3), np.uint8)
        for k, sec in enumerate(secs):
            img = np.zeros((self.ny, self.nx), np.uint8)
            if sec is not None:
                for p in sec.polygons_full:
                    cv2.fillPoly(img, [np.round((np.asarray(p.exterior.coords)[:, :2] - self.lo[:2]) / GRID).astype(np.int32)], 1)
                    for h in p.interiors:
                        cv2.fillPoly(img, [np.round((np.asarray(h.coords)[:, :2] - self.lo[:2]) / GRID).astype(np.int32)], 0)
            if img.any():
                small = img[:(self.ny // f) * f, :(self.nx // f) * f].reshape(self.ny // f, f, self.nx // f, f).max((1, 3)) > 0
                occ[k // zf, :small.shape[0], :small.shape[1]] |= small
                n, lab, st, cen = cv2.connectedComponentsWithStats(img, connectivity=8)
                if prev is None:
                    held = set()
                else:
                    held = set(np.unique(lab[cv2.dilate(prev, ker) > 0]).tolist())
                for i in range(1, n):
                    if i not in held:
                        ys, xs = np.nonzero(lab[st[i, 1]:st[i, 1] + st[i, 3], st[i, 0]:st[i, 0] + st[i, 2]] == i)
                        j = int(np.argmin((xs + st[i, 0] - cen[i][0]) ** 2 + (ys + st[i, 1] - cen[i][1]) ** 2))
                        self.islands.append((k, (xs[j] + st[i, 0] + 0.5) * GRID + self.lo[0], (ys[j] + st[i, 1] + 0.5) * GRID + self.lo[1],
                                             st[i, cv2.CC_STAT_AREA] * GRID * GRID))
            prev = img
        self.occ = occ
        self.dist = ndimage.distance_transform_edt(~occ, sampling=(zf * LH, OCC, OCC)).astype(np.float32)

    def clearance(self, p):
        """Distance (mm, to the collision grid's accuracy) from points to the model; 0 inside."""
        p = np.atleast_2d(p)
        zf = int(round(OCC / pwsz.LH))
        iz = np.clip((p[:, 2] / (zf * pwsz.LH)).astype(int), 0, self.dist.shape[0] - 1)
        iy = np.clip(((p[:, 1] - self.lo[1]) / OCC).astype(int), 0, self.dist.shape[1] - 1)
        ix = np.clip(((p[:, 0] - self.lo[0]) / OCC).astype(int), 0, self.dist.shape[2] - 1)
        return self.dist[iz, iy, ix]

    def clear(self, a, b, need, skip=0.0):
        """Is the straight bar a -> b at least `need` mm from the model everywhere past `skip` mm from a?"""
        a, b = np.asarray(a, float), np.asarray(b, float)
        ln = np.linalg.norm(b - a)
        if ln <= skip:
            return True
        t = np.linspace(skip / ln, 1.0, max(int((ln - skip) / (OCC * 0.6)) + 2, 2))
        return bool((self.clearance(a + t[:, None] * (b - a)) >= need).all())

    def ceiling(self, xy, need, z_from):
        """How high a vertical bar at xy can rise from z_from before it comes within `need` of the model."""
        zf = int(round(OCC / pwsz.LH)) * pwsz.LH
        iy = int(np.clip((xy[1] - self.lo[1]) / OCC, 0, self.dist.shape[1] - 1))
        ix = int(np.clip((xy[0] - self.lo[0]) / OCC, 0, self.dist.shape[2] - 1))
        col = self.dist[int(z_from / zf):, iy, ix] < need
        return z_from + (int(np.argmax(col)) * zf if col.any() else 1e3)

    def floor_below(self, p, need):
        """Going straight down from p: the height where the bar would come within `need` of the model (0 = the plate)."""
        zf = int(round(OCC / pwsz.LH)) * pwsz.LH
        iy = int(np.clip((p[1] - self.lo[1]) / OCC, 0, self.dist.shape[1] - 1))
        ix = int(np.clip((p[0] - self.lo[0]) / OCC, 0, self.dist.shape[2] - 1))
        col = self.dist[:int(p[2] / zf) + 1, iy, ix] < need
        idx = np.nonzero(col)[0]
        return (idx.max() + 1) * zf if len(idx) else 0.0


# ───────────────────────────────────────────────────────────── the starting edge

def ridge(mesh, max_slope_deg=45.0, band=8.0, step=0.25):
    """The starting edge of a placed part: for each position along its lowest side the lowest surface
    point, as far to either side of the lowest point as that line stays flatter than max_slope.
    Returns (points along it, unit level direction along it, unit level direction across it, origin xy)."""
    zmin = mesh.bounds[0][2]
    faces = np.nonzero(mesh.triangles[:, :, 2].min(1) < zmin + band)[0]
    sub = mesh.submesh([faces], append=True)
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
    tan = np.tan(np.radians(max_slope_deg))

    def grow(i, d):
        while 0 <= i + d < len(bins) and bins[i + d] == bins[i] + d:
            j = i + d
            k = int(np.clip(j - d * span, 0, len(bins) - 1))
            if abs(lowest[j, 2] - lowest[k, 2]) > abs(bins[j] - bins[k]) * step * tan or lowest[j, 2] > zmin + band:
                break
            i = j
        return i
    a, c = grow(i0, -1), grow(i0, +1)
    return lowest[a:c + 1], e, np.array([-e[1], e[0]]), org


def along_ridge(E, e, org, pts, reach=0.6):
    """Positions along the starting edge of the points that sit on it (within reach)."""
    pts = np.asarray(pts, float).reshape(-1, 3)
    if len(pts) == 0:
        return np.zeros(0), np.zeros(0, bool)
    d, _ = cKDTree(E).query(pts)
    on = d < reach
    return np.sort((pts[on, :2] - org) @ e), on


# ───────────────────────────────────────────────────────────── contacts

class Contacts:
    def __init__(self, mesh, space, rules, cosmetic_plate=None):
        self.mesh, self.space, self.r = mesh, space, rules
        self.cos = None if cosmetic_plate is None else np.asarray(cosmetic_plate, float) / np.linalg.norm(cosmetic_plate)
        if self.cos is not None:
            self.cos_far = float((mesh.vertices @ self.cos).max())
        self.items = []                                 # {"at", "normal", "cls"}
        self.inset = rules["edge_inset"] + rules["tip_d"] / 2

    def _xyz(self):
        return np.array([c["at"] for c in self.items]).reshape(-1, 3)

    def cosmetic(self, p, n):
        return self.cos is not None and float(np.dot(n, self.cos)) > 0.7 and float(np.dot(p, self.cos)) > self.cos_far - 0.3

    def add(self, p, n, cls, min_gap=0.0):
        p = np.asarray(p, float)
        if self.cosmetic(p, n):
            return False
        if min_gap and len(self.items) and np.linalg.norm(self._xyz() - p, axis=1).min() < min_gap:
            return False
        self.items.append({"at": p.tolist(), "normal": np.asarray(n, float).tolist(), "cls": cls})
        return True

    def minima(self):
        """A tip under the first layer of every island."""
        r = self.r
        for k, x, y, area in self.space.islands:
            if area < r["min_island_area"] or k == 0:
                continue
            self.add([x, y, k * pwsz.LH], [0, 0, -1.0], "minimum", min_gap=r["tip_d"])

    def starting_edge(self):
        r = self.r
        E, e, perp, org = ridge(self.mesh, r["edge_max_slope_deg"])
        sE = (E[:, :2] - org) @ e
        n = max(int(np.ceil((sE[-1] - sE[0] - 2 * self.inset) / r["starting_edge_spacing"])), 1)
        for s in np.linspace(sE[0] + self.inset, sE[-1] - self.inset, n + 1):
            q = E[int(np.argmin(np.abs(sE - s)))]
            best = None
            for sign in (1, -1):               # in from the edge, on whichever face is lower there
                xy = q[:2] + sign * perp * self.inset
                loc, _, tri = self.mesh.ray.intersects_location([[xy[0], xy[1], q[2] - 2.0]], [[0, 0, 1.0]], multiple_hits=False)
                if len(loc) and loc[0][2] - q[2] < 1.0 and (best is None or loc[0][2] < best[0][2]):
                    best = (loc[0], self.mesh.face_normals[tri[0]])
            if best is not None:
                self.add(best[0], best[1], "starting edge", min_gap=r["tip_d"])
        return E, e, org

    def edges(self):
        """Down-facing edges: convex, flatter than edge_max_slope, both faces rising away from them."""
        r, m = self.r, self.mesh
        fa, ed = m.face_adjacency, m.face_adjacency_edges
        ang = m.face_adjacency_angles
        ok = m.face_adjacency_convex & (ang > np.radians(r["edge_min_dihedral_deg"]))
        v = m.vertices
        a, b = v[ed[:, 0]], v[ed[:, 1]]
        d = b - a
        ln = np.linalg.norm(d, axis=1)
        u = d / np.maximum(ln, 1e-12)[:, None]
        ok &= (np.abs(u[:, 2]) < np.sin(np.radians(r["edge_max_slope_deg"]))) & (ln > 1e-6)
        rise = []
        for side in (0, 1):
            n = m.face_normals[fa[:, side]]
            t = np.cross(n, u)
            third = v[m.face_adjacency_unshared[:, side]] - a
            t *= np.sign(np.einsum("ij,ij->i", t, third))[:, None]
            rise.append(t)
        ok &= (rise[0][:, 2] > 0.02) & (rise[1][:, 2] > 0.02)
        cands = []
        for i in np.nonzero(ok)[0]:
            side = 0 if m.face_normals[fa[i, 0], 2] < m.face_normals[fa[i, 1], 2] else 1      # the flatter, more down-facing face
            n, t = m.face_normals[fa[i, side]], rise[side][i]
            k = max(int(ln[i] / 0.25), 1)
            for f in (np.arange(k) + 0.5) / k:
                cands.append((a[i] + f * d[i], t, n))
        if not cands:
            return
        cands.sort(key=lambda c: c[0][2])
        pts = np.array([c[0] + c[1] * self.inset for c in cands])
        _, dist, tri = trimesh.proximity.closest_point(m, pts)
        for (p0, t, n), p, dd, f in zip(cands, pts, dist, tri):
            if dd > 0.02:                      # the face is narrower than the inset: stay on the edge
                p, f_n = p0, n
            else:
                f_n = m.face_normals[f]
            self.add(p, f_n, "edge", min_gap=r["edge_spacing"])

    def faces(self):
        """Down-facing faces flatter than overhang_angle: lowest point first, then every face_spacing."""
        r, m = self.r, self.mesh
        down = m.face_normals[:, 2] < -np.cos(np.radians(r["overhang_angle_deg"]))
        if not down.any():
            return
        fa = m.face_adjacency
        both = down[fa[:, 0]] & down[fa[:, 1]]
        import networkx as nx
        g = nx.Graph()
        g.add_nodes_from(np.nonzero(down)[0].tolist())
        g.add_edges_from(fa[both].tolist())
        # the patches' rims: edges with a down-facing face on one side only
        rim = m.face_adjacency_edges[down[fa[:, 0]] != down[fa[:, 1]]]
        rim_pts = []
        for i, j in rim:
            k = max(int(np.linalg.norm(m.vertices[j] - m.vertices[i]) / 0.1), 1)
            rim_pts.append(m.vertices[i] + np.linspace(0, 1, k + 1)[:, None] * (m.vertices[j] - m.vertices[i]))
        rim_tree = cKDTree(np.vstack(rim_pts)) if rim_pts else None
        cands = []
        for comp in nx.connected_components(g):
            idx = np.array(sorted(comp))
            area = m.area_faces[idx].sum()
            if area < r["min_face_area"]:
                continue
            sub = m.submesh([idx], append=True)
            n_s = int(np.clip(area / 0.04, 30, 60000))
            pts, fi = trimesh.sample.sample_surface(sub, n_s, seed=4)
            nrm = sub.face_normals[fi]
            edge_d = rim_tree.query(pts)[0] if rim_tree is not None else np.full(len(pts), 9.0)
            keep = edge_d >= min(self.inset, 0.8 * edge_d.max())      # a strip narrower than the inset: its middle line
            cands += list(zip(pts[keep], nrm[keep]))
        cands.sort(key=lambda c: c[0][2])
        for p, n in cands:
            self.add(p, n, "face", min_gap=r["face_spacing"])


# ───────────────────────────────────────────────────────────── structure

class Builder:
    def __init__(self, space, rules):
        self.s, self.r = space, rules
        self.base_top = rules["base_height"]
        self.segs, self.pads, self.columns, self.on_model, self.dropped = [], [], [], [], []

    def _seg(self, a, da, b, db):
        a, b = np.asarray(a, float), np.asarray(b, float)
        if a[2] > b[2]:
            a, da, b, db = b, db, a, da
        if b[2] - a[2] > 1e-3:
            self.segs.append([*a, da, *b, db])

    def pillar_d(self, z, top):
        r = self.r
        t = np.clip((z - self.base_top) / max(top - self.base_top, 1e-6), 0, 1)
        return r["pillar_d_base"] + t * (r["pillar_d_top"] - r["pillar_d_base"])

    def _column_ok(self, xy, top):
        need = self.r["pillar_d_base"] / 2 + self.r["model_clearance"]
        return self.s.ceiling(xy, need, self.base_top) >= top

    def build(self, contacts):
        r = self.r
        need_bar = r["branch_d"] / 2 + r["model_clearance"]
        tips = []
        for c in contacts:
            p = np.array(c["at"])
            a = tip_direction(c["normal"], r["tip_max_tilt_deg"])
            length = min(r["tip_length"], max((p[2] - self.base_top) / max(-a[2], 0.2), 0.3))
            e = p + a * length
            if not self.s.clear(p, e, 0.15, skip=0.7):          # the leaning tip runs back into the part: go straight down
                a = np.array([0, 0, -1.0])
                length = min(r["tip_length"], max(p[2] - self.base_top, 0.3))
                e = p + a * length
            d_e = r["tip_d"] + (r["tip_d_base"] - r["tip_d"]) * length / r["tip_length"]
            tips.append({"c": c, "p": p, "a": a, "e": e, "d_e": d_e})
        # short ones first: a contact too low to branch gets a cone straight to the base
        groups = {}
        for t in tips:
            if t["e"][2] - self.base_top < r["pillar_min_height"] + 0.5:
                self._direct(t)
            else:
                groups.setdefault(tuple(np.floor(t["e"][:2] / r["pillar_pitch"]).astype(int)), []).append(t)
        for cell, members in groups.items():
            centre = (np.array(cell) + 0.5) * r["pillar_pitch"]
            mean = np.mean([t["e"][:2] for t in members], axis=0)
            rest = members
            for xy in (centre, mean):
                rest = self._pillar(xy, rest, need_bar)
                if not rest:
                    break
            for t in rest:                                      # a pillar of its own: under the tip, else moved aside
                ring = [t["e"][:2]] + [t["e"][:2] + d * np.array([np.cos(w), np.sin(w)]) for d in (2.0, r["branch_max_reach"])
                                       for w in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
                if not any(not self._pillar(xy, [t], need_bar) for xy in ring):
                    self._on_model(t)
        self._braces()
        return self

    def _join_z(self, t, xy):
        h = np.linalg.norm(t["e"][:2] - xy)
        return t["e"][2] - h * np.tan(np.radians(self.r["branch_min_angle_deg"])), h

    def _pillar(self, xy, members, need_bar):
        """Try one pillar at xy for these tips; returns the tips it could not take."""
        r = self.r
        take, rest = [], []
        for t in members:
            zj, h = self._join_z(t, xy)
            j = np.array([xy[0], xy[1], zj])
            if zj >= self.base_top + r["pillar_min_height"] and (h < 0.05 or self.s.clear(t["e"], j, need_bar)):
                take.append((t, j, h))
            else:
                rest.append(t)
        if not take:
            return rest
        top = max(j[2] for _, j, _ in take)
        if not self._column_ok(xy, top):
            return members
        foot = np.array([xy[0], xy[1], self.base_top])
        self._seg(foot, r["pillar_d_base"], [xy[0], xy[1], top], self.pillar_d(top, top))
        self.pads.append([float(xy[0]), float(xy[1])])
        self.columns.append({"xy": np.asarray(xy, float), "top": float(top)})
        for t, j, h in take:
            self._tip(t)
            if h >= 0.05:
                self._seg(t["e"], r["branch_d"], j, r["branch_d"])
        return rest

    def _tip(self, t):
        self._seg(t["p"] - t["a"] * self.r["tip_depth"], self.r["tip_d"], t["e"], t["d_e"])
        t["c"]["held"] = t["c"].get("held", "pillar")

    def _direct(self, t):
        """A contact near the base: one cone from the model to the base, on a pad of its own."""
        r = self.r
        p, a = t["p"], t["a"]
        foot = np.array([p[0], p[1], self.base_top])            # straight down, so braces can find it
        upright = self.s.clear(p, foot, 0.15, skip=0.7)
        if not upright:
            foot = p + a * ((p[2] - self.base_top) / max(-a[2], 0.2))
            foot[2] = self.base_top
        else:
            a = np.array([0, 0, -1.0])
        d_foot = min(r["pillar_d_base"], r["tip_d"] + (r["tip_d_base"] - r["tip_d"]) * np.linalg.norm(foot - p) / r["tip_length"] + 0.4)
        self._seg(p - a * r["tip_depth"], r["tip_d"], foot, d_foot)
        self.pads.append([float(foot[0]), float(foot[1])])
        if upright:
            self.columns.append({"xy": foot[:2].copy(), "top": float(p[2] - 0.3)})
        t["c"]["held"] = "cone to the base"

    def _on_model(self, t):
        """No way to the plate: the bar stands on the part below."""
        r = self.r
        z = self.s.floor_below(t["e"], 0.05)
        if z <= 0 or t["e"][2] - z < 0.6:
            self.dropped.append(t["c"])
            t["c"]["held"] = "NOT HELD: no room for a support"
            return
        self._tip(t)
        foot = np.array([t["e"][0], t["e"][1], z - 0.2])
        self._seg(foot, r["tip_d"], t["e"], r["branch_d"])
        t["c"]["held"] = "stands on the part"
        self.on_model.append({"contact": t["c"]["at"], "foot": foot.tolist()})

    def _braces(self):
        r = self.r
        cols = self.columns
        if len(cols) < 2:
            self.n_braces = 0
            return
        xy = np.array([c["xy"] for c in cols])
        tree = cKDTree(xy)
        done, n = set(), 0
        need = r["brace_d"] / 2 + 0.15
        for i in range(len(cols)):
            for j in tree.query_ball_point(xy[i], r["brace_max_span"]):
                if j <= i or (i, j) in done:
                    continue
                done.add((i, j))
                h = np.linalg.norm(xy[i] - xy[j])
                if h < 1.5:
                    continue
                # only nearest neighbours: skip a pair with a third column nearly between them
                mid = (xy[i] + xy[j]) / 2
                if any(k not in (i, j) for k in tree.query_ball_point(mid, h * 0.45)):
                    continue
                z, zhi = self.base_top + r["brace_start"], min(cols[i]["top"], cols[j]["top"]) - 0.4
                if zhi - z < r["brace_min_height"]:
                    continue
                flip = (i + j) % 2 == 0
                while zhi - z >= min(h, r["brace_min_height"]) * 0.99:
                    rise = min(h, zhi - z)
                    za, zb = (z, z + rise) if flip else (z + rise, z)
                    a, b = np.array([*xy[i], za]), np.array([*xy[j], zb])
                    if self.s.clear(a, b, need):
                        self._seg(a, r["brace_d"], b, r["brace_d"])
                        n += 1
                    z += rise + r["brace_gap_z"]
                    flip = not flip
        self.n_braces = n


def generate(mesh, rules, cosmetic_plate=None, space=None):
    """All supports for one placed part. Returns a dict: contacts, segments, pads, pad rule, summary."""
    space = space or Space(mesh)
    cs = Contacts(mesh, space, rules, cosmetic_plate)
    cs.minima()
    E, e, org = cs.starting_edge()
    cs.edges()
    cs.faces()
    b = Builder(space, rules).build(cs.items)
    by = {}
    for c in cs.items:
        by[c["cls"]] = by.get(c["cls"], 0) + 1
    held = {}
    for c in cs.items:
        held[c.get("held", "?")] = held.get(c.get("held", "?"), 0) + 1
    summary = {"contacts": len(cs.items), "by_class": by, "held_by": held, "pillars_and_cones": len(b.columns), "braces": b.n_braces,
               "islands_in_model": int(sum(1 for i in space.islands if i[0] > 0 and i[3] >= rules["min_island_area"])),
               "stand_on_the_part": b.on_model, "not_held": [c["at"] for c in b.dropped]}
    return {"contacts": cs.items, "segs": b.segs, "pads": b.pads,
            "pad_rule": {"top": rules["base_height"], "side0": rules["pad_side"], "grow": rules["pad_grow"]},
            "summary": summary, "ridge": (E, e, org)}


def spacing_stats(points, E, e, org):
    """How a set of contacts is spread: gaps along the starting edge, and nearest-neighbour distance elsewhere."""
    pts = np.asarray(points, float).reshape(-1, 3)
    s, on = along_ridge(E, e, org, pts)
    out = {"on_starting_edge": int(on.sum()), "elsewhere": int((~on).sum())}
    if len(s) > 1:
        g = np.diff(s)
        out["starting_edge_gap_mm_p10_p50_p90_max"] = [round(float(v), 2) for v in (*np.percentile(g, [10, 50, 90]), g.max())]
    rest = pts[~on]
    if len(rest) > 2:
        d = cKDTree(rest).query(rest, k=2)[0][:, 1]
        out["elsewhere_nearest_neighbour_mm_p10_p50_p90"] = [round(float(v), 2) for v in np.percentile(d, [10, 50, 90])]
    return out


def nearest(a, b):
    """For each point of a, the distance to the nearest point of b: percentiles and how many are far."""
    a, b = np.asarray(a, float).reshape(-1, 3), np.asarray(b, float).reshape(-1, 3)
    if len(a) == 0 or len(b) == 0:
        return None
    d = cKDTree(b).query(a)[0]
    far = np.argsort(-d)[:8]
    return {"p50": round(float(np.median(d)), 2), "p90": round(float(np.percentile(d, 90)), 2), "max": round(float(d.max()), 2),
            "within_1mm": int((d <= 1).sum()), "within_3mm": int((d <= 3).sum()), "over_3mm": int((d > 3).sum()), "of": len(a),
            "farthest": [[*np.round(a[i], 1).tolist(), round(float(d[i]), 1)] for i in far]}
