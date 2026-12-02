#!/usr/bin/env python3
"""Summary of an Encrust plate's own report, with the starting-edge tip gaps of each half.
  encrust_summary.py OUTDIR shell=PLACED.stl bezel=PLACED.stl
Edge tips: contacts within 1.2 mm above the part's lower outline (the lowest z of the model in each 0.5 mm of x)."""
import json, sys
from pathlib import Path
import numpy as np, trimesh
def edge_tips(mesh, pts, band=1.2, bin=0.5):
    v = mesh.vertices; x0 = v[:, 0].min()
    # lower outline from densely sampled surface points
    np.random.seed(1); s = mesh.sample(400000); i = ((s[:, 0] - x0) / bin).astype(int); n = i.max() + 1
    low = np.full(n, np.inf); np.minimum.at(low, i, s[:, 2])
    p = np.array(pts); j = np.clip(((p[:, 0] - x0) / bin).astype(int), 0, n - 1)
    e = p[p[:, 2] < low[j] + band]
    return e[np.argsort(e[:, 0])], (v[:, 0].min(), v[:, 0].max())
def main():
    out = Path(sys.argv[1]); stls = dict(a.split("=", 1) for a in sys.argv[2:])
    r = json.loads((out / "report.json").read_text()); c = r["cured"]
    print(out.name, "| islands", c["islands"], "cups", c["suction_cups"], "resin mm3", round(c["resin_mm3"]), "layers", r["slicing"]["layers"], "risks", [(x["kind"], x["layer"]) for x in c["risks"]][:8])
    res = {}
    for m in r["models"]:
        nm = next((k for k, f in stls.items() if Path(f).stem == Path(m["input"]).stem), Path(m["input"]).stem)
        s = m.get("supports", {})
        print(f"  {nm}: contacts {s.get('contacts')}, standing {s.get('standing')}, trunks {s.get('trunks')}, lifted {s.get('lifted_mm', 0):.3f}, unplaced {list(zip(s.get('no_room_why', []), [[round(q, 2) for q in p] for p in s.get('no_room_at_mm', [])]))}")
        if nm in stls and s.get("contacts"):
            e, (xa, xb) = edge_tips(trimesh.load(stls[nm]), s["contacts_at_mm"])
            g = np.diff(np.concatenate([[xa], e[:, 0], [xb]]))
            print(f"    starting edge ({xb - xa:.1f} mm in x): {len(e)} tips; gap between neighbours median {np.median(g[1:-1]):.2f}, p90 {np.percentile(g[1:-1], 90):.2f}, max {g[1:-1].max():.2f} mm; edge ends to first/last tip {g[0]:.2f} / {g[-1]:.2f} mm")
            res[nm] = e.tolist()
    (out / "edge_tips.json").write_text(json.dumps(res))
if __name__ == "__main__":
    main()
