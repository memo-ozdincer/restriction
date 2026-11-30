#!/bin/bash -l
#SBATCH --job-name=noise-fifteen-scaling
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p scaling
ps=()
for p in results/*.json;do
 python scaling.py --model "$p" --out "scaling/$(basename "$p")" & ps+=("$!")
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum scaling/*.json > scaling.sha256
exit "$rc"
