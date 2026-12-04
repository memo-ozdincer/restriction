#!/bin/bash -l
#SBATCH --job-name=paper1-wall-isolation
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="$PWD/deps"
date --iso-8601=seconds;hostname;lscpu | head -30
sha256sum -c staged.sha256
python - <<'PY'
import sys, numpy, pyzx, hashlib, os
import pyzx.linalg
print(sys.version,numpy.__version__,pyzx.__version__,pyzx.linalg.gauss_fast)
print('available cpus',sorted(os.sched_getaffinity(0)))
assert pyzx.__version__=='0.10.9' and pyzx.linalg.gauss_fast is None
PY
CORE=$(python -c 'import os;print(min(os.sched_getaffinity(0)))')
echo "Pinned single CPU $CORE, compiler inherits binding"
taskset -c "$CORE" python -u run.py > run.log 2>&1
taskset -c "$CORE" python audit.py > audit.log
python report.py
date --iso-8601=seconds
sha256sum LOCK.json calibration.json.gz test.json.gz summary.json audit.json RESULTS.md run.log audit.log > outputs.sha256
