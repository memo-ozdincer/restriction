# Causal/topology endpoint obligation relaxation

No AI; exact BFS over all invertible matrices at width4 and5 on complete graph, path, cycle. Gate unit cost, both directions allowed, no ancillas. See PLAN.md, bound.hpp, census.cpp. All six enumerations complete without violations.

| Width/topology | States | Existing BFJ+F29 tight | Add inverse/transpose inverse | Add causal directional | Add causal full orbit |
|---|---:|---:|---:|---:|---:|
|4 complete|20,160|15,844|15,844|15,877|15,901|
|4 path|20,160|1,033|1,033|1,166|1,299|
|4 cycle|20,160|4,765|4,765|5,561|6,289|
|5 complete|9,999,360|3,300,218|3,300,218|3,303,923|3,307,343|
|5 path|9,999,360|12,274|12,274|13,427|14,576|
|5 cycle|9,999,360|65,773|65,773|73,688|81,063|

The inverse symmetry gives **zero** gain on these exhaustive populations for the existing combined comparator. New bound strictly strengthens 7,665 GL5 complete matrices (+7,125 exact optima); path2,849,119 (+2,302 exact); cycle2,102,420 (+15,290 exact). This is an admissible but expensive capped relaxation (GL5 complete53.357s vs prior census2s local, different host; not a matched timing comparison). No solver speed claim.

## Proof

Let r count changed rows. Every changed row has a mandatory final write. A route costing r+k has k extra writes. Let B be the set of rows receiving extra writes. Each changed row in B requires ≥1 extra, each unchanged row in B ≥2 (if once written it cannot end at its initial row because all controls are nonzero). For each changed row outside B, the single write needs the exact control v_i=e_i XOR M_i. Consider the real order of these single writes. At its turn, any neighbor outside B has its known initial or final row according to that order. Relax all rows in B by making either endpoint available at every time. If no such endpoint offers v_i, the actual circuit must use a B neighbor with an intermediate, nonendpoint value. Such a value must be produced by an extra write, because the mandatory final write produces the final row. At most k distinct demanded temporary values can be produced. The relaxation enumerates all B satisfying the extra count, all single-write orders and counts distinct required temporaries; if none feasible, r+k impossible. Cap3 means only k=0,1,2 are excluded; returns r+3 on failure. It does not assume all demanded values can actually be produced. Symmetric topology makes reversal/inverse and transpose valid cost symmetries. Thus max of four transforms is admissible.

## Reproduction

Local Apple CPU C++17 -O3 width4; cluster def-zhijing debug job3025357 on tri0004, elapsed1m, width5 three independent processes. Source path and checksums in slurm log; raw JSONL include exact counts, residual sums, witness matrices, timing. Baseline source headers are unchanged. Reproduce with `c++ -O3 -std=c++17 census.cpp -o census; ./census 5 0` (graph0 complete,1 path,2 cycle). No GPU. Literature priority for this specific relaxation not established.
