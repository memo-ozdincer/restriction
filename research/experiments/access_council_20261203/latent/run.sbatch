#!/bin/bash
#SBATCH --job-name=associative-access
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:25:00
#SBATCH --output=slurm-%j.log
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export OMP_NUM_THREADS=1
echo "$(date) $(hostname)"
python -c 'import torch,numpy;print(torch.__version__,numpy.__version__,torch.cuda.get_device_name())'
nvidia-smi
python tree.py --checkpoint initial.pt --out result
