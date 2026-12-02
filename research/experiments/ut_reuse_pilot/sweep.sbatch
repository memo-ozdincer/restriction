#!/bin/bash -l
#SBATCH --job-name=ut-reuse-pilot
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:40:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
hostname; date --iso-8601=seconds
python -c 'import sys,numpy,torch; print(sys.version,numpy.__version__,torch.__version__)'
sha256sum run.py README.md sweep.sbatch test_run.py
python test_run.py
mkdir results
function panel() {
  local objective=$1; local pids=(); local rc=0
  for s in 100 101 102 103; do
    python run.py --seed "$s" --objective "$objective" --out "results/$objective-$s.json" > "results/$objective-$s.log" 2>&1 & pids+=("$!")
  done
  for p in "${pids[@]}"; do wait "$p" || rc=1; done
  return "$rc"
}
panel rl
# Prespecified fallback only if terminal-only RL acquisition fails.
n=$(python -c 'import json,glob; print(sum(json.load(open(f))["qualification"]["qualified"] for f in glob.glob("results/rl-*.json")))')
echo "RL qualified $n"
if [[ "$n" -lt 2 ]]; then panel ce; fi
sha256sum results/*.json > results.sha256
