# Ordinary-policy synchronization and endpoint merging: completed

[Registered design](MERGE_PLAN.md), [source](merge_loop.py), [scheduler batch](merge_sweep.sbatch).
Trillium 2978453 completed exit0, elapsed27s, 192 CPU allocation,
40 independent one-thread workers on one def-zhijing debug node.
Scratch /scratch/memoozd/rrl/ac-merge-weight-20261130.
All ten explicit staged source/checkpoint inputs match recorded SHA
before submission, all 97 retrieved output file hashes match.
Local five-arm 2-update smoke passed (interval1 in smoke only).
Original common checkpoint snapshots contain weights only; Adam state
zeroed in all arms. No environment/reward modifications, no branch resets.
40 runs, 8 paired blocks (four shared source snapshots × two independent
continuations), total 589,824,000 padded proposals.
Every native training win independently replayed by original verifier.

## Exact standalone policy results

Mean across eight paired continuation blocks (%), H64. Isolated A/B each
only receives half the original proposals, while combined pair consumes
same budget as other arms. Train-selected picks the stronger of A/B using
only training-root score. Fixed endpoint mean uses both policies' weights,
but one model at inference. Probability/logit mixes use two model forwards
per state and do not represent standalone capability.

| Mode | Train barrier | Train control | Train moderate | Four test reps | Test control | Test moderate | 124 test-group nonreps | 263 train-group nonreps | All400 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full ordinary | 43.51 | 54.43 | 87.84 | 8.26 | 21.85 | 14.04 | 13.80 | 13.11 | 13.96 |
| Full moment reset100 | 39.67 | 59.24 | 91.10 | 6.05 | 32.53 | 13.86 | 11.12 | 10.98 | 11.62 |
| Sequential half-batch reset100 | 41.13 | 45.66 | 85.95 | 3.20 | 21.05 | 12.46 | 13.99 | 13.08 | 13.89 |
| Isolated A | 46.50 | 50.45 | 85.61 | 6.76 | 31.11 | 14.55 | 13.18 | 12.55 | 13.45 |
| Isolated B | 37.09 | 41.77 | 85.99 | 4.92 | 24.56 | 13.35 | 11.88 | 11.30 | 12.00 |
| Isolated endpoint weight mean | 34.78 | 42.44 | 84.28 | 3.47 | 24.15 | 12.95 | 11.11 | 10.67 | 11.28 |
| Isolated train-selected | 46.50 | 50.45 | 86.24 | 6.42 | 31.12 | 15.05 | 13.47 | 12.81 | 13.71 |
| Isolated probability mean* | 37.49 | 41.92 | 84.52 | 4.55 | 23.66 | 14.69 | 11.74 | 11.30 | 11.96 |
| Isolated logit mean* | 34.66 | 43.05 | 84.29 | 3.62 | 24.93 | 13.31 | 11.02 | 10.53 | 11.16 |
| Periodic mean/reset100 | 37.43 | 52.64 | 87.20 | 6.58 | 27.09 | 14.02 | 12.07 | 11.53 | 12.23 |

*Dual-model inference. All400 includes all 13 reps and 387 nonreps.
The 4 held-out simple-canonical groups remain all within a single
cyclic-conjugacy family, not mathematical-family transfer.

Periodic mean improves over reset-full but not ordinary no-reset or
sequential half-batch at equal primitive budget. Independent ordinary
lineages plus endpoint mean show no generalizable complementarity benefit.
The previously observed seed44 midpoint synergy therefore should be
interpreted as a real but highly localized phenomenon involving donors
trained on distinct experience distributions, not evidence for generic
weight averaging within standard RL.

## Paired blocks, 124 held-out-group nonreps

| Source seed | Continuation | Full | Full reset | Half serial | Isolated mean | Periodic |
|---:|---:|---:|---:|---:|---:|---:|
| 42 | 20261130 | 6.98 | 3.74 | 8.54 | 5.13 | 3.13 |
| 42 | 20261201 | 9.19 | 1.64 | 2.32 | 2.06 | 2.60 |
| 43 | 20261130 | 6.71 | 7.00 | 9.32 | 9.20 | 8.35 |
| 43 | 20261201 | 7.31 | 7.21 | 6.30 | 7.25 | 6.60 |
| 44 | 20261130 | 7.52 | 8.05 | 27.91 | 3.33 | 10.55 |
| 44 | 20261201 | 11.24 | 3.26 | 4.56 | 6.49 | 7.65 |
| 45 | 20261130 | 31.45 | 27.02 | 25.56 | 30.16 | 28.24 |
| 45 | 20261201 | 29.97 | 31.08 | 27.39 | 25.28 | 29.45 |

## Realized compute accounting

All conditions 8 ×14,745,600 =117,964,800 padded actions. Active calls
differ from padded budget because successful trajectories terminate.

| Arm | Actual primitive calls | Training wins (native-replayed) | Actual nonzero optimizer updates |
|---|---:|---:|---:|
| Full | 61,430,463 | 1,160,827 | 7,143 |
| Full reset | 61,780,043 | 1,154,113 | 7,113 |
| Half serial reset | 62,830,198 | 1,118,787 | 12,777 |
| Isolated reset | 64,443,383 | 1,101,267 | 13,189 |
| Periodic reset | 63,586,136 | 1,118,934 | 13,104 |

Fork hashes paired per source+continuation; exact root schedule by common
per-update RNG construction. Each periodic run performs 9 fixed arithmetic
synchronizations, without test-informed choices. Moment resets are explicit
and matched in primary comparison. Higher parameter-update counts in
half-batch and two-lineage conditions are accounted, not held identical;
this is a controlled padded interaction comparison, not exact FLOP parity.
No additional training launched.

Independent saved-weight audit: [merge_verify.py](merge_verify.py)
reconstructs all eight task schedule hashes, checks all40 starting
hashes and padded/active/update/reset/merge counters, reloads all56
standalone saved weight files including isolated donor/mean models, and
recomputes every root's exact probability locally. Maximum absolute
cross-platform discrepancy 7.13e-8. Additional fresh independent
native replay: 27,776 attempts, 3,451 wins (every one independently
verified by original free-word replay), 1,657,039 primitive calls,
100,239 verified successful elementary moves. [Audit](merge_verify.json).
All results and saved weights in [merge_results](merge_results/);
remote-output manifest [merge_results.sha256](merge_results.sha256),
input manifest [merge_source.sha256](merge_source.sha256), full
[scheduler log](merge_scheduler.txt), [scheduler accounting](merge_scheduler_evidence.txt).
