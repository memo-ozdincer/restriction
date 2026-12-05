#!/bin/bash -l
#SBATCH --job-name=adam-timing
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date -Is
lscpu | head -22 || true
python -V
python -c 'import numpy; print(numpy.__version__)'
sha256sum -c stage.sha256
python run.py prepare
python run.py predict
sha256sum predictions/* > predictions.sha256
python run.py evaluate
python analyze.py
date -Is
