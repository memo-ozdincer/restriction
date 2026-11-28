#!/bin/bash -l
#SBATCH --job-name=latent-snapshots
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
#SBATCH --output=%j.log
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
python -m unittest -v test_run.py
mkdir -p results
pids=()
for seed in 42 43 44 45; do
  for mode in fixed independent same unrelated scrambled same-switch; do
    python run.py --seed "$seed" --mode "$mode" --out "results/$mode-$seed.json" >"results/$mode-$seed.log" 2>&1 &
    pids+=("$!")
  done
done
status=0
for pid in "${pids[@]}"; do
  wait "$pid" || status=1
done
if ((status != 0)); then exit 1; fi
sha256sum results/*.json results/*.log > results.sha256
python audit.py results
