# Path cut rank lower bound

| Width | BFJ+F29 tight | Add sum of oriented cut ranks | Add per-target mandatory writes |
|---|---:|---:|---:|
|4|1,033|1,152|1,152|
|5|12,274|18,032|18,032|

Full GL4/5 path-constrained BFS, zero violations; no gain from per-target combination. Rank cost sum reduces total GL5 residual gap81,293,782→47,651,472. This is separate from the causal bound; their union was not evaluated here.

Proof: split a path at edge (i,i+1). Rank of block rows left, columns right starts zero. Row additions within left preserve rank; operations entirely outside left do not change block. Only a right-to-left gate can increase rank, by at most one. Reverse direction analogous. Each cut corresponds to one physical edge, so summing these directed rank requirements is valid. For target row i, directed incident ranks give a minimum write count; combine with one mandatory write if row changed. On paths the latter adds nothing: a changed row has an off-diagonal nonzero entry (invertibility excludes a zero row), hence at least one adjacent cut has nonzero incoming block rank. This explains the observed zero gain. Cut ranks are established techniques; no novelty claim. CPU local, 2.189s GL5 loop, source run.cpp, full counts results.jsonl.
