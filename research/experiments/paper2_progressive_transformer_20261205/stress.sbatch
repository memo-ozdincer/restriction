#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:15:00
#SBATCH --job-name=paper2-stressattn
set -euo pipefail
module load StdEnv/2023 python/3.11.5
export UV_CACHE_DIR="$PWD/uv-cache-stress" UV_OFFLINE=1 OMP_NUM_THREADS=1
"$HOME/.local/bin/uv" run --no-project --python /scratch/memoozd/persona/.venv/bin/python python -u stress_gpu.py ordinary-h16-s42.json reset-progressive-h8-s42.json reset-progressive-h16-s42.json > stress-gpu.log 2>&1
sha256sum *.gpu-stress.json > stress_outputs.sha256
