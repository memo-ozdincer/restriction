#!/bin/bash -l
#SBATCH --job-name=interface-replay
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname;date --iso-8601=seconds
sha256sum fork_replay.py fork.py run.py baseline.py REPLAY_PLAN.md replay.sbatch
src=/scratch/memoozd/rrl/consequence-joint-terminal-goals-20261203-01/independent-43
prev=/scratch/memoozd/rrl/consequence-interface-fork-20261203-01
for m in continue reset-all pristine; do
 python -u fork_replay.py --source "$src" --seed 43 --mode "$m" --expected "$prev/$m-43" --out "$m-43" > "$m-43.log" 2>&1 &
done
wait
for m in continue reset-all pristine;do test -f "$m-43/timeline.json"; done
