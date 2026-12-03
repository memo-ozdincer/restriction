#!/bin/bash -l
#SBATCH --job-name=code-trades
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:08:00
set -eu
module load scipy-stack/2026a
python3 driver.py raw.json exact.json
