#!/bin/bash -l
#SBATCH --job-name=internal-compute
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import sys,numpy; print(sys.version, numpy.__version__)'
sha256sum run.py test_run.py audit.py README.md sweep.sbatch
python -m unittest -v
mkdir -p results
pids=()
for seed in 42 43 44 45; do
  for mode in fixed variable hidden_noise logit_noise interrupt dropout; do
    python run.py --mode "$mode" --seed "$seed" --updates 600 --prefix 100 --out "results/${mode}-${seed}.json" &
    pids+=("$!")
    if [[ "$mode" != fixed ]]; then
      python run.py --mode "$mode" --seed "$seed" --updates 600 --prefix 100 --switch-back 400 --out "results/${mode}-switch-${seed}.json" &
      pids+=("$!")
    fi
  done
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
[[ "$rc" == 0 ]]
python audit.py results
sha256sum results/*.json > results.sha256
