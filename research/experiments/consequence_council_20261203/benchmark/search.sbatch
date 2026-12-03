#!/bin/bash -l
#SBATCH --job-name=closure-cnot8
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:12:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import numpy,sys;print(sys.version,numpy.__version__)'
sha256sum search.py exact_search.cpp search_inputs.json weights.npz search.sbatch SEARCH_PLAN.md
g++ -O3 -std=c++17 exact_search.cpp -o exact_search
python search.py --workers 100
find runs -type f -print0 | sort -z | xargs -0 sha256sum > RAW_SHA256SUMS
sha256sum search_summary.json RAW_SHA256SUMS
