#!/bin/zsh
# make_goo.sh OUTDIR INPUTS_DIR STAGE_DIR DX DY [NAME.goo]
# A plate already cut for the Anycubic (make_plate.sh: STAGE_DIR = its OUTDIR/base or OUTDIR/edge, INPUTS_DIR = the
# placed STLs it was cut from), cut again for the Elegoo Saturn 4 Ultra 16K: both halves and their support points
# moved by DX, DY mm (the Saturn's plate is smaller: 211.68 x 118.37 mm), the same points stood again, no coupon.
set -e
R=${0:A:h:h:h}; W=${0:A:h:h}
E=${ENCRUST:-$HOME/src/slicer-eval/Encrust/target/release/encrust}; ENC_HOME=${ENCRUST_HOME:-$HOME/src/slicer-eval/encrust-home}; PY=/usr/bin/python3
O=$1; IN=$2; ST=$3; DX=$4; DY=$5; NAME=${6:-plate.goo}; mkdir -p $O
export ENCRUST_PRINTER=elegoo-saturn-4-ultra-16k ENCRUST_MATERIAL=${SATURN_RESIN:-$W/resin_saturn_print9.toml}
$PY - $IN $ST $O $DX $DY <<'P'
import json, sys, trimesh
from pathlib import Path
i, st, o = map(Path, sys.argv[1:4]); dx, dy = map(float, sys.argv[4:6]); pts = {}
for nm in ("shell", "bezel"):
    m = trimesh.load(i / f"{nm}_placed.stl"); m.apply_translation([dx, dy, 0]); m.export(o / f"{nm}_placed.stl")
    pts[nm] = [[p[0] + dx, p[1] + dy, p[2]] for p in json.loads((st / f"{nm}.points.json").read_text())["points"]]
    print(f"{nm}: bounds {m.bounds.round(2).tolist()}, {len(pts[nm])} points")
(o / "points.json").write_text(json.dumps(pts))
P
for nm in shell bezel; do $PY $W/scripts/place_all.py $O/${nm}_placed.stl ${SUPPORTS:-$W/supports_reference_weight.toml} $O/points.json $nm $O/$nm.encrust; done
HOME=$ENC_HOME $E slice $O/shell.encrust $O/bezel.encrust --printer $ENCRUST_PRINTER --material $ENCRUST_MATERIAL --no-anti-alias --no-progress --json -o $O/$NAME > $O/report.json 2> $O/stderr.log
$PY $W/scripts/goo_bottom_rest.py $O/$NAME ${BOTTOM_REST:-1.2}
HOME=$ENC_HOME $E info $O/$NAME
