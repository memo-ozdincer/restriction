#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --gpus-per-node=4
#SBATCH --time=04:00:00
#SBATCH --job-name=qwen-fork-audit
set -euo pipefail
module load StdEnv/2023 python/3.11.5
source /scratch/memoozd/persona/.venv/bin/activate
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
(cd completion_audit && sha256sum -c source.sha256)
sha256sum -c source.sha256
sha256sum -c data.sha256
sha256sum -c model.sha256
python analyze.py
pids=()
for i in 0 1 2 3; do
    python -u completion_audit/inference.py "$i" >"completion_audit/worker-$i.log" 2>&1 &
    pids+=("$!")
done
failed=0
for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
test "$failed" = 0
python completion_audit/score.py
(cd completion_audit && sha256sum divergence-*.json samples-*.jsonl problem-deltas.jsonl selection.json audit-result.json > outputs.sha256)
