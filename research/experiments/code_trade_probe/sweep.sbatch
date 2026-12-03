#!/bin/bash -l
#SBATCH --job-name=code-optimal-steps
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -eu
c++ -O3 -std=c++17 deviation.cpp -o deviation
for i in {1..11}; do ./deviation 1 "$i" < input-0 > "step-$i.json" & done
wait
module load scipy-stack/2026a
python3 -c 'import json; print(json.dumps([json.load(open(f"step-{i}.json")) for i in range(1,12)],indent=2))' > steps.json
