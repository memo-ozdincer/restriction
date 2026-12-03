#!/bin/bash -l
#SBATCH --job-name=code-fatal-fork
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -eu
module load scipy-stack/2026a
python3 masks.py
