#!/bin/bash -l
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m unittest -v
mkdir -p results
pids=()
for s in 42 43 44 45; do
 for m in fixed noise10 noise30 logit; do
  python run.py --mode "$m" --seed "$s" --out "results/$m-$s.json" &
  pids+=("$!")
 done
done
rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done
[[ "$rc" == 0 ]]
python audit.py results
sha256sum results/*.json > results.sha256
