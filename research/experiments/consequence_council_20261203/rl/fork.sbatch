#!/bin/bash -l
#SBATCH --job-name=terminal-interface-fork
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
sha256sum fork.py fork.sbatch FORK_PLAN.md run.py baseline.py
prev=/scratch/memoozd/rrl/consequence-joint-terminal-goals-20261203-01
sha256sum "$prev"/{staged-42,independent-43}/model.pt
for s in 42 43; do
  if [ "$s" = 42 ]; then src="$prev/staged-42"; else src="$prev/independent-43"; fi
  for m in continue freeze reset-freeze reset-all pristine; do
    python -u fork.py --source "$src" --seed "$s" --mode "$m" --out "$m-$s" > "$m-$s.log" 2>&1 &
  done
done
wait
for s in 42 43; do for m in continue freeze reset-freeze reset-all pristine; do test -f "$m-$s/report.json"; done; done
