#!/bin/bash -l
#SBATCH --job-name=attention-competent-fork
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
mkdir -p forks
ps=()
for arch in global local;do
 for s in 42 43 44 45;do
  for m in ordinary noise;do
   python fork.py --source "results/$arch-$s-ce.json" --mode "$m" --out "forks/$arch-$s-$m.json" & ps+=("$!")
  done
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum forks/*.json > forks.sha256
exit "$rc"
