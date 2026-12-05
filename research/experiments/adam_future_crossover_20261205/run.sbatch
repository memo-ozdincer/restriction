#!/bin/bash -l
#SBATCH --job-name=adam-future-cross
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c source.sha256
hostname
lscpu | head -n 22 || true
python -c 'import numpy,sys; print(sys.version,numpy.__version__)'
python run.py
