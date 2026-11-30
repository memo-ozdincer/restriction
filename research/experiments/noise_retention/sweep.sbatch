#!/bin/bash -l
#SBATCH --job-name=noise-retention
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m unittest -v
mkdir -p results
pids=()
for seed in 42 43 44 45; do
 python run.py --seed "$seed" --reference reference --out results &
 pids+=("$!")
done
rc=0; for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
[[ "$rc" == 0 ]]
sha256sum results/*.json > results.sha256
