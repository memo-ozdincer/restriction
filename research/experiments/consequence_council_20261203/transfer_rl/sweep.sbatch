#!/bin/bash -l
#SBATCH --job-name=connect4-interface-transfer
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname;date --iso-8601=seconds
sha256sum run.py baseline.py PLAN.md sweep.sbatch checkpoint-0.npz checkpoint-1024.npz roots.json Test_L3_R1.txt official_analysis.txt old_results.json
for m in continue reset-all pristine freeze reset-freeze;do python -u run.py --mode "$m" --out "$m" > "$m.log" 2>&1 & done
wait
for m in continue reset-all pristine freeze reset-freeze;do test -f "$m/report.json";done
