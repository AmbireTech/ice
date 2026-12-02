#!/usr/bin/env python3
"""Extra support points for the starting edge of each half, from a first Encrust run's contacts.
  edge_points.py RUN_DIR shell=PLACED.stl bezel=PLACED.stl [--max-gap 1.0] [--rise 6.0]  ->  RUN_DIR/edge_points.json, prints --support-at flags
The starting edge is the part's lower outline (lowest model point in each 0.25 mm of x) up to RISE mm above the
part's lowest point, so the rounded corners count. A point goes into every stretch of it that has no tip within
MAX_GAP: stretches are split evenly so no gap between neighbouring tips stays above MAX_GAP."""
import json, sys
from pathlib import Path
import numpy as np, trimesh
sys.path.insert(0, str(Path(__file__).resolve().parent)); from encrust_summary import edge_tips
def main():
    a = sys.argv[1:]; run = Path(a[0])
    mg = float(a[a.index("--max-gap") + 1]) if "--max-gap" in a else 1.0
    rise = float(a[a.index("--rise") + 1]) if "--rise" in a else 6.0
    stls = dict(x.split("=", 1) for x in a[1:] if "=" in x)
    rep = json.loads((run / "report.json").read_text()); out = {}
    for m in rep["models"]:
        nm = next((k for k, f in stls.items() if Path(f).stem == Path(m["input"]).stem), None)
        if nm is None: continue
        mesh = trimesh.load(stls[nm]); np.random.seed(1); s = mesh.sample(1500000)      # seeded: the same points every run
        x0 = mesh.bounds[0, 0]; i = ((s[:, 0] - x0) / 0.25).astype(int)
        order = np.lexsort((s[:, 2], i)); first = np.r_[True, np.diff(i[order]) > 0]
        low = s[order][first]                                   # the lower outline, one point per 0.25 mm of x
        low = low[low[:, 2] < mesh.bounds[0, 2] + rise]
        tips, _ = edge_tips(mesh, m["supports"]["contacts_at_mm"])
        xs = np.r_[low[0, 0] - mg / 2, tips[(tips[:, 0] >= low[0, 0]) & (tips[:, 0] <= low[-1, 0])][:, 0], low[-1, 0] + mg / 2]
        pts = []
        for xa, xb in zip(xs[:-1], xs[1:]):
            if xb - xa > mg:
                n = int(np.ceil((xb - xa) / mg)) - 1
                for t in np.arange(1, n + 1) / (n + 1):
                    pts.append(low[np.abs(low[:, 0] - (xa + t * (xb - xa))).argmin()].round(3).tolist())
        out[nm] = pts
        print(f"{nm}: outline x {low[0,0]:.1f}-{low[-1,0]:.1f} mm (z up to {low[:,2].max():.2f}), {len(tips)} edge tips, {len(pts)} points added", file=sys.stderr)
    (run / "edge_points.json").write_text(json.dumps(out))
    print(" ".join(f"--support-at={p[0]},{p[1]},{p[2]}" for v in out.values() for p in v))
if __name__ == "__main__":
    main()
