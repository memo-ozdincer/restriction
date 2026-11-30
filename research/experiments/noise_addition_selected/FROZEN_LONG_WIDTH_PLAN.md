# Frozen long-width arithmetic diagnostic

Registered after selected seed43 continuation panel observed hidden noise .3
near-perfect 32-bit actual full addition across all three paired streams,
while ordinary continuation lost most width32 uniform success and logit
noise partially improved it.

Question: does the learned computation genuinely extrapolate far beyond 32
bits, or fail at greater distances/lengths? Without any additional training,
checkpoint selection or inference tuning, evaluate **all 12 final policies**
on widths 64, 128, 256 (train max width5), exactly 2w and 4w ticks. Each
width uses independent deterministic banks of 64 uniform operand+carry,
64 balanced carry-run stress, and 32 fully propagating examples. Every
policy sees the same banks and sample uniforms. Generate arbitrary precision
labels by Python integer addition; independently verify them using ripple
arithmetic. One clean recurrent unroll per width/policy, record readout at
2w and 4w; match inference compute across arms. No perturbations, reward
updates, or solver assistance. Full-word probability product in float64,
sampled and greedy word counts against integer verifier, per-bit and final
carry accuracy. Selected historical base seed and small finite test draw
limit population inference. No claim that finite exact examples prove
unbounded algorithmic correctness.
