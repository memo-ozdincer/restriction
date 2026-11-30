#!/bin/bash -l
#SBATCH --job-name=peer-puzzles
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c source.sha256
mkdir -p results
for domain in sliding hanoi sokoban; do python run.py --domain "$domain" --out "results/$domain.json" > "results/$domain.txt" 2>&1 & done
wait
for domain in sliding hanoi sokoban; do test -s "results/$domain.json"; done
sha256sum results/* > results.sha256
