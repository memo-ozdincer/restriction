#!/bin/bash -l
#SBATCH --job-name=ac-barrier
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import sys,numpy; print(sys.version); print(numpy.__version__)'
sha256sum graph.py run.py test_graph.py PLAN.md sweep.sbatch
python -m unittest -v test_graph.py
python run.py --workers 4 --out results
sha256sum results/* > results.sha256
date --iso-8601=seconds
