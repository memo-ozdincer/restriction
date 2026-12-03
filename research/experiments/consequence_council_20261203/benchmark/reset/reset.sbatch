#!/bin/bash -l
#SBATCH --job-name=reset-alpha4
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=12 OPENBLAS_NUM_THREADS=12 MKL_NUM_THREADS=12
hostname; date --iso-8601=seconds
python -c 'import numpy,sys;print(sys.version,numpy.__version__)'
sha256sum train.py eval.py train.npz eval.npz inputs.json weights.npz reset.sbatch PLAN.md
pids=()
for mode in ordinary T4 reset-all reset-head fresh; do
  python train.py "$mode" --steps 160 --groupsize 4096 > "$mode.log" 2>&1 &
  pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
if [ "$status" -ne 0 ]; then exit "$status"; fi
python eval.py > eval.log 2>&1
sha256sum evaluation.json eval.log */summary.json */witness.json.gz */roots.npz */initial.npz */final.npz */raw_actions.npy > RESULT_SHA256SUMS
