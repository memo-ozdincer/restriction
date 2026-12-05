# Parallel routing / commutation results

Exact connected unlabeled graph populations inherited from previous graph census. Multi-source BFS over all n! layouts with every hardware matching as unit edge; compare each violated target pair against every geodesic first layer. All 142 graphs complete, no caps. Both permissive and strict predicates use exact same unrestricted matching-layer distance denominator.

| n | Graphs | Serial JIT positive | Permissive matching positive | Strict matching positive |
|---:|---:|---:|---:|---:|
|2|1|1|1|1|
|3|2|2|2|2|
|4|6|5|5|5|
|5|21|7|8|3|
|6|112|11|21|5|

Permissive layer predicate increases class at n5 and n6; all previously serial-positive graphs remain positive in these populations. New n5 positive is complete graph minus two edges sharing endpoint (complement P3 + two isolates). New n6 positives include six-cycle, several joins with nontrivial complement components. Strict predicate shrinks class; all new permissive-positive graphs absent under strict. n5 strict survivors star, complete, complete minus one edge. n6 strict survivors star, K3,3, K2,2,2, complete minus edge, complete. Full edge lists and exact shortest witnesses in parallel.jsonl / strict.jsonl.

**Concrete strict obstruction on C5:** graph edges03,04,12,14,23; layout [0,1,3,4,2], target gate03 at physical positions0,2. Orbit distance1, only geodesic first matching {(0,3),(1,4)}. First component resolves gate; second touches neither operand and hence violates strict predicate. Permissive layer allows it. This is a causal distinction, not approximation error.

Follow-up path/cycle panels: P5,P6,P7,P8 negative; C5,C6 positive, C7,C8 negative. [All-width deduction](THEOREMS.md) proves negative P_n>=5 and C_n>=7 without further census. C6 newly positive (720 layouts, 12 automorphisms,17 matchings, diameter3).

Targeted joins of C5 with independent-part sizes [2], [1,1] at n7 and [3], [2,1] at n8 all permissive positive (orbit diameter2). No proof of arbitrary C5 joins under permissive layers here.

## Mathematical results

[THEOREMS.md](THEOREMS.md):
- matching-layer orbit criterion for both definitions, exact as in serial case;
- complete multipartite permissive positive all widths;
- arbitrary core H plus >=|H| universal clique vertices permissive positive all widths;
- complete bipartite strict iff star or balanced sides of size<=3; K_n minus one edge strict positive all widths;
- introducing arbitrary precedence DAG or permitting all disjoint-gate commutation with same-wire-order dependencies does NOT change universal class (any chosen serial or matching predicate; gates themselves zero cost);
- free initial placement also does NOT change universal class. Constructive repeated closed-edge-walk forcing prefixes/suffixes.

No complete characterization of parallel positive graph families claimed. No full physical circuit-depth objective (gate and swap layers both charged) claim. No learned intervention or GPU. All scripts local CPU and compact outputs preserved; code parallel.py, path_cycles.py, pentagon_joins.py. Initial seed/graph input previous result.jsonl, deterministic.
