#!/bin/bash -l
#SBATCH --job-name=compiled-terminal-GL8
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 MKL_NUM_THREADS=8
hostname;date --iso-8601=seconds
sha256sum run.py network.py PLAN.md sweep.sbatch compiler.cpp data.npz weights.npz
g++ -O3 -std=c++17 -DLOCAL_WIDTH=5 compiler.cpp -o compiler
for m in raw compiled frozen;do python -u run.py "$m" --out "$m" > "$m.log" 2>&1 & done
wait
for m in raw compiled frozen;do test -f "$m/report.json.gz";done
