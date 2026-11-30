#!/bin/bash -l
#SBATCH --job-name=noise-fifteen-puzzle
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p results
ps=()
python run.py --baseline --out baseline.json & ps+=("$!")
for s in 42 43 44 45;do
  for m in fixed noise30;do
    python run.py --seed "$s" --mode "$m" --out "results/$s-$m.json" & ps+=("$!")
  done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json baseline.json > results.sha256
exit "$rc"
