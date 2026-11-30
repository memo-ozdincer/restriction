#!/bin/bash -l
#SBATCH --job-name=noise-semantic-direct
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
pids=()
(cd semantic && bash sweep.sbatch) > semantic.log 2>&1 & pids+=("$!")
(
 cd direct
 python -m unittest -v
 mkdir -p results
 ps=()
 for task in mul pop; do
  for s in 42 43 44 45; do
   python run.py --task "$task" --policy "policies/fixed-$s.json" --out "results/$task-$s.json" & ps+=("$!")
  done
 done
 rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
 sha256sum results/*.json > results.sha256
 exit "$rc"
) > direct.log 2>&1 & pids+=("$!")
(
 cd supplement
 mkdir -p results
 ps=()
 for i in $(seq 0 8);do
  for p in policies/*.json;do
   python supplement.py --spec "$i" --policy "$p" --out "results/$i-$(basename "$p")" & ps+=("$!")
  done
 done
 rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
 sha256sum results/*.json > results.sha256
 exit "$rc"
) > supplement.log 2>&1 & pids+=("$!")
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
