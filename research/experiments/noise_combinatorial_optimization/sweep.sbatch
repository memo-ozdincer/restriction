#!/bin/bash -l
#SBATCH --job-name=noise-maxcut-mis
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -m unittest -v
python run.py --build-bank bank.json
mkdir -p results
ps=()
for obj in cut mis;do
 for seed in $(seq 42 49);do
  for mode in fixed noise30;do
   python run.py --objective "$obj" --seed "$seed" --mode "$mode" --out "results/$obj-$seed-$mode.json" & ps+=("$!")
  done
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json bank.json > results.sha256
exit "$rc"
