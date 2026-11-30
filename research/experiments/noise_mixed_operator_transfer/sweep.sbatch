#!/bin/bash -l
#SBATCH --job-name=noise-mixed-ops
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=01:00:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p results
ps=()
for seed in $(seq 171 178); do
  for mode in fixed noise30 ce ce_noise; do
    python run.py --seed "$seed" --mode "$mode" --out "results/p1-$seed-$mode.json" & ps+=("$!")
  done
done
rc=0
for p in "${ps[@]}"; do wait "$p" || rc=1; done
if [[ "$rc" != 0 ]]; then exit 1; fi
python - <<'PY'
import json,glob
r=[json.load(open(f)) for f in glob.glob('results/p1-*.json')]
assert len(r)==32
trigger=any(q['qualified'] and q['eval']['mixed-d2-enum']['greedy']/q['eval']['mixed-d2-enum']['n']<.99 for q in r)
open('phase2-trigger.txt','w').write(str(int(trigger)))
print('phase2 trigger',trigger,'qualified',sum(q['qualified'] for q in r))
PY
# If trigger fails because nobody qualified, no claim about composition transfer.
if [[ "$(cat phase2-trigger.txt)" == 1 ]]; then
  ps=()
  for seed in $(seq 171 178); do
    for mode in fixed noise30 ce ce_noise; do
      for exp in hom mix; do
        extra=()
        if [[ "$exp" == mix ]]; then extra+=(--mixed); fi
        python run.py --seed "$seed" --mode "$mode" --phase 2 --source "results/p1-$seed-$mode.json" --out "results/p2-$exp-$seed-$mode.json" "${extra[@]}" & ps+=("$!")
      done
    done
  done
  rc=0
  for p in "${ps[@]}"; do wait "$p" || rc=1; done
fi
sha256sum results/*.json > results.sha256
exit "$rc"
