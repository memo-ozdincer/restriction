#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:15:00
#SBATCH --job-name=ouro-credit-replay
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_MODULES_CACHE="$PWD/modules"
export OMP_NUM_THREADS=2
sha256sum -c replay.sha256
python -u replay.py --previous /scratch/memoozd/rrl/latent-ou-credit-20261203-01 --out "$PWD/replay.json"
