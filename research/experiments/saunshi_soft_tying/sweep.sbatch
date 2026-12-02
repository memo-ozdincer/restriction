#!/bin/bash -l
#SBATCH --job-name=saunshi-soft-tying
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c source.sha256
sha256sum -c inputs.sha256
python test.py
python -c 'import torch,numpy; print(torch.__version__,numpy.__version__)'
mkdir results
pids=()
for seed in 42 43 44; do
 for objective in ce rl; do
  for mode in hard free soft01 soft10; do
   python run.py --seed "$seed" --objective "$objective" --mode "$mode" --out "results/$seed-$objective-$mode.json" > "results/$seed-$objective-$mode.log" 2>&1 & pids+=("$!")
  done
 done
done
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1; done
sha256sum results/*.json results/*.pt > results.sha256
exit "$rc"
