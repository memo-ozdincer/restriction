# Shared-evidence oracle — archived 15-root result

**Negative for large remaining time-saving headroom on the original constrained objective; positive for exact work sharing.** Reconstructed every original frame and fixed chunk, called original C++ deterministic optimizer on canonical ordered chunk inputs, checked each linear map and matched all 750 archived coarse/outer scores, checked all 729 valid final circuits. Within-root cache reduces 45,446 chunk requests to 14,520 distinct input keys (68.05% reduction; no inter-root caching). For each root and k=1,8 all online policies preserve lexicographic exhaustive finalists. All 60 MILP solves report status optimal; independent serialized audit verifies all winner completion requirements and every loser's admissible elimination or invalidity.

| k | Method | Unique chunk calls | Residual queries | Residual logical calls | Work-cost proxy s |
|---:|---|---:|---:|---:|---:|
|1|Outer-first cache|4,157|156|3,573|1.04685|
|1|Residual-first cache|1,378|229|5,179|1.31269|
|1|Shared chunk frequency|981|229|5,179|1.29452|
|1|Exact minimum work-cost oracle|761|156|3,573|.90001|
|1|Exact min action-count oracle|598|229|5,179|1.27915|
|8|Outer-first cache|7,593|331|7,341|2.17759|
|8|Residual-first cache|4,588|407|8,849|2.45838|
|8|Shared chunk frequency|3,843|407|8,849|2.42436|
|8|Exact minimum work-cost oracle|3,445|331|7,341|1.99639|
|8|Exact min action-count oracle|3,291|402|8,782|2.38115|

Cache-aware exhaustive proxy 5.00047s. Oracle vs residual-first saves 31.44% (k1),18.79% (k8), below 2×; vs strongest fixed online outer-first only 14.03%,8.32%. Therefore discovering a scheduler is not likely to yield a dramatic additional speedup on this *specific* archived constrained task under this work proxy. The oracle can minimize number of queries and obtain very different time cost: k1 action count 827 vs 4313 for outer-first (~5.2×), yet cost proxy worse than outer-first because residuals dominate after caching. This is an actual cost-accounting lesson, not a reason to retire whole hardware/Pareto/learning scheduling research.

Offline MILP: choose exact shared action subset, fix all actually best k candidates completed; for each nonwinner, require base bound + observed nonnegative per-action tightenings ≥ kth actual score (plus 1 for lower-index ties), or observed invalid residual. For each candidate repeated chunk occurrences count multiplicity; action cost paid once per key. This is an unattainable clairvoyant minimum for the registered additive evidence model. Does not prove optimality over other certificates, finisher choices, online learning or unrestricted compilation.

**Timing scope:** recorded cost of individual warmed C++ pipe call on shared local host + archived inner-time + residual logical calls weighted by old live64 neural time / calls; no live rerun of neural inference and no end-to-end wall claim; cost varies with cache/coexecution. Outer-first and residual-first are exact lower-bound best-first, with shared chunk frequency only after current candidate residual seen. No hidden outcome used by online action selection. Baseline comparison should include cache-aware batching in actual deployment. Scripts, source checksums, raw action graph and decisions retained. One JSON serializer type failure corrected before replay; no scientific design change.

Next independent discovery questions: actual 16–256+ width structured workloads, real backend Pareto, learned solver-friendly constructions and unrestricted compiler analysis are open. Do not claim new scheduling superiority based on oracle alone.
