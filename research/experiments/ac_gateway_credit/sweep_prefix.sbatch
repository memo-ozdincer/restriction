#!/bin/bash -l
#SBATCH --job-name=ac-gateway-prefix
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
sha256sum graph.py run_prefix.py test_prefix.py PLAN_PREFIX.md sweep_prefix.sbatch
python -c 'import sys,numpy; print(sys.version); print(numpy.__version__)'
python -m unittest test_prefix -v
python run_prefix.py --workers 4 --out results
sha256sum results/*
date --iso-8601=seconds
