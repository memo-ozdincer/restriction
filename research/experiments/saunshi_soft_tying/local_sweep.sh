#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/tmp/saunshi-cpu-venv/bin/python
mkdir -p results
for pair in 'hard free' 'soft01 soft10'; do
 pids=()
 for mode in $pair; do
  "$PY" run.py --seed 42 --objective ce --mode "$mode" --out "results/42-ce-$mode.json" > "results/42-ce-$mode.log" 2>&1 & pids+=("$!")
 done
 for pid in "${pids[@]}"; do wait "$pid"; done
done
shasum -a 256 results/*.json results/*.pt > results.sha256
