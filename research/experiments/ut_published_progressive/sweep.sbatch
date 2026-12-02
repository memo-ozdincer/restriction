#!/bin/bash -l
#SBATCH --job-name=published-dt-noise
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:40:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1
sha256sum -c source.sha256
sha256sum -c input.sha256
mkdir -p results data
# Extract only required official data files.
tar -xzf prefix_sums_data.tar.gz -C data prefix_sums_data/{32,128,512}_{data,targets}.pth
# Verify native and paper distribution before training; do not derive any hyperparameter from these.
python run.py eval --mode frozen --width 32 --threads 16 --out results/frozen-32.json > results/frozen-32.txt 2>&1 & p1=$!
python run.py eval --mode frozen --width 512 --threads 32 --out results/frozen-512.json > results/frozen-512.txt 2>&1 & p2=$!
wait "$p1"; wait "$p2"
pids=()
for mode in clean noise; do
 python run.py train --mode "$mode" --threads 16 --out "results/train-$mode.json" > "results/train-$mode.txt" 2>&1 & pids+=("$!")
done
for p in "${pids[@]}"; do wait "$p"; done
pids=()
for mode in frozen clean noise;do
 for w in 32 128 512 1024;do
  [[ "$mode" == frozen && ( "$w" == 32 || "$w" == 512 ) ]] && continue
  args=()
  [[ "$mode" != frozen ]] && args+=(--model "results/train-$mode.pth")
  python run.py eval --mode "$mode" --width "$w" --threads 16 "${args[@]}" --out "results/$mode-$w.json" > "results/$mode-$w.txt" 2>&1 & pids+=("$!")
 done
done
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json results/*.pth > results.sha256
exit "$rc"
