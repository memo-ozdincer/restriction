#!/bin/bash -l
#SBATCH --job-name=sort-suffix-atlas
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
sha256sum panel.py PLAN.md sweep.sbatch
python panel.py 6 panel6.jsonl.gz > meta6.json &
pid=$!
python panel.py 8 panel8.jsonl.gz > meta8.json
wait "$pid"
sha256sum panel?.jsonl.gz
