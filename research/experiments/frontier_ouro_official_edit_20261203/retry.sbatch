#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:20:00
#SBATCH --job-name=ouro-official-edit
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OMP_NUM_THREADS=2
export HF_MODULES_CACHE="$PWD/modules"
export UV_CACHE_DIR="$PWD/uv-cache"
mkdir -p "$UV_CACHE_DIR"

MODEL=/scratch/memoozd/rrl/latent-app-ouro-20261203/ouro
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
sha256sum -c SHA256SUMS
(cd "$MODEL" && sha256sum -c "$OLDPWD/model_sha256.txt")
~/.local/bin/uv run --active --no-project python -u run.py --model "$MODEL" --out result.json
