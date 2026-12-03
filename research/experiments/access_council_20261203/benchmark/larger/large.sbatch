#!/bin/bash -l
#SBATCH --job-name=access-L6-delayed
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname; date --iso-8601=seconds
python -c 'import numpy,sys;print(sys.version,numpy.__version__)'
sha256sum run.py L_inputs.json L_weights.npz large.sbatch PLAN.md
python run.py --top L --workers 100
find L_runs -type f -print0 | sort -z | xargs -0 sha256sum > RAW_SHA256SUMS
sha256sum L_summary.json RAW_SHA256SUMS
