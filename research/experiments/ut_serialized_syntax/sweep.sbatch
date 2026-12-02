#!/bin/bash -l
#SBATCH --job-name=ut-syntax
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
hostname;date --iso-8601=seconds;sha256sum base.py run.py README.md sweep.sbatch
python - <<'PY'
import base,run,torch,numpy as np
torch.set_num_threads(1)
for n in (2,4,16):
 x,y=base.bank(np.random.default_rng(n),n,16);a=run.cast(x,y,'inert');b=run.cast(x,y,'closing')
 assert a.shape==b.shape and np.array_equal(np.sort(a,1),np.sort(b,1))
m=run.Model();x,y=base.primitives();z=m(torch.from_numpy(run.cast(x,y,'closing')),4);assert z.shape==(18,3)
z.sum().backward();assert all(p.grad is not None for p in m.parameters());print('oracle, equal-length/multiset and gradient tests pass')
PY
mkdir results
ps=()
for s in 42 43;do
 for fmt in raw inert closing;do
  python run.py --seed "$s" --format "$fmt" --out "results/$fmt-$s.json" > "results/$fmt-$s.txt" 2>&1 & ps+=("$!")
 done
done
rc=0;for p in "${ps[@]}";do wait "$p" || rc=1;done
sha256sum results/*.json > results.sha256
exit "$rc"
