#!/bin/bash -l
#SBATCH --job-name=code-point-repair
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:16:00
set -euo pipefail
module load scipy-stack/2026a
unzip -qo '*.whl' -d ./lib
export PYTHONPATH="$PWD/lib"
export PACKING_SOURCE="$PWD/published31.txt"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
hostname
python --version
sha256sum *.py *.whl *.txt PLAN.md boundary.sbatch
time python boundary.py
