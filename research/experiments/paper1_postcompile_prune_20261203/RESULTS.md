# W4C — certified post-compilation pruning, two-stage variant

**Positive consequence, qualified scope.** We can certify preservation of the actual *finished* top-eight finalist identities and exact deterministic sequences (not raw-ranked finalists) for a constrained finisher that obeys immutable segment boundaries. The constraint does not preserve unrestricted global optimization. On 15 preregistered public 16/32/64-wire targets, separate precompiled outer blocks preserve aggregate quality within 0.26% of full unrestricted compile-all, while pruning 48% of logical neural calls. However, preparing every outer block costs almost all the unrestricted workload. A second-stage certificate on fixed outer chunks largely eliminates this overhead, preserving exact finished winners of that stricter interface. See [formal argument](THEOREM.md) and the separate preregistrations.

## 1. Primary archival comparison: unchanged frozen 50-frame portfolios

729/750 candidates were valid, all raw and compiled outputs independently replayed in exact GF(2). Failed proposals incur calls. Fifteen roots (6+6+3, all predetermined by archived source order). Counts are sums of each root's best gate cost, not claimed optima.

| Width | Exhaustive unrestricted | Immutable raw outer | Independently precompiled immutable outer | Total logical calls | Lazy precompiled, batch4 |
|---:|---:|---:|---:|---:|---:|
|16|406|437|411|6468|4588|
|32|1329|1419|1333|6159|2611|
|64|3690|3726|3695|3162|939|
|All|5425|5582|5439|15789|8138|

Raw immutable fails pooled quality (+2.89% ratio of sums, +6.53% average per-root relative degradation). Precompiled immutable passes (+0.258% ratio of sums, +0.693% mean per-root relative degradation; 4 shorter/3 tied/8 longer). It is possible for independent outer finishing to improve upon unrestricted deterministic finishing because the latter is heuristic, not globally optimal. Batch4 exact stopped top-eight = exhaustive constrained identities for all 15; serial calls 7605. Full known outer prep costs34.24s, original unrestricted compile all42.27s on this local run. This is why the first constrained interface alone does not establish a substantial end-to-end benefit.

Live three width64: all 24 final sequences byte-identical versus exhaustive constrained, 3162→939 logical calls, 3077→938 unique evaluated states, 150→40 queried layouts. Search-only .784→.244 seconds. Common precompiled outer preparation costs32.53s, overwhelming .54s search saving. Both arms use exactly the same known outer output; preparation charged once to each schedule, not excluded.

## 2. Second-stage lower bound on known chunks: exact *both* stages

To respond to precomputation overhead, partition known outer segments into fixed original ≤8-wire chunks; finish independently once, no cross-chunk/intersegment edits. Each chunk has exact padded-eight linear map, so its mathematical lower bound can be added to the residual bound. Best-first refine a candidate's cost by actually compiling its known chunks only if its coarse bound can still compete; reinsert it with exact known cost before querying neural residual. Stop by lower-bound/index against the eighth-best fully finished result. See theorem. All 15 roots exactly preserve eight final constrained candidate identities; all emitted circuits verified against original matrices.

| Width | Full unrestricted quality | Fixed chunk quality | Outer chunk compiler evaluations full→staged | Neural logical calls full→staged |
|---:|---:|---:|---:|---:|
|16|406|415|2872→1980|6468→4304|
|32|1329|1354|11002→4819|6159→2182|
|64|3690|3705|31572→7728|3162→855|
|All|5425|5474|45446→14527|15789→7341|

Gate passes: +0.903% total quality cost, −68.03% outer compiler evaluations and −53.50% neural calls. At width64: +0.4065% gate cost, −75.52% outer work, −72.96% neural calls. Original Python analytic prebound cost8.69s exceeded avoided compiler wall6.57s, so the archived work saving alone did not imply runtime benefit.

Packed integer transpose/interval-free GF(2) calculation then matched *every one* of all45,446 original chunk bound evaluations. The actual frozen policy live runs compare exhaustive and staged fixed-chunk schedules on the same three width64 roots, alternate order, charge all dynamic prep, bounds, compiler and verification. Exact same 24 final circuits and exact same archive queried identities. See staged_live.json.

| Live 64-wire total | Exhaustive fixed chunk | Two-stage certified |
|---|---:|---:|
|logical|3162|855|
|unique|3077|855|
|chunks|31572|7728|
|outer_candidates|150|42|
|neural_candidates|150|36|
|prep_seconds|4.759|4.188|
|outer_seconds|8.168|2.410|
|inner_seconds|0.869|0.211|
|neural_seconds|0.365|0.308|
|wall_seconds|14.169|7.119|

Measured paired warm wall-clock improvement 1.99× on this small designated panel, holding exact same constrained objective. Not a runtime claim against unrestricted best heuristic.

## Limit and strongest heuristic competitor

The old raw top-eight shortcut with full unrestricted compiler happens to achieve the same *best gate count* as compile-all on 14/15 roots (including all three64): total5427 versus unrestricted5425. It is stronger quality-wise than the new fixed-chunk constrained interface and likely cheaper. It does not guarantee preservation of exact post-compilation rankings; even here it misses two gates on FSE_LiWang16_4x4_4. Consequently the present new result is a theorem-backed exact selection/work tradeoff **within a constrained finisher**, not evidence that it beats the fastest existing approximate classical/neural portfolio in deployed runtime or quality. The new proof objective is substantive (certify finished selection), but no result on arbitrary unrestricted postcompiler finalist preservation.

CPU local Apple; no model training, GPU or cluster jobs. Actual frozen checkpoint SHA checked in live; raw archive source hashes and all result file hashes preserved. Operational live import bug failed prior to inference, fixed by explicit module name, same bound. Original archived implementation is archived separately. Restore source model and archived data per selection_applications. Run run.py, live.py (optional phase1 gate), staged.py, staged_live.py and summarize.py. Model weights not copied; all compact raw final paths retained.
