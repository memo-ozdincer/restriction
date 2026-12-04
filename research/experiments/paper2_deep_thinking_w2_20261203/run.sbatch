#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --time=00:40:00
#SBATCH --job-name=paper2-dt-W2
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export OMP_NUM_THREADS=2 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python -c 'import torch,numpy;print(torch.__version__,numpy.__version__,torch.cuda.is_available())'
sha256sum -c source.sha256
ORIG=/scratch/memoozd/rrl/ut-published-progressive-20261202
(cd "$ORIG" && sha256sum -c input.sha256)
python -u run.py smoke
mkdir results
for mode in ordinary progressive noise combined gain; do
  python -u run.py train --mode "$mode" --data "$ORIG/data" --out "results/$mode" >"results/$mode.train.log" 2>&1
  python -u run.py eval --mode "$mode" --data "$ORIG/data" --out "results/$mode" >"results/$mode.eval.log" 2>&1
  if test -e "results/$mode/step1200.pth"; then
     python -u run.py eval --mode "$mode" --data "$ORIG/data" --out "results/$mode" --model step1200.pth >"results/$mode.equalupdates.log" 2>&1
  fi
done
find results -type f ! -name '*.log' -print0 | sort -z | xargs -0 sha256sum > outputs.sha256
