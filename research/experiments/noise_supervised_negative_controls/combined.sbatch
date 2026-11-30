#!/bin/bash -l
#SBATCH --job-name=noise-width-neg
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
(cd tables && python width_sweep.py && sha256sum results/*.json > results.sha256) > tables.log 2>&1 & pids+=("$!")
(
 cd supervised
 mkdir -p results
 ps=()
 for s in 42 43 44 45;do
  for m in ce ce_noise;do
   python sort.py --seed "$s" --mode "$m" --out "results/sort-$s-$m.json" & ps+=("$!")
  done
 done
 for d in reach nearest distance3;do
  for s in 42 43 44;do
   for m in ce ce_noise;do
    python graph.py --domain "$d" --seed "$s" --mode "$m" --out "results/$d-$s-$m.json" & ps+=("$!")
   done
  done
 done
 rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
 sha256sum results/*.json > results.sha256
 exit "$rc"
) > supervised.log 2>&1 & pids+=("$!")
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
