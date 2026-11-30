#!/bin/bash -l
#SBATCH --job-name=ac-merge-weight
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
date --iso-8601=seconds
python -c 'import sys,numpy,scipy; print(sys.version); print(numpy.__version__,scipy.__version__)'
sha256sum merge_loop.py MERGE_PLAN.md merge_sweep.sbatch native/* checkpoints/*
python merge_loop.py --workers 40 --out results
date --iso-8601=seconds
sha256sum results/* > results.sha256
