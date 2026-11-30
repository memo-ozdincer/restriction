# Andrews–Curtis gateway: gradient-conflict and complementary-lineage tests

Two registered discriminating experiments, not a broader claim about AC
or LLM RLVR. [First plan](PLAN.md), [second plan](PEER_PLAN.md).
See original [native barrier experiment](../ac_barriers/README.md).
All training uses the original 12 elementary moves, cap11 graph,
32-hidden-unit MLP and binary terminal trivialization reward. Neither
held-out roots nor gateway labels/distances enter training.

## Gradient-conflict intervention

The PCGrad-inspired treatment replaces only the aggregate update direction
by per-training-root conflict projection, norm matched to the unmodified
aggregate. Same fork Adam, 600 common and 900 continuation updates,
64-step horizon, 8 groups of 32, seeds42–45. No additional native rollouts.
Unlike group weighting, duplicate sampled roots are merged into one
objective and observed gradients projected only on negative dot products.
No-conflict behavior is bit-identical to original trainer.

Four tests pass (projection norm; no-conflict exact original; zero
cancellation; group contribution sum and original Adam equivalence).
All four controlled baseline fork hashes, final optimizer/parameter
digests, and sampled evaluation records exactly match the original
Nov28 experiment. Actual active calls differ due termination; projected
gradient calculations add optimizer-side compute, recorded elapsed time.
All positive paths independently replayed by original rollout.

| Method | Held-out barrier /4096 | Matched control /4096 | Moderate /10240 |
|---|---:|---:|---:|
| Ordinary | 131 | 1233 | 1955 |
| Gradient projection | 51 | 985 | 1363 |

| Seed | Ordinary barrier /1024 | Projected barrier /1024 |
|---|---:|---:|
| 42 | 17 | 0 |
| 43 | 11 | 2 |
| 44 | 99 | 15 |
| 45 | 4 | 34 |

Root-gradient negative dot products are frequent: 41.0%,44.6%,47.7%,
44.7% of nonzero pairs (seeds42–45). Projected final gradient cosine
averaged over 900 updates remains 0.992,0.980,0.978,0.969 against the
unmodified gradient of each batch. This treatment is not a remedy.

### Exact frozen gradient and access audit

Offline DP on the full finite graph yields actual expected terminal
success and probability of entry into cap10 solvable component, no
rollout sampling. Gradient of expected terminal return uses backward
values, forward action-state occupancies and analytic policy softmax
derivatives. [Finite-difference check](audit_check.txt) on cap6 agrees
within 3.7e-7 for all parameter arrays.

At the common checkpoint, compute exact gradient for ordinary training
mixture (half hard, half moderate, uniform within) and each held-out
barrier root. This uses held-out information only after training,
never as update or selection rule. Three of sixteen cosine similarities
are negative (−0.087, −0.009, −0.065); most are positive. The historical
seed45 gateway root340520 is the −0.065 case. This demonstrates some
local gradient interference but not ubiquitous gradient misalignment.

| Method | Exact mean held-out barrier success | Exact mean entry |
|---|---:|---:|
| Ordinary | 3.2019% | 17.6606% |
| Projected | 1.1591% | 11.9924% |

For seed45/root340520 alone, projection raises exact entry 1.42%→12.21%,
success 1.41%→11.96%; conditional success remains ~98%. Most other
roots worsen. A per-root conflict criterion protects gradients on
training roots, not necessarily transfer on unseen orientations.
Even when exact training/holdout expected gradients align at one
checkpoint, long-horizon nonconvex optimization need not improve both.

Job 2978377, Trillium debug def-zhijing, 192 allocated physical CPUs,
completed exit0 in 67 seconds. All 21 output hashes verified.
See [results manifest](results.sha256), [scheduler evidence](scheduler_evidence.txt),
[archived scheduler log](scheduler_log.txt), [source snapshot](sources.sha256).
Baseline source and graph are unmodified copies from ac_barriers.

## Complementary-lineage successful native snapshot banks

The earlier credit and branching experiments suggest successful approaches
can arise in different seeds. Instead of modifying the mathematical policy
or selecting promising gates, share *experiences* from independently
learned policies. Each frozen common policy generates 256 native episodes
per training root (38 roots), H64. Every successful trajectory is verified;
retain one random positive-depth nonterminal state, its provenance,
prefix and suffix. The learner receives only the state. Fresh suffix
RL has the unchanged terminal prize and residual horizon. No oracle
solution, gate, held-out root, distance, progress label or preferred move
is supplied. Each population member pays its own source generation;
banks are reused across the population. This explicitly changes start
distribution, not reward; it is not a pure absence of intervention.

Matched own/peer arms have exactly identical bank count at every shared
root/depth stratum (uniformly downsample to common minimum). All matched
draws use same root/depth and index choices; only originating policy
differs. If no matched support, both fall back to ordinary root.
Peer-available adds coverage from others' successful experience where
own/peer matched support is absent. Compare ordinary with the same
padded-slot cost including source generation (38 extra updates).

Source bank generation and support:

| Seed | Verified snapshots | Source actual calls | Matched snapshots | Matched roots /38 | Additional peer-only roots |
|---|---:|---:|---:|---:|---:|
| 42 | 3991 | 408682 | 3313 | 14 | 17 |
| 43 | 5635 | 339377 | 4459 | 23 | 10 |
| 44 | 5368 | 327883 | 4491 | 22 | 11 |
| 45 | 6838 | 333586 | 3789 | 23 | 6 |

Each seed source acquisition 622592 padded slots = 38 ordinary updates.
No held-out roots in bank. Actual matched root restorations exactly
39264,68224,64736,68640 across seeds; identical prefix-depth histograms
and counts between own and matched peer; provenance verified. Some
intermediate states could coincide with held-out root states by natural
training visitation, as in original experiment. No held-out selection.

| Arm | Held-out barriers /4096 | Controls /4096 | Moderate /10240 | Exact barrier success | Exact barrier entry |
|---|---:|---:|---:|---:|---:|
| Original ordinary | 131 | 1233 | 1955 | 3.202% | 17.661% |
| Ordinary +38 | 128 | 1231 | 1987 | 3.454% | 12.259% |
| Own-matched | 333 | 874 | 1475 | 8.136% | 15.275% |
| Peer-matched | **553** | **1427** | **2475** | **13.468%** | **33.489%** |
| Peer-available | 433 | 1758 | 2468 | 10.754% | 13.701% |

Per seed held-out barrier wins /1024:

| Seed | Ordinary +38 | Own matched | Peer matched | Peer available |
|---|---:|---:|---:|---:|
| 42 | 1 | 247 | 293 | 24 |
| 43 | 3 | 7 | 76 | 0 |
| 44 | 124 | 62 | 176 | 376 |
| 45 | 0 | 17 | 8 | 33 |

Matched peer beats extra ordinary on all four paired seeds and own
matched on three of four. The strongest advantage is the same gateway
root340520: peer matched seed42 exact entry 99.38%, success 98.89%;
seed44 entry 75.86%, success 68.02%. Own seed42 also reaches it
(96.55% entry,96.53% success); own seed44 entry21.63%, success21.49%.
Peer matched seed45 entry4.26%, success1.88% (own6.34%,6.16%).
Peer-available seed44 reaches gateway with 99.87% entry,99.84% success.
The original ordinary success on this target is negligible in all but
seed45 (1.41%), so the behavior can now emerge across distinct seeds,
not just the original isolated branching seed.

**Localization caveat:** excluding root340520, peer-matched succeeds
119/3072, extra ordinary126, own22; peer-available179. Peer-matched
wins at barrier root307901 106 vs extra ordinary5, but at root336018
12 vs extra ordinary121; root324378 remains unsolved except one win.
Thus this is consistent pooled improvement across seeds, not uniform
reliable access across every problem or policy. All barrier roots in
this test are variants within one cyclic conjugacy family. No genuine
cross-family transfer claim. It is encouraging that ordinary matched
controls and moderate held-out starts also improve in aggregate; not
simply sacrificing all other competencies to boost gateway.

Padded post-fork slots including the population's amortized source
acquisition: 61,472,768 each arm. Actual active calls including source
bank generation (1,409,528 total): own29,156,470; peer-matched31,329,863;
peer-available27,570,373; extra ordinary31,396,886. Matched own/peer
restored prefixes 1,926,240 steps (historically generated, zero new
proposals); peer-available4,360,448. Every accepted new trajectory
checks complete prefix+suffix natively, counts in result records.
Bank generation is genuinely additional, paid once per seed;
cross-lineage sharing would not be cheaper for a single isolated
learner without peers. Source eligibility biases toward successful
training trajectories but does not label internal math. Same terminal
reward, no behavioral preference supplied.

Job 2978412 compute def-zhijing, 192 CPUs, exit0 36 sec, all 33
result files verified against scheduler-side SHA256. Local independent
bank verification replays all 21,832 source certificates and 1,207
saved evaluation examples (597 wins), verifies baseline fork
hashes, ordinary matched training, own/matched-peer exact support
and depth histogram equality. See [verification](peer_verification.txt),
[second manifest](peer_results.sha256), [scheduler](peer_scheduler_evidence.txt).
Exact checkpoints available. Source snapshot SHA manifest [here](peer_sources.sha256).

## Joint interpretation (not additional runs)

Generic gradient surgery did not reliably address the phenomenon,
despite frequent negative root-gradient pairs. Complementary
training-state experience improved all four pooled barrier scores
compared with ordinary matched-cost continuation; three of four
compared with own successful experiences, and overall held-out
control/moderate competence. Both exposure and which *source*
generated it matter even at equal support/depth/count. This supports
a testable hypothesis: different lineages independently acquire
different routes to useful downstream mathematics, and experience
sharing can expose a learner to complementary native regions without
prescribing how to navigate them. The more general ambition is
still open. Since all variant results are localized and the same
root340520 frequently accounts for spectacular gains, the next
decision would concern independent fresh barrier families and
whether training-only evidence can choose/compose diverse experience
reliably, not adding seeds solely for significance.
