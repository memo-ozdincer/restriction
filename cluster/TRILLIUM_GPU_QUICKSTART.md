# GPU access for experiment workers

Memo's instruction, 2026-12-03: **“ssh trillium to get to gpus”**. Use `ssh trillium` for GPU work and [trillium-cpu](TRILLIUM_CPU_QUICKSTART.md) for CPU allocations. The SSH destination is a login node. Slurm is on the login-shell path.

```sh
ssh -o BatchMode=yes trillium 'bash -l -s' <<'REMOTE'
hostname
command -v sbatch
sacctmgr -nP show assoc where user=$USER format=Account,Partition
sinfo -o '%P %G %l'
squeue -u "$USER" -o '%i %a %j %T %M %R'
REMOTE
```

Verified on 2026-12-03: trig-login01, association def-zhijing, H100 resources. For the single-H100 pilot the site submission wrapper accepted `--partition=debug --gpus-per-node=1` (job 1474638). Although sinfo lists debug_s4h, the wrapper rejected explicitly requesting that partition. Availability and limits can change. Prefer def-zhijing per the project contract. Register the experiment, stage its named files on scratch, reuse a compatible environment and run inference or training inside the allocation. Use sacct for the resulting allocation, exit code and elapsed time. A successful SSH login alone establishes no accelerator reservation.

## Environment preference (2026-12-03)
Use `uv` on Trillium for new Python environments and execution. For exact historical replay, preserve the pinned interpreter/package versions (use `uv run --no-project --python <pinned-python>` where appropriate rather than silently resolving new packages). Never record Hugging Face download credentials in source, scheduler logs, manifests, shell history, or Git; use authenticated pinned caches when available and transient credential handling only when an authorized download actually requires it.

Compute-node home cache may be read-only; set `UV_CACHE_DIR` to a writable run-specific scratch directory before `uv run`. On Trillium the executable may be at `$HOME/.local/bin/uv` even when absent from login PATH. Keep cache path changes operational (no package re-resolution or scientific parameter changes).
