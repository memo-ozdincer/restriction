#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
#SBATCH --job-name=paper2-W2-recovery
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=64 MKL_NUM_THREADS=64 OPENBLAS_NUM_THREADS=1
SOURCE=/scratch/memoozd/rrl/ut-published-progressive-20261202
sha256sum -c source.sha256
(cd "$SOURCE" && sha256sum -c "$OLDPWD/input.sha256")
mkdir results
pids=()
for m in frozen clean noise; do
  python -u run.py --source "$SOURCE" --mode "$m" --out "results/$m.json" > "results/$m.log" 2>&1 & pids+=("$!")
done
for p in "${pids[@]}"; do wait "$p"; done
sha256sum results/*.json > outputs.sha256
