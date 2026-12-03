#!/bin/bash -l
#SBATCH --job-name=rrl-live-handoff
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname; date --iso-8601=seconds
python -c 'import torch,numpy;print(torch.__version__,numpy.__version__)'
sha256sum -c source.sha256
python live.py
sha256sum live_results.json ordinary.pt stop.pt live.pt > results.sha256
