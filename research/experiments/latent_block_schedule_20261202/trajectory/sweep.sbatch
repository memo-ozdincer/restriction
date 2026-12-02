#!/bin/bash -l
#SBATCH --job-name=latent-temporal-average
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
sha256sum -c source.sha256;sha256sum -c inputs.sha256;sha256sum -c trajectory/source.sha256;sha256sum -c trajectory/named_inputs.sha256;sha256sum -c trajectory/followup_ref.sha256
mkdir -p results/pointer results/named
pids=()
for seed in 42 43 44;do for obj in ce rl;do python trajectory/pointer_run.py --seed "$seed" --obj "$obj" --out "results/pointer/$seed-$obj.json" > "results/pointer/$seed-$obj.log" 2>&1 & pids+=("$!");done;done
for d in nand rps minimax minrps;do for seed in 42 43 44;do python trajectory/named_run.py --domain "$d" --seed "$seed" --out "results/named/$d-$seed.json" > "results/named/$d-$seed.log" 2>&1 & pids+=("$!");done;done
rc=0;for p in "${pids[@]}";do wait "$p" || rc=1;done
find results -type f -print0|sort -z|xargs -0 sha256sum > results.sha256
exit "$rc"
