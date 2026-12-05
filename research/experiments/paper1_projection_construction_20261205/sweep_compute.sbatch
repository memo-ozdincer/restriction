#!/bin/bash -l
#SBATCH --job-name=p1-proj-guide
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
g++ --version
g++ -O3 -march=native -std=c++17 -pthread run.cpp -o run
sha256sum run.cpp roots.txt train_roots.txt obligation.hpp symmetric_projected.hpp
# Baseline actual PyZX timing same remote node. Prior pinned dependencies; no install on compute.
module load scipy-stack/2026a
PYTHONPATH=/scratch/memoozd/rrl/paper1-wall-isolation-20261203/deps ~/.local/bin/uv run --no-project --python "$(command -v python)" python bench_pyzx.py > pyzx.jsonl
./run 7 12 0 > beam-7.jsonl &
p7=$!
./run 8 12 0 > beam-8.jsonl &
p8=$!
wait "$p7"
wait "$p8"
date --iso-8601=seconds
sha256sum pyzx.jsonl beam-*.jsonl
