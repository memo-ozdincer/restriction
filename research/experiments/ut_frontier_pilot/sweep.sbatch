#!/bin/bash -l
#SBATCH --job-name=ut-pointer-pilot
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python test.py
mkdir -p results
pids=()
for a in global static; do
 for s in 42 43 44; do
  for obj in rl ce; do
   b="results/prefix-${a}-${s}-${obj}"
   python run.py prefix --arch "$a" --seed "$s" --obj "$obj" --out "$b.json" > "$b.txt" 2>&1 & pids+=("$!")
  done
 done
done
rc=0
for p in "${pids[@]}"; do wait "$p" || rc=1; done
[[ "$rc" == 0 ]]
pids=()
for b in results/prefix-*.json; do
 if python -c 'import json,sys;sys.exit(not json.load(open(sys.argv[1]))["qualified"])' "$b"; then
  for obj in rl rl_noise ce ce_noise; do
   s="results/suffix-${b#results/prefix-}"; s="${s%.json}-$obj"
   python run.py suffix --base "$b" --obj "$obj" --out "$s.json" > "$s.txt" 2>&1 & pids+=("$!")
  done
 fi
done
for p in "${pids[@]}"; do wait "$p" || rc=1; done
sha256sum results/*.json results/*.pt > results.sha256
exit "$rc"
