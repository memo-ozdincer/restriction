#!/bin/bash -l
#SBATCH --job-name=revival-cnot-h12
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum run_h12.py PLAN_H12.md sweep_h12.sbatch
python run_h12.py --out results --workers 4
sha256sum results/*.json
