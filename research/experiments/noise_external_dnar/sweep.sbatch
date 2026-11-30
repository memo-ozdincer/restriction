#!/bin/bash -l
#SBATCH --job-name=dnar-external
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=01:00:00
set -euo pipefail
module load scipy-stack/2026a
python -m venv --system-site-packages .venv
source .venv/bin/activate
pip install --no-index torch torch_geometric tqdm PyYAML networkx
python -m pip freeze > installed.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5 MKL_NUM_THREADS=5
mkdir -p pilot results
# Qualification: both official and added-noise hooks actually execute.
for d in bfs mis;do
 for mode in fixed noise30;do
  python run.py --algorithm "$d" --mode "$mode" --seed 40 --pilot --out "pilot/$d-$mode.json" & 
 done
done
wait
test "$(find pilot -name '*.json' | wc -l)" = 4
ps=()
for d in bfs mis;do
 for s in 40 41 42;do
  for m in fixed noise30;do
   python run.py --algorithm "$d" --mode "$m" --seed "$s" --out "results/$d-$s-$m.json" > "results/$d-$s-$m.txt" 2>&1 & ps+=("$!")
  done
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
