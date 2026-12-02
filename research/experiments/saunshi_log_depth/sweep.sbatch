#!/bin/bash -l
#SBATCH --job-name=saunshi-log-depth
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
sha256sum -c source.sha256
python test_run.py
mkdir -p results
ps=()
for s in 100 101 102; do
 for obj in ce rl; do
  for a in ordinary noise; do
   b=results/$s-$obj-$a
   python run.py --seed $s --objective $obj --arm $a --out "$b.json" > "$b.log" 2>&1 & ps+=("$!")
  done
 done
done
rc=0;for p in "${ps[@]}"; do wait "$p" || rc=1;done
sha256sum results/*.json results/*.pt > results.sha256
exit "$rc"
