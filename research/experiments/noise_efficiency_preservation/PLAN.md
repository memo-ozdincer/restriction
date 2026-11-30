# Consolidating an acquired arithmetic computation while learning to execute faster

Registered before training. Motivated by the verified high-noise full-adder
policies (one historical base seed, three continuation streams, trained only
on widths1–5 at six ticks). At width5, frozen measurement on fresh uniform
words (seed98700,2048) is .836–.868 at four ticks, .988–.991 at six.
Thus faster execution is a concrete *new learning objective under the same
exact terminal correctness reward*, not preservation alone. The architecture
prevents all arbitrary-length propagations at four ticks, so do not require
perfect native performance. The new training distribution of widths1–5
uniform inputs is unchanged; only active deliberation budget changes. No
long-width training, teacher outputs, process rewards, hidden labels or
long-width-based checkpoint selection. Other experiments study longer
training distributions separately.

## Questions and arms

Does shortening inference depth specialize away the learned long-run
algorithm? Can a generic optimization modification preserve it while
learning faster execution?

Use each of the three recorded high-noise full-adder continuations at step
4000. Reconstruct exact weights, Adam moments, all RNG clocks from selected
base checkpoint (2400→4000). Verify final historical float32 weights exactly
before training; if hardware replays differ, document and report distinct
reconstructed checkpoint rather than claim exact restoration. Historical
source weights used only for verification.

New suffix 800 updates per arm, independently paired per historical stream.
Groups=16 split into two eight-rollout subgroups identically in all arms
(gradient baselines within subgroup), same 24 tasks/step, width1–5 uniform,
same sampling uniforms. No hidden or logit noise during new training.
Fixed 32-tick forward/BPTT arrays for all arms, early outputs at selected
depth; exact identical padded recurrent node-work, identical number of
sampled actions/reward queries; active depth credit is separately counted.

- fixed: four-tick ordinary continued Adam.
- skip: same but no optimizer application/counter advance on exactly zero
  terminal gradients (moments unchanged).
- current: Adam without first-moment accumulation (beta1=0), same retained
  second moment and clock; zero gradient cannot move weights.
- anchor: ordinary Adam followed by projection into Euclidean ball of
  radius 1% of initial parameter norm after every update.
- stepmatch: ordinary Adam with proposed delta rescaled to match actual
  accepted anchor-step L2 norm from corresponding update; same cumulative
  path budget, no radial constraint. If no finite nonzero direction, log
  unmatched step. No evaluation-derived controls.
- mix6: half four, half six ticks. Tests whether keeping native old
  computation-depth outcomes suffices.
- mix32: half four, half 32 ticks. Tests whether allowing learners to
  continue more computations under the *same short input tasks and final
  objective* preserves globally useful recurrent computations.
- frozen: no reward training, start policy retained as learning/retention
  reference (not compute-matched).

Each training arm 800×24×16 =307,200 complete exact-reward rollouts;
32 padded forward/BPTT ticks per sample. Fixed-like arms have 4 active
reward ticks per sample; mix6 mean 5, mix32 mean 18. Exactly matched
rollout counts and padded work, *not* equal active credit horizon by
design; mixed arms have half as many four-tick reward proposals. Record
sample count at each depth, actual node-ticks and native/long successes;
no artificial computation counted as useful learning. Compare trajectory
reward count and actual parameter-moving steps, zero-gradient/moving steps,
cumulative path norm and endpoint displacement.

Primary Pareto outcomes: independently generated width5 exact whole-word
success at four ticks versus width256 exact whole-word success at512
ticks. Width5/6 preserves old native skill; 8/16/32 at matched 2w,
balanced and fully propagating stress secondary. Fixed evaluation banks,
independent of training and prior banks, never used to gate training or
select stops. Evaluate all predetermined checkpoints, not maxima.
Ordinary retained Adam is the main native comparison; freeze reference
cannot improve faster execution. If anchor/skip prevents drift but learns
nothing, report retention only. Selected base checkpoint prohibits
population inference. No claim of novel optimizer or arbitrary arithmetic.

## Cross-host replay discrepancy and conservative fallback (before training)

Local Mac reconstruction of stream0 preserved exact historical RNG states
but diverged in weights (max abs .18139910698). The source historical run
was on AMD Trillium. Try exact reconstruction on Trillium; if any stream
differs, explicitly restore that stream's **original archived weights**
with zero Adam moments and clock0 for every arm in that stream, while
restoring its exactly matched historical RNG stream. The fallback is
recorded, and it is never called exact optimizer restoration. Keep
within-stream comparisons, stratify optimizer origin. Do not introduce
new gradient-bearing training to reconstruct moments from a different
policy. This preserves the target algorithm and the primary speed-vs-
generalization test in any cross-platform scenario; momentum comparisons
are conditional on whether historical Adam was actually restored.
