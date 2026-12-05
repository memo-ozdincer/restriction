# Solver-friendly equivalent construction: initial reward predictor fails, access hypothesis survives

A new intervention distinct from raw gate-policy compiled-reward RL: choose semantics-preserving rewrites of an existing strong PyZX draft, and score it by exact deterministic downstream finisher. Every proposed edit's local GF(2) map, every chosen full draft and every compiler result independently checked against target. Candidate includes legal commuting operations, one-gate-expanding swaps of noncommuting adjacent pair, insert canceling gates around commuting interval, identical pair removal. Maintain raw draft separate from compiled incumbent to preserve neutral basin changes. Learn ridge predictor from 2,880 random legal edit outcomes on 60 development GL8 roots; only 45 positive improvements (1.56%). Frozen test uses 40 heldout GL8 plus first20 of each public9/12/15-wide panel. 32 finishes per arm, 12 legal edit proposals per step for all mutation arms; compare 32 next raw-ranked classical frames. Exact original cached compiler seed per frame reproduced; initial operational discrepancy (single-call vs repeated sweeps at width8) corrected before training.

| Panel | N | Strong classical8 starting | Uniform edit walk | Raw-length rank | Learned predictor | 32 further public classical frames |
|---|---:|---:|---:|---:|---:|---:|
|GL8|40|18.025|17.800|18.000|18.025|17.725|
|CNOTRL9|20|10.800|10.700|10.750|10.800|10.600|
|CNOTRL12|20|18.850|18.650|18.800|18.800|18.800|
|CNOTRL15|20|29.350|29.000|29.100|29.150|29.350|

Uniform edits improve 18/100 starting circuits, learned 5/100. In wider 12/15 sets uniform edits beat next32 archived classical frames in aggregate, but wall longer (2.36 vs1.74s and3.20 vs2.80s respectively); classical frame cost excludes pre-generation (cached historical proposals); edits cost includes 12 generated proposal choices/step, so not a matched end-to-end speedup. Learned feature ranking fails to earn its keep. This does not falsify solver-friendly construction: actual neutral/equivalent editing reveals new lower finished counts even from a strong classical starting portfolio. Need investigate sequences of edits, sparse positive outcome acquisition, macro-level policy and true downstream compute, rather than simply repeating mean-improvement regression.

Source checkpoint is historical public PyZX portfolio (not a learned policy). No claim of novel algorithm, RL, new globally fresh benchmark or global optimality. Final circuits and per-update accepted scores, edit kinds, chosen positions and initial training outcomes archived; reproduce using source SHA and fixed RNG. No GPU, local CPU.
