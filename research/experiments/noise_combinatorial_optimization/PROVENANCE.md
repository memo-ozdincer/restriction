# Provenance

Trillium job 2982136, def-zhijing, compute, 192 CPUs, COMPLETED exit0, 61s.
Snapshot /scratch/memoozd/rrl/noise-combinatorial-optimization-20261130.
Source hashes and all 32 run result hashes/immutable evaluation bank
verified. NumPy/SciPy environment module scipy-stack/2026a; each worker
single BLAS thread. Run records preserve weights, exact optimizer fork
hashes, proposal counts, training graph/feature hashes, baseline score
records, per-graph and per-variant scores.

All records are tracked in compressed records.tar.gz to avoid bulky
raw JSON. Every member is independently checked against the original
remote results.sha256 manifest. Extracted files remain local and
ignored by Git. To restore in this directory:

    shasum -a 256 -c archive.sha256
    tar -xzf records.tar.gz
    shasum -a 256 -c results.sha256
    python3 analyze.py

No data from held-out graph bank, exact optimum solver or reference
heuristics is accessed during training. Exact logical verifier compares
matrix terminal-score calculation to edge-list calculation on every
rollout. Spectral upper bound uses numeric eigensolver and is not a
formal interval certificate. Evaluation domains are purely abstract
graphs and combinatorial optimization.
