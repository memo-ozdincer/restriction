#!/bin/bash -l
# Executed on Fir login2, never directly on the user's workstation.
set -euo pipefail
cd /scratch/memoozd/rrl/adam-qwen4b-fork-20261205
node=$(squeue -h -j 8644661 -t RUNNING -o %N)
[[ "$node" =~ ^[[:alnum:]][[:alnum:].-]*$ ]]
ssh -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=accept-new \
    -o UserKnownHostsFile="$PWD/ops/known_hosts" "$node" 'bash -l -s' <<'NODE'
set -euo pipefail
cd /scratch/memoozd/rrl/adam-qwen4b-fork-20261205
# Short private node-local socket path avoids collisions and Unix socket path limits.
socket="/tmp/adam-fir-$UID-8644661.sock"
if tmux -S "$socket" has-session -t qwen8644661 2>/dev/null; then exit 0; fi
if test -f ops/phase; then cat ops/phase; exit 0; fi
tmux -S "$socket" new-session -d -s qwen8644661 "bash -l '$PWD/ops/node.sh'"
tmux -S "$socket" has-session -t qwen8644661
NODE
