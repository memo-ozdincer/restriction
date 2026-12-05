#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
#SBATCH --job-name=p1-evidence-prep
set -euo pipefail
module load scipy-stack/2026a
export UV_CACHE_DIR=/scratch/memoozd/rrl/.uv-cache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
c++ -O3 -std=c++17 -DLOCAL_WIDTH=5 windows.cpp -o compiler
"$HOME/.local/bin/uv" run --no-project --python "$(command -v python)" python -u rankone.py
sha256sum results.json.gz
