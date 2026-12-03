#!/bin/bash -l
#SBATCH --job-name=cnot-failure-native
#SBATCH --account=def-zhijing
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=192
#SBATCH --time=00:15:00
set -euo pipefail
module load scipy-stack/2026a
export OMP_NUM_THREADS=12 OPENBLAS_NUM_THREADS=12 MKL_NUM_THREADS=12
hostname;date --iso-8601=seconds
python -c 'import numpy,sys;print(sys.version,numpy.__version__)'
sha256sum train.py base_train.py evaluate.py train.npz eval.npz data.json weights.npz train.sbatch PLAN.md
pids=();for mode in T1 T4 T8 failure;do python train.py "$mode" > "$mode.log" 2>&1 & pids+=("$!");done
status=0;for p in "${pids[@]}";do wait "$p"||status=1;done
if [ "$status" -ne 0 ];then exit "$status";fi
python evaluate.py > eval.log 2>&1
sha256sum evaluation.json eval.log */final.npz */initial.npz */raw.npz */summary.json */witness.json.gz > RESULT_SHA256SUMS
