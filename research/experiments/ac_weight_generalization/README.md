# Same-policy weight-space alternatives: AC gateway

Registered hypotheses and staged followups: [PLAN.md](PLAN.md). All
experiments use the benign finite elementary Andrews–Curtis puzzle from
[ac_barriers](../ac_barriers/README.md); no altered correctness signal,
oracle paths, or gateway labels enter intervention construction. Four
existing seeds. Primitive actions are unchanged, and each sampled
successful trajectory is replayed independently with elementary string
operations. Exact finite-state dynamic programming provides a separate
numerical evaluation of stationary policies over horizon 64.

## 1. Same policy, different coherent exploratory weights

Per-tensor RMS-scaled antithetic random directions are drawn once and then
frozen. A perturbation is calibrated to one-direction forward KL on 512
training-occupancy state draws (ordinary rollouts, no heldout state data).
A single candidate network is selected for the entire episode vs
resampling from identical candidate networks at each action. Same one
network evaluation per active action; stochastic state-conditioned marginals
are not identical. Temperature controls and checkpoint-chord edits also
included. 128 proposals per native root and method; four seeds.

| Configuration | Heldout barriers /2048 | Heldout controls /2048 | Train all /19456 |
|---|---:|---:|---:|
| Ordinary | 64 | 622 | 13666 |
| Temperature 1.25 | 86 | 607 | 13617 |
| Temperature 1.75 | 117 | 545 | 13095 |
| Random weight noise KL .10 episode-fixed | 81 | 561 | 13217 |
| Same pool stepwise | 109 | 598 | 13537 |
| Random weight noise KL .50 episode-fixed | 48 | 174 | 7847 |
| Same pool stepwise | 108 | 349 | 10734 |
| 25% rollback toward common checkpoint | 162 | 621 | 13602 |
| Layerwise norm-matched noise episode-fixed | 74 | 613 | 13645 |
| Same pool stepwise | 92 | 616 | 13662 |
| 50% rollback | 139 | 516 | 12548 |

Temperature and random perturbations can change barrier visitation, but
coherent per-episode weight noise did not outperform stepwise resampling
on these matched roots. The larger perturbation strongly hurts routine
competence. Selection of the best single candidate among 16 perturbations
plus ordinary weights, based solely on 32 train proposals/root, chose
unchanged ordinary in **all eight** seed/scale combinations. This is
not a successful generalizable exploration/learning method.

## 2. Exact same-lineage direction test

Unexpected gain from the pre-registered quarter rollback led to a
diagnostic, not tuning on the special root. We calculated finite-horizon
hitting probabilities by sparse transition-matrix recursion, verified
against previously saved exact gateway result (seed45 root340520 matches
both success and component-entry probabilities within 1e-15).
Compare backward vs forward displacement along the same ordinary
update chord, random directions with equal empirical KL, output
temperature with equal KL, and literal convex interpolation of the two
policies' action distributions with equal KL. Average target KL 0.03319.

| Exact policy | Train barrier | Train control | Train moderate | Heldout barrier | Heldout control | Heldout moderate |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary | 47.06% | 55.45% | 87.41% | 3.20% | 30.03% | 19.20% |
| .25 rollback | 46.46% | 54.73% | 87.26% | **7.62%** | 30.03% | 18.62% |
| .25 forward extrapolation | 46.99% | 55.13% | 87.31% | 0.91% | 28.93% | 19.06% |
| KL-matched temperature | 43.14% | 52.08% | 85.46% | 5.71% | 26.22% | 19.60% |
| KL-matched policy mixture | 36.74% | 50.10% | 87.03% | 4.69% | 24.68% | 18.36% |
| KL-matched random step | 46.79% | 55.24% | 87.31% | 4.24% | 29.63% | 19.27% |
| KL-matched random episode | 46.24% | 54.78% | 87.17% | 3.80% | 28.94% | 19.05% |

All four seed-level averages of heldout barrier success increase under
rollback (roughly 1.5→5.2%, 1.2→2.4%, 9.7→21.8%, 0.4→1.1%).
This is more compatible with a special recent-update direction than
merely increasing stochasticity, though forward extrapolation has
smaller KL (0.02395) and the result is exploratory on this bank. Rollback
does **not** recover the earlier spectacular seed45 gateway; it only
shifts its success from 1.41% to 4.4%.

Disaggregate the barrier result using its certified mandatory length
threshold and entry into the cap10 goal component:

| Policy | P(entry) | P(win given entry), weighted by entry |
|---|---:|---:|
| Ordinary | 17.66% | 18.13% |
| Rollback | 23.06% | **33.04%** |
| Forward | 15.66% | 5.83% |
| KL-matched temperature | 27.49% | 20.77% |
| KL-matched policy mixture | 19.10% | 24.53% |
| KL-matched random step | 20.68% | 20.49% |
| KL-matched random episode | 17.86% | 21.27% |

The aggregate gain is both access and downstream transfer, unlike the
particular seed45 branch-training gateway effect which had almost-perfect
downstream competence already. The average conditional is not a uniform
average of conditional rates per root; it is total success mass divided by
total entry mass.

## 3. Hidden representation gain

For preactivation z=xW1+b1, hidden center mu, and multiplier g, edit
weights as W1'=gW1, b1'=g b1+(1-g)mu, W2'=W2/g,
b2'=b2+(1-1/g)tanh(mu)W2. This preserves logits and first derivative
at z=mu exactly, checked for every edit. Away from the anchor, this
changes nonlinear curvature, not just output logit scale. mu can be
zero or empirical mean preactivation of training-occupancy states.
No reward/skill signals are used. Calibrate increased and decreased gain
to same empirical forward KL as .25 rollback.

| Action model | Heldout barrier | Heldout control | Train barrier |
|---|---:|---:|---:|
| Ordinary | 3.20% | 30.03% | 47.06% |
| Gain lower, zero center | 2.46% | 30.52% | 46.24% |
| Gain higher, zero center | 4.84% | 27.60% | 44.74% |
| Gain lower, train-mean center | 1.36% | 29.25% | 45.86% |
| Gain higher, train-mean center | 5.27% | 26.72% | 42.10% |
| KL-matched temperature | 5.71% | 26.22% | 43.14% |
| .25 rollback | 7.62% | 30.03% | 46.46% |

No superiority over output-only controls. Greater saturation can
sometimes improve access but sacrifices routine behavior. Not a
generalizable activation-gain intervention on current evidence.

## Primary-source prior art (searched after initial design)

- [Plappert et al., Parameter Space Noise for Exploration, ICLR 2018](https://arxiv.org/abs/1706.01905):
  episode-consistent perturbation and policy-distance adaptation are
  established. No novelty in our generic random noise.
- [Bai et al., PSN-RLVR, 2026](https://arxiv.org/abs/2602.02555):
  direct overlap with parameter noise in RLVR, consistent rollout-
  level exploration, clean policy updates with truncated importance
  sampling and adaptive noise scheduler. Our frozen diagnostic is
  not that training algorithm; coherence advantage was absent here.
- [Parameter Exploration for RLVR via Variational Learning, 2026](https://arxiv.org/abs/2608.09805):
  samples parameters from a learned posterior, direct further
  precedent. [Latent-space rollout diversification](https://arxiv.org/abs/2608.21595)
  also a close activation-space exploration precedent.
- [WARP, 2024](https://arxiv.org/abs/2406.16768): policy-weight
  averaging, dynamic EMA anchor, independent finetune merging and
  interpolation toward initialization; strong conceptual overlap
  for checkpoint rollback.
- [Linear Dynamics in RLVR Training](https://arxiv.org/abs/2601.04537)
  and [Extrapolating LLMs via Rank-1 Trajectories](https://arxiv.org/abs/2605.21468):
  closely related use of RL training vectors/interpolation/extrapolation.
  [Extrapolative Weight Averaging in Code RL](https://arxiv.org/abs/2605.28751)
  explicitly assesses inference diversity from extrapolated checkpoints.
  No novelty claim for weight interpolation itself.
- [Learning Dynamics and Generalization in Deep RL, 2022](https://proceedings.mlr.press/v162/lyle22a):
  relevant analyses of parameter-update interference on unseen states.
- [Noisy Activation Functions](https://arxiv.org/abs/1603.00391)
  discusses saturation/hidden dependency issues. [Single-neuron
  activation adaptation](https://pmc.ncbi.nlm.nih.gov/articles/PMC11676530/)
  learns gain and saturation parameters; activation gain broadly is
  not novel. Our first-order anchored gain edit is a diagnostic,
  not a successful proposed training algorithm.

Defensible research angle is exact mathematical decomposition of what
weight edits change (reaching state vs completing from it) under native
terminal verification and matched behavior displacement. The methods
themselves have substantial overlapping literature; no novelty claim.


## 4. Does rollback transfer beyond the representative roots, or help inside training?

**No on both tests.** This is the decisive result, and qualifies the positive
frozen representative-root finding. All 400 states outside the cap10
component at total length 10 belong to the known single cyclic barrier
family; classify them by the original simpler canonical group assignment.
There are 13 original representative roots and 387 additional states;
124 additional held-out-group states (rather than 4 original heldout
representatives) per seed. We excluded each representative when scoring
the additional-state panel. No additional-state results feed training.

| Historical frozen weights | Original heldout reps | Additional heldout-group states |
|---|---:|---:|
| Ordinary | 3.202% | **14.985%** |
| .25 rollback | **7.619%** | 14.982% |

The dramatic relative improvement on four representative states
**does not transfer across the group's other configurations**. Their
baseline is actually much stronger, indicating just how misleading
this tiny representative panel can be.

To test the proposed training-loop version, we ran the same upstream small
REINFORCE trainer locally (600 common updates, three 300-update continuation
blocks; four paired seeds). The continuation schedules are matched, and
both forks share model and optimizer state; ordinary has no weight edit,
periodic rollback blends at each segment boundary with that segment's
initial weights. All other mechanisms unchanged, including root sampling,
terminal verifier, optimizer moment update, action space and horizon.
We additionally evaluate a post hoc final-only blend of the unchanged
segmented ordinary checkpoint toward its last segment's initial weights
or common checkpoint. This is not a reproduction of the historical
cluster-trained trajectory: local common hashes do not match archived
cluster hashes, and splitting into blocks reseeds the existing trainer
at each segment boundary. Both arms share the new segmentation and RNG
rules. All four first post-fork blocks exactly match observed training
counts and pre-edit weight and optimizer-moment digests.

| New matched local policy | Original heldout reps | Additional heldout-group states | Train barrier | Train control | Test control |
|---|---:|---:|---:|---:|---:|
| Common (600 updates) | 0.36% | 6.99% | 21.82% | 22.50% | 6.50% |
| Continued ordinary | **18.98%** | 17.54% | 55.43% | 51.55% | **15.66%** |
| Periodic quarter rollback | 14.08% | 15.69% | 50.85% | 47.12% | 12.35% |
| Final-only toward previous block | 19.07% | 17.51% | 55.46% | 50.77% | 14.69% |
| Final-only toward common | 19.41% | 17.84% | 55.06% | 50.39% | 11.72% |

All four additional heldout subgroup seed averages are reported in raw
JSON, not just aggregate. Periodic rollback improves one of four and
hurts the others; no net improvement. Final-only edits do not provide
a compelling Pareto improvement.

Training budget: 39,321,600 common padded actions and 58,982,400 post-fork
padded actions per continuation arm pooled across four seeds. Actual
ordinary continuation 29,702,676 native moves, periodic 30,202,418.
Native trainer independently replays 601,935 ordinary continuation hits
and 587,716 periodic hits; no invalid reward. Optimizer moments and
step count untouched by parameter blending. These actual calls differ
because successful trajectories terminate early, and are counted
separately. The tiny frozen representative improvement had substantial
selection limitations and did not warrant a larger training run beyond
this targeted transfer test.

**Conclusion:** neither coherent noise nor generic hidden gain nor the
rollback schedule improved reliably; the most interesting finding is
that undoing one direction restores behavior on a small frozen panel
but leaves the larger same-family bank unchanged. We cannot claim a
generalizable weight-level improvement. A better mechanism must be
evaluated on a broader independent collection of mathematical families,
not just the interesting seed/root trajectories.

## Reproduction

Run from repository root:
```
python3 research/experiments/ac_weight_generalization/experiment.py
python3 research/experiments/ac_weight_generalization/followup.py
python3 research/experiments/ac_weight_generalization/gain.py
python3 research/experiments/ac_weight_generalization/train_loop.py
python3 research/experiments/ac_weight_generalization/verify.py
```
All run locally with four fork workers, single-thread BLAS. No cluster
allocation. Original source files imported from ac_barriers; exact
transition SHA compared to archived bank. Followup episode-fixed
mixture was evaluated by averaging exact stationary hitting probabilities
instead of repeating the registered 128 sampled episodes; this strictly
removes Monte Carlo noise and does not alter the policy. Initial panel
still provides sampled coherent-v-step comparison. Saved weights are
small numpy matrices for the local trained policies, not large external
checkpoints. No new benchmark or solved mathematical conjecture claims.

Independent verification: reloaded 16 saved final policy weights;
a separate dense-array recurrence agrees with sparse DP for all
original roots and 400 variant rows, tolerance 1e-9; fresh native
rollouts additionally replay every verified win. See
[verification.json](results/verification.json). This is verification,
not new experimental repetition.
