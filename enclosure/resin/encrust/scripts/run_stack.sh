#!/bin/zsh
# run_stack.sh STACK OUTDIR NAME "TOOL" "TITLE": any tool's layers -> reference container -> check. Skips finished steps.
set -e
W=${0:A:h:h}; cd $W
S=$1; O=$2; N=$3; TOOL=$4; T=$5; PE=${PROFILE:-profile_eval}
[ -f $O/$N.pwsz ] || /usr/bin/python3 scripts/stack_to_pwsz.py $S $O/$N.pwsz --work $O/work --tool "$TOOL" --profile $PE > $O/convert.log 2>&1
[ -f "$O/$N - views bezel.png" ] || /usr/bin/python3 scripts/eval_check.py $O/$N.pwsz --work $O/work --profile $PE --title "$T" > $O/check.log 2>&1
echo "$N done"
