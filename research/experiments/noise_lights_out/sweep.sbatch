#!/bin/bash -l
#SBATCH --job-name=noise-lights-out
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
hostname
date --iso-8601=seconds
python -m unittest -v
mkdir -p results
pids=()
for s in 42 43 44 45; do
 for m in fixed noise matched; do
  python run.py --mode "$m" --seed "$s" --out "results/$m-$s.json" &
  pids+=("$!")
 done
done
rc=0; for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
[[ "$rc" == 0 ]]
python audit.py results
sha256sum results/*.json > results.sha256
