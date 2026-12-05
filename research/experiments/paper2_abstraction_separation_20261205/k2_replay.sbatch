#!/bin/bash
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:10:00
#SBATCH --job-name=ppr2-k2-proof-replay
set -euo pipefail
module load scipy-stack/2026a
export PATH="$HOME/.local/bin:$PATH"
export UV_CACHE_DIR=/scratch/memoozd/rrl/uv-cache-ppr2
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
uv run --no-project --python "$(command -v python)" python k2_replay.py
