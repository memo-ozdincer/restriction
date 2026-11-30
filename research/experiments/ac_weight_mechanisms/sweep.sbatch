#!/bin/bash
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
#SBATCH --job-name=ac-weight-null
set -eu
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiment.py --stage frozen --out results --workers 4
scale=$(python scale.py results)
python experiment.py --stage train --out results --workers 16 --frac "$scale"
