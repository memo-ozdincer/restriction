#!/bin/bash -l
#SBATCH --job-name=failure-stop-first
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
sha256sum STOP_PLAN.md stop.py sample_stop.py sampler_stop.cpp train.py baseline.py sample.py sampler.cpp source.pt
g++ -O3 -std=c++17 -shared -fPIC sampler.cpp -o sampler.so
g++ -O3 -std=c++17 -shared -fPIC sampler_stop.cpp -o sampler_stop.so
for m in failure-stop ordinary-stop T4-stop;do python -u stop.py --mode "$m" --out "$m" > "$m.log" 2>&1 & done
wait
for m in failure-stop ordinary-stop T4-stop;do test -f "$m/report.json";done
