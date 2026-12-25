#!/bin/bash
# the real lists, two at a time
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=3
r() { ../../.venv/bin/python -W ignore code/fair_run.py $2 $3 $4 > "$1/fl_$2_$3_$4.txt" 2> "$1/fl_$2_$3_$4.err"; }
r $1 loans fixed 1 & r $1 loansurveyed fixed 1 & wait
r $1 A own 1 & r $1 A own 2 & wait
r $1 AS own 1 & r $1 Ahindi own 1 & wait
r $1 C own 1 & r $1 loans own 1 & wait
r $1 AS fixed 1 & r $1 C fixed 1 & wait
r $1 Ahindi fixed 1 & wait
