#!/bin/bash -l
#SBATCH --job-name=ouro-note-base
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:45:00
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export HF_MODULES_CACHE="$PWD/modules"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OMP_NUM_THREADS=2
python -u frozen.py /scratch/memoozd/rrl/latent-app-ouro-20261203/ouro
