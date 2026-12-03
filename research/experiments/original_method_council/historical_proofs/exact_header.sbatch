#!/bin/bash -l
#SBATCH --job-name=proof-cross-exact
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:10:00
set -euo pipefail
hostname
date --iso-8601=seconds
sha256sum exact_header.py blind_panel.json exact_header.sbatch
git -C /scratch/memoozd/rrl/restriction-rl/verifier/DeepSeek-Prover-V1.5/mathlib4 rev-parse HEAD
/scratch/memoozd/rrl/restriction-rl/lean/elan/toolchains/leanprover--lean4---v4.9.0-rc1/bin/lean --version
python3 exact_header.py
