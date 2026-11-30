#!/bin/bash -l
#SBATCH --job-name=mixed-structured-dag
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:20:00
set -euo pipefail
module load scipy-stack/2026a
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p structured
ps=()
for f in results/p*.json; do
  python structured.py "$f" "structured/$(basename "$f")" & ps+=("$!")
done
rc=0
for p in "${ps[@]}"; do wait "$p" || rc=1; done
sha256sum structured/*.json > structured.sha256
exit "$rc"
