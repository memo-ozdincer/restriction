#!/bin/bash -l
#SBATCH --job-name=internal-compute-followup
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:25:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import sys,numpy; print(sys.version,numpy.__version__)'
sha256sum -c source.sha256
pids=()
for item in internal_replan_followup internal_snapshot_exposure internal_history_balanced; do
  (cd "$item" && bash sweep.sbatch > parent-run.log 2>&1) &
  pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
exit "$status"
