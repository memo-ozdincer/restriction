# Published baseline comparisons — 2026-12-02

![Primary exact curves](published_curves.png)

The council's prior synthetic experiments repeatedly failed native acquisition.
The user asked instead whether interventions improve generalization beyond
published strong models. We obtained actual released checkpoints from
Bansal et al. and Kohli et al., and tested their original objectives and task
semantics in paired short CPU continuations. These are **terminal-label CE**
experiments, not RL-from-scratch. One checkpoint per published method;
no claim of surpassing their aggregate paper statistics, nor that noise is
universally superior. The third published-code comparison uses reduced Fan
configuration without released checkpoint.

## 1. Released progressive Deep Thinking model: positive compute efficiency

[Detailed report](../ut_published_progressive/RESULTS.md) and
[2048-bit boundary](../ut_published_progressive/followup/RESULTS.md).
[Bansal et al.](https://arxiv.org/abs/2202.05826) report a mean peak of
97.12±1.88% at 237 loops on 512-bit prefix sums from 32-bit training.
Their particular released 3,123,600-parameter recall/progressive model
already solves every test case on our registered 32-example official subset.
Original Adam state, 48 matched short-width (32-bit) updates, batch16,
actual release progressive objective alpha1. Noise is 0.20 times detached
activation RMS applied after recurrent block; approximate absolute std.0098.

First tick after which **every** tested answer remains entirely correct
through evaluation horizon:

| Input width | Cases | Frozen release | Clean continuation | Noise continuation |
|---|---:|---:|---:|---:|
| 32 | 128 | 13 | 13 | 13 |
| 128 | 32 | 56 | 48 | 46 |
| 512 | 32 | 218 | 191 | **169** |
| 1024 | 4 | 425 | 377 | **301** |

At fixed 169 loops on 512-bit official bank: 4/32 frozen, 17/32 clean,
32/32 noisy. At fixed 300 loops on new 1024-bit bank: 0/4, 0/4, 3/4.
All 512/1024 cases ultimately correct, so strongest finding is faster
computation at fixed weights after continuation and matched inference loop
budget, not higher ultimate correctness. Reduction in required loops vs
clean 11.5% (512) and20.2% (1024), not wall-clock speedup. Follow-up
2048 bits, 8 fresh cases at a fixed 500 loops: all three 0/8; residual
wrong bits2859/2334/2365 of16384. No further training, no unlimited
extrapolation claim. Two completed Trillium jobs3000434/3000557,
68s/43s. Exact source/optimizer hashes, all 30k official labels and
case-metric audits validated; no independent full neural-forward replay
claimed for this larger model.

## 2. Released Loop, Think & Generalize model: negative depth generalization

[Detailed report](../ut_published_composition/RESULTS.md).
[Kohli et al.](https://arxiv.org/abs/2604.07822) dynamic 12-hop release,
28,519,680 parameters. Native 12-hop frozen49/50 at8 loops. Same original
optimizer moments and 100 updates ×32 examples, clipped Poisson dynamic
recurrence, exact official 1–12-hop records. Noise relative per-token RMS
.1/.3. 810 held-out official subset cases, fixed loop curves and both
published/adaptive-code stopping criteria (different thresholds documented).

| Endpoint | Frozen | Ordinary CE | Noise .1 | Noise .3 |
|---|---:|---:|---:|---:|
| Native 12 hop at8 | 49/50 | 47/50 |48/50 |6/50 |
| Native 12 hop at16 |49/50 |47/50 |48/50 |47/50 |
| OOD13–19 at16 |97/140 |88/140 |73/140 |23/140 |
| OOD13–19 at32 |80/140 |69/140 |55/140 |13/140 |
| OOD13–19 released adaptive at16 |98/140 |89/140 |73/140 |23/140 |
| Easy2–11 at32 |152/200 |138/200 |153/200 |187/200 |

No noisy branch improves compositional depth over frozen/ordinary; high
noise maintains easy answers at late horizons yet slows the more difficult
native task and destroys OOD depth capability. Frozen adaptive easy199/200
already excellent, so late retention alone is not practical improvement.
No reliable extension beyond published hop boundary. Job3000577 completed
2m47s, exact training sequence and compute, independent label and outcome
arithmetic audit. Do not extrapolate this result to other noise scalings or
long training; no post-hoc retuning attempted.

## Interpretation

These two tests put a sharper boundary on the original stability claim.
For already successful local recurrent execution, perturbation may speed up
computational convergence even over a strong progressive-learning baseline.
For an attention model whose useful depth depends on repeated compositional
reasoning, forcing robust internal representations may remove precisely the
productive changes needed at later steps. The latter is a behavioral
inference consistent with the results, not a mechanistic proof. The user
specifically wants better generalization, so **do not optimize answer
retention as a surrogate for that goal**. Strong frozen baselines and
fixed-budget accurate execution curves are primary. Investigate progress
vs stability, rather than equating both with a fixed point.

## 3. Fan et al. published-code reduced parity configuration

[Detailed report](../ut_published_length/RESULTS.md).
[Fan et al.](https://arxiv.org/abs/2409.15647) report near-perfect parity
extrapolation beyond 40 bits after training up to20. No released checkpoint
located. Official model, generator, curriculum and adaptive terminal-label
objective used, but CPU-reduced width64/16 heads, batch16, 4000 updates vs
paper/release width256/64 heads, batch64, 100001 updates; no EMA as released
config (paper mentions EMA; recorded discrepancy). All four endpoints
fail native acquisition. Native20 fixed-depth counts ordinary56/128,
72/128 vs noise67/128,62/128; OOD remains near chance, padding tokens
mastered. Thus this small configuration does not establish failure of
noise to improve the published competent model or superiority over its
result. Do not scale this failed regime blindly. Job3000435 completed
11m16s.
