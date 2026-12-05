# Live shared evidence: preparation dominates
Job 3027673, Trillium CPU node tri0926, def-zhijing, 25 seconds allocated; 16 fresh synthetic roots, 8 per width. All four arms preserve exact candidate identity, length and gate sequence on 16/16 roots. Independent reversed gate replay confirms 64/64 returned circuits. Each arm includes fresh preparation; compiler process warmed; eight concurrent roots, randomized arm order. Sum of per-root wall durations (not node makespan):

| Width | Cached exhaustive | Outer-first | Residual-first | Shared-frequency |
|---|---:|---:|---:|---:|
|128|2.567s|2.185s|2.191s|2.173s|
|256|9.239s|7.588s|7.730s|7.743s|

At 256 shared-frequency reduces chunk calls 5298→3562 and compiler-query seconds .1465→.1087 relative to outer-first, but preparation consumes 7.32s in each arm (95%+ of wall), so no end-to-end advantage over outer-first. At 128 query seconds .0849→.0604, wall practically tied. This rejects the inference that the prior additive proxy saving automatically turns into a wall-speed gain. Exact constrained candidate objective only. Future discriminating test: whether evidence construction itself can be avoided or reused across frames, without changing the objective. No need for more timing replication of this implementation.
