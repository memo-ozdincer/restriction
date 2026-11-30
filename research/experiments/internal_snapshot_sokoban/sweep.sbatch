#!/bin/bash -l
#SBATCH --job-name=snapshot-push-soko
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:25:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import numpy,sys; print(sys.version,numpy.__version__)'
sha256sum base.py run.py test_run.py audit.py README.md sweep.sbatch
python -m unittest -v
mkdir -p results
pids=()
for seed in 42 43 44 45; do
 for mode in fixed independent same same-switch; do
  python run.py --mode "$mode" --seed "$seed" --out "results/$mode-$seed.json" &
  pids+=("$!")
 done
done
status=0
for p in "${pids[@]}"; do wait "$p" || status=1; done
[[ $status == 0 ]]
python audit.py results
sha256sum results/*.json > results.sha256
