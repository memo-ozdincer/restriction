#!/bin/bash -l
#SBATCH --job-name=f01-coast
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:45:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export PYTHONPATH="/scratch/memoozd/rrl/ut-published-composition-20261202/deps:/scratch/memoozd/rrl/ut-published-composition-20261202"
export OMP_NUM_THREADS=48 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=48
hostname; date --iso-8601=seconds
sha256sum -c inputs.sha256
python replay_capture.py > replay.log 2>&1
pids=()
for k in 0 16 32 48; do python coast.py "$k" > "pre$k.log" 2>&1 & pids+=("$!"); done
for pid in "${pids[@]}"; do wait "$pid"; done
sha256sum replay.json pre*.jsonl > outputs.sha256
date --iso-8601=seconds
