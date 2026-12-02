#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --job-name=saunshi-igsm
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
hostname; date --iso-8601=seconds
python -c 'import torch,numpy;print(torch.__version__,numpy.__version__)'
sha256sum -c source.sha256
python test_data.py
python run.py --arch tied6 --seed 42 --smoke --out /tmp/saunshi_igsm_smoke
mkdir results
pids=()
for s in 42 43; do
 for a in tied6 untied6 tied1 untied_narrow6; do
  python run.py --arch "$a" --seed "$s" --prefix ce --budget cluster --out "results/$a-ce-$s.json" >"results/$a-ce-$s.txt" 2>&1 & pids+=("$!")
 done
 python run.py --arch tied6 --seed "$s" --prefix rl --budget cluster --out "results/tied6-rl-$s.json" >"results/tied6-rl-$s.txt" 2>&1 & pids+=("$!")
done
rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done
sha256sum results/*.json results/*.txt > results.sha256
exit "$rc"
