# Full-adder computation: frozen local-rule and propagation audit

Registered before running. Full addition noise .3 generalizes on uniform
256-bit arithmetic although ordinary continuation computes all-propagate
words effectively. Hypothesis: the difference is not merely propagation
of a carry, but stable composition of generate/kill/propagate and local
sum readout under repeated computation. Freeze all 12 selected-checkpoint
policies. On new width64 banks, compare matched counterfactual pairs:
(1) all propagate, opposite initial carry; (2) opposite generate/kill at
cell9, remaining suffix propagates; (3) same opposite generated carry,
but shared overriding generate/kill at cell33. Both sides' full sum
verified independently by Python integer and ripple. Measure paired
greedy and exact expected per-bit correctness by position, first
durable correct bit through 256 ticks, final all-word scores and
counterfactual output difference fidelity. The native readout is used;
no probes fitted or trained. Uniform pair orientation randomized.
Compare clean recurrence at same ticks. Frozen diagnostic only; no model
selection, reward updates or inference tuning. Also test uniform
words at width64 and stratify local readout errors by carry length and
generate/kill/propagate; distinguish long-distance from local-rule errors.

## Frozen outcomes

Mean exact expected whole-word probability (%) at width64 and 256 ticks,
three paired continuation streams from selected base. Paired banks have
64 independently generated orientations, each with two counterfactual inputs
(384 aggregate evaluations across three policies); uniform bank 64 words
(192 evaluations).

| Condition | Initial carry only | Internal generate/kill | Internal generate then override | Uniform |
|---|---:|---:|---:|---:|
| Ordinary | 96.32 | 20.55 | 9.10 | ~0 |
| Hidden .1 | 77.59 | 33.57 | 16.65 | ~0 |
| Hidden .3 | 98.13 | 99.68 | 99.68 | 99.76 |
| Logit | 53.65 | 48.44 | 33.07 | 76.04 |

Both counterfactual whole words greedy correct (out of 192 pairs):
ordinary 178/3/0 across boundary/generated/overridden; hidden .3
185/191/191. On uniform input, ordinary local bit error 40–46% even
for carry-run length zero (not just long propagation); logit error near
zero for lag0–2 but rises for longer carry runs; .3 noise remains
~0.001–0.008% across measured local input classes and carry lags.
This indicates distinct learned stable local computations, not simply
longer paths. Exact probability is the model's independent output
Bernoulli product. No theorem of infinite length, no new training,
one selected initial checkpoint. Source hashes and complete trajectories
at selected ticks stored in results.json; every label checked via
independent arbitrary-precision and ripple arithmetic.
