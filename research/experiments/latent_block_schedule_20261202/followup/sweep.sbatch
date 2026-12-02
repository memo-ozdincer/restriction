#!/bin/bash -l
#SBATCH --job-name=latent-block-compress
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
hostname;date --iso-8601=seconds
python -c 'import torch,numpy;print(torch.__version__,numpy.__version__)'
sha256sum -c source.sha256;sha256sum -c inputs.sha256;sha256sum -c archive_inputs.sha256;sha256sum -c followup/source.sha256;sha256sum -c phase_inputs.sha256
mkdir -p source_weights results/average results/scheduler;tar -xzf source_weights.tar.gz -C source_weights
pids=()
for seed in 42 43 44;do for obj in ce rl;do
 python followup/run_more.py average --seed "$seed" --obj "$obj" --out "results/average/$seed-$obj.json" > "results/average/$seed-$obj.log" 2>&1 & pids+=("$!")
done;done
for f in source_weights/results/*.json phase_results/*-fixed.json;do
 [[ "$f" == *-hard.json ]] && continue
 tag=old;[[ "$f" == phase_results/* ]] && tag=new
 for mode in global dynamic;do
  name="$tag-$(basename "$f" .json)-$mode"
  python followup/run_more.py scheduler --source "$f" --mode "$mode" --out "results/scheduler/$name.json" > "results/scheduler/$name.log" 2>&1 & pids+=("$!")
 done
done
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1;done
find results -type f -print0|sort -z|xargs -0 sha256sum > results.sha256
exit "$rc"
