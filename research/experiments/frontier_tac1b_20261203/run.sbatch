#!/bin/bash -l
#SBATCH --job-name=frontier-tac1b
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:40:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname; date --iso-8601=seconds
sha256sum -c source.sha256
(cd source; sha256sum -c input.sha256)
python -c 'import sys,numpy;print(sys.version,numpy.__version__)'
mkdir results
python -u run.py --source source --out results --prepare
for a in pos_anchor signed_anchor rft_anchor; do
 for s in .3 .4 .5 .6 .7 .8 .9 1 1.1 1.2; do python -u run.py --source source --out results --mode "$a" --scale "$s" > "$a-$s.log" 2>&1 & done
done
wait
test "$(find results -name report.json | wc -l)" -eq 30
