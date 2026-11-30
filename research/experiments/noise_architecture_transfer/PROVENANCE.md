# Source and run provenance

All three Trillium jobs completed exit 0 under def-zhijing and one
192-CPU node each; see slurm_accounting.txt. Main source manifest
and job stdout in this directory; stateless/ and long/ contain separate
registered snapshots and logs. 192 main + 48 stateless fresh training
endpoints, then 240 frozen long-battery records. Every JSON retained
individually (total experiment <7MB). The primary analyzer verifies
cross-cell task hashes and budget counts, within-cell paired checkpoint
forks, and all test bank hashes. The long analyzer checks every frozen
source model SHA-256, remote source/policy manifest and bank hashes.
The exact prior tanh forward/backward is bitwise checked against the
original trainer. Noisy GRU/LSTM/stateless BPTT passes finite differences;
discrete STE is explicitly not the actual discrete derivative. Clean
stateless recurrence evaluated on both DAG types is bitwise identical
at depth+1 and 2(depth+1) under a randomly initialized checkpoint.
No outstanding cluster work for this strand.

Interpretation:
- GRU expresses the recurrent primitive with a richer gated cell,
  but its ordinary baseline still fails; noise yields six of six
  perfect NAND executors under both feedback types.
- LSTM also benefits though not every model succeeds.
- Hard sign discretization alone gives a stronger ordinary NAND RL
  baseline, not universal correctness. Noise benefit there is negligible
  on 256-leaf RL average, but clearer on CE/mixed execution.
- Most decisive counterexample: stateless feedforward graph processor
  ordinary terminal CE solves NAND without noise, 6/6 exact in the
  long multiplier/DAG battery. Ordinary stateless RL gives 5/6 perfect;
  noise does not increase that fraction.
- Yet on mixed operators even stateless models gain from noise after
  shallow mixed exposure, and they face no temporal settling/drift by
  construction. This shows improvement is not *only* self-state drift
  reduction. Composition errors still remain, including with noise.
- No claim these cells reproduce CLRS/DNAR or prove need for noise.
  All graph structure/operator tags supplied, terminal output only.
  This is an architectural comparison, not autonomous problem solving.
