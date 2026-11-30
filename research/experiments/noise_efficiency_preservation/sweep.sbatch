#!/bin/bash -l
#SBATCH --job-name=noise-efficiency-preserve
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:25:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m unittest -v
mkdir -p results checkpoints
pids=()
for stream in 0 1 2; do
 (
 python run.py reconstruct --stream "$stream" --base-checkpoint sources/checkpoint.npz --base-meta sources/checkpoint.json --historical "sources/noise30-$stream.json" --out "checkpoints/checkpoint-$stream.npz" --fallback-reset
 ) & pids+=("$!")
done
rc=0;for pid in "${pids[@]}";do wait "$pid" || rc=1;done
[[ "$rc" == 0 ]]
pids=()
for stream in 0 1 2; do
 for mode in fixed skip current mix6 mix32 frozen; do
  (python run.py train --mode "$mode" --checkpoint "checkpoints/checkpoint-$stream.npz" --out "results/$mode-$stream.json") &
  pids+=("$!")
 done
 (
 python run.py train --mode anchor --checkpoint "checkpoints/checkpoint-$stream.npz" --out "results/anchor-$stream.json"
 python run.py train --mode stepmatch --checkpoint "checkpoints/checkpoint-$stream.npz" --anchor-record "results/anchor-$stream.json" --out "results/stepmatch-$stream.json"
 ) & pids+=("$!")
done
rc=0;for pid in "${pids[@]}";do wait "$pid" || rc=1;done
[[ "$rc" == 0 ]]
python audit.py results
sha256sum results/*.json checkpoints/* > results.sha256
