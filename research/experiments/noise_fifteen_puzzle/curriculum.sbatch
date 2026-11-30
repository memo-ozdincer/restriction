#!/bin/bash -l
#SBATCH --job-name=noise-fifteen-curriculum
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p curriculum
ps=()
for s in 42 43 44 45;do
 python curriculum.py --seed "$s" & ps+=("$!")
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum curriculum/*.json > curriculum.sha256
exit "$rc"
