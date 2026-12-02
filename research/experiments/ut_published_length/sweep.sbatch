#!/bin/bash -l
#SBATCH --job-name=ut-fan-parity-pilot
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export PYTHONPATH="$PWD/src:$PWD/deps"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
hostname;date --iso-8601=seconds
sha256sum -c source.sha256
python -c 'import torch,numpy,transformers;print(torch.__version__,numpy.__version__,transformers.__version__)'
python test_run.py
mkdir results
ps=();for s in 100 101;do for mode in ordinary noise;do
 python run.py --seed "$s" --condition "$mode" --out "results/$mode-$s.json" > "results/$mode-$s.log" 2>&1 & ps+=("$!")
done;done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
