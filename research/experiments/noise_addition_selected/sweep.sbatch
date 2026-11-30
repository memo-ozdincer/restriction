#!/bin/bash -l
#SBATCH --job-name=noise-addition-selected
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import numpy,sys; print(numpy.__version__,sys.version)'
sha256sum run.py base.py make_checkpoint.py checkpoint.npz checkpoint.json test_run.py audit.py sweep.sbatch README.md
python -m unittest -v
mkdir -p results
pids=()
for stream in 0 1 2; do
    for mode in fixed noise10 noise30 logit; do
        python run.py --mode "$mode" --stream "$stream" --out "results/$mode-$stream.json" &
        pids+=("$!")
    done
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
[[ "$rc" == 0 ]]
python audit.py results
sha256sum results/*.json > results.sha256
