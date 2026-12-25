#!/bin/bash
# invented worlds for the corrected model, six at a time
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
for k in oneS spread30 spread15 one; do
  for a in 0 5 10 15 20 25; do ../../.venv/bin/python -W ignore code/fair_worlds.py $k $a $((a+5)) > "$1/fw_${k}_$a.txt" 2> "$1/fw_${k}_$a.err" & done; wait
done
