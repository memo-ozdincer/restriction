#!/bin/bash -l
#SBATCH --job-name=noise-rollout-capture
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p captured
python rollout_capture.py --source policies/tiny-noise30.json --out captured/tiny-noise30.json
sha256sum captured/*.json > captured.sha256
