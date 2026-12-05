#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
#SBATCH --job-name=capgeo-dt-recall
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export UV_CACHE_DIR=/scratch/memoozd/rrl/.uv-cache OMP_NUM_THREADS=64 MKL_NUM_THREADS=64 OPENBLAS_NUM_THREADS=1
uv="$HOME/.local/bin/uv"; py="$(command -v python)"
hostname; date --iso-8601=seconds
sha256sum -c inputs.sha256
sha256sum -c source.sha256
mkdir results
pids=()
for m in published ordinary progressive; do
 t=16; [[ "$m" != published ]] || t=64
 "$uv" run --no-project --python "$py" python -u run.py --source /scratch/memoozd/rrl/ut-published-progressive-20261202 --w2 /scratch/memoozd/rrl/paper2-deep-thinking-w2-20261203 --prior /scratch/memoozd/rrl/frontier-dt-premise-change-20261203 --mode "$m" --threads "$t" --out "results/$m" >"$m.log" 2>&1 & pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
sha256sum results/*/* > outputs.sha256
