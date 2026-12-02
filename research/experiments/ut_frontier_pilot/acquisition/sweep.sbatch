#!/bin/bash -l
#SBATCH --job-name=ut-pointer-acq
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
sha256sum -c source.sha256
mkdir -p results
pids=()
for s in 42 43 44; do
  for mode in all after800; do
    p=results/acq-${s}-${mode}
    python acquire.py --seed "$s" --mode "$mode" --out "$p.json" > "$p.txt" 2>&1 & pids+=("$!")
  done
done
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json results/*.pt > results.sha256
exit "$rc"
