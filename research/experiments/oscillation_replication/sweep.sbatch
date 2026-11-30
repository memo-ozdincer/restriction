#!/bin/bash -l
#SBATCH --job-name=oscillation-repro
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import numpy,sys; print(sys.version,numpy.__version__)'
sha256sum run.py base.py prior_train.py test_run.py audit.py README.md sweep.sbatch checkpoints/*.json historical/*.json
python -m unittest -v
mkdir -p results
pids=()
python run.py --mode replan_interrupt --checkpoint checkpoints/hidden_noise-45.json --offset 0 --out results/replan_interrupt-45-0.json &
pids+=("$!")
for seed in 42 43 44 45; do
 for mode in ordinary12 replan replan_interrupt same_interrupt reset jitter_replan jitter_interrupt; do
  python run.py --mode "$mode" --checkpoint "checkpoints/hidden_noise-$seed.json" --offset 1000 --out "results/$mode-$seed-1000.json" &
  pids+=("$!")
 done
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
[[ "$rc" == 0 ]]
python audit.py results --historical historical
sha256sum results/*.json > results.sha256
