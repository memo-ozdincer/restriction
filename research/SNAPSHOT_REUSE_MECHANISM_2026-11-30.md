# Internal snapshot reuse: mechanism-first investigation

User steering: focus on reproducing the exceptional internal-state reuse
policy (rather than noise alone), explaining what computation emerged,
why it emerges, whether training is actually better than ordinary RL,
and whether the effect generalizes to different domains. Investigate
fragility independently. Separate parallel hidden-noise research is in
[INTERNAL_NOISE_RESEARCH_PROGRAM](INTERNAL_NOISE_RESEARCH_PROGRAM_2026-11-30.md).

## Important distinction: unchanged marginal versus changed joint sampling

The original live-donor intervention generates independent noisy three-tick
prefixes for each observation before any external action. Independent arm
assigns a unique prefix to each rollout; same-observation reuse assigns
uniformly with replacement. Both continue for three noisy ticks. For a
single rollout, marginal distribution over prefixes and suffixes is the
same (given fixed parameters and task). All gradients flow through the
actual donor computations. Reuse changes the *joint* distribution of
rollouts, not the marginal support of internal computations. This is
not a random start into previously unreachable state space.

Let G be group size, R_i terminal score, L_i total action log probability,
and g=(1/G) sum_i (R_i - mean(R)) grad L_i. Conditional on the precomputed
bank and task, external action samples are independent. Donor selection
is reward-independent and the score-function conditional mean is zero.
Consequently the cross terms E[R_j grad L_i] for j!=i vanish under those
conditions (also conditional on any shared donor assignment independent of
actions). The expected estimator is (1-1/G) times the ordinary expected
policy gradient; same versus independent noisy marginal episodes yield
same expectation. This argument requires bank samples drawn at current
parameters, correct gradient through selected donor, no outcome-dependent
selection, independent action RNG, and no cross-rollout adaptive decisions.
Different gradient covariance, within-group contrast, effective information,
nonlinear Adam updates and optimization trajectories may still be very
consequential. Finite Monte Carlo estimates can differ; do not declare
mean-gradient bias without evidence. The sign/direction of covariance
change is an empirical question, not implied by reuse.

## Main experiments (registered before full runs)

- Reproduce and localize correlation: unique donors, permuted unique,
  with-replacement, all-shared, root-only, second-junction-only, fixed.
  Preserve all donor-bank compute, compare fresh independent seeds and
  assignment-only RNG offsets; inspect fixed-weight gradient statistics,
  whole learning curves, fixed held-out computation budgets.
- Frozen spatial causality: separator clamps/transplant isolated goal
  deltas, spatially matched stale-state resets. Distinguish signal
  transmission from generic oscillation and persistence; no training.
- Exact optimizer continuation from reproduced historical snapshot
  checkpoint. Separate moving after zero gradient from genuinely new
  reward updates and removing reuse/noise; include momentum-only control.
- Transfer in a separate symbolic Boolean expression-composition task;
  terminal exact scalar verifier, no intermediate labels, matched
  independent-noise and reuse arms. Further native environments if feasible.

Primary scientific question is the distribution of acquired procedures,
not a selected maximum. Historical seed42 is a mechanism case, not a
fresh population estimate. Retain negative results and identify structural
limits (e.g. finite receptive fields) before interpretation. All
held-out evaluation uses clean ordinary computation unless explicitly
labeled frozen diagnostic. No pre-specified beautiful algorithm.
