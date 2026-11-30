# Provenance

Trillium job 2982163, def-zhijing, compute, 192 CPUs, COMPLETED exit0,
53 seconds. Snapshot /scratch/memoozd/rrl/noise-sequential-mis-20261130.
Source/immutable original bank hashes and all result archive members
verified. No pending jobs. Extract the original parent bank first,
then restore this run's complete records:

    shasum -a 256 -c archive.sha256
    tar -xzf records.tar.gz
    shasum -a 256 -c results.sha256
    python3 analyze.py

Every terminal candidate verified as independent set. No exact target or
reference heuristic accessed by training. Inherited original bank
contains exhaustive references but is read only after the final update.
Noise versus fixed matched node-tick costs including padded inactive
decision steps; actual selected vertices and actions differ legitimately.
