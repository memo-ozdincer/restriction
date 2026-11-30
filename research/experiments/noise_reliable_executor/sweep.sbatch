#!/bin/bash -l
#SBATCH --job-name=nand-reliable
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=01:00:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python train_sweep.py
sha256sum training/*.json > training.sha256
python eval_sweep.py
sha256sum results/*.json > results.sha256
