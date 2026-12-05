# Huginn 3.5B native factual revision qualified: 24/24 late edits recover
Actual released checkpoint bb6621b65e90b6a4b9b29ef88dc83866d450470c (all files authenticated under sibling first assay); stock native final logits bit-identical to one-step API (max0). First cluster allocation1488876 cancelled by UID0 before script started; identical operational retry1488882 COMPLETE, H100 65s, model run38.02s. 24 changed directions, 12 reciprocal pairs across 10 capital and14 chemical-symbol prompts. All 24 changed original and edited exact full-vocab native next-token at age8,32,64 (edited cold at64), no outcome selection. 12 unchanged discourse edits weak original competence (2/12 at ages32/64, edited12/12), so report only qualified controls. These are native factual completion examples, not advanced reasoning or post-sampled-output generation.

## Changed-input success by additional native recurrence steps from old age64
| Method | tick1 | tick4 | tick8 | tick16 | tick32 | tick64 |
|---|---:|---:|---:|---:|---:|---:|
| Cold edited |0|19|24|24|24|24|
| Warm new recall |11|24|24|24|24|24|
| Coordinate corrected warm |10|24|24|24|24|24|
| Warm with 2× recall delta first8 |23|24|23|24|24|24|
| Warm with 4× recall delta first8 |19|18|19|24|24|24|
| Wrong-sign delta first8 |0|0|0|24|24|24|
| Keep old recall |0|0|0|0|0|0|

The same exact count rows apply at age32; age8 warm tick1=13 and coordinate=13, 2×23,4×18. All 24 changed inputs revise; native warm improves early latency relative to cold, even without explicit coordinate correction. 2× improves immediate answer count (11→23 at age64), but has one later regression at tick8 and does not improve persistent final correctness. 4× worse mid-course. Strong recall provides native re-entry even after64 iterations; no late hysteresis in these qualified factual tasks. All arms preserve both qualified unchanged controls at age32/64, but low control qualification prevents broad preservation claims. The 24 directional observations are 12 reciprocal pairs, not independent 24 facts. Exact next-token semantics, not whole text/PPL. No broad cross-model hysteresis or universal gain claim.

The previous reasoning challenge was native-unqualified; this factual fallback is a valid narrow positive scale witness, not evidence about advanced mathematical reasoning. Continue substantive constraint-revision test on released native TRM rather than more prompt variants.
