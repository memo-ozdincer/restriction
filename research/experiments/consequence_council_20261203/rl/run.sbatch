#!/bin/bash -l
#SBATCH --job-name=joint-terminal-goals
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
hostname
date --iso-8601=seconds
python -c 'import sys,numpy,torch; print(sys.version,numpy.__version__,torch.__version__)'
sha256sum run.py baseline.py PLAN.md run.sbatch
for s in 42 43; do
  for m in independent conjunction staged alternating; do
    python -u run.py --seed "$s" --mode "$m" --out "$m-$s" > "$m-$s.log" 2>&1 &
  done
done
wait
for s in 42 43; do for m in independent conjunction staged alternating; do test -f "$m-$s/report.json"; done; done
