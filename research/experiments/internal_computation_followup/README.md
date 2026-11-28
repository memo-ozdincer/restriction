# Internal computation follow-up panel

Registered before full training based on [first panel results](../internal_computation_panel/README.md).
Three discriminating questions motivate this followup, not additional-seed
replication:

1. Can a learner preserve the long-range propagation discovered under
   hidden-noise training while acquiring the ability to abandon stale
   computations? The strongest original seed had 98.9% fresh first-branch
   success versus 0.4% after a goal change. All arms fork its historical
   learned weights and three paired other seeds, with fresh Adam (original
   moments unavailable), equal 12-tick budgets, and unchanged true final
   task. Six arms include ordinary compute and noise controls.
2. Does actual same-observation internal state reuse add anything beyond
   independent noise (same marginal support)? Live same-weight donor
   bank, no outcome filtering, full gradients through donor scatter.
   Unrelated and scrambled controls; count all generated donors.
3. Removing a demonstrably biased 16/8 hidden-permutation split: parity
   12/12 train/test with balanced unary/pair marginals. Does stable
   identity enable learned evidence binding instead of memorized prior,
   and does history branching improve it? Identical prior training budget
   plus separate diagnostic-only probe costs.

See individual registered plans. These remain small mechanism models,
not full Sokoban, Alchemy, or LLM RLVR. 64 runs total (24+24+16).

## Submission

Job 2963488, def-zhijing/debug, 192 CPUs, 25-minute limit. Snapshot
33a4212, all 22 staged hashes verified, including four compact checkpoint
records identical to original artifacts. 19 new local tests passed.
Remote /scratch/memoozd/rrl/internal-computation-followup-20261128-33a4212.
