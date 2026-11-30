## Frozen size-transfer probe (no retraining)
The previous 2×3 sliding-tile panel has near-perfect native learned competence
and paired ordinary/noise checkpoints. Its direction-specific local recurrent
weights accept arbitrary grid sizes without changing parameter count or input
feature definitions (coordinates normalized by grid dimensions as in original).
Test these eight frozen policies on exact 3×3 BFS distance strata 1–6,
7–12,13–20,21–31 (fixed RNG seed 193711; 16 states per stratum), and on
the existing 4×4 shallow, medium, hard and PDB-hard stress banks. 16 paired
action trajectories per case, ticks 3/6/12/24, horizons ≤320. No retraining,
no solution supervision, no changing transition rules. This is transfer across
topology/size as well as depth; a negative result does not localize which
factor fails. The previous 2×3 evidence is the same model's native baseline.
