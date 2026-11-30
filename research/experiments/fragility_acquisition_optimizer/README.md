# Is transient algorithm discovery specific to hidden noise or optimizer?

## Registered hypothesis before any run

Earlier corridor noise-trained weights were observed to enter useful long-range
computational states and then lose them after tiny residual Adam updates.
The user asks whether such transient discovery is specific to noise or occurs
under ordinary exploration/optimizer dynamics, and whether generic optimizer
changes affect discovery versus retention separately. We cross two existing
sampling mechanisms with three optimizer treatments, starting from the identical
exact ordinary update100 checkpoint for each of the four historical seeds.
No validation-based training, retries, or model selection.

**Sampling:** fixed clean ordinary vs existing iid .1 post-tanh hidden-noise
through every active recurrent tick. Exact same original native goals, 24 boards
×4 grouped rollouts, 6 active/10 padded ticks, terminal exact path replay,
and identical two-forward/one-backward cost (same original localization batch).
Use exact archived update100 parameters, Adam moments, and all three RNG states;
original continuation update101–600. Archived fixed/all anchors are included
with source hashes. Dense baseline replay is justified by the absence of prior
update-by-update long-horizon diagnostic trajectories.

**Optimizer:** all use existing global gradient clipping and lr .003,
β2=.999, epsilon1e-8. (1) original Adam unchanged (β1=.9, global bias correction
step101–600); (2) remove first-moment history at fork and use β1=0 adaptive
current-only thereafter; second moment retained and evolved at every update,
bias correction t=101–600, m=current clipped gradient, no first-moment
correction. Zero gradient causes no parameter motion but variance still
decays. (3) skip-zero Adam: preserve inherited m/v and count100; if the
entire gradient is exactly zero, skip parameter and moment update, increment
environment update only. Effective Adam clock counts actual updates, increments
only on nonzero gradient. This is different from discarding residual momentum
while allowing variance to decay. No hand-labelled direction or learned
optimizer objective. All arms still compute and replay every rollout.

**Detection:** evaluate a fixed independent 32-board long32 bank after EVERY
update, including the initial fork. No eval result changes training. Define
entry as exact mean success >=.90; after entry, first loss <.80. Record all
high/low state transitions with hysteresis. Also report maximum and duration
above threshold, descriptive only. Native and long18/32 on an independent
64-board bank every 5 updates; fresh independent 128-board confirmation on
native6/long18/long32 at fixed 100-update checkpoints and at FIRST entry/loss
and neighboring steps (done post-run from saved weights, cannot change any
training result). Fresh confirmation may still be selected by diagnostic,
not unbiased final performance. All inference clean, original exact evaluator.
Save full post-step weights, m, v and clocks every update as compressed
NumPy trajectory, with exact per-step RNG states separately in JSON.
Report gradient counts, zero-vs-nonzero motion counts (exact bitwise check),
parameter drift and actual cumulative path length; use shell hash manifest
for compact trajectory artifacts.

This is four paired seeds × two noise modes × three optimizers =24 new
continuations, 500 updates each. No extra seeds or optimization schedule
tuning. Main observation is whether high computational states are encountered
at all, when first, and whether lost with optimizer motion; ordinary competence
and fresh confirmation are necessary to interpret transient gains.

Submission 2981114, def-zhijing/debug, 192 CPUs. Source 41b5081,
eight remote source hashes verified; four unit tests passed. Remote
/scratch/memoozd/rrl/fragility-acquisition-20261130-41b5081.
