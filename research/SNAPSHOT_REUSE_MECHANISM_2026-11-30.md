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

## Results through strict transition replay

The [127-run panel](experiments/snapshot_research_panel/README.md) and
[per-update exact replay](experiments/snapshot_transition_replay/RESULTS.md)
completed on Trillium. Independent noise also discovers near-perfect
long-path computations; native snapshot superiority is not generally
established. Exact reproduction matches all twelve original modes/seeds,
and fresh banks validate acquired and lost skills rather than selected
historical boards. Among 1,491 captured states, 40 (24 trajectories)
have >=90% fresh long18; only same-reuse seed42@600 has portable local
regenerative signal under the prespecified signature. A separate
high-capture phase sweep confirms only this one has strong local-pulse
separation over 1..32 continuation ticks. Many others maintain a useful
distributed state; high performance alone does not imply same algorithm.

The mechanism is a coherent self-sustaining localized goal mark,
with a nonlinear amplitude threshold and spatial boundary condition.
Frozen intervention to transplant a single-node mark learned across
other boards changes decisions on new goal-absent boards; opposite
placement reverses decisions, matched random direction does not.
Natural tanh-range clipping rules out an apparent ordinary-control pulse
advantage outside the normal activation support. Old branch information
causes stale-plan failures. Small momentum-only weight drift can preserve
the mark but send it across the current-position boundary into both
branches: near-perfect first choice, chance second choice. Diagnostic
current-position clamp restores success, not an unassisted policy.
See [mechanism](experiments/snapshot_path_mechanism/README.md),
[timeline](experiments/snapshot_path_mechanism/TIMELINE.md),
[retention diagnosis](experiments/snapshot_path_mechanism/RETENTION.md).

Strict acquisition replay: after nonzero gradient update586, updates
587–597 have exactly zero current gradient, yet optimizer momentum
moves the parameters. The portable-mark signature appears at592;
long18 success jumps ~46%→99.8% at593. The historical full state hashes,
including Adam and all random streams, match exactly.
Independent-noise seed42's different procedure is also a genuine
fresh-bank extrapolator, but is lost during continuation. Starting
same42@600 and continuing 20 updates drops fresh 99.87%→24.95%.
This establishes immediate capability emergence/destruction under
zero-current-gradient updates, not that all earlier training gradients
were irrelevant. Useful algorithms can be extremely sensitive to
optimizer dynamics despite unchanged native reward.

## Broad frozen optimizer-coast screen

[Coast screen](experiments/snapshot_optimizer_coast/README.md), job
2978534, tested all 1,176 base captures and five fixed horizons
0/1/5/10/20 zero-current-gradient Adam updates; no new reward-bearing
training. All 5,880 endpoint weights independently rederived exactly;
105/105 candidate confirmations replayed. 32 endpoints from 27
captures cross >=90% on three independent banks from below threshold,
but 70 endpoints from 22 captures robustly lose >=90%. Only
initializations42/47 acquire; fixed ordinary arm never crosses >=90.
Mean long score declines 43.55→38.67% across coast20, native mean
99.31→93.87%. Selected independent42@525+20 improves 24.1→99.96%
on third fresh bank, yet no newly acquired strong portable-mark
signature. Coasting alone can reveal high-performing regimes,
but is not a generally effective improvement or unsupervised selector.
