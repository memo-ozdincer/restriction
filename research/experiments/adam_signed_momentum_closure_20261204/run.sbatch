#!/bin/bash -l
#SBATCH --job-name=adam-sign-close
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export UV_CACHE_DIR=/scratch/memoozd/.cache/uv
pypath=$(command -v python)
uv="$HOME/.local/bin/uv"
hostname; date --iso-8601=seconds
"$uv" run --no-project --python "$pypath" python -c 'import numpy,sys; print(sys.executable,sys.version,numpy.__version__); assert numpy.__version__=="2.4.2"'
sha256sum -c historical_inputs.sha256
sha256sum -c source.sha256
mkdir results
pids=()
for spec in 1:5 1:15 1:25 1:35 3:5; do
  scale=${spec%%:*}; pre=${spec#*:}
  "$uv" run --no-project --python "$pypath" python -u run.py --prior /scratch/memoozd/rrl/frontier-tac1a-20261203 --scale "$scale" --pre "$pre" --out "results/s${scale}_pre${pre}" >"s${scale}_pre${pre}.log" 2>&1 &
  pids+=("$!")
done
for p in "${pids[@]}"; do wait "$p"; done
sha256sum results/*/* > outputs.sha256
date --iso-8601=seconds
