# Oscillatory computation: paired training reproduction and cause screens

## Registered hypotheses (before smoke/training)

Finding 4 in internal_replan_followup: seed45's learned replan_interrupt
policy alternates correct/wrong root action preference as computation time
varies, including fresh inputs where goal never changes. Its apparently useful
revision at old6+new18 is contradicted by same-goal old6+new18. This is a
candidate learned phase-dependent dynamical failure, not successful revision.

Questions: (A) Is original training exactly reproducible from same historical
checkpoint and random streams? (B) Does the stale input, interruption, or fixed
phase boundary create stronger oscillation than matched ordinary12 training?
(C) Does randomizing the boundary while preserving total recurrent steps
reduce phase sensitivity, or merely destroy competence? (D) Does this
depend on the learned source checkpoint and/or fresh training randomness?

Use all four original source hidden_noise policies, same fresh Adam as prior
panel; paired independent random streams (offset1000), plus original seed45 exact replay (offset0).
The seven arms are ordinary12, replan (stale goal + continuous hidden),
replan_interrupt (stale goal + 20% erasure at old6/new6 boundary, exact
historical reproduction), same_interrupt (unchanged true goal + same erasure), reset (stale goal discarded),
jitter_replan (stale goal + full retention, variable boundary as below), jitter_interrupt (stale goal + erasure, old interval uniformly 3..9 ticks
sampled once per decision; new interval 12-old). All prethought independent
of success. Unchanged actual external board, goal, action, terminal verifier,
sampling, optimizer and twelve active/backward recurrent ticks per decision.
For the historical replay random streams match prior train implementation
exactly when offset0, except new same_interrupt uses generated alternate
targets only for budget/control. Jitter's dedicated schedule RNG is independent
of other streams; no new tokens, oracle labels, or rewards. Same number of
matmul ticks and backprop operations per decision.

29 runs (7 arms x 4 checkpoints plus one historical replay), 300 updates, default
24 boards ×4 rollouts per update. Original offset-zero fixed arm is included
to check exact replay (seed45 interruption). Other seeds are paired causal
conditions, not additional significance-only replications. Full original
parameter and terminal count comparison with archived results is performed
by audit. Fresh Adam is the previous study design, not pristine old optimizer.

Evaluation at checkpoints 0,100,200,300: fixed independent long boards, root
probability trace at every tick1..48 under unchanged goal from zero hidden.
Final stress bank is independently seeded. No intermediate reward. Frozen
same/changed-goal prethought traces compare phase dependence at same compute.
Metrics: individual board peak-to-peak correct-action range over ticks12..48;
fraction crossing both <.25 and >.75 (strong phase-dependent sign reversal);
mean number of strict .25↔.75 crossings (hysteresis) per board; aggregate
mean correctness range; mean correct probability across time; root-only
diagnostic, distinguish from full episode success. A policy may show phase
sensitivity merely due a single eventual discovery: require >=2 hysteresis
crossings for repeated reversal. Report this as primary diagnostic; a
comparison can fail because policy is uninformative/near chance rather
than robust. Native six-tick episode success and twelve-tick native and
18-tick long-scale success report competence/extrapolation tradeoff.
No claim of exact limit cycle from these finite readout traces.

Decision: evidence of repeated reversal across new stream and checkpoint
settings warrants dynamical followup. If restricted to historical seed45
do not generalize. If random boundary helps but all useful computation
disappears, report negative. Frozen sweep is exploratory; no statistical
population claim, no more seeds solely for significance.

Addendum before full run: independent frozen prevalence analysis identified
oscillation in all historical replan and replan_interrupt seeds, motivating
crossing goal conditioning and retained-state interruption rather than simply
more seeds. Late-phase diagnostic now extends to ticks 120. Primary late
metric: fraction of boards at ticks61–120 showing >=3 alternations
between probabilities <=.2 and >=.8 (ignore intermediate values).
Early diagnostic ticks12–48 retained separately for comparability. Among
late strong oscillators also report best lag 1–30 minimizing mean absolute
readout residual across overlapping late samples; do not infer exact
recurrence of hidden state from this readout-period proxy. Historical
seed45 replay uses identical RNG initialization/streams, training and
optimizer as prior; source gradient test verifies exact equality with old
implementation for historical arms. Historical reference JSON staged
explicitly; audit reports exact weights/count match or numerical discrepancy.
