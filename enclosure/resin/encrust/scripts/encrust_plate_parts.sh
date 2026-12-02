#!/bin/zsh
# encrust_plate_parts.sh OUTDIR SUPPORTS.toml POINTS.json|- SHELL.stl BEZEL.stl COUPON.stl
# Each half becomes an Encrust project with its own supports (automatic, plus that half's points from POINTS.json
# {"shell": [[x,y,z],..], "bezel": [..]}); the coupon a project with none; the three are sliced on one plate.
# (--support-at given beside several models is applied to every one of them, the coupon too.)
set -e
R=${0:A:h:h:h}                                   # enclosure/resin
E=${ENCRUST:-$HOME/src/slicer-eval/Encrust/target/release/encrust}
O=$1; S=$2; P=$3; SHELL_STL=$4; BEZEL_STL=$5; COUPON=$6; mkdir -p $O
export ENC_HOME=${ENCRUST_HOME:-$HOME/src/slicer-eval/encrust-home}
COMMON=(--printer anycubic-photon-mono-m7-pro --material $R/encrust/resin_print11.toml --no-progress --json)
: > $O/command.txt
for nm in shell bezel; do
  [ $nm = shell ] && STL=$SHELL_STL || STL=$BEZEL_STL
  AT=()
  [ "$P" != "-" ] && AT=($(/usr/bin/python3 -c "
import json,sys
print(' '.join('--support-at=%s,%s,%s'%tuple(p) for p in json.load(open(sys.argv[1])).get(sys.argv[2],[])))" $P $nm))
  [ -n "$ONLY_AT" ] && AT+=(--support-only-at)      # ONLY_AT=1: stand exactly the listed points, no automatic placement
  CMD=($E estimate $STL $COMMON --support-profile $S $AT --project-out $O/$nm.encrust)
  print -r -- "${CMD[@]}" >> $O/command.txt
  HOME=$ENC_HOME "${CMD[@]}" > $O/$nm.json 2> $O/$nm.err
done
CMD=($E estimate $COUPON $COMMON --project-out $O/coupon.encrust)
print -r -- "${CMD[@]}" >> $O/command.txt
HOME=$ENC_HOME "${CMD[@]}" > $O/coupon.json 2> $O/coupon.err
CMD=($E slice $O/shell.encrust $O/bezel.encrust $O/coupon.encrust $COMMON --no-anti-alias -o $O/plate.pwsz)
print -r -- "${CMD[@]}" >> $O/command.txt
HOME=$ENC_HOME "${CMD[@]}" > $O/report.json 2> $O/stderr.log
