# Internal computation and experience panel

Registered before training. User requests implementations of the
[Alchemy/Sokoban-inspired proposals](../../INTERNAL_COMPUTATION_EXPOSURE_2026-11-27.md)
and access to Trillium CPU. These are deliberately cheap mechanism models,
not reproductions of the published Alchemy/Sokoban systems. Do not claim
that a positive toy result establishes learned bidirectional planning,
mathematical abstraction, or LLM RLVR generalization.

## Discriminating hypotheses

- Computation-duration variability, hidden-state exploration and interrupted
  deliberation may teach more generalizable internal computations than
  identical fixed-budget ordinary learning. Evaluate at common native
  inference depth, then distinguish extra inference compute.
- Transparent object identity can help an ordinary policy link observations
  across experiences; this is interface engineering. Reusing shared
  experience prefixes may independently teach exploitation of information
  already available. Cross representation and branching rather than
  attributing all gains to exploration.
- Generic model-owned parallel scratch computation may learn different
  strategies from serial computation without role assignments. Compare
  learned routing with random routing and serial controls at fixed actual
  shared updates and external actions. This is a computational architecture
  change, not simply a reset intervention.

Decision: determine which mechanisms show independent held-out benefits
at matched costs and which do not; only a mechanism-specific result
justifies subsequent investigation on richer environments. Never claim
success from an assisted-only or easier in-distribution score.

## Assigned implementations

- internal_compute_puzzle — local recurrent geometric/graph puzzle with
  fixed and variable ticks, hidden perturbation, interruption, controls.
- internal_history_alchemy — small hidden permutation task, identity
  versus slot interface and unbiased history branching.
- internal_latent_branch — small graph reasoning task, generic latent
  workspaces versus matched serial and random routing.

Each uses isolated paths, independent unit tests and smoke runs, immutable
train/eval split, no process reward or oracle-provided solution at training.
Report practical approximations (e.g. graph puzzle not full Sokoban).

## Scheduler preparation

Verified SSH alias trillium-cpu reaches tri-login04 as memoozd; login shell
required for Slurm. Valid accounts def-aspuru, def-rgrosse, def-zhijing,
rrg-aspuru; prefer def-zhijing. Debug 1h maximum, 192 physical CPUs per node.
scipy-stack/2026a has NumPy/SciPy, torch not installed. No user jobs in
queue at initial check. Stage only explicit source snapshots after local
tests, verify hashes, avoid duplicate jobs. Results to be appended.

## Submission

Job 2963472, def-zhijing/debug, one 192-core node, 25-minute wall limit.
Source snapshot 2ef75bc; all sixteen staged source hashes verified on
remote. Directory /scratch/memoozd/rrl/internal-computation-panel-20261128-2ef75bc.
76 registered runs (44 recurrent corridor, 16 history, 16 latent branching).
All 19 local tests passed. The latent workspace design was revised after
independent review: matched stochastic updates now allow distinct equal-depth
latent trajectories, plus pre-switch fork comparisons.
