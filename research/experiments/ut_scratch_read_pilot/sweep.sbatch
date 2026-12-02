#!/bin/bash -l
#SBATCH --job-name=ut-scratch-read-pilot
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:30:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
hostname; date --iso-8601=seconds
python -c 'import sys,numpy,torch;print(sys.version,numpy.__version__,torch.__version__)'
sha256sum run.py test_run.py oracle_replay.py README.md sweep.sbatch
python test_run.py
mkdir results
ps=()
for m in soft hard; do
 for s in 100 101; do python run.py --seed "$s" --mode "$m" --out "results/$m-$s.json" > "results/$m-$s.log" 2>&1 & ps+=("$!"); done
done
rc=0; for p in "${ps[@]}"; do wait "$p" || rc=1; done
[[ "$rc" = 0 ]]
r=$(python -c 'import glob,json;print(min(sum(json.load(open(f))["qualification"]["qualified"] for f in glob.glob("results/"+m+"-*.json")) for m in ("soft","hard")))')
echo "min RL qualified $r"
if [[ "$r" -lt 1 ]]; then
 ps=();for s in 100 101; do python run.py --seed "$s" --mode ce --out "results/ce-$s.json" > "results/ce-$s.log" 2>&1 & ps+=("$!"); done
 rc=0;for p in "${ps[@]}";do wait "$p" || rc=1; done
 [[ "$rc" = 0 ]]
fi
sha256sum results/*.json > results.sha256
