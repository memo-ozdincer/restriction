#!/bin/bash -l
#SBATCH --job-name=noise-parametric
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
mkdir -p results
ps=()
for regimen in small mixed;do
 for seed in 42 43 44 45;do
  for mode in fixed noise30;do
   python run.py --regimen "$regimen" --seed "$seed" --mode "$mode" --out "results/$regimen-$seed-$mode.json" & ps+=("$!")
  done
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
