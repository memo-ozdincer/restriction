#!/bin/bash -l
#SBATCH --job-name=snapshot-assignment-repro
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
#SBATCH --output=%j.log
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m unittest -v test_run.py
mkdir -p results
pids=()
for seed in 42 43 44 45 46 47 48 49; do
  for mode in fixed independent permute same root-only late-only all-shared; do
    python run.py --seed "$seed" --mode "$mode" --out "results/$mode-$seed.json" >"results/$mode-$seed.log" 2>&1 &
    pids+=("$!")
  done
done
for offset in 1 2 3; do
  for mode in permute same root-only late-only all-shared; do
    python run.py --seed 42 --mode "$mode" --select-offset "$offset" --out "results/$mode-42-offset$offset.json" >"results/$mode-42-offset$offset.log" 2>&1 &
    pids+=("$!")
  done
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
((status == 0)) || exit 1
python audit.py results
python gradient_audit.py results --out results/gradient_audit.json
sha256sum results/*.json results/*.log > results.sha256
