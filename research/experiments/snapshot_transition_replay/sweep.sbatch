#!/bin/bash -l
#SBATCH --job-name=snapshot-transition-replay
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m unittest -v test_replay.py
mkdir -p results
pids=()
for interval in acquisition loss immediate; do
 python replay.py --interval "$interval" --out "results/$interval.json" >"results/$interval.log" 2>&1 &
 pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
sha256sum results/* > results.sha256
exit "$status"
