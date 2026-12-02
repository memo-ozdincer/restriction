#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/tmp/saunshi-cpu-venv/bin/python
for seed in 42 43 44; do
 for obj in ce rl; do
  [[ $seed == 42 && $obj == ce ]] && continue
  for pair in 'hard free' 'soft01 soft10'; do
   pids=()
   for mode in $pair; do
    [[ ! -f results/$seed-$obj-$mode.json ]]
    "$PY" run.py --seed "$seed" --objective "$obj" --mode "$mode" --out "results/$seed-$obj-$mode.json" > "results/$seed-$obj-$mode.log" 2>&1 & pids+=("$!")
   done
   for pid in "${pids[@]}"; do wait "$pid"; done
  done
 done
done
shasum -a 256 results/*.json results/*.pt > results.sha256
