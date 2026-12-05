#!/bin/bash -l
#SBATCH --job-name=timing-verify
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:05:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c verify_source.sha256
sha256sum -c outputs.sha256 > verified_manifest.log
python verify_native.py
sha256sum native_greedy.json > native_greedy.sha256
