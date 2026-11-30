# Andrews–Curtis gateway council

Registered November 30, 2026. User authorizes exploratory literature,
mechanistic diagnostics and small training experiments to find a
reproducible improvement in access to already-acquired mathematical
capabilities. Prior evidence: [barrier experiment](../ac_barriers/README.md).
The observed effect is exact finite-horizon gateway entry 1.42% vs 91.75%
for one seed/root, with conditional completion near 100% in both.
It is not yet consistent across roots/seeds.

Three independent tracks: credit allocation, exploratory policy
distribution, mechanistic diagnostics. Original terminal correctness,
native primitive operations, no mathematical path/gateway/distance
labels or preferred strategy. Oracle graph computations permitted for
offline evaluation only. Preserve controlled baseline source and
separate all training modifications. Each track preregisters its own
hypothesis and cost before execution; no scale solely for significance.

Success means more than one spectacular seed: independent root/seed
improvements, retained unassisted ordinary policy performance, and
diagnostics separating access from downstream execution. Existing
cap-11 barrier roots are one cyclic-conjugacy family, so no claim
of cross-family mathematical generalization. Avoid tuning to historical
root340520, report exploratory selection and any corroboration separately.

Trillium CPU live check: tri-login02, def-zhijing association valid,
no jobs at initial check. SSH alias available as user confirmed.
No jobs launched by root; agents coordinate unique directories.

## Registered expanded frozen-policy audit (before inspecting new results)

The original four held-out representatives are a small sample of the
400 certified length-10 barrier states, and the historical large gain
is concentrated on one representative. To distinguish an isolated
representation effect from consistent access within the same cyclic
family, evaluate each final policy on **all** 400 native barrier starts,
partitioned by the same 13 simpler canonical groups and their original
train/test assignment. Evaluate the original test representatives and
all test-group variants both with and excluding those representatives.
Use the original horizon 64 and exact numerical Markov recurrence
(success, entry into low-cap solvable component, conditional success).
No rollouts or training on these audit starts. Record per-state and
per-group results, paired seed comparisons and probability of success
at least 50% as a descriptive reliability measure, not a new reward.
No policy or intervention selected using this audit, and no claim of
cross-cyclic-family generalization. Predictions: if a method improves
only historical root340520 or a subset of seed/representations, it will
not show broad paired improvements on this larger frozen state set.

Full-state frozen audit submitted 2978428, def-zhijing debug, 192 allocated
CPUs requested, 24 independent workers, unique directory
/scratch/memoozd/rrl/ac-gateway-full-audit-20261130. Exact 81 input
hashes verified before submission, 76 saved policies (19 arms ×4)
including historical ordinary, branch, shape, common and all council
final variants. No fitting, policy changes, rollout or new reward.

## Integrated adjudication (completed)

All six training/diagnostic jobs completed with exit 0:
credit 2978371, gradient projection 2978377, temperature 2978379,
full-prefix credit 2978381, peer snapshots 2978412, specialization
2978418. Full-state audit 2978428 completed exit0 in 17s; all 76
policy hashes, 400 identical root identities/group assignments per
policy, and probability bounds verified locally. Independent source
and evaluation replay in the linked tracks. No jobs outstanding in
this panel.

### Evidence

| Mechanism | Barrier representative sampled wins /4096 | Main interpretation |
|---|---:|---|
| Ordinary | 131 | Baseline reproduced exactly |
| Credit normalization | 307 | Seed-dependent access |
| Positive-only credit | 324 | Seed-dependent, moderate loss |
| Episode credit normalization | 189 | Seed-dependent |
| Projected root gradients | 51 | Anti-conflict insufficient |
| Temperature mixture then ordinary | 511 | Localized unlock; at least three distinct entry paths across successful temperature variants |
| Original failed-state branch | 330 | One seed/root drives |
| Norm-matched full-prefix credit | 304 | Access in all 4 seeds, downstream completion degraded |
| Norm full-prefix credit → ordinary | 569 | Aggregate entry retained, execution recovered; 3/4 seed improvement |
| Suffix branch → ordinary | 312 | Matched specialization control |
| Extra ordinary (source budget) | 128 | Peer experiment control |
| Own successful snapshot bank | 333 | Matched reset control |
| Peer successful snapshots, matched | 553 | Improves representative success all 4 seeds and aggregate control/moderate |
| Peer snapshots, extra available | 433 | More coverage not necessarily greater benefit |

Details: [credit and specialization](../ac_gateway_credit/README.md),
[temperature](../ac_gateway_exploration/README.md),
[gradient and peer](../ac_gateway_mechanism/README.md).

The integrated credit schedule is a genuine causal comparison:
normalizing full-prefix off-policy verified-success credit broadened
entry consistently but worsened conditional success. After removal,
ordinary specialization changed exact representative entry 29.33% to
31.79%, conditional completion 20.27% to 42.30%, total 5.94% to
13.45%. Persistent norm credit 34.39% entry, 23.21% conditional,
7.98% success. This supports separating acquiring access from
specializing execution. No mathematical preferences or gateway labels
were used.

Temperature variants found multiple independently distinct entry edges
to the historical low-component region. One seed's same edge contribution
grew from 0.0342% to 98.14% during ordinary specialization, with
conditional execution already strong at the switch. Gradient projection
failed despite frequent conflicts; exact gradient alignment at common
checkpoint negative only 3/16 heldout pairings, not a general mechanism.
This rules against explaining all behavior by one local conflict or
maximizing stochasticity alone.

### Full-state audit: consistency beyond the historical representative

[Raw finite-horizon recurrence](all400.json), [verified summary](summary.json),
[reduction/validation script](summarize.py).
Of 400 length-10 certified barrier states, 128 are in the four original
test canonical groups. Excluding their four representatives leaves
124 roots per seed (496 policy-root pairs across four seeds). These
are not independent mathematical families and may occur as intermediate
states during training. Means are numerical exact probabilities under
each saved policy, not sampled pass@1; group/seed repetitions are dependent.

| Arm | Test canonical group mean success | Excluding 4 reps | Excluding historical root's entire group | Nonrep entry |
|---|---:|---:|---:|---:|
| Ordinary | 14.62% | 14.99% | 15.74% | 21.07% |
| Extra ordinary | 14.26% | 14.61% | 15.44% | 19.38% |
| Original branch | 18.80% | 19.14% | 18.44% | 27.23% |
| Norm full-prefix | 13.39% | 13.56% | 13.54% | 32.66% |
| Norm prefix → ordinary | 19.01% | 19.19% | 18.78% | 32.37% |
| Temperature step | 12.46% | 12.45% | 12.81% | 20.05% |
| Own snapshots matched | 17.70% | 18.00% | 18.49% | 24.17% |
| Peer snapshots matched | **21.49%** | **21.75%** | **21.64%** | **30.16%** |
| Peer available | 18.10% | 18.34% | 18.06% | 27.72% |

Peer matched vs extra ordinary on nonrepresentatives (124 per seed):
42 14.00 vs 6.18%; 43 16.26 vs 7.53%; 44 30.46 vs 19.02%;
45 26.28 vs 25.70%. All four mean improvements, though seed45 small.
All four group means improve: group0 23.54 vs17.29%, group3
18.76 vs11.61%, group8 21.03 vs10.72%, group10 22.63 vs17.42%.
Excluding entire historical group8 strengthens confidence this is not
only a single spectacular representation. Fraction of nonrep
policy-roots with >=50% exact success: peer21.4%, extra ordinary14.1%.
Peer matched beats own on only 2/4 nonrep seed means (aggregate
21.75 vs18.00%); strongest consistency is relative to extra ordinary,
not always own. Per-state improvement not universal: peer vs extra
ordinary 309 positive,146 negative differences above1e-8, 41 negligible.
The original representative bank understates ordinary mean within
the wider family; never conflate 3.20% representative and 14.99%
nonrep metrics.

### Council consensus

The best *implemented* mechanism is complementary peer-state exposure:
independent ordinary lineages share successful native snapshot states,
not their chosen continuation or mathematical solution. Own and peer
banks are matched by root/depth/count, residual horizon, verifier and
padded budget including source acquisition. This is evidence that
experience origin/coverage matters, not simply exposure to easier
states. It produces broad, albeit modest, gains even outside the
spectacular root group and retains ordinary control/moderate competence.
It does not reproduce 90% success on every seed or establish transfer
to new cyclic families. Source success conditioning is a real
distribution intervention, not a purely unchanged expected objective.

The separate verified-prefix-to-ordinary mechanism shows broadening
access and retaining/ recovering execution can be separated. These
are two complementary empirical results, not proof their combination
would be additive. Do not launch another panel just to enumerate
combinations or polish statistics. Next decision-worthy question is
whether peer-experience sharing (possibly staged before ordinary
specialization if needed) works on independently constructed barrier
families and across scales. A single generic method should be frozen
before this test. No heldout gateway or proof supervision.

Related theory: [Li et al. 2021](https://proceedings.mlr.press/v134/li21b.html)
establishes exponential convergence-time lower bounds for softmax
policy gradient in particular MDPs; [PCGrad](https://arxiv.org/abs/2001.06782)
is established multi-task gradient projection. Neither implies that
our observed mechanism is a novel universal policy-gradient pathology.
