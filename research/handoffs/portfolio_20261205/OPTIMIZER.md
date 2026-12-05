# Optimizer thread handoff

## F17–18 — existing capability can be inaccessible to ordinary sampling and updates

F17: on rare AlphaCNOT root14637, a frozen trunk with output-side specialization changes native exact shortest-hit probability from 8.13e-18 to .2661. Output-only pass@128 .8318, temperature4 .4011. This is a concrete example of dramatically different access to an already trained computational core.

[Source, raw roots and reset interventions](../../experiments/consequence_council_20261203/benchmark/reset/RESULTS.md).

F18: matching first correct target at update35, native importance-sampling gradient norm4.26e-17 versus conditional GRPO .00567. Native-IS branch received958 successful hits without acquisition. These are different objectives.

[Access experiments](../../experiments/access_council_20261203/rl/RESULTS.md) · [Importance-access experiment](../../experiments/access_council_20261203/importance_access/RESULTS.md).

## Pre-update-13 replay: inherited moments move the capability distribution

From the same signed-training checkpoint, frozen rare q1.1016%, broad q92.2796%. One exact signed step and one literal zero-current-gradient step lose 2,888 versus2,891 previously solved broad roots (2,875 shared); behavior-change cosine .999261 across all20,160 roots. After ten more zero-gradient steps the signed arm reaches rare q9.8913%, broad61.3400%, and zero-current-gradient arm rare10.0990%, broad63.5621%. Both cross q=.9 on the same seven rare roots and discover eight new greedy solutions. Matched random displacement and opposite-direction controls are retained.

[Full counterfactual replay](../../experiments/frontier_tac_optimizer_replay_20261203/RESULTS.md) · [Moment audit](../../experiments/frontier_tac_optimizer_replay_20261203/moment_audit.json) · [Trajectory evidence](../../experiments/frontier_tac_optimizer_replay_20261203/results/).

## Sign decomposition across checkpoints

The prospective five-checkpoint signed-moment closure shows positive and negative components affect distinct capabilities; at LR1 pre15, norm-matched negative-only gains .634pp rare q and loses .029pp broad q, compared with positive-only +.560/−.864pp. At LR3 pre5, natural positive-only gains3.556pp rare q, negative-only loses.831pp and23.789pp broad q. The complete result includes the other checkpoints and both native and norm-matched displacements.

[Prospective signed-momentum closure and per-root evidence](https://github.com/memo-ozdincer/restriction/blob/20276c72/research/experiments/adam_signed_momentum_closure_20261204/RESULTS.md) · [Raw summary](https://github.com/memo-ozdincer/restriction/blob/20276c72/research/experiments/adam_signed_momentum_closure_20261204/summary.json) · [Original projection comparison](../../experiments/frontier_tac_positive_projection_20261203/RESULTS.md).

## Same-hit credit assignment

The retention-matched signed vs positive-only vs RFT factorial and intermediate checkpoint Pareto comparison provide the control for interpreting changes in access as distinct from credit assignment and optimizer transport.

[First controlled factorial](../../experiments/frontier_tac1a_20261203/RESULTS.md) · [Full trajectory Pareto comparison](../../experiments/frontier_tac1b_20261203/RESULTS.md).
