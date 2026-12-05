#!/bin/bash -l
#SBATCH --job-name=p1-abc-construct
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load gcc/13.3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export CCACHE_DIR="$PWD/ccache" CCACHE_TEMPDIR="$PWD/ccache-tmp" UV_CACHE_DIR="$PWD/uv-cache"
mkdir -p "$CCACHE_DIR" "$CCACHE_TEMPDIR" "$UV_CACHE_DIR"

hostname; date --iso-8601=seconds; git -C abc rev-parse HEAD; git -C epfl rev-parse HEAD
sha256sum run.py PLAN.md sweep.sbatch
make -C abc -j 96 abc > build.log 2>&1
export ABC="$PWD/abc/abc" EPFL="$PWD/epfl"
sha256sum "$ABC" 
"$ABC" -c version
~/.local/bin/uv run --no-project --no-sync python run.py
