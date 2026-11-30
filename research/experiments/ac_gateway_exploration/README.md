# AC gateway training through generic policy-temperature distributions

[Registered plan](PLAN.md), [post-result route audit plan](AUDIT_PLAN.md).
One training job (2978379, def-zhijing, compute because debug occupied,
tri0065, 192 allocated CPUs / four worker processes), completed exit zero
in 86 sec including the 44-model finite-state DP audit. All 42 retrieved
cluster artifact hashes passed. Local and cluster unit tests passed:
exact baseline T=1 sampling, finite-difference tempered score gradient,
legal actions and fixed episode temperature. Ordinary wrapper matches
the historical full-graph phase exactly (weights, Adam, archive and
objective counters). Full original 600-step common and final ordinary
checkpoint digests match for all four seeds; all saved ordinary weights
and held-out sampled counts exactly match the prior AC experiment.
No changed native verifier, goals, observations, horizon, data or reward.
No training trajectories starting at an oracle-chosen state.

## Results

All evaluations below use unmodified T=1 from original roots, including
the inspection immediately before the final 300 ordinary-only updates.
All four arms match 58,982,400 padded post-fork primitive slots across
four paired seeds. Actual interactions differ with early stopping:
ordinary 30.183M, constant 29.245M, episode 32.911M, step 30.904M.
The original group-centered advantage and Adam are unchanged; gradient
uses derivative of sampled tempered log-softmax, including 1/T factor.
Temperature randomness is independent of the baseline sampling RNG.

| Mode | Barrier at switch /4096 | Barrier final /4096 | Controls final /4096 | Moderate final /10240 |
|---|---:|---:|---:|---:|
| Ordinary |36|131|1233|1955|
| Constant T2 then T1 |83|405|1203|1578|
| Episode T mixture then T1 |337|260|1170|1746|
| Step T mixture then T1 |499|511|1554|1859|

Fixed T mixture uses probabilities (1/2,1/4,1/4) of temperatures (1,2,4).
At switch all arms return to T=1; at evaluation no intervention.
All modifications increase aggregate barrier hits (step arm ~4x baseline);
none produces a consistent improvement across all seeds or roots. Step
mixture also improves controls, with moderate competence slightly lower.
The first 600 common updates and task schedule are exactly paired. Mixed
reward groups increase from 3213 ordinary to 6768/9726/10061 respectively
across four seeds, yet not necessarily a broad skill improvement.

| Seed | Ordinary barrier | Constant | Episode | Step |
|---:|---:|---:|---:|---:|
|42|17|2|256|0|
|43|11|0|1|0|
|44|99|256|1|255|
|45|4|147|2|256|

## Exact probability (finite graph, numeric recurrence)

| Policy | H64 barrier success | Entry | Control success | Moderate success |
|---|---:|---:|---:|---:|
| Historical ordinary T=1 |3.202%|17.661%|30.029%|19.203%|
| Historical ordinary T=2 (inference only) |6.090%|28.656%|24.605%|19.880%|
| Historical ordinary T=4 (inference only) |2.247%|30.418%|6.125%|15.082%|
| Constant at switch, T=1 |2.235%|7.868%|28.118%|15.200%|
| Constant final, T=1 |10.020%|13.573%|29.377%|15.352%|
| Episode at switch, T=1 |8.333%|22.122%|23.350%|12.447%|
| Episode final, T=1 |6.329%|20.404%|28.519%|17.077%|
| Step at switch, T=1 |12.343%|16.346%|34.072%|18.086%|
| Step final, T=1 |12.524%|18.219%|38.185%|18.195%|

Thus broader sampling can improve frozen-policy entry, but severe
temperature destroys downstream precision. Training through randomized
temperatures can change actual T1 policy behavior after specialization;
that is not identical to test-time stochastic rescue.
However the aggregate entry rate is not generally raised by training.
Most success gain is one distinct root, not broad entry coverage.

## Crucial root-level result: multiple independent routes to one latent skill

For each held-out root, mean exact final probabilities across seeds:
success / entry / conditional completion given entry (entry-weighted).

| Root | Ordinary | Constant | Episode | Step |
|---|---:|---:|---:|---:|
|324378|0.00 / 10.80 / 0.00%|0.00 / 0.24 / 0.00%|0.00 / 5.91 / 0.00%|0.01 / 18.19 / 0.06%|
|307901|3.49 / 31.59 / 11.04%|0.24 / 11.55 / 2.11%|0.26 / 47.36 / 0.55%|0.10 / 1.32 / 7.55%|
|340520|1.13 / 1.14 / 98.90%|39.83 / 39.85 / 99.96%|25.04 / 25.06 / 99.90%|49.90 / 49.92 / 99.95%|
|336018|8.19 / 27.12 / 30.20%|0.00 / 2.66 / 0.08%|0.02 / 3.28 / 0.51%|0.08 / 3.44 / 2.43%|

Almost all improvement is localized to **the same held-out root340520
as the original branching finding**. Other barrier roots largely lose.
The target is from the same cyclic-conjugacy family as the training
barrier tasks; not new-family transfer.

Exact probability on root340520, each cell is entry / completion
conditional on entry, before → after ordinary specialization (percent).
Small entries displayed as <0.001 rather than exact zero.

| Seed | Ordinary | Constant | Episode | Step |
|---|---|---|---|---|
|42|0.003 / 39.371 → <0.001 / 30.879|0.034 / 0.360 → 0.011 / 0.314|97.811 / 99.959 → 99.584 / 99.981|<0.001 / 4.342 → <0.001 / 2.292|
|43|<0.001 / 13.201 → <0.001 / 16.632|<0.001 / 51.968 → <0.001 / 59.705|<0.001 / 6.678 → <0.001 / 1.472|<0.001 / 6.271 → <0.001 / 51.232|
|44|5.530 / 95.013 → 3.151 / 98.734|0.036 / 94.925 → 99.701 / 99.980|4.663 / 79.897 → 0.283 / 81.160|99.996 / 99.978 → 99.779 / 99.912|
|45|3.257 / 99.343 → 1.422 / 99.270|38.816 / 91.869 → 59.674 / 99.956|30.584 / 99.076 → 0.383 / 92.296|93.698 / 99.998 → 99.919 / 99.997|

Three independent initial seeds now achieve >90% terminal hit on this
root via at least one treatment (seed42 episode, seed44 constant and
step, seed45 step). Importantly only seed45 uses the old branch route;
the others enter different low-component states. We decomposed exact
successful probability by first-entry edge, evaluated on frozen policy.

| Policy | Dominant first entry (state/action → state) | Entry | Terminal success | Absolute success contribution of edge |
|---|---|---:|---:|---:|
| seed42 episode final |71928/3→29327|99.584%|99.565%|99.006%|
| seed44 constant switch |73765/9→30155|0.036%|0.034%|0.034%|
| seed44 constant final |73765/9→30155|99.701%|99.681%|98.143%|
| seed44 step final |73765/9→30155|99.779%|99.692%|98.507%|
| seed45 constant final |291599/3→325134|59.674%|59.648%|33.623%|
| seed45 step final |291599/3→325134|99.919%|99.916%|82.174%|
| seed45 historical ordinary |291599/3→325134|1.422%|1.411%|1.406%|
| seed45 historical branch |291599/3→325134|91.745%|91.697%|87.580%|

The seed44 constant result is especially revealing: at switch, sampled
test barrier successes 1/1024, exact target entry only 0.036%, but the
policy already completes 94.93% of attempts conditional on entry. After
300 ordinary updates, same gateway, entry 99.70%, conditional completion
99.98%. It learned to access its existing useful continuation during
ordinary specialization, after a period of wider exploration. This is
a genuine second example of the original mechanistic discovery, not a
general cure. Seed43 does not recover this root under any temperature
experiment; observed results depend strongly on training history.
No gateway, route, low-component information, test states or exact
probabilities were used during learning.

## Synthesis and next mechanism (proposal only)

Together with the independent council tracks, evidence suggests
approach and downstream execution have distinct learning dynamics.
Increasing temperature can raise exposure but erodes precise execution;
training through temperature sometimes opens access, and ordinary
specialization can amplify dormant capabilities. Norm-matched positive
prefix credit empirically increases average barrier entry in every seed
but harms conditional completion and controls. Gradient-conflict
projection is insufficient. None provides a single consistent unassisted
solution improvement across seeds/roots.

The natural integrated hypothesis is not a menu of new knobs: use
blind branch reservoirs and verified norm-matched full-prefix credit as
an access stage, then remove all modifications and perform ordinary
root-only T1 specialization. Compare persistent prefix norm, suffix-only
branch→ordinary and ordinary at identical schedules. This is motivated by
consistent prefix entry gains and the exact latent continuation→later
entry conversion seen in seed44. Do not include temperature simultaneously
until this narrower mechanism is understood; no gateway labels, no
test-based scheduling. Ordinary specialization might instead erase access
again, an important falsifier. No further training launched by this track.

## Artifacts and verification

- Exact staged baseline sources and historical weight hashes in
  [source.sha256](source.sha256); copies originate in ../ac_barriers.
- All [cluster output hashes](results.sha256) verified; [scheduler evidence](scheduler_evidence.txt)
  and [scheduler log](scheduler_log.txt), resolved configs, saved weights,
  per-seed trajectories and complete [DP audit](results/dp_audit.json).
- All accepted training/evaluation episodes independently replayed during
  generation using original native scalar cancellation. [Independent
  archive verification](verify.py) replays 56 certificate paths,
  1069 successful and 1011 failed example traces (82,610 primitive moves),
  validates all exact graph/data hashes and proposal counters.
- [Route decomposition](results/route_compare.json) from saved final
  and switch weights, numerically matches DP terminal probability.
  Full finite-state probability computed in float64, using model logits
  in float32 normalized in double precision. No learned judge.
- [Summary](results/summary.json) includes exact baseline equality,
  aggregate/per-seed counts and per-root DP. Separate local audit hashes
  below avoid modifying cluster evidence manifests.

Context/precedents: generic temperature exploration is not novel;
[parameter space noise](https://arxiv.org/abs/1706.01905) and
[temperature meta-policy](https://arxiv.org/abs/2602.11779) illustrate
related approaches to coherent and adaptive exploration. Our question
is exact decomposition of learned access and completion, not novelty
of temperature sampling.
