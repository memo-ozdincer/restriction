# Structured 16–256 scaling: shared evidence becomes substantially more valuable with width

**Positive scaling consequence in a new synthetic classical setting.** 100 invertible generated structured matrices (20 each width16/32/64/128/256, four data generators), 16 predetermined algebraic frames per root, 1,600 verified completed candidates. Uses classical residual elimination and original constrained fixed-chunk deterministic C++ finisher, not neural archives; no public benchmark population claim. Every output checked against original GF2 target in worker. All 400 MILPs status optimal; independent serialized trace audit preserves exact lexicographic best/top8 and verifies all loser bounds.

| Width | Raw outer requests | Distinct normalized keys | Best-candidate cost proxy: outer→shared→oracle | Top8 proxy: outer→shared→oracle |
|---:|---:|---:|---:|---:|
|16|2,161|2,049|.0985→.0799→.0714|.1621→.1456→.1395|
|32|8,471|6,306|.1293→.0755→.0613|.2386→.2125→.1891|
|64|29,647|12,018|.1421→.0942→.0648|.3065→.2743→.2526|
|128|105,280|20,857|.1889→.1272→.0836|.4165→.3787→.3459|
|256|373,718|35,082|.3657→.2269→.1354|.7064→.6293→.5513|

At 256, cache reduces unique outer evaluations by 90.61%. Shared-frequency acquisition improves best-candidate additive proxy by 38.0% over outer-first and 38.7% over residual-first. Clairvoyant exact oracle is 2.70× cheaper than outer-first / 2.73× than residual-first; after shared frequency still ~1.68× headroom. Top8 benefit smaller. Contrast with archived 15 neural roots where residual costs dominated after caching and time proxy oracle saved <15% vs strongest fixed outer-first. The scaling gate is now positive on this *new* objective/workload; it should not be extrapolated into a wall-time claim.

Costs measured in actual independent warmed per-key optimizer calls plus actual classical residual generation/compilation duration, summed after cache reuse; **not** physical online wall time of these schedules. Construction of all decomposition states is common prerequisite, not included in summed proxy; elapsed per-root data preserved. 24-worker concurrency can vary timings; no claim of speedup once preprocessing, scheduling overhead or parallel execution is charged. Offline cost oracle uses known true action outcomes only as a diagnostic, never deployable. Raw graphs include all scores/requirements/action deltas and timings; source and seed regenerate full verified circuits.

Trillium CPU3027651 def-zhijing compute, 30s allocated×192 CPUs=1.6 allocated CPU-hours, source checksums matched, results SHA matches. Pending initial job3027641 cancelled before allocation following metadata-index bug detected by static review, smoke of revised code verified one width16 root before resubmission. No external assets or GPU. Further live and hardware/Pareto work independently warranted, no blanket cull.
