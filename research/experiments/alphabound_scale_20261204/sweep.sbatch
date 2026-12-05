#!/bin/bash -l
#SBATCH --job-name=alphabound-scale
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export UV_CACHE_DIR=/scratch/memoozd/uv-cache
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
UV=$HOME/.local/bin/uv
PY=$(command -v python)
hostname ; date --iso-8601=seconds
"$UV" run --no-project --python "$PY" python -c 'import sys,numpy,scipy;print(sys.version,numpy.__version__,scipy.__version__)'
sha256sum scale.py cycle_pack.cpp inputs.json sweep.sbatch
c++ -O3 -std=c++17 cycle_pack.cpp -o cycle_pack
mkdir -p out logs
names=($("$UV" run --no-project --python "$PY" python -c 'import json;print(" ".join(r["name"] for r in json.load(open("inputs.json")) if "error" not in r))'))
for name in "${names[@]}"; do
 "$UV" run --no-project --python "$PY" python scale.py "$name" --solve-seconds 60 --cert-seconds 60 --out out > "logs/$name.log" 2>&1 &
done
wait
date --iso-8601=seconds
