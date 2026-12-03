#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:15:00
#SBATCH --job-name=sudoku-actual-trm
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export OMP_NUM_THREADS=2
export MKL_NUM_THREADS=2
sha256sum -c reference.sha256
python -u reference.py --model model --banks banks.json --out reference.json
