#!/bin/bash -l
#SBATCH --job-name=q-obligation
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
hostname; date -Is; c++ --version | head -1
cd "$SLURM_SUBMIT_DIR"
sha256sum census.cpp bound.hpp ../selection_safe_prune/{bound,lmc}.hpp
c++ -O3 -std=c++17 census.cpp -o census
for g in 0 1 2; do ./census 5 "$g" > "gl5-$g.jsonl" 2>"gl5-$g.stderr" & done
wait
cat gl5-*.jsonl
date -Is
