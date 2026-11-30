# Results: variable-size graph construction

All 16 runs complete; paired fork, prefix scores and budgets match. Every saved greedy/success graph independently checker replayed (1421 checks). Model never sees reference solutions or graph labels; all frozen evaluations are clean.

| Train schedule | Mode | n5 training hits / attempts | n10 training hits / attempts | n15 training hits / attempts | Mixed groups n5/10/15 |
|---|---|---|---|---|---|
| mixed | fixed | 667465/1126400 | 0/204800 | 0/204800 | 3432/0/0 |
| mixed | noise30 | 642927/1126400 | 0/204800 | 0/204800 | 4666/0/0 |
| small | fixed | 975809/1536000 | 0/0 | 0/0 | 4094/0/0 |
| small | noise30 | 991573/1536000 | 0/0 | 0/0 | 7803/0/0 |

## Frozen size and recurrent horizon sweep

Each stochastic cell is exact verified success out of 1024 samples (256 per model), greedy is number of four model checkpoints whose deterministic output is accepted.

| Regimen | Mode | Size | t6 exact | t12 exact | t24 exact | Greedy t6/12/24 |
|---|---|---:|---:|---:|---:|---|
| mixed | fixed | 5 | 771 | 771 | 771 | 3/3/3 |
| mixed | fixed | 10 | 0 | 0 | 0 | 0/0/0 |
| mixed | fixed | 15 | 0 | 0 | 0 | 0/0/0 |
| mixed | fixed | 20 | 0 | 0 | 0 | 0/0/0 |
| mixed | fixed | 25 | 0 | 0 | 0 | 0/0/0 |
| mixed | fixed | 30 | 0 | 0 | 0 | 0/0/0 |
| mixed | fixed | 40 | 0 | 0 | 0 | 0/0/0 |
| mixed | fixed | 55 | 0 | 0 | 0 | 0/0/0 |
| mixed | noise30 | 5 | 3 | 1023 | 1023 | 0/4/4 |
| mixed | noise30 | 10 | 0 | 0 | 0 | 0/0/0 |
| mixed | noise30 | 15 | 0 | 0 | 0 | 0/0/0 |
| mixed | noise30 | 20 | 0 | 0 | 0 | 0/0/0 |
| mixed | noise30 | 25 | 0 | 0 | 0 | 0/0/0 |
| mixed | noise30 | 30 | 0 | 0 | 0 | 0/0/0 |
| mixed | noise30 | 40 | 0 | 0 | 0 | 0/0/0 |
| mixed | noise30 | 55 | 0 | 0 | 0 | 0/0/0 |
| small | fixed | 5 | 771 | 771 | 771 | 3/3/3 |
| small | fixed | 10 | 0 | 0 | 0 | 0/0/0 |
| small | fixed | 15 | 0 | 0 | 0 | 0/0/0 |
| small | fixed | 20 | 0 | 0 | 0 | 0/0/0 |
| small | fixed | 25 | 0 | 0 | 0 | 0/0/0 |
| small | fixed | 30 | 0 | 0 | 0 | 0/0/0 |
| small | fixed | 40 | 0 | 0 | 0 | 0/0/0 |
| small | fixed | 55 | 0 | 0 | 0 | 0/0/0 |
| small | noise30 | 5 | 768 | 1023 | 1021 | 3/4/4 |
| small | noise30 | 10 | 0 | 0 | 0 | 0/0/0 |
| small | noise30 | 15 | 0 | 0 | 0 | 0/0/0 |
| small | noise30 | 20 | 0 | 0 | 0 | 0/0/0 |
| small | noise30 | 25 | 0 | 0 | 0 | 0/0/0 |
| small | noise30 | 30 | 0 | 0 | 0 | 0/0/0 |
| small | noise30 | 40 | 0 | 0 | 0 | 0/0/0 |
| small | noise30 | 55 | 0 | 0 | 0 | 0/0/0 |

## Interpretation

The n5 native task is learned reliably enough to rule out complete
reward starvation as the only difficulty. Yet larger-size transfer
fails entirely: zero successes among 86,016 frozen n>=10 proposals
(16 checkpoints × seven sizes × three horizons × 256), including
zero greedy graphs. Mixed schedules also receive no exact training
signal at n10 or n15: 409,600 attempts across those sizes per mode.
Noise does not bootstrap the family from easy native instances.

The native timing result is substantial but does not extrapolate.
The n5-only noisy arm improves from 768/1024 at t6 to 1023/1024 at t12,
while ordinary remains 771/1024. The mixed-noise arm is only 3/1024
at t6 but 1023/1024 at t12; this suggests slower settling or altered
time-dependent behavior rather than native six-tick improvement.
The preregistered follow-up [TIMING_RESULTS.md](TIMING_RESULTS.md)
enumerates all 12 valid five-vertex graphs at every tick, showing exact
probabilities 74.994→99.863→99.809% at t6/12/128 for n5-only noise.
All four native noisy policies settle persistently versus three ordinary.
For mixed noise, 0.180→99.937→74.965%; one model relapses by t128.
No larger-size greedy result appears at any tick through 128, so the
failure of deterministic size extrapolation is not merely a missed
inference window. Neither larger-task stochastic search beyond the
registered horizons nor any additional training was attempted.

Analytically the graph family has a simple known construction. This
negative result diagnoses a learning-generalization failure against the
specific previous ordinary generator/program baselines, not hardness
for state-of-the-art constructive mathematics.
