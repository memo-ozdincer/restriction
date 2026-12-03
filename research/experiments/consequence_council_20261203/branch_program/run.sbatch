#!/bin/bash -l
#SBATCH --job-name=primitive-branch
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname
date --iso-8601=seconds
python -c 'import sys,numpy,torch;print(sys.version,numpy.__version__,torch.__version__)'
sha256sum -c source.sha256
for arm in scratch transplant frozen dot; do
 for obj in rl ce; do
   python -u run.py --arm "$arm" --objective "$obj" --out "$arm-$obj" > "$arm-$obj.log" 2>&1 &
 done
done
wait
for arm in scratch transplant frozen dot; do
 for obj in rl ce; do test -f "$arm-$obj/report.json"; done
done
