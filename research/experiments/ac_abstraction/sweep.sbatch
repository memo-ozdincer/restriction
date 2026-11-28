#!/bin/bash -l
#SBATCH --job-name=ac-abstraction-pilot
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
sha256sum environment.py train.py test_environment.py PLAN.md sweep.sbatch
python -c 'import sys,numpy; print(sys.version); print(numpy.__version__)'
python -m unittest test_environment -v
python train.py --workers 16 --steps 1800 --out results
date --iso-8601=seconds
sha256sum results/*.json
