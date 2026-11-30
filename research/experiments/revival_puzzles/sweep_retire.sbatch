#!/bin/bash -l
#SBATCH --job-name=revival-puzzle-retire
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
sha256sum -c source_retire.sha256
python -m unittest test_retire -v
python retire.py --domain sliding --out results/sliding.json --workers 8 &
a=$!
python retire.py --domain sokoban --out results/sokoban.json --workers 8 &
b=$!
wait "$a"
wait "$b"
sha256sum results/*.json
