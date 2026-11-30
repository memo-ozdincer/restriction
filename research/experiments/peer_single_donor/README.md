# Single-donor vs pooled peer sliding control

[Registered plan](PLAN.md). Prior [three-puzzle panel](../peer_puzzles/README.md)
found pooled-peer exposure improving held-out sliding success in all four
seeds. A pooled peer bank draws from three independently trained sources,
where own bank draws from one. This follow-up tests a fixed cyclic single
donor and pooled peer against own under exactly the same three-way matched
root/depth/count support.

| Seed (donor) | Ordinary extra | Own | Single donor | Pooled peer |
|---|---:|---:|---:|---:|
| 42 (43) |21.78%|22.06%|22.21%|22.43%|
| 43 (44) |32.09%|34.56%|26.05%|31.95%|
| 44 (45) |19.63%|30.14%|20.58%|27.31%|
| 45 (42) |28.31%|28.65%|27.07%|28.31%|
| Mean |25.45%|**28.85%**|23.98%|27.50%|
| Deeper roots mean |13.62%|**16.61%**|11.08%|14.18%|

Exact finite-horizon success on original 307 held-out starting states,
including 244 deeper roots. Single donor beats own only seed42 on overall
success; pooled beats single all four seeds, but pooled beats own only
seed42. All three-way treatments use identical proposal budget and exact
same restoration depth/count schedule by seed. Results therefore do not
support a robust single-peer advantage and do not establish pooled
peer superiority under this restricted support. Pool size and source
distribution remain entangled with lineage diversity.

The important changed confound is common support. Adding single donor
to the intersection of own and pooled forces fewer sampled snapshots
and fewer root/depth strata. This changes what each learner experiences,
not merely who provided it.

| Seed | Original two-way count | Joint three-way count | Original strata | Joint strata | Matched restored episodes |
|---|---:|---:|---:|---:|---:|
|42|3046|2261|277|242|110688|
|43|3174|2348|277|223|111552|
|44|3438|2796|272|256|111392|
|45|3347|2229|283|233|110784|

The own condition itself changes from 25.74% (original two-way comparison)
to 28.85% under new jointly matched support. That prevents attributing
the changed pooled-vs-own contrast to single-donor pool size alone.
New joint matched pooled score 27.50% also differs from original 28.93%.
No claim that original peer effect is exactly explained by support;
rather it is sensitive to source-bank sampling/support choices.

## Provenance

Job 2978524, def-zhijing compute, 192 cores, 11s exit0. Reused exact
original source bank under SHA-256; source file archived at
../peer_puzzles/results/sliding.json and not duplicated here. Source
input hash matches remote staged file and result metadata. All four
common checkpoint weight+optimizer digests match prior run exactly
on Trillium. Independent local saved-policy recurrence checks passed
(<1e-5) and exact bank count/restore equality checks passed. All reward
paths independently replayed by baseline verifier during training.
Original source bank's 14,077 certificates were independently replayed
in previous experiment. Audit script recomputes joint support using
original bank and fixed cyclic derangement.

Proposal charge per learner/arm remains 7,487,488 padded continuation +
acquisition slots, of which 114,688 source acquisition slots (one
lineage; four lineages total 458,752 source slots). All source banks
were generated independently before treatment in original experiment;
new arms reuse them rather than redo collection, but charge the original
collection budget as if executed. Pooled and single arms use states
from peers' charged source banks, not a separate uncharged pool. This
is population-level accounting; a single isolated recipient obtaining
three additional donor models and banks would incur their costs.
Actual observed active transitions differ by success/early stop, logged.
Four-seed small-panel diagnostic, not generalization to a new puzzle
family. No further training launched.
