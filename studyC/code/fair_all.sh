#!/bin/bash
# real lists, then invented worlds, six single-core jobs at a time. $1: folder for results
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1; P="../../.venv/bin/python -W ignore"
{ for x in "A 1" "A 2" "loans 1" "loansurveyed 1" "Ahindi 1" "C 1" "A 1 other" "A 1 equal" "AS 1"; do echo "fair_real.py $x"; done
  for s in $(seq 0 19); do for k in oneS spread30 spread15; do echo "fair_worlds.py $k $s $((s+1))"; done; done; } |
xargs -P 6 -I{} sh -c "$P code/{} >> $1/all.txt 2>> $1/all.err"
