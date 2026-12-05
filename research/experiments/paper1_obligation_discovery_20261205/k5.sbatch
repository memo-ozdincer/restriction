#!/bin/bash -l
#SBATCH --job-name=p1-k5-quotient
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
hostname
date --iso-8601=seconds
sha256sum solver_orbit.cpp obligation.hpp orbit_projected.hpp roots.txt
g++ -O3 -march=native -std=c++17 -pthread solver_orbit.cpp -o solver_orbit
for n in 6 7; do ./solver_orbit "$n" 12 0 > "search-k5-$n.jsonl" & done
wait
date --iso-8601=seconds
sha256sum search-k5-*.jsonl
