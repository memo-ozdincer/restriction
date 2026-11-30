#!/bin/bash -l
#SBATCH --job-name=ac-gateway-full-audit
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c ac_gateway_council/full_source.sha256
python ac_gateway_council/full_audit.py --manifest ac_gateway_council/manifest.json --out ac_gateway_council/all400.json --workers 24
sha256sum ac_gateway_council/all400.json
