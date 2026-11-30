# Stability intervention comparisons at competent checkpoint forks

Hypothesis: noise need not be unique. A label-free alternative that explicitly
reduces perturbation sensitivity or temporal instability may match its deep
compositional benefit when applied to precisely the same already-competent
terminal-RL models. A negative result limits only these specified penalties
and strengths, not all alternatives or published architectures.

All 19 qualifying prefixes from the prior 36-table, 72-seed prospective
competent-fork panel, no fresh selection. Exact archived prefix weights,
Adam moments (reconstructed using exact baseline and checked by digest),
table, seed, task/action/noise RNG, 1200 suffix updates, optimizer, clipping,
and terminal correctness reward. Compare archived frozen, ordinary and
noise (.3) against three new smooth label-free controls:

* temporal: mean squared hidden state change between ticks 5 and 6, with
  exact BPTT into both ticks.
* Jacobian: mean squared Frobenius norm of the local tanh cell Jacobian with
  respect to self and each available child state, over all nodes and ticks.
  Analytic local direct parameter term plus exact BPTT via clean activations.
  This encourages low local sensitivity, not a proof of contraction.
* consistency: one-step perturbed-parent/child state prediction agrees with
  its clean twin, using .3 Gaussian state perturbations from the existing
  independent stream. Clean target and predecessor tensors are detached;
  direct semigradient through the perturbed cell only. No correct
  intermediate labels, no changed terminal policy or sampled actions.

Two fixed strengths per method, selected prospectively from the same first
16 clean training batches at the fork (no updates; cloned RNG). Let lambda =
{.25,1} times ratio of mean terminal-gradient norm to mean regularizer-gradient
norm across these batches. Repeat those batches as part of normal training
with the unmodified RNG; this is calibration overhead, included separately.
Cap lambda at 100 to avoid division by zero, report every realized scale.
No scale chosen by held-out accuracy. All suffix proposals/ticks same;
temporal/Jacobian use an extra backward pass and consistency an extra local
cell forward/direct gradient. Exact node-tick accounting distinguishes
original RL from auxiliary and calibration arithmetic. Jacobian direct
parameter terms and elementwise temporal penalties add FLOPs not represented
by node-tick count; not an equal-walltime or equal-FLOP claim.

Primary endpoint prior irregular-256 expected accuracy. Also report
native exact/primitive retention, whole graph exact, extended settling
window and local clamp. All fixed held-out banks and oracle identical to
prior fork protocol. Report all 19, no post-treatment filtering.
