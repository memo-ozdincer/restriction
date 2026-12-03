#!/bin/bash -l
#SBATCH --account=def-zhijing
#SBATCH --partition=compute
#SBATCH --job-name=xor-native-apps
#SBATCH --nodes=1
#SBATCH --cpus-per-task=48
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
hostname
sha256sum -c wide.sha256
# Preserve function pointers and masks through an opaque, separately compiled timer.
sed -n '/^typedef void (\*kernel)/,$p' affine.c | sed 's/size_t,uint64_t)/size_t,const uint64_t*)/;s/size_t n,uint64_t mask/size_t n,const uint64_t *mask/;s/uint64_t timer(/uint64_t wide_timer(/' > timer-body.inc
{ echo '#include <stddef.h>'; echo '#include <stdint.h>'; echo '#include <time.h>'; cat timer-body.inc; } > timer.c
ls wide*.c timer.c | xargs -P 48 -n 1 gcc -O3 -march=native -fPIC -c
gcc -shared ./*.o -o wide.so
python wide_bench.py
