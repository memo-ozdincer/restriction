#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
#SBATCH --job-name=dt-trigger-fresh
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export UV_CACHE_DIR=/scratch/memoozd/rrl/.uv-cache OMP_NUM_THREADS=64 MKL_NUM_THREADS=64 OPENBLAS_NUM_THREADS=1 THREADS=64
sha256sum -c inputs.sha256
"$HOME/.local/bin/uv" run --no-project --python "$(command -v python)" python -u fresh.py
sha256sum fresh.json fresh_raw.npz
