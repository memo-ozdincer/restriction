# Provenance

Trillium compute job 2982303, def-zhijing, 192 allocated CPUs, elapsed
42s, exit 0. Remote immutable directory
/scratch/memoozd/rrl/noise-tree-polynomial-20261130.
Source manifest remote_sources.sha256 checked before submission; exact
environment.py byte-copy from tree_polynomial_discovery/environment.py.
Source baseline commit base_commit.txt; no external model or data.
All 40 result JSON files match remote results.sha256. Locally ran
analyze.py, checking common paired fork hashes, prefix counters and
prefix evaluation dictionaries, and independently replaying 160
saved best/greedy graphs. Training counts are exact verifier calls,
not archival replay of every proposal. Unit tests include noisy
BPTT finite differences and valid tree coefficient checks.
