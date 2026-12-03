#!/bin/bash -l
#SBATCH --job-name=failure-only-terminal
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname;date --iso-8601=seconds
sha256sum PLAN.md train.py baseline.py sample.py sampler.cpp source.pt gate.json verify_sampler.py
g++ -O3 -std=c++17 -shared -fPIC sampler.cpp -o sampler.so
python verify_sampler.py
for m in failure-exact all-exact ordinary-exact ordinary T4 reset pristine;do python -u train.py --mode "$m" --out "$m" > "$m.log" 2>&1 & done
wait
for m in failure-exact all-exact ordinary-exact ordinary T4 reset pristine;do test -f "$m/report.json";done
