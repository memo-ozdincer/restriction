#!/bin/bash -l
#SBATCH --job-name=ouro-cache-argmax
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:15:00
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export HF_MODULES_CACHE="$PWD/modules"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OMP_NUM_THREADS=2
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
sha256sum run.py engine.py ../train.py ../test.json ../full-192.pt ../sealed-192.pt
python -u recover_argmax.py
