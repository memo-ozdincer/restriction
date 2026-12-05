#!/bin/bash -l
#SBATCH --job-name=q-jit-lean
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
LEAN=/scratch/memoozd/.elan/toolchains/leanprover--lean4---v4.9.0-rc1/bin/lean
hostname;date -Is; "$LEAN" --version; sha256sum LocalRepair.lean
/usr/bin/time -v "$LEAN" LocalRepair.lean
date -Is
