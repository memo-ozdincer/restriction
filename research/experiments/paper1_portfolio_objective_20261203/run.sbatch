#!/bin/bash -l
#SBATCH --job-name=paper1-portfolio
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 MKL_NUM_THREADS=8
hostname;date --iso-8601=seconds
sha256sum -c source.sha256
g++ -O3 -std=c++17 -DLOCAL_WIDTH=5 compiler.cpp -o compiler
pids=()
for m in mean_loo max_loo;do
 for l in .3 1 3;do python -u run.py "$m" --lr-scale "$l" --out "$m-$l" > "$m-$l.log" 2>&1 & pids+=("$!");done
done
for m in compiled frozen;do python -u run.py "$m" --out "$m-1" > "$m-1.log" 2>&1 & pids+=("$!");done
for p in "${pids[@]}";do wait "$p";done
test "$(find . -name report.json.gz | wc -l)" -eq 8
date --iso-8601=seconds
