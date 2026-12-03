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

Verified on 2026-12-03: trig-login01, association def-zhijing, single-H100 partitions debug_s4h and compute_s4h. Availability and limits can change. Prefer def-zhijing per the project contract. Register the experiment, stage its named files on scratch, reuse a compatible environment and run inference or training inside the allocation. Use sacct for the resulting allocation, exit code and elapsed time. A successful SSH login alone establishes no accelerator reservation.
