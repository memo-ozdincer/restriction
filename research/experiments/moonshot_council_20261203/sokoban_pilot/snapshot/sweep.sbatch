#!/bin/bash -l
#SBATCH --job-name=soko-native-snapshot
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export BASE=/scratch/memoozd/rrl/sokoban-frame-audit-20261203-retry
sha256sum run_snapshot.py PLAN.md sweep.sbatch "$BASE/soksolv"
hostname;date --iso-8601=seconds
python run_snapshot.py
sha256sum results.json > results.sha256
