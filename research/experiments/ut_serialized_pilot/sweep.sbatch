#!/bin/bash -l
#SBATCH --job-name=ut-serialized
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
hostname
date --iso-8601=seconds
python -c 'import torch, numpy as np;print(torch.__version__,np.__version__)'
sha256sum run.py README.md sweep.sbatch
python - <<'PY'
import run,torch,numpy as np
torch.set_num_threads(1)
for n in (2,4,16):run.bank(np.random.default_rng(n),n,16);run.pairbank(np.random.default_rng(n),n,16)
m=run.Model();x,y=run.primitives();assert all(run.parse(xx[1:])==yy for xx,yy in zip(x,y))
z=m(torch.from_numpy(x),4);assert z.shape==(18,3);z.sum().backward();assert all(p.grad is not None for p in m.parameters())
print('generator/parser/pairs and model smoke pass')
PY
mkdir results
ps=()
for pref in rl ce; do
 for s in 42 43; do
  for mode in fixed noise horizon horizon_noise; do
   python run.py --prefix-objective "$pref" --seed "$s" --mode "$mode" --out "results/$pref-$s-$mode.json" > "results/$pref-$s-$mode.txt" 2>&1 & ps+=("$!")
  done
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
