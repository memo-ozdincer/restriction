#!/bin/bash -l
#SBATCH --job-name=noise-tree-poly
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
for spec in 26:13 56:28;do
 n=${spec%:*};i=${spec#*:}
 scores="raw normalized"
 [[ "$n" == 26 ]] && scores="$scores binary"
 for score in $scores;do
  for seed in 42 43 44 45;do
   for mode in fixed noise30;do
    python run.py --n "$n" --index "$i" --score "$score" --seed "$seed" --mode "$mode" --out "results/$n-$score-$seed-$mode.json" & ps+=("$!")
   done
  done
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
