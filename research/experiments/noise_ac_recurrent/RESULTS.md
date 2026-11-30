# Recurrent hidden-noise AC: results

All four paired seeds retained. Prefix/fork hashes, padded budget and all task, action-uniform, and noise-tensor streams match exactly across continuations. Exact finite-state rollouts are evaluated without noise; no solver traces or process rewards in training.

| Seed | Common training moderate P(success) | Qualifies ≥.5 | Common held-out nonrep P(success) | Ordinary | Noise .1 | Noise .3 |
|---:|---:|---|---:|---:|---:|---:|
| 42 | 63.27% | True | 0.02% | 0.00% | 5.86% | 9.20% |
| 43 | 14.98% | False | 0.00% | 0.00% | 0.00% | 0.00% |
| 44 | 54.92% | True | 0.00% | 1.19% | 3.11% | 0.01% |
| 45 | 30.47% | False | 0.00% | 0.00% | 0.00% | 0.28% |

## Primary and extended exact hitting probability

Mean across four seeds; full 124 nonrepresentative held-out barrier roots. The finite graph is solvable by exact search and remains one cyclic family. H128 is a secondary horizon, not extra training.

| Endpoint | H32 | H64 | H128 | Cap10 component entry by64 | H64 conditional P(goal given entry) |
|---|---:|---:|---:|---:|---:|
| frozen | 0.00% | 0.01% | 0.04% | 4.35% | 0.15% |
| ordinary | 0.21% | 0.30% | 0.35% | 2.09% | 14.22% |
| noise10 | 1.87% | 2.24% | 2.26% | 7.03% | 31.90% |
| noise30 | 1.72% | 2.37% | 2.57% | 7.18% | 33.05% |

## Representative banks (exact H64)

| Endpoint | Train barriers | Train controls | Train moderate | Heldout barriers | Heldout controls | Heldout moderate |
|---|---:|---:|---:|---:|---:|---:|
| frozen | 0.01% | 2.76% | 40.91% | 0.00% | 0.00% | 8.58% |
| ordinary | 2.77% | 2.77% | 44.17% | 0.00% | 0.00% | 7.70% |
| noise10 | 10.81% | 5.40% | 45.13% | 0.00% | 0.00% | 10.75% |
| noise30 | 8.68% | 12.62% | 49.63% | 0.00% | 6.25% | 10.38% |

## Training budget

| Arm | Padded primitive slots | Active decisions | Actual computational ticks forward+gradient replay | Successes | Mixed groups |
|---|---:|---:|---:|---:|---:|
| ordinary | 58,982,400 | 47,782,535 | 286,695,210 | 200,603 | 1,495 |
| noise10 | 58,982,400 | 46,614,654 | 279,687,924 | 231,603 | 2,179 |
| noise30 | 58,982,400 | 45,575,818 | 273,454,908 | 253,428 | 2,769 |

Padded compute and rollout budgets are fixed; realized active calls differ due to episode termination. Recomputing forward with exactly the generating noise before BPTT is counted (six recurrent forward ticks per active decision, three propagation steps additional). The hit11 field in the raw exact record is a nonabsorbing Markov-chain hitting probability; for barrier roots every goal path must enter length11 first, but controls could visit length11 after reaching a goal, so it is not used in the summary. Entry and goal hitting are correct absorbing recurrences.

Historical context (not a matched causal comparison): exact nonrepresentative heldout H64 mean old MLP ordinary 14.99%, uniform full revival 19.19%, adaptive full revival 25.91%. The recurrent model differs in architecture and padded RNG implementation; within-recurrent ordinary/noise causal comparison is the primary evidence.
