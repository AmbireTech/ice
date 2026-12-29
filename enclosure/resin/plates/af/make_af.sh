#!/bin/zsh
# make_af.sh any|sat : plate AF (two fronts on opposite lower corners), after setup.py. Settings as plate AE.
set -e; setopt pipefail
E=${0:A:h:h:h:h:h}/encrust; O=${0:A:h}; T=$1; PY=/usr/bin/python3; cd $E:h
ENC=$HOME/src/slicer-eval/Encrust/target/release/encrust; EH=$HOME/src/slicer-eval/encrust-home; mkdir -p $O/$T/base
if [ $T = any ]; then export ENCRUST_PRINTER=anycubic-photon-mono-m7-pro ENCRUST_MATERIAL=$E/resin_print11.toml
else export ENCRUST_PRINTER=elegoo-saturn-4-ultra-16k ENCRUST_MATERIAL=$E/resin_saturn_print9_soft.toml; fi
pids=()
for n in frontL frontR; do $PY encrust/scripts/place_all.py $O/$T/in/${n}_placed.stl encrust/supports_reference_weight.toml $O/$T/in/points.json $n $O/$T/base/$n.encrust & pids+=($!); done
for p in $pids; do wait $p; done
S=(--printer $ENCRUST_PRINTER --material $ENCRUST_MATERIAL --no-anti-alias --no-progress)
if [ $T = any ]; then
  HOME=$EH $ENC slice $O/any/base/{frontL,frontR}.encrust $S -o $O/any/base/plate.pwsz > $O/any/slice.log 2>&1
  mkdir -p $O/any/v2
  $PY encrust/scripts/stack_to_pwsz.py $O/any/base/plate.pwsz $O/any/v2/ref.pwsz --work $O/any/v2/work --tool "Encrust 0.9.0" --profile $O/any/in/profile
  $PY encrust/scripts/add_slab.py $O/any/v2/ref.pwsz $O/any/v2/slab.pwsz
  $PY encrust/scripts/set_settings.py $O/any/v2/slab.pwsz $O/any/R.pwsz --exposure 2.2 --bottom 4,35 --rest 2.0 --bottom-rest 30 --down 6 --lift 8,2 --bottom-lift 12,1,10
  $PY encrust/scripts/set_settings.py $O/any/R.pwsz $O/any/AF.pwsz --exposure 2.8 --transition 4
else
  HOME=$EH $ENC slice $O/sat/base/{frontL,frontR}.encrust $S -o $O/sat/base/AF.goo > $O/sat/slice.log 2>&1
  $PY encrust/scripts/goo_bottom_rest.py $O/sat/base/AF.goo 1.2
  $PY encrust/scripts/goo_slab.py $O/sat/base/AF.goo $O/sat/AF.goo --layers 20
  HOME=$EH $ENC info $O/sat/AF.goo
fi
