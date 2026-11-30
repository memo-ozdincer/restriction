# Frozen architecture stress test
Main architecture panel identified six noisy GRUs with perfect small-DAG
and irregular-tree evaluation. This follow-up, requested as part of the
architecture comparison, tests whether those gains survive long DAGs and
full-output arithmetic. No retraining, all 240 endpoints retained.
NAND: prior carry-save 8-bit multiplier (32 uniform operand pairs,
every internal gate + whole product); 10000-gate depth100 layered random
NAND circuit (four uniform 64-input assignments, all gates scored).
Mixed: 64 layers x 8 gates with shared predecessors plus a binary
root reduction (519 total internal nodes, all reachable). Uniform
leaf/operator assignments, all internal gates; report root histogram
to avoid misreading trivial final values. Also prior depth15 structured
DAG balanced root and matched root-changing operator-flip bank, generated
exactly as prior. Inference noise absent at identical 2(D+1) horizon.
Expected all-gate = average correct-class posterior over internal gates,
not product of probabilities. Exact all-gate = fraction of assignments
for which every internal greedy value is right; for NAND multiplier
also exact whole product. The same root/node readout is applied at all
nodes without supervision. This is not algorithm synthesis.
