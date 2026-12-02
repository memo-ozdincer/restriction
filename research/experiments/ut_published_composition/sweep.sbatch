#!/bin/bash -l
#SBATCH --job-name=ut-published-12hop
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:45:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export PYTHONPATH="$PWD/deps:$PWD"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
hostname;date --iso-8601=seconds
sha256sum run.py launch.py README.md prepare.py artifacts_manifest.json sweep.sbatch upstream/gpt_utils_extrapolation.py
sha256sum artifacts/checkpoint_epoch_5019.pt artifacts/vocab.json artifacts/train_subset.json artifacts/test_subset.json
python launch.py
sha256sum results/*.json results/*.pt > results.sha256
