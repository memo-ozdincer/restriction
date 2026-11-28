#!/bin/bash -l
#SBATCH --job-name=ac-transport-followup
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:40:00
#SBATCH --output=slurm-%j.out
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
module load scipy-stack/2026a
source venv/bin/activate
export JAX_PLATFORMS=cpu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export XLA_FLAGS=--xla_cpu_multi_thread_eigen=false
cd upstream
export AC_TRANSPORT_RESULTS=../followup AC_TRANSPORT_SKIP_SUFFIX=1
python ../sweep.py
python ../audit_long.py --source ../results/suffix_audit.json --out ../followup/suffix_audit_long.json
