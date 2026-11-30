#!/bin/bash -l
#SBATCH --job-name=noise-census-tiny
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
(cd census && python census.py && sha256sum results/*.json > results.sha256) > census.log 2>&1 & pids+=("$!")
(
 cd tiny
 mkdir -p results
 ps=()
 for i in $(seq 0 4);do
  for p in policies/*.json;do
   python tiny.py --spec "$i" --policy "$p" --out "results/$i-$(basename "$p")" & ps+=("$!")
  done
 done
 rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
 sha256sum results/*.json > results.sha256
 exit "$rc"
) > tiny.log 2>&1 & pids+=("$!")
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
