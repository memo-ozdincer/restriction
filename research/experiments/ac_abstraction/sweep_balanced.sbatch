#!/bin/bash -l
#SBATCH --job-name=ac-abstraction-balanced
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
sha256sum -c source_balanced.sha256
python -c 'import sys,numpy; print(sys.version); print(numpy.__version__)'
python -m unittest test_balanced -v
python train_balanced.py --workers 12 --steps 1800 --modes random frequency endogenous --out results
date --iso-8601=seconds
sha256sum results/*.json
