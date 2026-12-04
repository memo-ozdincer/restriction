#!/bin/bash -l
#SBATCH --job-name=online-dualmoment
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:40:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname;date --iso-8601=seconds
sha256sum -c source.sha256
(cd source;sha256sum -c input.sha256;sha256sum -c final.sha256)
PYTHON="$(command -v python)"
UV="$HOME/.local/bin/uv"
export UV_CACHE_DIR="$PWD/.uv-cache"
mkdir -p "$UV_CACHE_DIR"
"$UV" run --no-project --python "$PYTHON" python -c 'import sys,numpy;print(sys.version,numpy.__version__)'
mkdir results
for s in 812603 947221; do
 for a in signed pos firstonly dual negmemless bothmemless; do
  "$UV" run --no-project --python "$PYTHON" python -u run.py --source source --out "results/$a-$s" --mode "$a" --seed "$s" > "$a-$s.log" 2>&1 &
 done
done
wait
test "$(find results -name report.json | wc -l)" -eq 12
