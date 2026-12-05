#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --time=00:40:00
#SBATCH --job-name=capgeo-trm-adapter
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 UV_CACHE_DIR=/scratch/memoozd/rrl/.uv-cache
sha256sum -c source.sha256
sha256sum -c model_inputs.sha256
BASE=/scratch/memoozd/rrl/moonshot-sudoku-trm-20261203-01
~/.local/bin/uv run --active --no-project python -u train.py --model "$BASE/model" --out result.json --updates 400 --batch 16
sha256sum result.json adapter_weights/* > outputs.sha256
