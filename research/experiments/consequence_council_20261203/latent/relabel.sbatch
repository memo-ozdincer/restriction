#!/bin/bash
#SBATCH --job-name=latent-relabel
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:32:00
#SBATCH --output=slurm-%j.log
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export OMP_NUM_THREADS=1
echo "$(hostname) $(date)"
python -c 'import torch,numpy;print(torch.__version__,numpy.__version__,torch.cuda.get_device_name())'
nvidia-smi
python relabel.py --checkpoint age_result/direct.pt --out relabel_result
