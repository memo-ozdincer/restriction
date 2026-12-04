#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --time=00:15:00
#SBATCH --job-name=paper2-dt-W2-gain
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python -c 'import torch,numpy;print(torch.__version__,numpy.__version__,torch.cuda.is_available())'
sha256sum -c source.sha256
sha256sum -c retry.sha256
ORIG=/scratch/memoozd/rrl/ut-published-progressive-20261202
(cd "$ORIG" && sha256sum -c input.sha256)
test ! -d results/gain
python -u run.py train --mode gain --data "$ORIG/data" --out results/gain > results/gain.train.log 2>&1
python -u run.py eval --mode gain --data "$ORIG/data" --out results/gain > results/gain.eval.log 2>&1
find results -type f ! -name '*.log' -print0 | sort -z | xargs -0 sha256sum > outputs.sha256
