#!/bin/bash -l
#SBATCH --job-name=rrl-guarded
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname; date --iso-8601=seconds
sha256sum -c source.sha256
python -c 'import torch,numpy;print(torch.__version__,numpy.__version__)'
python run.py --mode rl > rl.log 2>&1 & a=$!
python run.py --mode ce > ce.log 2>&1 & b=$!
wait $a; wait $b
sha256sum *results.json *_raw.json.gz *.pt > results.sha256
