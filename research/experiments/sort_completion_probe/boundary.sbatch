#!/bin/bash -l
#SBATCH --job-name=sort-boundary
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --time=00:10:00
set -eu
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
hostname
sha256sum boundary.py BOUNDARY_PLAN.md panel.py panel8.jsonl.gz
python boundary.py 4 > boundary_meta4.json &
pid=$!
python boundary.py 5 > boundary_meta5.json
wait "$pid"
sha256sum boundary?.jsonl.gz
