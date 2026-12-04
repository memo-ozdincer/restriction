#!/bin/bash -l
#SBATCH --job-name=tac-grad-proj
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
python -u run.py --prior /scratch/memoozd/rrl/frontier-tac1a-20261203 --cross /scratch/memoozd/rrl/frontier-tac-optimizer-replay-20261203 --out results
sha256sum results/* > outputs.sha256
date --iso-8601=seconds
