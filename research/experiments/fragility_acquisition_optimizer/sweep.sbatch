#!/bin/bash -l
#SBATCH --job-name=fragility-acquisition
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m unittest -v
mkdir -p results
pids=()
for seed in 42 43 44 45; do
 for mode in fixed all; do
  for opt in adam current skipzero; do
   python run.py --mode "$mode" --optimizer "$opt" --seed "$seed" --out "results/$mode-$opt-$seed.json" &
   pids+=("$!")
  done
 done
done
rc=0; for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
[[ "$rc" == 0 ]]
python audit.py results
sha256sum results/* > results.sha256
