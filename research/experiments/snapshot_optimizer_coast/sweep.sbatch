#!/bin/bash -l
#SBATCH --job-name=snapshot-coast
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import numpy,sys; print(sys.version,numpy.__version__)'
python -m unittest -v test_run.py
python run.py --workers 56 --out results/coast.json
sha256sum results/coast.json > results.sha256
