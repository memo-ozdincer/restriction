# Provenance

Trillium compute job 2982358, def-zhijing, 192 allocated CPUs, elapsed
38s, exit 0. Remote snapshot /scratch/memoozd/rrl/noise-parametric-graph-20261130.
All source manifest checks passed before submission; verifier.py exact
byte copy of parametric_tree_transfer/run.py. Its known feasibility
witness is in the archived test function, never called by the training
or evaluation. Trainer imports only audit and inputs. All 16 JSONs
match remote results.sha256. Local analysis checks paired common fork
hashes, all common prefix counts and evaluations, equal per-size
episode counts and node-ticks, and independently replays 1421 saved
greedy/success graphs. Counts are exact training verifier calls,
not archival replay of every generation. Timing diagnostic uses local
NumPy, fixed saved weights, and independently enumerates all 12 valid
five-vertex outputs; checks registered greedy counts exactly at 6/12/24.
No additional training or checkpoint selection.
