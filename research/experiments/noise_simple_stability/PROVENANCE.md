# Provenance

Trillium job 2982558, def-zhijing, one 192-CPU node, elapsed 69s,
exit0. Remote /scratch/memoozd/rrl/noise-simple-stability-20261130.
Source manifest and original qualified fork records checked.
All 203 raw result hashes checked, including archive re-read.
Training data generated from original deterministic streams; no external
dataset. Complete raw records are preserved in results.tar.gz. Restore:
```sh
shasum -a 256 -c archive.sha256
tar -xzf results.tar.gz
shasum -a 256 -c results.sha256
```
Run analyze.py for primary summary (requires extracted prior fork and
regularizer archives), audit.py for source and named baseline identity
and calibration schedule. Additional interpretive notes in RESULTS.md.
No pending cluster work.
