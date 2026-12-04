#!/bin/bash -l
#SBATCH --job-name=overcook-harvest
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname; date --iso-8601=seconds
sha256sum -c source.sha256
(cd source;sha256sum -c input.sha256;sha256sum -c replay.sha256)
python -c 'import sys,numpy;print(sys.version,numpy.__version__)'
python -u run.py --source source --out results
