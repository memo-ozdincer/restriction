#!/bin/bash -l
#SBATCH --job-name=p1-orbit-quotient
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
hostname
date --iso-8601=seconds
sha256sum solver_sym.cpp obligation.hpp symmetric_projected.hpp roots.txt
g++ -O3 -march=native -std=c++17 -pthread solver_sym.cpp -o solver_sym
for n in 6 7 8; do ./solver_sym "$n" 12 0 > "search-sym-$n.jsonl" & done
wait
date --iso-8601=seconds
sha256sum search-sym-*.jsonl
