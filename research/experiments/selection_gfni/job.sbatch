#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --job-name=xor-native-wide
#SBATCH --cpus-per-task=24
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
hostname
sha256sum -c staged.sha256
ls bulk*.c affine.c | xargs -P 24 -n 1 gcc -O3 -march=native -fPIC -c
gcc -shared ./*.o -o kernels.so
objdump -d --disassemble=affine --no-show-raw-insn kernels.so > affine.asm
python bench.py
