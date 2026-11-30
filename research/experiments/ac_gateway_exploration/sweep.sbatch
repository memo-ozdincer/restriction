#!/bin/bash -l
#SBATCH --job-name=ac-gateway-temp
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
sha256sum -c source.sha256
python -c 'import sys,numpy; print(sys.version); print(numpy.__version__)'
python -m unittest test_train -v
python train.py --workers 4 --out results
python dp_audit.py --workers 8 --out results --historical historical
date --iso-8601=seconds
find results -type f -print0 | sort -z | xargs -0 sha256sum > results.sha256
