#!/bin/bash -l
#SBATCH --job-name=alphabound-census
#SBATCH --partition=debug
#SBATCH --account=def-zhijing
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=3
#SBATCH --time=00:20:00
set -eu
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
hostname
lscpu | head -25
g++ --version | head -1
python -c 'import sys,numpy;print(sys.version,numpy.__version__)'
sha256sum -c inputs.sha256
cd research/experiments/alphabound_residual_20261205
g++ -std=c++17 -O3 census.cpp -o census
./census free > free.txt 2>&1 & free_pid=$!
./census line > line.txt 2>&1 & line_pid=$!
python routing.py > routing.jsonl & route_pid=$!
wait "$free_pid"
wait "$line_pid"
wait "$route_pid"
