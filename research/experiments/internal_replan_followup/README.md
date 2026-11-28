# Persistence versus revision: counterfactual internal planning

## Registered hypothesis (before any follow-up training)

The completed internal-computation panel independently verified that hidden-noise training can induce useful long-range computation, but not necessarily revisable computation. In seed 42, the hidden-noise model reached 97.0% exact full long-scale success at 18 ticks, while its root correctly chose the new goal only 0.4% of the time after six ticks of obsolete goal deliberation plus 18 new-goal ticks (fresh 98.9%). Other hidden-noise seeds reached ~41–51% long-scale success, so seed 42 was the motivating observation, not a robust cross-seed result. See `../internal_computation_panel/results/internal_compute_puzzle/results/hidden_noise-{42..45}.json`.

Hypothesis: generic repeated exposure to stale-but-valid internal computations can produce a better persistence/revisability tradeoff than additional ordinary or noise-only training. We do not prescribe a particular plan, a reset operation, or a desirable latent channel. The original terminal goal and every external action remain unchanged. The alternate target appears only during an internal pre-thinking segment, after which the true target observation is restored *before any external action*. Only the actual final leaf produces reward. This tests internal counterfactual revision, not real-world target changes, and does not establish Sokoban backtracking.

## Common starting checkpoint and comparison

Use four historical 600-update hidden-noise weights (seed 42 through 45), because their fresh computation robustness but poor stale recovery motivated the experiment. The old result format did not save optimizer state, so all arms restart the **same** learned weights with freshly zeroed Adam moments and paired new training/action RNG streams; no claim of exact continuation of past optimizer. Every arm executes two six-tick segments per junction and receives the same binary terminal reward. During training an alternate target is selected independently of success: true target with p=1/2, otherwise uniformly among the other leaves. Same alt RNG stream in all arms. No extra environment states visited during thought. All arms have the same padded forward and backward computation (including zero-gradient dummy segment where reset). Primary arms:

- reset: alternate pre-thought, reset hidden state, six ticks true observation; exactly equivalent in output/gradient to ordinary six-tick training, but matches the compute/alternate observations.
- noise6: reset comparator plus isotropic hidden noise during true six-tick segment; matches historical effective noise mechanism, not historical total compute or optimizer.
- ordinary12: full 12 ticks on true observation, retained state (compute-only control).
- replan: alternate pre-thought, retain full state at switch to true observation; grad through both segments, no process reward.
- replan_noise: same with hidden noise during true segment.
- replan_interrupt: same with random 20% erasure of hidden coordinates at boundary; no inference-time erasure.

Run 300 updates ×24 boards ×4 rollouts, 4 paired seeds, all six arms. Every arm 691,200 active recurrent ticks (600 updates equivalent from prior six-tick panel) and identical 691,200 backward-tick tensor operations. All training terminal successes independently replayed. Canonical native evaluation uses fresh hidden state and no treatment; compare untreated longer/deeper six-tick performance, long 12/18-tick extrapolation. Revision tests: alternate opposite-root target used for old deliberation, then true observation with retained hidden state (no perturbation), old 6/12 ticks and new 6/12/18 ticks. Same-target prethought control distinguishes stale revision from generic long-compute failure. Report root correct probabilities and exact/joint final success conditional on native subsequent decisions. Primary motivating contrast: seed42 and paired seed-wide replan versus reset, ordinary12 and noise6 on **long-scale stale 6→18 and 12→18** performance, retaining fresh long-scale 18-tick capability. Secondary: ordinary training-distribution retention. If revision improves only by dropping long-range planning, that's a tradeoff, not a better algorithm. If reset baseline or compute-only learns revision, no unique counterfactual intervention effect. Do not add seeds simply for significance.

The original model's finite receptive field means fresh long-scale roots are impossible to distinguish at six ticks; long-scale 12/18 are meaningful. Training task distribution unchanged from previous panel. Use the same original held-out banks for longitudinal comparability (not newly searched); add separately seeded stress banks to check the specific motivating case has not overfit evaluation. Seed42 deliberately selected post hoc as mechanistically revealing, no population claim from that seed alone.

## Post-hoc frozen phase probe (seed 45 interruption-trained policy)

The apparent success of the replan-interrupt seed-45 policy at revising a
goal after 6→18 ticks did not survive controls: it solved approximately
91% of changed-goal long cases but only 10% of unchanged-goal cases at
the same computational schedule. This motivates a **frozen evaluation
only**, not additional training. Run `OPENBLAS_NUM_THREADS=1 python3 phase_probe.py`
from this directory to reproduce [phase_probe.json](phase_probe.json).

The saved policy is loaded from the audited follow-up result with its file
SHA-256 recorded. The same 256 long boards (and an independently seeded
256-board stress bank) are evaluated under fresh zero initialization,
6 or 12 ticks of unchanged-goal prethought, and 6 or 12 ticks of opposite-
branch goal prethought. All cases then use the exact same true observation,
weights, candidate ordering and renewed computation length (3 to 42 ticks,
every 3). Old goal selection is reproducibly sampled from leaves in the
other root branch, then held fixed across compute schedules. No external
move, parameter change, optimizer, noise or erasure occurs. The metric is
mean exact first-branch correctness probability, **not episode success**.
The evaluator asserts that same-goal prethought plus continued ticks equals
fresh uninterrupted computation at the same total ticks.

| New ticks | Fresh | Same pre6 | Changed pre6 | Same pre12 | Changed pre12 |
|---:|---:|---:|---:|---:|---:|
| 6 | .499 | .862 | .131 | .513 | .472 |
| 12 | .862 | .513 | .473 | .097 | .906 |
| 18 | .513 | .097 | .910 | .855 | .146 |
| 24 | .097 | .855 | .097 | .364 | .866 |
| 30 | .855 | .364 | .779 | .591 | .300 |
| 36 | .364 | .591 | .361 | .477 | .640 |

Stress bank tracks the oscillation (e.g. fresh ticks 12/24/30: .854/.104/.846,
changed pre6 at 18 ticks .899, same pre6 .104). Oscillatory sign reversals
in action preference, not generalizable plan correction, explain the
otherwise attractive schedule-selected result. Seed 45 was selected
post hoc for revealing this phenomenon; no population inference or claim
about the individual latent-channel dynamics is warranted.
