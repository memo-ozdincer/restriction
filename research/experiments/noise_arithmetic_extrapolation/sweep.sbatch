#!/bin/bash -l
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m unittest -v
mkdir -p results
pids=()
for file in policies/*.json; do
 python run.py --source "$file" --out "results/$(basename "$file")" &
 pids+=("$!")
done
rc=0; for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
[[ "$rc" == 0 ]]
sha256sum results/*.json > results.sha256
