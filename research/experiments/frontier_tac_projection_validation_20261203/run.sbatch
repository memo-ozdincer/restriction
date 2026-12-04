#!/bin/bash -l
#SBATCH --job-name=tac-proj-val
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname; date --iso-8601=seconds
sha256sum -c inputs.sha256
mkdir results
pids=()
for scale in 1 3; do
 for pre in 5 15 25 35; do
  python -u run.py --prior /scratch/memoozd/rrl/frontier-tac1a-20261203 --scale "$scale" --pre "$pre" --out "results/s${scale}_pre${pre}" >"s${scale}_pre${pre}.log" 2>&1 & pids+=("$!")
 done
done
for p in "${pids[@]}"; do wait "$p"; done
sha256sum results/*/* > outputs.sha256
date --iso-8601=seconds
