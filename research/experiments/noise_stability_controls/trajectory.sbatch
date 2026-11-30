#!/bin/bash -l
#SBATCH --job-name=noise-traj-cons
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m unittest test_trajectory -v
mkdir -p trajectory_results
ps=()
for p in old/*.json;do
 python trajectory.py --old "$p" --out "trajectory_results/$(basename "$p")" & ps+=("$!")
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum trajectory_results/*.json > trajectory_results.sha256
exit "$rc"
