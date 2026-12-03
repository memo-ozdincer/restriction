#!/bin/bash -l
#SBATCH --job-name=kohli-terminal-audit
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
hostname;date --iso-8601=seconds
sha256sum audit_train.py replay.py PLAN.md sweep.sbatch
src=/scratch/memoozd/rrl/ut-published-composition-20261202
sha256sum "$src"/artifacts/checkpoint_epoch_5019.pt "$src"/artifacts/train_subset.json "$src"/artifacts/test_subset.json "$src"/artifacts/vocab.json "$src"/upstream/gpt_utils_extrapolation.py
# sequential to avoid uncontrolled CPU resource contention; each uses 48 threads
OUTPUT="$PWD/sampled" python audit_train.py sampled > sampled.log 2>&1 &
p1=$!
OUTPUT="$PWD/exact" python audit_train.py exact > exact.log 2>&1 &
p2=$!
wait "$p1"; wait "$p2"
if test -f sampled/witness.pt; then OUTPUT="$PWD/sampled" python replay.py > replay.log 2>&1; fi
sha256sum sampled/*.json exact/*.json sampled/*.pt exact/*.pt > outputs.sha256
date --iso-8601=seconds
