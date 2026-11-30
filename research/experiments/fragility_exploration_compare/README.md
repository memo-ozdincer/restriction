# Does other exploration discover the same extrapolating computation?

## Registered hypothesis before training

The selected full-addition checkpoint trained with iid internal noise .3 went
from weak longer arithmetic to near-perfect held-out 256-bit full sums. Is this
specific to internal perturbation, or can ordinary action exploration/credit
selection produce similar algorithms? Compare the already completed exact
selected checkpoint continuations (fixed, noise10, noise30, Gaussian logit)
to four new matched continuation arms. No rerun of archived training records.
All arms preserve the native exact binary whole-word verifier, train only widths
1–5, six recurrent ticks, identical architecture, optimizer, task and sample
streams, and three paired continuation RNG streams from historical seed43.
This is a selected-base mechanistic comparison, not independent seed evidence.

A full sum is unique given the input, and the small corridor task also has one
correct trajectory. Dominant correct *output* exclusion would block every
correct output rather than encouraging mathematically distinct reasoning.
The rarity credit arm below therefore asks whether reweighting rare *correct
input-conditioned successes* helps; it cannot test proof-mode restriction.

Four new conditions, all preserving the same unperturbed inference:

- `rare`: success-only inverse-likelihood credit. Under the native clean policy,
  sampled word probability q=∏p_i^a(1-p_i)^(1-a). For each mixed group of
  rollouts, calculate the mean of min(10,1/sqrt(max(q,1e-2))) over verified
  successful rollouts (identical output per group). Normalize these detached
  group weights to mean 1 across mixed groups. Multiply the original centered
  binary advantage by the group weight. Incorrect rewards remain zero; this
  changes their centered advantages, not verifier or original raw reward.
  All-win/all-loss groups have zero original and weighted policy gradients.
  No labels, teacher, or gradients through weight computation. Equivalent to
  scaling positive credit then centering within groups; not ordinary RLVR.
- `rare-shuffle`: random permutation of those same group weights across mixed
  groups, using an independent preregistered RNG seed [43,stream,update,653].
  Tests task-specific rarity selection against arbitrary credit variation. RNG
  is separate from the native training/action/noise streams.
- `temp`: sample Bernoulli probabilities sigmoid(logit/2). Differentiate
  exact tempered log-probability gradient, including factor 1/2. Only original
  binary reward, no entropy reward. Native untempered clean evaluation.
- `entropy`: add 0.02 times mean per-bit Bernoulli entropy (nats) to policy
  objective. This is a deliberately shaped objective, not unchanged reward
  optimization. Derivative of negative entropy w.r.t logit is p(1-p)*logit;
  normalize per bit per proposal. All-win groups can have nonzero entropy
  gradient despite zero terminal gradient.

All draws include the same redundant calibration passes/noise RNG draws as the
historical arms (three forwards, one backward, fixed six ticks); action RNG
consumption and board streams remain identical. Count actual node-ticks,
verified wins, mixed groups, entropy, sampled correct-word surprisal and
weight extrema; inference at previously registered 5/8/16/32-bit widths is
noise-free, identical to previous panel. Selection and reward-shaping arms are
not claimed to optimize identical expected objectives. No use of held-out
results in training. The clean native baseline was already qualified; no
additional hyperparameter search. New 12 runs total. Source historical
checkpoint and fixed/noise/logit outputs in ../noise_addition_selected;
compare exact historical task-stream, fork and budget hashes. If controls do
not improve, this does not establish that *all* other exploration mechanisms
are ineffective. Diagnose differences in final generalization, native reward,
and rarity/entropy; no new larger-width runs before observing substantive
benefit.

Each endpoint also serializes final Adam m/v, update counter, exact RNG states
and hash of weights+moments to support subsequent exact preservation
experiments. Audit reloads and verifies these hashes. No scientific change.
