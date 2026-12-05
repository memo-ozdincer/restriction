#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:25:00
#SBATCH --job-name=p1-share-scale
set -euo pipefail
module load scipy-stack/2026a
export UV_CACHE_DIR=/scratch/memoozd/rrl/.uv-cache
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
uv="$HOME/.local/bin/uv"
hostname;date --iso-8601=seconds
sha256sum -c inputs.sha256
c++ -O3 -std=c++17 -DLOCAL_WIDTH=5 windows.cpp -o compiler
"$uv" run --no-project --python "$(command -v python)" python -u scale.py 24
date --iso-8601=seconds
sha256sum results.json.gz
