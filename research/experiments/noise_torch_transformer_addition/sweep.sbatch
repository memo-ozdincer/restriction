#!/bin/bash -l
#SBATCH --job-name=transformer-add-noise
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=01:00:00
set -euo pipefail
module load scipy-stack/2026a
source /scratch/memoozd/rrl/noise-external-dnar-20261130/.venv/bin/activate
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python - <<'PY'
import run,numpy as np,torch
x,y=run.tasks(np.random.default_rng(1),4,5)
for loc in (False,True):
 m=run.Model(loc);z=m(torch.from_numpy(x),6);assert z.shape==y.shape;z.sum().backward();assert all(p.grad is not None for p in m.parameters())
print('task oracle and both attention forward/backward pass')
PY
mkdir -p results
ps=()
for arch in global local;do
 for s in 42 43 44 45;do
  for m in rl rl_noise ce ce_noise;do
   python run.py --arch "$arch" --seed "$s" --mode "$m" --out "results/$arch-$s-$m.json" > "results/$arch-$s-$m.txt" 2>&1 & ps+=("$!")
  done
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
