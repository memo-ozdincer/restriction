#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus-per-node=4
#SBATCH --cpus-per-task=12
#SBATCH --time=03:00:00
#SBATCH --job-name=adam-qwen-fork
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 UV_CACHE_DIR="$PWD/uv-cache" OMP_NUM_THREADS=1
sha256sum -c source.sha256
sha256sum -c model.sha256
sha256sum -c data.sha256
nvidia-smi --query-gpu=name,memory.total --format=csv
~/.local/bin/uv run --active --no-project python -u run.py
python analyze.py
