#!/bin/bash -l
#SBATCH --job-name=code-core-release
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:16:00
set -euo pipefail
module load scipy-stack/2026a
export PACKING_SOURCE="$PWD/published31.txt"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
hostname
python --version
sha256sum release.py pool.cpp published31.txt invariants.jsonl release.sbatch
g++ -O3 -std=c++17 -march=native pool.cpp -o /tmp/rrl-code-pool
time python release.py
