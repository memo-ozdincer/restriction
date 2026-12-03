#!/bin/bash -l
#SBATCH --job-name=inverse-learned-nand
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:15:00
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c source.sha256
nvidia-smi --query-gpu=name,memory.total --format=csv
python -c 'import torch; print(torch.__version__)'
python -u run.py --device cuda
