#!/bin/bash -l
#SBATCH --job-name=alphabound-shell
#SBATCH --partition=debug
#SBATCH --account=def-zhijing
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=96
#SBATCH --time=00:12:00
set -eu
module load scipy-stack/2026a
sha256sum -c shell-inputs.sha256
hostname
python research/experiments/alphabound_residual_20261205/survivors.py > survivors.jsonl
