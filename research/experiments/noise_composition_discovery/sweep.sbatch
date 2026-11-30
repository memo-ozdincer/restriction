#!/bin/bash -l
#SBATCH --job-name=noise-composition
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p results
python -m unittest -v
pids=()
for d in mixed implication mod3 mul5 compare functions minimax; do
 for seed in 42 43 44; do
  for mode in fixed noise30; do
   python run.py --domain "$d" --seed "$seed" --mode "$mode" --out "results/$d-$seed-$mode.json" &
   pids+=("$!")
  done
 done
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
sha256sum results/*.json > results.sha256
exit "$rc"
