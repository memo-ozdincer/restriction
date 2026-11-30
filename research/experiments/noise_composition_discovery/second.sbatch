#!/bin/bash -l
#SBATCH --job-name=noise-discovery-2
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
pids=()
(cd extensions && bash sweep.sbatch) > extensions.log 2>&1 & pids+=("$!")
(cd graphs && bash sweep.sbatch) > graphs.log 2>&1 & pids+=("$!")
(cd stretch && python stretch.py) > stretch.log 2>&1 & pids+=("$!")
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
exit "$rc"
