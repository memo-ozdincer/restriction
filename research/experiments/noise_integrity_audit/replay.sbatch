#!/bin/bash -l
#SBATCH --job-name=noise-integrity
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p results
ps=()
for kind in original tiny;do
 for mode in fixed noise30;do
  python replay.py --kind "$kind" --source "policies/$kind-$mode.json" --out "results/$kind-$mode.json" & ps+=("$!")
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
