# Exact hardware graph classification and general sufficient condition

**New deductive result:** [Complete multipartite theorem](THEOREM.md): for every width and ordered gate stream, any connected complete multipartite hardware graph admits an optimal JIT route. Proof uses a minimum transposition permutation modulo within-part equivalence and splits off a cycle predecessor to make the next nonadjacent gate executable without increasing the optimum. Stars, complete bipartite and complete graphs are special cases. This extends the previous finite path result in a different direction. It is an existence theorem, not a guarantee for arbitrary greedy tie breaking.

## Exhaustive finite results

| Hardware size | Connected unlabeled graphs | Proved JIT-optimal | Exact counterexample | Unresolved |
|---:|---:|---:|---:|---:|
|2|1|1|0|0|
|3|2|2|0|0|
|4|6|5|1|0|
|5|21|7|14|0|
|6|112|10 (general theorem)|85|17|

All positive graphs through width5 are complete multipartite **except P4 and C5**. The four-vertex paw (triangle plus pendant) already fails: ordered stream (0,2),(0,1),(1,2),(0,2),(0,1) and layout [1,0,3,2], unrestricted2 versus JIT3. All gates share an operand with other gates in a way that the tested disjoint-commutation relaxation still costs2 vs3. Explicit counterexamples for cycle6 (3 vs4) and 2x3 grid (2 vs3). C5 universally positive (598 normalized suffix states). Remaining width5 graph initially capped at30k, resolved with independent Lipschitz closure at55,663 states; 2 vs3.

The full graph enumeration uses canonical edge permutations, exact integer min-plus suffix vectors and restricted graph-distance moves. The finite closure proof includes every future interaction on every normalized suffix, not just random streams. For positive cases initial layout arbitrary. The independent replay.py uses shortest path over actual layouts and precedence masks. 14 original counterexamples independently replayed; 6 retain a gap allowing all disjoint gates to commute (not all possible quantum commutations). The remaining width5 and all width6 counterexamples from extend.py are also independently replayed by solve() before being emitted. Selected K2,4 and K3,3 closure proofs independently agree (2,071 and146 states). No assertion that the 17 capped width6 graphs are negative.

**Conjecture**, not proof: connected universal JIT-optimal graphs consist exactly of complete multipartite graphs plus P4/C5. The full width≤5 population supports it; width6 found no negative evidence against it but 17 remain unresolved. This is a genuinely different question from generic optimal token swapping and fixed final placement.

## Literature and scope

[Algorithmic Theory of Qubit Routing](https://arxiv.org/abs/2305.02059) treats ordered and partially ordered routing with complexity results; [Parallel Token Swapping](https://arxiv.org/abs/2411.18581) handles fixed target permutations and parallel costs. Targeted searches did not establish an identical complete-multipartite universal JIT theorem; further theorem-level priority review needed. Exact routing restrictions remain unit swaps, fixed order, free end layout. No external priority/SOTA claim.

Sources and reproducibility: run.py, graphs.jsonl (initial full widths2–5), replay.py and replay.json, extend.py and extended.jsonl (resolved cap and selected width6), six.py and six.jsonl (all 112 connected width6). NumPy2.4.2 local Apple CPU, deterministic enumeration. All code and compact results retained; timing per graph logged. No cluster required.
