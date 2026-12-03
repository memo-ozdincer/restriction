#!/bin/bash -l
#SBATCH --job-name=kohli-loss-replay
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:25:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export PYTHONPATH="/scratch/memoozd/rrl/ut-published-composition-20261202/deps:/scratch/memoozd/rrl/ut-published-composition-20261202"
export OMP_NUM_THREADS=48 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=48
export ORIGINAL=/scratch/memoozd/rrl/kohli-terminal-audit-20261203
hostname;date --iso-8601=seconds;sha256sum trace_loss.py FOLLOWUP_PLAN.md followup.sbatch
OUTPUT="$PWD/sampled" python trace_loss.py sampled > sampled.log 2>&1 &
p1=$!
OUTPUT="$PWD/exact" python trace_loss.py exact > exact.log 2>&1 &
p2=$!
wait "$p1"; wait "$p2"
sha256sum sampled/*.json exact/*.json sampled/*.pt exact/*.pt > outputs.sha256
