#!/bin/bash -l
#SBATCH --job-name=q-jit8-min
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
hostname;date -Is;sha256sum minimum.cpp inputs8.txt graph8c.g6
c++ -O3 -std=c++17 minimum.cpp -o census
mkdir chunks
split -l 116 inputs8.txt chunks/input-
find chunks -name 'input-*' -print0 | xargs -0 -P 96 -I '{}' bash -c './census < "$1" > "$1.out"' _ '{}'
cat chunks/*.out > minimum8.txt
test "$(wc -l < minimum8.txt)" -eq 11117
date -Is
