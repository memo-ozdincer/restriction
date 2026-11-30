#!/bin/bash -l
#SBATCH --job-name=noise-floor-cons
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m unittest -v
mkdir -p floor_results
ps=()
for p in old/*.json;do
 python floor.py --old "$p" --out "floor_results/$(basename "$p")" & ps+=("$!")
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum floor_results/*.json > floor_results.sha256
exit "$rc"
