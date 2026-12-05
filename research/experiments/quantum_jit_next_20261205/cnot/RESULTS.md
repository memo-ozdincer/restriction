# CNOT proper-subspace restriction and global coherence obstruction

## Exact structural witness

For fixed-label, all-to-all, ancilla-free unit-CNOT synthesis, let d(M) be exact CNOT count. For an input subspace H of F2^n, define b_H(M) = min{d(N): N invertible, N restricted to H equals M restricted to H}.
Every circuit implements all such restrictions, hence max over H is admissible. Every proper subspace lies in a hyperplane; so the maximum over hyperplanes equals the maximum over all proper subspaces. Applying the same to M^T is valid because transposing and reversing a CNOT sequence preserves gate count.

**There exists a 5-wire matrix with d(M)=10 but b_H(M)≤8 and b_H(M^T)≤8 for every proper subspace H.** Rows (bit i is input i): [2,21,12,15,6], integer bit-packed 6795938. The exact 10-gate path is in witness.jsonl. Independent meet-in-middle no-≤9 certificate: identity radius4 ball22,531 states, target radius5 ball140,391, intersection empty. For all31 hyperplane normals, in each orientation, explicitly exhibit a completion and a path of≤8 gates. Independent Python replay checks all 62 paths and verifies equality on every vector of the respective hyperplanes. Thus even all proper-subspace exact costs lose global information; this is a precise finite counterexample, not a proof that all algebraic lower bounds fail.

Why the fiber enumeration is exact: for normal w≠0, H=ker w^T, all linear maps agreeing on H differ by rank-one u w^T; for invertible M write N=M(I+v w^T). Matrix determinant lemma over F2 says invertible iff w^T v=0. Exactly 2^(n−1) completions. Equivalently choose pivot p with w_p=1 and basis e_j+w_j e_p for j≠p; key rows in the restricted frame group exactly these completions.

## Exhaustive GL4/5

| Bound | GL4 exact optima | GL5 exact optima | GL5 residual distance sum |
|---|---:|---:|---:|
|BFJ+F29|15,844|3,300,218|7,702,202|
|Coordinate hyperplanes|13,981|6,298,991|3,775,717|
|All hyperplanes|16,233|7,894,241|2,118,087|
|Add transpose|17,315|8,607,696|1,399,532|
|Combine BFJ+F29|18,191|8,646,568|1,359,412|
|One Bellman common-gate lookahead|19,523|9,617,780|381,580|
|Two Bellman steps|20,039|9,979,900|19,460|

All 9,999,360 GL5 matrices exactly enumerated; zero violations. Combining proper-subspace costs yields 86.47% tight; gap two on 6,620 matrices (1,200 at d10,5,420 at d11); others gap≤1. Two-step common-gate compatibility via ordinary admissible Bellman closure brings tightness to 99.8054%, gap≤1. This is standard lookahead, not a new structural formula. The original exhaustive calculation uses the full GL5 table as a diagnostic; cannot infer scalable efficiency. hard5.txt retains all gap-two matrices; hyperplane.jsonl, coherence.jsonl full histograms.

## Direct smaller quotient at width6

For fixed full-column-rank frame X (n×r), BFS on n×r binary matrices of full column rank under the same row additions computes exact distance from X to MX, equal to min{d(N):NX=MX}. No full GL(n) table is needed. Coordinate r=4 on six wires gives 13,124,160 states instead of 20,158,709,760 GL6; one table by wire relabel symmetry covers all15 coordinate subspaces. More generally coordinate permutations identify hyperplane normals by Hamming weight, so n tables suffice for all hyperplanes. Table construction1.074s on local CPU. Sample of128 generated length8/10 circuits, true optima from identical baseline and quotient-pruned exact search, same branch order/commutation, fresh caches, alternating arm order.

| Metric | BFJ+F29 | Add coordinate rank4+transpose |
|---|---:|---:|
| Exact tight roots | 91/128 | 120/128 |
| Residual gap sum | 38 | 8 |
| Nodes | 10,668 | 3,357 |
| Sum search wall | 0.000759s | 0.006565s |

Projection prunes substantial work but slower on these easy instances; tables not included in search time. No deployment advantage claimed. All output paths replayed at run time, 128 paired exact costs agree. Larger/harder n6 workloads or selective root probing could have different cost tradeoffs, not tested.

## Scope / provenance

Classical pattern databases and quotient distances are established techniques; targeted source review [Bu–Fan–Joo](https://arxiv.org/abs/2408.07898), [Patel–Markov–Hayes](https://arxiv.org/abs/quant-ph/0302002), [Clifford LMC](https://arxiv.org/abs/2609.16208). No priority claim for a new abstraction method. The distinct research consequence is the exact proper-subspace coherence obstruction and quantified residual population. All CPU local C++17 -O3; no cluster or learned training. Existing BFJ and missing-control source reused unchanged. witness.cpp and witness.jsonl preserve the exact certificate. See PLAN.md for hypotheses.
