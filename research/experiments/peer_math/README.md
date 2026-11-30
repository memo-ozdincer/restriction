# Complementary peer state exposure in reversible transformations

## Design

See pretraining [PLAN.md](PLAN.md). Two new finite native environments:
all invertible 4-bit linear maps (GL4, 20,160 states, 12 row-XOR CNOT
generators); all reversible 3-bit truth-table permutations (perm3,
40,320 states, 3 NOT + 6 CNOT + 3 Toffoli). Transform each presented
starting map to identity. Both use horizon24, raw state MLP, binary
terminal reward, no process reward or solution supplied. Exact BFS
stratifies difficulty and makes graph-wide evaluation possible; no
distance in policy input or reward. Forty-eight train roots and
forty-eight heldout representatives per domain, disjoint by simultaneous
wire relabeling canonical orbit. This is a distinct family of input
transformations within a fixed native graph, not generalization to
larger wire counts or disjoint mathematical equivalence classes.

Four seeds42--45; same common ordinary600 updates per seed, then
900 post-fork updates. Compare own vs peer verified successful native
snapshot banks matched root/depth/count; four peers independently
generate source policies, own vs union of other three. Exactly one
positive-depth nonfinal state per verified source success; source
prefix/suffix not shown to learner, only native state with remaining
horizon. Half groups restore in reset phase. Matched own/peer state
banks have different unique state diversity despite same cardinality
(counting multiplicity) and root/depth distribution. No heldout roots
are used for source generation. Ordinary has 48 additional training
updates compensating per-member source collection. Fixed switch at
post-fork update600 then ordinary300; both own and peer have persistent
and switch arms. All arms evaluated at switch/final, with shared
initial fork and deterministic task schedules.

## Result: ordinary already nearly solves these environments

All seed/arm panels completed on Trillium job 2978519, def-zhijing
compute, tri0027, 192 allocated cores with 20 workers per domain,
elapsed61s, exit0. Forty trained continuations and eight source
lineages. Original objective exact unassisted probability at H24:

| Domain | Arm | Hard sampled wins /24576 | Hard exact % | At switch exact % |
|---|---|---:|---:|---:|
| GL4 | Ordinary |24401|99.245|98.993|
| GL4 | Own |24428|99.396|99.198|
| GL4 | Peer |24284|98.842|98.970|
| GL4 | Own→ordinary |24360|99.120|99.198|
| GL4 | Peer→ordinary |24371|99.191|98.970|
| Perm3 | Ordinary |24482|99.583|99.625|
| Perm3 | Own |24521|99.763|99.744|
| Perm3 | Peer |24513|99.776|99.784|
| Perm3 | Own→ordinary |24511|99.687|99.744|
| Perm3 | Peer→ordinary |24531|99.766|99.784|

Moderate roots essentially all solved (GL4 24576/24576 for every arm;
perm3 24570--24576/24576). The full nontraining-orbit graph is also near
ceiling: GL4 at d8 ordinary98.789%, peer98.097%, peer→ordinary98.332%;
six d9 states ordinary92.978%, peer91.730%, peer→ordinary91.606%.
Perm3 d8 (577 states) ordinary99.727%, peer99.829%, peer→ordinary99.857%.
No meaningful gain on original reward; ordinary already achieves strong
generalization. This does not falsify peer exposure in harder domains.

## Frozen short-horizon efficiency diagnostic

After the terminal success ceiling was observed, registered
[SHORT_HORIZON_AUDIT.md](SHORT_HORIZON_AUDIT.md). No further training.
Exact probability of completion by native shortest distance d plus
slack, evaluated with original saved policies. The training objective
did not reward minimum length; this examines emergent efficiency,
not a new measure of original task correctness.

| Domain | Arm | At d | At d+2 | At d+4 | At d+8 | Mean truncated time |
|---|---|---:|---:|---:|---:|---:|
| GL4 | Ordinary |6.67%|36.14%|62.37%|90.39%|11.18|
| GL4 | Own |7.02%|36.83%|63.53%|91.37%|11.03|
| GL4 | Peer |7.07%|36.32%|63.53%|90.62%|11.15|
| GL4 | Own→ordinary |7.32%|36.75%|63.33%|90.75%|11.08|
| GL4 | Peer→ordinary |7.17%|35.74%|63.14%|90.57%|11.16|
| Perm3 | Ordinary |2.37%|23.37%|51.45%|84.01%|11.13|
| Perm3 | Own |3.15%|23.64%|52.66%|85.60%|10.98|
| Perm3 | Peer |2.82%|26.38%|53.79%|86.54%|10.83|
| Perm3 | Own→ordinary |2.99%|23.56%|52.48%|85.67%|11.00|
| Perm3 | Peer→ordinary |2.84%|25.28%|53.21%|86.69%|10.87|

Perm3 peer improves d+2 by 3.01 percentage points vs ordinary and
2.74 vs own. Per seed relative to ordinary: 37.7 vs38.0, 42.8 vs35.6,
10.5 vs5.5, 14.6 vs14.4%. Positive 3/4 but modest absolute mean,
and no clear improvement from specialization. GL4 no material
efficiency improvement beyond own-bank control. No new training
on these near-ceiling tasks; prefer environments with meaningful
residual terminal reward headroom.

## Matching and accounting

Both environments have near-perfect source competence: 49,140/49,152
and 49,148/49,152 successful source episodes. All restored eligible
groups have support. Per seed persistent matched own/peer restores
exactly115,200 episodes, switch variants76,800; root/depth histograms
and total restored prefix moves identical. Mean post-fork active
primitive calls excluding source acquisition:

| Domain | Ordinary | Own | Peer | Own→ordinary | Peer→ordinary |
|---|---:|---:|---:|---:|---:|
| GL4 |1,789,854|1,206,309|1,221,633|1,363,811|1,381,066|
| Perm3 |1,937,798|1,320,198|1,360,959|1,488,827|1,521,735|

Padded total per seed is 948*256*24=5,824,512 across arms including
source generation; active calls differ because terminal stops and
residual horizons. Source bank recorded actual active and replay moves
per root in source.json; collection charged per lineage and reused
across population, not charged every receiver for all donor policies.
Own-bank and peer-bank unique counts differ even after matching total
row/depth counts (e.g. GL4 seed42 sum of per-root/depth unique counts
3039 vs3762, shared804); this is a complementary experience effect,
not enough to yield terminal improvement in these simple tasks.

Natural trajectory overlap: although no heldout roots are used as
source collection starts, independent source-success trace audit finds
GL4 15--17/48 heldout roots and 38--45/48 heldout canonical orbits
visited via successful source trajectories; perm3 7--10/48 and
15--24/48 respectively. Full ordinary training trajectory overlap
not persisted. Thus disjoint start-orbit sets do not imply every
intermediate state is unseen; no claim of such independence.

## Verification and provenance

- 158 submitted output hashes validated. Source snapshot hashes and
  original source commit/dirty state in sources.sha256, source_commit.txt,
  source_dirty.txt; scheduler details/log in scheduler_evidence.txt and
  scheduler_log.txt. Remote directory
  /scratch/memoozd/rrl/peer-math-20261201-v1.
- Independent scalar replay all 98,288 source certificates and 8,242
  saved evaluation examples; online independent scalar replay for
  all training/evaluation positive episodes. Graph tests on both
  finite transition tables, involution, independent scalar operation,
  exact BFS shortest paths. Full exact probability vectors for every
  switch/final policy recomputed in independent float64 recurrence
  on Mac; max abs delta 8.1e-7 (GL4),5.1e-7 (perm3).
- Audit checkpoint filename collision: the persistent own/peer
  switch-time names overlap the own-switch/peer-switch final names.
  Final specialized checkpoints were retained; equivalent stage
  checkpoints also exist as own-switch-switch and peer-switch-switch.
  Their preceding optimizer-aware digests match across persistent and
  specialized arms. Independent audit selects these aliases to validate
  all 80 computed switch/final DP vectors. Source and artifacts kept
  unchanged; no training rerun or metric reconstruction needed.
- [audit.py](audit.py), [audit.txt](audit.txt), [short_audit.py](short_audit.py),
  [short_audit.txt](short_audit.txt), results/audit_summary.json and
  results/short_audit.json contain audit and reductions. No extra
  seeds or training after this diagnostic.

Publication inventory: raw source JSON is retained locally/on Trillium
and losslessly archived as results/*-source.json.gz (decompress to the
original name before audit). The 40 redundant full exact-vector NPZ
files (15.5MB total) remain local/on Trillium and are excluded from
Git to avoid bulk duplication; saved weights and independent audit
code reconstruct the same numerical recurrence. All original raw
hashes, lengths and remote paths are in bulk_inventory.json and
results.sha256. To reproduce strict comparison against the archived
vectors, retrieve those NPZ files from the original remote path.
