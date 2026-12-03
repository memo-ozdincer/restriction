#!/bin/bash -l
#SBATCH --job-name=alpha-looped-access
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --gpus-per-node=1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --time=00:20:00
set -euo pipefail
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=/scratch/$USER/GAD/GAD_plus/.venv/bin/python
hostname; date --iso-8601=seconds; nvidia-smi
"$PY" -c 'import torch,numpy; print(torch.__version__,numpy.__version__,torch.cuda.is_available()); assert torch.cuda.is_available()'
sha256sum run.py verify.py sample.py job.sbatch PLAN.md
"$PY" run.py --device cuda --out output --updates 1600 --groups 32 --mode both
"$PY" verify.py output
"$PY" sample.py output
date --iso-8601=seconds
