# Frozen-core readout specialization without algorithm supervision

## Registered hypothesis before running

Frozen transplantation showed that a noise-trained recurrent backbone can
retain extrapolation with a paired ordinary readout. Does training only this
generic readout interface permit native performance improvement at a shorter
thinking horizon, without destroying the acquired computation? This differs
from full-weight optimizer gating/preservation. We test *readout-only
specialization*, not a new discovery method, starting from a transplanted
noise30 core and ordinary readout.

Three paired donor streams from one selected historical base; no population
inference about initializations. We do not use intervention outcomes to select
stream, mask, checkpoint, or training horizon. Extract exact float32 donor
weights and source SHA256 from noise_addition_selected/results. Core = existing
self, near, obs, bias; head = existing sum, sum_b, carry, carry_b. All arms
start from hybrid noise30 core + paired fixed ordinary heads. Fresh zero Adam
moments and bias-correction counter in every arm, because original optimizer
states belonged to different full models. The untouched original noise30
donor and the untouched hybrid are separately evaluated at initialization.

* Fixed frozen hybrid (all coordinates blocked but same compute).
* Full ordinary updates (all coordinates available).
* Readout-only ordinary updates (34 coordinates, architecture-defined
  split; no learned selection).
* Random mask ordinary updates (exactly 34 coordinates selected uniformly
  without replacement over every parameter by independent stream-specific RNG;
  controls for lower trainable parameter count, not its inductive bias).

Uniform independent arithmetic width1–5 sampled uniformly per update, four
recurrent ticks, exact binary terminal full-word reward. Same architecture,
training task stream, sampled action uniforms, BPTT and Adam hyperparameters
as original selected run (24 input examples ×16 group samples, lr .003).
600 updates each. Four ticks is *not* enough to represent every carry-
propagation case at widths4/5 given this architecture: width1–3 accuracy is
separately reported and larger native-width results not interpreted as
failures of learning if outside the local causal receptive field. Larger
widths/ticks test whether short-horizon specialization generalizes:
native widths1,2,3,4,5 at4/6 ticks, random/balanced/propagate banks
width8/16/32 at4/6/12/32/64 ticks. Independent fixed seeded banks (256 examples
each) and paired action uniforms. All evaluation unperturbed; no heldout
feedback to training.

Every sampled training word replayed through independent ripple arithmetic;
every frozen eval verifies sampled and greedy outputs. Match full forward
and backward compute including blocked parameters; block gradients by zeroing
and keep their moments zero so no optimizer motion. Assert blocked weights
stay bitwise equal to initialization after every update. Random mask is a
fixed control, not generic parameter selection. Report all arms' costs
(actual recurrent node-ticks, updates, verified successes, mixed groups,
masked gradient norm, masks), exact endpoint weight/Adam/RNG hashes and
native/long accuracy. No claim that frozen core improving short performance
is equivalent to learning where to freeze. Negative result on one hybrid
would not disprove portability; choice of ordinary head and fresh Adam matter.
