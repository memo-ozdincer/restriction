#!/bin/bash -l
#SBATCH --job-name=peer-math
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname; date --iso-8601=seconds
python -c 'import sys,numpy,scipy;print(sys.version,numpy.__version__,scipy.__version__)'
sha256sum -c sources.sha256
python -m unittest test_peer.py
python run.py --out results
find results -type f -print0 | sort -z | xargs -0 sha256sum > results.sha256
