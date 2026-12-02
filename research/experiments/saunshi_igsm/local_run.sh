#!/bin/bash
# Exact run command used after local smoke, with shared local venv.
set -euo pipefail
cd "$(dirname "$0")"
mkdir local_results
shasum -a256 -c source.sha256
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
pids=()
for a in tied6 untied6; do
 /tmp/saunshi-cpu-venv/bin/python run.py --arch "$a" --prefix ce --seed 42 --budget local --threads 1 --out "local_results/$a-ce-42.json" >"local_results/$a-ce-42.txt" 2>&1 & pids+=("$!")
done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
