#!/bin/bash -l
#SBATCH --job-name=published-dt-2048
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=32 MKL_NUM_THREADS=32 OPENBLAS_NUM_THREADS=1
sha256sum -c source.sha256
sha256sum -c input.sha256
mkdir -p results
pids=()
for mode in frozen clean noise;do
 args=()
 [[ "$mode" != frozen ]] && args+=(--model "input/train-$mode.pth")
 python run2048.py eval --mode "$mode" --width 2048 --threads 32 --eval-batch 4 "${args[@]}" --out "results/$mode-2048.json" > "results/$mode-2048.txt" 2>&1 & pids+=("$!")
done
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
