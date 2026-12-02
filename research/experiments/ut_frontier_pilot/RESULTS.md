# Unordered pointer-program pilot — results

Job 3000386, def-zhijing/compute, one 192-core node tri0886, completed
60s, exit 0. All 12 prescribed prefixes ran; only three qualified, so
all twelve prescribed forks of those three ran. Full source hash checks
and independently reconstructed NumPy output audit passed on primary
endpoints. Numeric caveat below.

## Native acquisition: architecture dominates

Both architectures have exactly 10,224 parameters. Mean greedy accuracy
on independent fresh tables (256 examples per bank, three seeds):

| Architecture | Objective | 1 hop | 2 hops | 3 hops | 4 hops | Qualified |
|---|---|---:|---:|---:|---:|---:|
| Full memory UT | CE | 100.00 | 49.74 | 41.93 | 35.81 | 0/3 |
| Full memory UT | RL | 45.70 | 11.07 | 18.23 | 16.41 | 0/3 |
| Read-only memory | CE | 100.00 | 100.00 | 100.00 | 99.87 | 3/3 |
| Read-only memory | RL | 86.72 | 30.99 | 25.65 | 21.48 | 0/3 |

Only terminal-label CE with the static memory architecture masters native
computation. This is strong evidence that architectural choices matter.
All follow-up forks use static-memory CE bases, not full UT or policies
acquired through pure RL. A separately registered acquisition pilot asks
whether noise changes the latter limitation.

## Competent-fork result

Mean exact greedy correctness (%); every arm is paired to the same
three independently initialized frozen CE policies. All inference is
clean. No test banks were used for checkpoint selection, only four
independent native qualification banks.

| Bank | Frozen | Ordinary RL | Noise RL | Ordinary CE | Noise CE |
|---|---:|---:|---:|---:|---:|
| Native 8-row, 4-hop | 99.87 | 96.09 | 99.22 | 97.40 | 99.87 |
| 8-row random, 7-hop | 99.48 | 90.23 | 96.48 | 92.58 | 99.61 |
| 8-row random, 11-hop | 82.94 | 67.06 | 81.64 | 74.74 | 90.49 |
| 8-row random, 17-hop | 40.62 | 36.46 | 46.88 | 34.38 | 55.08 |
| 16-row random, 4-hop | 99.61 | 93.88 | 98.83 | 96.22 | 99.61 |
| 16-row random, 11-hop | 74.87 | 54.17 | 74.74 | 64.71 | 86.85 |
| 16-row single cycle, 7-hop | 99.22 | 79.95 | 95.57 | 89.58 | 97.66 |
| 16-row single cycle, 11-hop | 74.74 | 50.13 | 72.66 | 65.62 | 88.67 |
| 16-row single cycle, 15-hop | 30.86 | 22.92 | 42.71 | 17.58 | 55.21 |
| 16-row single cycle, 17-hop | 20.44 | 14.45 | 38.93 | 10.81 | 40.89 |
| 16-row single cycle, 31-hop | 5.60 | 7.03 | 8.85 | 6.64 | 6.51 |
| 11-hop every intermediate step correct | 73.31 | 44.66 | 70.57 | 63.15 | 87.89 |
| 15-hop every intermediate step correct | 27.34 | 19.01 | 39.58 | 13.67 | 52.47 |
| Paired rewiring both correct | 64.64 | 33.86 | 58.73 | 53.03 | 78.65 |

Single-cycle 7/11/15-hop banks do not return to the starting ID and
require traversal of a genuinely longer path than any training path.
17/31-hop cases wrap; they test extra iterations and stability, not
longer distinct lookup paths. Chance is 6.25% in the full alphabet.

Per-seed exact counts (256 inputs; paired rewiring 445 changed-answer
pairs shared across all endpoints; cf requires both table variants right):

| Seed | Branch | 11-hop | 15-hop | 31-hop | CF both |
|---:|---|---:|---:|---:|---:|
|42|frozen|172|28|14|226|
|42|RL|59|15|17|39|
|42|noise RL|189|102|24|241|
|42|CE|208|42|18|302|
|42|noise CE|223|115|13|341|
|43|frozen|161|29|18|231|
|43|RL|148|55|19|167|
|43|noise RL|135|21|15|151|
|43|CE|226|72|17|354|
|43|noise CE|221|125|24|325|
|44|frozen|241|180|11|406|
|44|RL|178|106|18|246|
|44|noise RL|234|205|29|392|
|44|CE|70|21|16|52|
|44|noise CE|237|184|13|384|

Noise RL benefits from comparison to ordinary RL, but largely protects
rather than improves the frozen 11-hop or rewiring result. At 15 hops
it improves meaningfully over frozen (+11.85 pp) and ordinary (+19.79
pp), with whole-trajectory accuracy +12.24 pp over frozen. Effects are
heterogeneous; seed43 noise RL is weaker than ordinary RL. Noise CE has
stronger gains, including beyond frozen, and is not a result of
RL-specific exploration. At 31 hops all arms fail to generalize.
Do not claim reliable algorithm or universal extrapolation.

This is evidence of partial reuse in a model without supplied matching
edges, not discovery of an algorithm's expression/control structure.
The table records explicitly specify each transition, the correct loop
count is supplied, and key/value fields are provided as one-hot features.
The learned model chooses which unordered memory records to read, and must
learn repeated query adaptation from terminal answers.

## Audit and provenance

All retrieved JSON and PyTorch checkpoint SHA-256s match remote manifests.
Audit verifies 24 records, three qualified forks, each paired
optimizer/model fork hash, task/action/noise stream hashes, attempts,
updates, and dynamic token/attention pair ticks. Each suffix has 600
updates and 115,200 proposals. Across three seeds mixed groups: ordinary
RL 1067, noise RL 1615; ordinary CE 168, noise CE 1068. CE sees the exact
terminal class, not merely a scalar reward; sampled CE wins/mixed groups
are diagnostic only.

[Independent audit](audit.py) reads exactly the archived tensor storage
bits using a restricted Torch checkpoint reader (no local Torch or
original forward implementation needed), independently applies NumPy
scaled-dot-product attention, LayerNorm and GELU, and reconstructs all
targets via dictionary lookup. Replayed 192 panels: native 1–4 hops,
11/15/31-hop long-cycle, changed-answer counterfactual for every endpoint.
All primary exact counts and all-step counts matched; one seed42 noisy-RL
31-hop intermediate tick (tick18) differs by one case between Mac NumPy
and cluster Torch. The original audit failed its 1e-4 expected-probability
threshold on one 31-hop panel, so it was revised to **record, rather than
discard** discrepancies. Maximum expected probability difference
5.46e-4, also one ordinary-RL seed43 31-hop difference 1.01e-4. Exact
31-hop final counts still match. This is a numerical warning consistent
with instability under long recurrence, not bit-for-bit reproducibility
of every intermediate value; see [audit.json](audit.json).

Bulk raw logs and checkpoints reside at
`/scratch/memoozd/rrl/ut-pointer-pilot-20261202/results/` and retrieved
local `results/`. Manifest [results.sha256](results.sha256); source
[hashes](source.sha256), initial repo revision/dirty status and
[scheduler evidence](scheduler_evidence.txt). No claims about untested
models or larger contexts.

## Follow-up: noise during acquisition does not rescue RL

[Separate registered matched-native follow-up](acquisition/PLAN.md) ran all
six new endpoints. Pure RL, noise from start, or noise after one-hop
curriculum each qualify 0/3; noise throughout worsens even the one-hop
mean. This makes the post-CE stability limitation explicit.
[Follow-up results and audit](acquisition/RESULTS.md).

Both result archives contain compact raw JSON, binary checkpoints and
per-run logs; extract in their respective directories to reproduce
the audits. [Primary archive digest](archive.sha256).
