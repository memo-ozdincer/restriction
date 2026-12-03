#!/bin/bash -l
#SBATCH --job-name=access-perm-n8
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname;date --iso-8601=seconds
sha256sum -c source.sha256
for m in full-topk T4-stop legal-topk legal-unique; do python -u run.py --mode "$m" --out "$m" > "$m.log" 2>&1 & done
wait
for m in full-topk T4-stop legal-topk legal-unique; do test -f "$m/report.json"; done
