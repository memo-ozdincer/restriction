#!/bin/bash -l
#SBATCH --job-name=noise-direct-long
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
mkdir -p results
python run.py --screen --eval-n 128 --out results/screen.json
modes=(direct8 direct16 direct32 direct32x10 curriculum curriculumx10)
if python -c 'import json,sys;sys.exit(not json.load(open("results/screen.json"))["run256"])'; then modes+=(direct256x10); fi
pids=()
for seed in 0 1 2; do
 for mode in "${modes[@]}"; do
  python run.py --mode "$mode" --stream "$seed" --out "results/$mode-$seed.json" &
  pids+=("$!")
 done
done
rc=0; for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
[[ "$rc" == 0 ]]
python audit.py results
sha256sum results/*.json > results.sha256
