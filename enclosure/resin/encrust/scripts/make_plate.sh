#!/bin/zsh
# make_plate.sh OUTDIR INPUTS_DIR PROFILE_EVAL_DIR SUPPORTS.toml [EDGE_MAX_GAP]
# 1 automatic supports per half (Encrust places the contacts)            -> OUTDIR/auto
# 2 that contact list minus contacts on outward-leaning (cosmetic-side) surfaces, stood again point by point
#   (--support-only-at; head-blocked points nudged 0.3 mm steps along x)  -> OUTDIR/base
# 3 with EDGE_MAX_GAP: plus points on each half's starting edge wherever neighbouring tips are farther apart -> OUTDIR/edge
# The plate (halves + coupon without supports) is OUTDIR/plate.pwsz with OUTDIR/report.json.
set -e
R=${0:A:h:h:h}; W=${0:A:h:h}                     # enclosure/resin, enclosure/resin/encrust (scripts/ is beside this file)
E=${ENCRUST:-$HOME/src/slicer-eval/Encrust/target/release/encrust}; ENC_HOME=${ENCRUST_HOME:-$HOME/src/slicer-eval/encrust-home}; PY=/usr/bin/python3
O=$1; IN=$2; PE=$3; S=$4; GAP=$5; mkdir -p $O
COUPON=${COUPON:-$IN/coupon_placed.stl}       # the coupon, already placed (place_inputs.py writes it)
COMMON=(--printer anycubic-photon-mono-m7-pro --material $R/encrust/resin_print11.toml --no-progress --json)
$W/scripts/encrust_plate_parts.sh $O/auto $S - $IN/shell_placed.stl $IN/bezel_placed.stl $COUPON
stage() {   # stage NAME POINTS.json
  mkdir -p $O/$1
  for nm in shell bezel; do $PY $W/scripts/place_all.py $IN/${nm}_placed.stl $S $2 $nm $O/$1/$nm.encrust; done
  cp $O/auto/coupon.encrust $O/$1/coupon.encrust
  HOME=$ENC_HOME $E slice $O/$1/shell.encrust $O/$1/bezel.encrust $O/$1/coupon.encrust $COMMON --no-anti-alias -o $O/$1/plate.pwsz > $O/$1/report.json 2> $O/$1/stderr.log
}
$PY $W/scripts/filter_contacts.py $O/auto $PE $O/base_points.json
stage base $O/base_points.json
LAST=base
if [ -n "$GAP" ]; then
  $PY $W/scripts/edge_points.py $O/base shell=$IN/shell_placed.stl bezel=$IN/bezel_placed.stl --max-gap $GAP > /dev/null
  $PY $W/scripts/filter_contacts.py $O/auto $PE $O/edge_points_all.json $O/base/edge_points.json
  stage edge $O/edge_points_all.json
  LAST=edge
fi
cp $O/$LAST/plate.pwsz $O/plate.pwsz; cp $O/$LAST/report.json $O/report.json; for nm in shell bezel; do cp $O/$LAST/$nm.json $O/$nm.json; done
echo "plate from stage $LAST"
$PY $W/scripts/encrust_summary.py $O shell=$IN/shell_placed.stl bezel=$IN/bezel_placed.stl
$PY $W/scripts/outer_count.py $PE $O | grep contacts
