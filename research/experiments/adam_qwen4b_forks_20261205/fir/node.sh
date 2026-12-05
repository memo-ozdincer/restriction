#!/bin/bash -l
set -euo pipefail
umask 077
export SCRATCH=${SCRATCH:-/scratch/$USER}
cd "$SCRATCH/rrl/adam-qwen4b-fork-20261205"
exec >>ops/node.log 2>&1
mark() { echo "$1" >ops/phase.tmp; mv ops/phase.tmp ops/phase; }
trap 'r=$?; if ((r!=0)); then mark "failed:$r"; fi' EXIT
date -Is
hostname
job=8644661
node=$(squeue -h -j "$job" -t RUNNING -o %N)
[[ ${node%%.*} == "$(hostname -s)" ]]
[[ ! -e train-0.jsonl && ! -e summary.json ]]
mark preflight
module load StdEnv/2023 python/3.11.5
# SSH-adopted sessions do not always inherit the batch environment.
node_scratch=$(python - <<'PY'
import glob,os
for file in glob.glob('/proc/[0-9]*/environ'):
    try:
        if os.stat(file).st_uid != os.getuid(): continue
        entries=dict(v.split(b'=',1) for v in open(file,'rb').read().split(b'\0') if b'=' in v)
    except (OSError,ValueError): continue
    if entries.get(b'SLURM_JOB_ID')==b'8644661':
        path=os.fsdecode(entries.get(b'SLURM_TMPDIR',b''))
        if path and os.path.isdir(path) and os.access(path,os.W_OK):
            print(path);break
PY
)
export TMPDIR=${node_scratch:-${SLURM_TMPDIR:-/localscratch/$USER.$job.0}}
[[ -d "$TMPDIR" && -w "$TMPDIR" ]]
node_work=$(mktemp -d "$TMPDIR/qwen-fir-8644661.XXXXXX")
trap 'r=$?; if ((r!=0)); then mark "failed:$r"; fi; rm -rf -- "$node_work"' EXIT
export PYTHONDONTWRITEBYTECODE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export HF_HOME="$node_work/hf" UV_CACHE_DIR="$node_work/uv" XDG_CACHE_HOME="$node_work/cache" TMPDIR="$node_work"
(cd ops && sha256sum -c runtime.sha256 && sha256sum -c launch.sha256)
sha256sum -c source.sha256
sha256sum -c data.sha256
sha256sum -c model.sha256
(cd completion_audit && sha256sum -c source.sha256)
tar --zstd -xf ops/runtime.tar.zst -C "$node_work"
py="$node_work/runtime/bin/python"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
"$py" - <<'PY'
import torch, transformers
assert torch.cuda.device_count()==4
for d in range(4):
    assert "H100" in torch.cuda.get_device_name(d)
    assert torch.cuda.get_device_properties(d).total_memory > 75*1024**3
    print(torch.ones(2,device=d) @ torch.ones(2,device=d))
print("GPU and runtime checks passed",torch.__version__,torch.version.cuda,transformers.__version__)
PY
mark training
export OMP_NUM_THREADS=1
timeout 3h "$py" -u run.py
"$py" analyze.py
mark audit
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
pids=()
for i in 0 1 2 3; do
    timeout 4h "$py" -u completion_audit/inference.py "$i" >"completion_audit/worker-$i.log" 2>&1 &
    pids+=("$!")
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
test "$rc" = 0
"$py" completion_audit/score.py
(cd completion_audit && sha256sum divergence-*.json samples-*.jsonl problem-deltas.jsonl selection.json audit-result.json >outputs.sha256 && sha256sum -c outputs.sha256)
mark complete
date -Is
