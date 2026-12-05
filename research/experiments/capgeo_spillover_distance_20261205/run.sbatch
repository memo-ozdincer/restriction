#!/bin/bash -l
#SBATCH --job-name=capgeo-spill
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export UV_CACHE_DIR=/scratch/memoozd/.cache/uv
P=$(command -v python)
U="$HOME/.local/bin/uv"
PY() { "$U" run --no-project --python "$P" python "$@"; }
hostname; date --iso-8601=seconds
PY -c 'import sys,numpy; print(sys.version,numpy.__version__); assert numpy.__version__=="2.4.2"'
sha256sum -c source.sha256
sha256sum -c inputs.sha256
SNAP=/scratch/memoozd/rrl/snapshot-research-20261130-cd09479/snapshot_exact_retention/results
DIRECT=/scratch/memoozd/rrl/fragility-panel-20261130-5c6529e/fragility_full_corridor/results
# Smoke bank structural verification itself is on compute node.
PY -c 'import run; print("calibration board hash",run.bank(run.A)[1])'
PY -u run.py --phase calibration --snapshot "$SNAP" --direct "$DIRECT" --out results --workers 64
sha256sum results/predictions_pre_eval.json
PY -u run.py --phase heldout --snapshot "$SNAP" --direct "$DIRECT" --out results --workers 64
PY -u analyze.py --out results | tee analysis.log
find results -type f -print0 | sort -z | xargs -0 sha256sum >outputs.sha256
date --iso-8601=seconds
