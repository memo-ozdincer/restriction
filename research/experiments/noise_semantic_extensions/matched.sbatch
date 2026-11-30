#!/bin/bash -l
#SBATCH --job-name=noise-matched-semantics
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p results
ps=()
for i in $(seq 0 5);do
 if [[ "$i" -lt 3 ]];then domain=minimax;else domain=sets;fi
 for p in policies/$domain-*.json;do
  python matched.py --spec "$i" --policy "$p" --out "results/$i-$(basename "$p")" & ps+=("$!")
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
