#!/bin/bash -l
#SBATCH --job-name=p1-quotient-exact
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
hostname
date --iso-8601=seconds
sha256sum solver.cpp obligation.hpp projected.hpp roots.txt
g++ --version
g++ -O3 -march=native -std=c++17 -pthread solver.cpp -o solver
for n in 6 7 8; do ./solver "$n" 12 0 > "search-$n.jsonl" & done
wait
date --iso-8601=seconds
sha256sum search-*.jsonl
