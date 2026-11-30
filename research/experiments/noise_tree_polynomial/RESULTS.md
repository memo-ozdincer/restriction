# Results: hidden noise in exact tree polynomial discovery

All 40 runs completed; source hashes and paired fork/prefix evaluation checked. 5242880 exact training verifier calls; 160 saved best/witness graphs independently verified via alternative Prüfer decoding and leaf elimination. Every endpoint accounted for. No inference noise, no local search, no witness proposals.

| n, target | Terminal reward | Mode | Prefix hits | Suffix hits | Nonzero prefix / suffix groups | Fresh exact hits /16384 | Greedy hits /4 | Mean endpoint raw/normalized reward | Mean unique tree ids /4096 |
|---|---|---|---:|---:|---|---:|---:|---:|---:|
| 26, 13 | binary | fixed | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 4095.8 |
| 26, 13 | binary | noise30 | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 4095.8 |
| 26, 13 | normalized | fixed | 0 | 0 | 1780 / 1559 | 0 | 0 | -0.080216 | 29.0 |
| 26, 13 | normalized | noise30 | 0 | 0 | 1780 / 1564 | 0 | 0 | -0.0802189 | 30.0 |
| 26, 13 | raw | fixed | 0 | 0 | 2048 / 2048 | 0 | 0 | -2.48967e+06 | 4095.2 |
| 26, 13 | raw | noise30 | 0 | 0 | 2048 / 2048 | 0 | 0 | -2.95381e+06 | 4095.2 |
| 56, 28 | normalized | fixed | 0 | 0 | 1818 / 1560 | 0 | 0 | -0.0374874 | 1914.0 |
| 56, 28 | normalized | noise30 | 0 | 0 | 1818 / 1581 | 0 | 0 | -0.0374862 | 1896.0 |
| 56, 28 | raw | fixed | 0 | 0 | 2048 / 2048 | 0 | 0 | -3.70332e+15 | 4096.0 |
| 56, 28 | raw | noise30 | 0 | 0 | 2048 / 2048 | 0 | 0 | -2.97221e+15 | 4096.0 |

## Per-seed best score and diversity

| n | Reward | Seed | Mode | Best training score | Best frozen score | Largest frozen family | Frozen support |
|---|---|---|---|---:|---:|---:|---:|
| 26 | binary | 42 | fixed | 0 | 0 | 1/4096 | 14.88 |
| 26 | binary | 42 | noise30 | 0 | 0 | 1/4096 | 14.88 |
| 26 | binary | 43 | fixed | 0 | 0 | 1/4096 | 14.87 |
| 26 | binary | 43 | noise30 | 0 | 0 | 1/4096 | 14.87 |
| 26 | binary | 44 | fixed | 0 | 0 | 2/4096 | 14.86 |
| 26 | binary | 44 | noise30 | 0 | 0 | 2/4096 | 14.86 |
| 26 | binary | 45 | fixed | 0 | 0 | 1/4096 | 14.85 |
| 26 | binary | 45 | noise30 | 0 | 0 | 1/4096 | 14.85 |
| 26 | normalized | 42 | fixed | -0.0797224 | -0.0830357 | 285/4096 | 23.00 |
| 26 | normalized | 42 | noise30 | -0.0797224 | -0.0830357 | 275/4096 | 23.00 |
| 26 | normalized | 43 | fixed | -0.0769231 | -0.0797224 | 745/4096 | 24.00 |
| 26 | normalized | 43 | noise30 | -0.0769231 | -0.0769231 | 753/4096 | 24.00 |
| 26 | normalized | 44 | fixed | -0.0769231 | -0.0797224 | 741/4096 | 24.00 |
| 26 | normalized | 44 | noise30 | -0.0769231 | -0.0797224 | 746/4096 | 24.00 |
| 26 | normalized | 45 | fixed | -0.0769231 | -0.0769231 | 4096/4096 | 25.00 |
| 26 | normalized | 45 | noise30 | -0.0769231 | -0.0769231 | 4096/4096 | 25.00 |
| 26 | raw | 42 | fixed | -900 | -1600 | 1/4096 | 14.65 |
| 26 | raw | 42 | noise30 | -784 | -1627 | 2/4096 | 14.63 |
| 26 | raw | 43 | fixed | -900 | -1388 | 2/4096 | 14.69 |
| 26 | raw | 43 | noise30 | -900 | -1444 | 1/4096 | 14.65 |
| 26 | raw | 44 | fixed | -729 | -1764 | 2/4096 | 14.68 |
| 26 | raw | 44 | noise30 | -900 | -4640 | 1/4096 | 14.84 |
| 26 | raw | 45 | fixed | -676 | -2176 | 1/4096 | 14.69 |
| 26 | raw | 45 | noise30 | -676 | -900 | 2/4096 | 14.68 |
| 56 | normalized | 42 | fixed | -0.0375814 | -0.0377255 | 5/4096 | 51.00 |
| 56 | normalized | 42 | noise30 | -0.0375814 | -0.0376977 | 6/4096 | 51.00 |
| 56 | normalized | 43 | fixed | -0.0362846 | -0.0362846 | 154/4096 | 53.00 |
| 56 | normalized | 43 | noise30 | -0.0362846 | -0.0362846 | 164/4096 | 53.00 |
| 56 | normalized | 44 | fixed | -0.0357143 | -0.0357143 | 4096/4096 | 55.00 |
| 56 | normalized | 44 | noise30 | -0.0357143 | -0.0357143 | 4096/4096 | 55.00 |
| 56 | normalized | 45 | fixed | -0.037608 | -0.0377286 | 6/4096 | 51.00 |
| 56 | normalized | 45 | noise30 | -0.037592 | -0.0377265 | 6/4096 | 51.00 |
| 56 | raw | 42 | fixed | -3.05411e+08 | -9.42769e+08 | 1/4096 | 31.79 |
| 56 | raw | 42 | noise30 | -7.67331e+07 | -3.28851e+08 | 1/4096 | 31.82 |
| 56 | raw | 43 | fixed | -2.22965e+08 | -5.15384e+08 | 1/4096 | 31.83 |
| 56 | raw | 43 | noise30 | -7.34106e+07 | -1.32158e+08 | 1/4096 | 31.83 |
| 56 | raw | 44 | fixed | -1.96361e+07 | -1.56222e+09 | 1/4096 | 31.89 |
| 56 | raw | 44 | noise30 | -1.00663e+08 | -4.46224e+07 | 1/4096 | 31.84 |
| 56 | raw | 45 | fixed | -6.17825e+07 | -5.61682e+08 | 1/4096 | 31.80 |
| 56 | raw | 45 | noise30 | -3.07776e+07 | -2.068e+08 | 1/4096 | 31.89 |

The exact native success indicator is positive defect with strictly positive neighboring coefficients. Raw and normalized terminal margins differ and should not be compared numerically across rewards. As previously documented, raw reward can assign zero to out-of-support incorrect examples; raw best score alone is not a success.

## Interpretation

Neither target has a single exact success across 5.24 million training
verifier calls and 163,840 final fresh stochastic proposals (plus 40
greedy outputs and 40,960 frozen prefix proposals). The binary control
has no reward-bearing group at all, so it cannot establish a training
effect of hidden noise. In contrast, all raw-reward groups were nonzero,
and normalized reward gave numerous nonzero groups; nonetheless neither
intervention discovered a verified counterexample. Normalized n26
collapsed to roughly 29–30 unlabelled types out of 4096 samples, while
raw n26 remained structurally diverse. Raw n56 mean reward is somewhat
less negative under noise, but this remains entirely unsuccessful and
does not establish mathematical progress.

This is a fixed-size autoregressive policy and hence does not test
extrapolation to larger n. The separate variable-size graph family
test addresses that question. The prior CEM+local-search approach
achieved positive search-assisted hits at these two sizes, so the
negative outcome is specifically autonomous generation under this
reward and architecture, not impossibility of finding such objects.
No further scale escalation is warranted without a credible source
of informative exact rewards. Harder previously unsolved i27 and
double-violation tasks are deliberately not run blindly.
