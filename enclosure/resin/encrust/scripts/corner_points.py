#!/usr/bin/env python3
"""corner_points.py INPUTS_DIR OUT.json [--brace 9.0] [--stub 4.0]: the few support points of a half standing on a corner.

Three kinds, all in plate mm on the placed model:
  start  one under every place where the model begins in mid-air (a vertex lower than all its neighbours),
  stub   a cluster (1.2 mm apart) on the down-looking surface within STUB mm of the lowest point,
  brace  on the outer side wall's down-looking stretch, every BRACE mm, to steady the part against the peel.
Stub and brace points keep off the snap rim (bezel: model z under 2.4; shell: over -0.6) and off the outside face.
Start points go wherever the model starts, the rim included; those are listed."""
import json, sys
from pathlib import Path
import numpy as np, trimesh
from scipy.spatial import ConvexHull
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT.parent / "slicer")); import pwsz
RIM = {"bezel": lambda z: z < 2.4, "shell": lambda z: z > -0.6}
BAND = {"bezel": (3.0, 4.7), "shell": (-5.2, -2.0)}          # the outer side wall away from the rim and the face's edge


def spaced(pts, gap, have=()):
    out = list(have)
    for q in pts:
        if all(np.linalg.norm(q - r) >= gap for r in out):
            out.append(q)
    return out[len(have):]


def lowest_places(m, tie=0.002):
    """Where the mesh begins in mid-air, lowest first: vertices with nothing lower beside them. Neighbours within
    `tie` mm of each other count as one place (a level edge has no single lowest vertex, and its start was missed:
    plate AE's back, 28 mm up); its middle-most vertex stands for it."""
    V, nb, seen, out = m.vertices, m.vertex_neighbors, set(), []
    for i in np.argsort(V[:, 2]):
        if i in seen:
            continue
        group, todo, low = {i}, [i], True
        while todo:
            for j in nb[todo.pop()]:
                if V[j][2] < V[i][2] - 1e-6:
                    low = False
                elif V[j][2] <= V[i][2] + tie and j not in group:
                    group.add(j); todo.append(j)
        seen |= group
        if low:
            g = V[sorted(group)]; out.append(g[np.linalg.norm(g - g.mean(0), axis=1).argmin()])
    return out


def main():
    inp, out = Path(sys.argv[1]), Path(sys.argv[2])
    arg = lambda n, d: float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d  # noqa: E731
    brace, stub = arg("--brace", 9.0), arg("--stub", 4.0)
    p = json.loads((inp / "profile/profile.json").read_text()); res = {}
    for nm, pp in p["parts"].items():
        m = trimesh.load(inp / f"{nm}_placed.stl"); m.merge_vertices(); V = m.vertices; pose = pp["pose"]
        mz = lambda q: pwsz.to_model(pose, np.atleast_2d(q))[:, 2]  # noqa: E731
        mins = lowest_places(m)
        starts = spaced(mins, 1.5)
        np.random.seed(1); s, f = trimesh.sample.sample_surface(m, 400000); n = m.face_normals[f]
        zmod = mz(s); xy = pwsz.to_model(pose, s)[:, :2]
        ref = trimesh.load(inp / "profile" / pp["reference_stl"]); hull = ConvexHull(ref.vertices[:, :2])
        edge = (hull.equations[:, :2] @ xy.T + hull.equations[:, 2:3]).max(0) > -0.6          # on the outer outline
        ok = (n[:, 2] < -0.35) & ~RIM[nm](zmod)
        low = V[:, 2].min()
        near = ok & (np.linalg.norm(s - mins[0], axis=1) < stub)
        st = spaced(s[near][np.argsort(s[near][:, 2])], 1.2, starts)
        wall = ok & edge & (zmod > BAND[nm][0]) & (zmod < BAND[nm][1]) & (s[:, 2] > low + stub)
        br = spaced(s[wall][np.argsort(s[wall][:, 2])], brace, starts + st)
        res[nm] = np.array(starts + st + br).round(4).tolist()
        rim = [q for q in starts if RIM[nm](mz(q)[0])]
        print(f"{nm}: {len(starts)} starts ({len(rim)} on the rim: " + ", ".join(f"{q[2] - low:.0f} mm up" for q in rim) + f"), {len(st)} stub, {len(br)} brace (up to {max((q[2] for q in br), default=low) - low:.0f} mm) -> {len(res[nm])}")
    out.write_text(json.dumps(res))


if __name__ == "__main__":
    main()
