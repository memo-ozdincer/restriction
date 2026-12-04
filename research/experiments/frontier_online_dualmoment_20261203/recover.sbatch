#!/bin/bash -l
#SBATCH --job-name=dual-recovery
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 UV_CACHE_DIR="$PWD/.uv-cache"
"$HOME/.local/bin/uv" run --no-project --python "$(command -v python)" python -u recover.py --source source --out recovery --mode signed --seed 812603
