# Snapshot-reuse causal research panel

Registered after the exceptional seed42 observation, before cluster training.
See [mechanism and hypotheses](../../SNAPSHOT_REUSE_MECHANISM_2026-11-30.md).
The panel includes 71 assignment-localization/trajectory runs, 16 symbolic
Boolean transfer runs, and 24 optimizer-retention continuations (four
reconstructed common roots). Frozen spatial probes separately completed.
These tests aim to distinguish correlated estimator variation, latent
algorithm formation, cross-domain transfer, and optimizer fragility.
Not simply more seeds; seed offsets alter donor assignments only, and
same/permutation/root/late/all-shared comparisons identify causal factors.
All native terminal verification and paired accounting preserved.

First submission attempt was rejected by the site wrapper (exit 64): a
concurrent research job 2978499 was already running in debug. No snapshot
job was created; do not cancel or alter the concurrent job. Wait for the
existing slot, then submit the already-checksummed isolated snapshot.

Before submission, added 16 native push-Sokoban transfer runs (first-push
reuse only; later decisions independent noise) to the same node. Total
127 training trajectories including 24 continuation forks. The initial
remote source directory was unlaunched and is updated with the new checksum
manifest before submission; original scripts remain pinned in Git.

## Submission

Job 2978501 submitted after prior debug slot cleared. def-zhijing/debug,
192 requested CPU cores, 40min limit. Source snapshot eb1829f (all 30
staged files verified by SHA256); original staging path remains
/scratch/memoozd/rrl/snapshot-research-20261130-cd09479. 20 tests passed
locally (7 reproduction, 6 Boolean, 3 retention, 4 native Sokoban).

## Completed panel

Job 2978501 completed exit 0 in 2m11s, node tri0144, 192 CPUs. All 127
run records retrieved, source result digests verified. Original 12
historical fixed/independent/same runs reproduced bitwise in weights,
historical evaluations, common-fork hash, switch hash and board stream.
All local/remote tests passed. Boolean 480, Sokoban 256 and exact
retention 96 independent replay panels matched sampled counts.

### Reproduction and gradient mechanism

See [full analysis](../internal_snapshot_reproduction/RESULTS.md) and
compact run/checkpoint table. Primary native longer/deeper exact
success (%) and clean fresh long18, eight paired seeds:

| Arm | Native longer6 | Native deeper6 | Fresh long18 | Fresh long18, new seeds only |
|---|---:|---:|---:|---:|
| Fixed | 81.76 | 91.30 | 40.23 | 44.77 |
| Independent noise | 86.68 | 91.04 | 47.22 | 55.21 |
| Permuted unique donors | 86.21 | 90.00 | 54.39 | 55.66 |
| Same-observation reuse | 84.75 | 89.34 | 55.99 | 53.36 |
| Root-only reuse | 88.35 | 93.06 | 51.27 | 50.16 |
| Late-only reuse | 87.46 | 91.77 | 52.84 | 53.29 |
| Maximal sharing | 84.11 | 88.36 | 52.61 | 55.50 |

The exceptional historical seed reproduced, but no same-reuse advantage
on new paired seeds. Independent seed42 reaches 99.5% long18 at update550,
loses to 24.4% final. Independent seed47 fresh final95.3%. All six noisy
arms have transient strong policies, always initializations42/47;
no fixed arm reaches 90% on capture bank. Fifteen donor-selection
offset variants at seed42 all have >=90% historical sampled checkpoint
but very different final outcomes, including near-perfect permutation
(no reuse). Offsets are not independent policy initializations.
Root-only modest native advantage (6/8 paired against independent on
both longer/deeper). Frozen Monte Carlo estimator audit: same reuse
covariance trace relative independent ranges 1.02–1.42 (7 panels);
no systematic reduction. Noisy mean difference within 1.6 vector
standard errors, consistent with conditional equality proof; not a
formal equivalence test. Noise itself restores nonzero gradient at
saturated fixed600 (noise-free zero120/128, noisy nonzero128/128).

### Exact continuation and fragility

All four historical same-reuse roots reproduced exactly (zero max
weight difference, integer wins and board hashes match).
Seed42 original fresh long18 ~99.9%. Six 200-update matched continuations
from exact reconstructed Adam/RNG state:

| Mode | step20 | step50 | step200 |
|---|---:|---:|---:|
| Same retain | 25.0 | 96.4 | 96.3 |
| Fixed retain | 25.0 | 49.5 | 80.8 |
| Same reset | 59.1 | 50.0 | 100.0 |
| Fixed reset | 25.0 | 25.0 | 49.8 |
| Fixed skip zero | 24.2 | 25.0 | 60.8 |
| Fixed momentum only | 69.2 | 48.8 | 48.6 |

Native six-tick competence essentially unchanged. Momentum-only movement
does not use any new reward gradient; it alone substantially changes
extrapolation. Skipping all-zero updates does not prevent later losses.
Continued same-reuse can recover long18 score but does not recover
the unique portable-mark signature. See separate frozen retention
diagnostics and strict per-update transition replay.

### Cross-domain transfer

Boolean expression trees: fixed/independent/same/switch native exact
82.81/82.53/82.44/82.77%; deeper12 69.30/67.30/67.93/69.12%;
skew18 79.08/75.76/79.87/79.86%. No broadly superior computation.
All arms share per-seed failure to learn primitive XOR (OR-like or
constant-zero), and mixed expressions admit short-circuit shortcuts.
Native push-Sokoban first-decision reuse (independent noise thereafter):
long two-box native6 fixed846/1024, independent867, same894,
switch843; fresh independent banks fixed874, independent862, same895,
switch864. Small positive generalization effect specific to two-box
puzzles, not exceptional computational extrapolation. Extra ticks
typically harm every arm. See the respective transfer README/replay
artifacts for caveats.

### Artifact inventory

Full 71 training records with 1,491 parameter/optimizer/RNG captures
(60 MB expanded, 19 MB gzip archive) remain local at
results/internal_snapshot_reproduction/training_results.tar.gz and
results/internal_snapshot_reproduction/results/, and remote at the
submitted workdir. Not pushed as bulk data per user preference.
Tracked archive SHA256 and original per-file SHA256 manifest, compact
summary, final weights (gzip), frozen gradient audit, and selected
exact transition fixtures allow verification. The original archive was
taken before gradient audit completion; that separate JSON is tracked
with its original checksum. Boolean/Sokoban/retention compact raw
records and logs are tracked. Large timeline JSON stored losslessly
compressed (timeline.json.gz; decompress to reproduce downstream
scripts). No model/dataset/credential artifacts outside scope staged.
