#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --time=00:35:00
#SBATCH --job-name=capgeo-huginn-facts
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OMP_NUM_THREADS=4 UV_CACHE_DIR=/scratch/memoozd/rrl/.uv-cache HF_MODULES_CACHE="$PWD/modules"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
sha256sum -c source.sha256
(cd /scratch/memoozd/rrl/capgeo-huginn-recall-20261204 && sha256sum -c model.sha256)
~/.local/bin/uv run --active --no-project python -u run.py --model "/scratch/memoozd/rrl/capgeo-huginn-recall-20261204/model" --out result.json --batch 4
sha256sum result.json > outputs.sha256
