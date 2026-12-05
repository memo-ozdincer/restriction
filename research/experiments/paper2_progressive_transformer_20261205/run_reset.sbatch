#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --gpus-per-node=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:40:00
#SBATCH --job-name=paper2-resetattn
set -euo pipefail
module load StdEnv/2023 python/3.11.5
export UV_CACHE_DIR="$PWD/uv-cache-reset" UV_OFFLINE=1 OMP_NUM_THREADS=1
UV="$HOME/.local/bin/uv"
PY=/scratch/memoozd/persona/.venv/bin/python
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
"$UV" run --no-project --python "$PY" python -c 'import torch,numpy;print(torch.__version__,numpy.__version__,torch.cuda.is_available())'
sha256sum -c reset_source.sha256
for h in 8 16; do
  for m in progressive ordinary; do
    "$UV" run --no-project --python "$PY" python -u train_reset.py --width "$h" --mode "$m" >"reset-${m}-h${h}.log" 2>&1
  done
done
sha256sum reset-*.json reset-*.json.gz > reset_outputs.sha256
