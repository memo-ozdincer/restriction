#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:50:00
#SBATCH --job-name=adam-private-rule
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export UV_CACHE_DIR=/scratch/memoozd/rrl/.uv-cache OMP_NUM_THREADS=2 CUBLAS_WORKSPACE_CONFIG=:4096:8
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
sha256sum -c source.sha256
~/.local/bin/uv run --active --no-project python -u run.py
sha256sum result.json states.pt > outputs.sha256
