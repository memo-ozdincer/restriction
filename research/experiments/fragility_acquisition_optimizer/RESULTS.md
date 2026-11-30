# Dense acquisition: transient discovery is not exclusive to noise or Adam momentum

Job 2981114 completed 2026-11-30 in 42 seconds on tri0008, 192 CPU cores,
def-zhijing/debug, all 24 continuations and remote audit passed. Reconstructed
ordinary100 forks, original Adam endpoints exactly identical to archived
weights (all four clean and all four noise max weight discrepancy 0).
No checkpoint selected for additional training.

## Factorial result

The 32-board dense long32 diagnostic was evaluated after every update.
Entry threshold ≥.90, loss threshold <.80 (hysteresis). Rows contain four
paired seeds; high-state counts not independent samples because one policy
can cross many times.

| Mode / optimizer | Peak by seed42/43/44/45 (%) | Final by seed (%) | Entries / losses total |
|---|---|---|---:|
| Clean / Adam | 91.6 / 48.6 / 49.2 / 45.1 | 25.0 / 35.9 / 47.1 / 39.3 | 1 / 1 |
| Clean / current-only | 92.4 / 48.7 / 48.3 / 44.3 | 50.0 / 44.1 / 25.0 / 40.7 | 1 / 1 |
| Clean / skipzero | 50.5 / 47.5 / 48.2 / 40.8 | 41.5 / 35.9 / 41.9 / 37.9 | 0 / 0 |
| Noise / Adam | 99.9 / 52.6 / 83.5 / 48.1 | 98.3 / 50.3 / 50.0 / 42.1 | 29 / 28 |
| Noise / current-only | 99.9 / 93.2 / 70.4 / 48.7 | 25.0 / 38.5 / 58.0 / 46.7 | 22 / 22 |
| Noise / skipzero | 99.9 / 54.7 / 66.1 / 48.4 | 68.3 / 49.8 / 44.4 / 41.9 | 15 / 15 |

Noise arms have more transitions in these seeds, but high transient
computational states are also discovered by ordinary exploration. Removing
all zero-gradient parameter motion does NOT prevent acquisition or
destruction; it can also reduce discovery frequency, depending on optimizer.
Only original noisy Adam seed42 ends above .90 among these runs. The two
noise/current-only successes involve two seeds rather than recurring events
in a single seed; not proof of a general optimizer effect.

## Independent fresh confirmation around first entry and loss

Exact mean success, long32 separate 128-board evaluator:

| Run | First entry update / confirmation | First loss update / confirmation | Final |
|---|---:|---:|---:|
| Clean Adam42 | 541 / 87.5% | 542 / 49.9% | 25.0% |
| Clean current42 | 320 / 87.7% | 323 / 66.5% | 50.0% |
| Noise Adam42 | 145 / 90.4% | 146 / 64.8% | 98.0% |
| Noise current42 | 131 / 88.5% | 132 / 25.0% | 25.0% |
| Noise skipzero42 | 145 / 90.4% | 146 / 64.8% | 65.6% |
| Noise current43 | 589 / 91.9% | 593 / 49.7% | 37.1% |

The first clean threshold crossings are confirmed substantial gains,
though not literally ≥90% on the independently sampled bank. This is
evaluation conditional on diagnostic state selection, not independent training
or proof of true performance crossing a deterministic universal threshold.
Noise current42 reached 99.9% on fresh long32 at scheduled update300 but
ended at 25.0%; noise skipzero42 scored 99.7% then 99.9% at scheduled
updates200/300 and ended 65.6%. Native accuracy remains high. The first high
period in clean Adam42 lasts one step, in clean current42 three steps.

## Which transitions had a new gradient?

The six event-bearing NPZ traces independently reconstruct gradient classes
using exact Adam moment recurrence (with matching aggregate zero/nonzero
counts). Zero gradient implies m_new=.9*m_prev and v_new=.999*v_prev for
ordinary Adam; β1=0 stores the current clipped gradient. Skipzero changes
the effective step counter only for actual optimizer steps. All retrieved
NPZ hashes match the original records.

- Noise Adam42: 18/29 entries and 16/28 losses occur on exact-zero-gradient
  optimizer updates. The inherited momentum can CREATE as well as erase
  useful long-horizon computational states.
- Clean Adam42: entry on nonzero gradient; sole loss on zero-gradient
  optimizer update (L2 motion .00676).
- Every high/low transition for current-only and skipzero is a nonzero
  gradient event; these arms have exactly zero parameter motion during
  zero-gradient steps.

A simple momentum skip rule does not solve fragility. The rare loss events
in current-only are much sharper at onset (e.g. seed42 first loss L2 move
.07065), so this is not an equal-step-size optimizer causal contrast.

## Artifacts / verification

Original directory:
`/scratch/memoozd/rrl/fragility-acquisition-20261130-41b5081/results`
(43 MB: 24 full JSON, 24 compressed NPZ trajectories, summary). All remote
files verified against original results.sha256 (checksum_verification.txt).
Full JSON and the six event-bearing NPZ are also in untracked local temporary
directory `/tmp/fragility-acquisition-2981114/results`; all JSON checked
against original sha256 (local_json_verification.txt). The other 18 NPZ
remain remote. Temporary copies are not persistent backup. Do not commit
full dense RNG arrays or NPZ. Compact tracked records: summary.json,
compact_curves.json (every step's diagnostic + reduced history, fresh
confirmations, counts/hashes), event_updates.json (classified entry/loss
updates), compact_analysis.py (reproducible derivation), logs/checksums and
scheduler record. Original remote self-audit independently replayed selected
weights and checked paired task, compute, fork and optimizer invariants.
No additional training.
