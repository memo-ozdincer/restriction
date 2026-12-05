---
title: "Obstructions and Exact Projection Bounds for CNOT Synthesis"
author: Memo Ozdincer
date: December 2026
---

# Abstract {.unnumbered}

The minimum number of CNOT gates realizing an invertible binary matrix is difficult to certify even when a short construction is available. We derive complementary lower bounds by reasoning about the scarce intermediate row values of a near-minimal circuit and by computing exact distances in projected state spaces. A five-wire witness demonstrates a strict limitation of projection: a matrix needs ten gates, although every proper input-subspace restriction of either orientation admits a completion using at most eight. On complete GL(5) populations, the structural history portfolio and the separate projection portfolio are tight on 61.30% and 86.47% of targets, respectively, with no overestimates. An exact compressed quotient search reduces warm seven-wire search nodes by 72.8 times on a fixed panel, with substantial table setup cost; cheap structural bounds also accelerate a matched six-wire repair workload. We distinguish finite tightness, admissibility proofs, warm search cost and end-to-end computation.

# Introduction

Exact linear reversible synthesis asks for the shortest sequence of elementary row additions that realizes an invertible binary target. An efficient constructive heuristic provides an upper bound, but cannot certify that there is no shorter circuit. The effectiveness of exact search depends on lower bounds that eliminate unpromising residual transformations without excluding an optimum.

Existing structural bounds constrain information flow through rows and columns, and exact pattern databases can strengthen search by restricting the target. A relaxation may nevertheless miss obligations that must coexist in a single circuit. In particular, a control form absent from both endpoints requires intermediate workspace, while independently optimal restrictions can correspond to different completions of a target.

We exploit these two perspectives separately. A short circuit with few extra row writes has a finite family of possible temporary-value histories; rejecting every permissible history rules out the corresponding length. Projection onto a lower-dimensional input subspace gives an exact distance in a smaller rectangular state graph. Its symmetries allow exact compression, but an explicit witness proves that considering even every proper subspace separately cannot recover the global optimum for all matrices.

Our contributions are (i) all-width structural bounds based on missing controls and surplus writes, (ii) projection potentials and a certified quantitative obstruction to independently optimized restrictions, and (iii) exact compressed quotient tables with measured consequences for finite exact search. We give complete four- and five-wire censuses and matched repair and search experiments, accounting for the costs of stronger bounds. We also extend the analysis to line-constrained CNOTs. The objective throughout is gate count, not logical depth, and finite census tightness is not a claim to have solved an equal number of previously open problems.

# Model

Wires are labeled, ancillas are absent, and each allowed CNOT costs one. The operation $t\gets t\mathbin{\oplus}c$ adds the control row to a distinct target row over $\mathbb F_2$. Initially the rows are the standard basis vectors $e_i$. Write $f_i$ for target row $i$ and $\delta_i=e_i\oplus f_i$. Invertibility prevents zero rows throughout the circuit. Reversing the gates and swapping their controls and targets realizes the transpose with the same gate count on the undirected topologies considered here.

Bu, Fan and Joo's link–middle–cut theorem supplies the algebraic baseline. Jørgensen extends link–middle–cut reasoning to Clifford tableaux. Qin et al. give a complexity separation for circuits of depth two and three; the metric studied here counts individual gates. Historical exact counts use the repository's literal, transpose-strengthened implementation of BFJ. Its GL5 count differs from the distribution in the original publication, as documented in the original census. [Bu, Fan and Joo](https://arxiv.org/abs/2408.07898) · [Jørgensen](https://arxiv.org/abs/2609.16208) · [Qin et al.](https://arxiv.org/abs/2611.40889) · [Census discrepancy](https://github.com/memo-ozdincer/restriction/blob/658f6a58/research/experiments/paper1_gl5_bounds_20261203/RESULTS.md).

# A hierarchy of write-budget obstructions

Let $r$ count the changed rows. The endpoint set contains every $e_i$ and $f_i$. Let $D$ contain the distinct nonzero $\delta_i$ absent from this set. A row written once requires its own $\delta_i$ as a control. If the circuit uses $r+k$ writes, at most $k$ changed rows receive multiple writes. At most $k$ intermediate occurrences exist after deducting the last write on each touched row. Every member of $D$ must be either a multiply written row's demand or an intermediate value. Hence $k\ge\lceil |D|/2\rceil$.

**One surplus write.** If a missing demand exists and there is only one surplus write, exactly one changed row $i$ is written twice. It holds a single temporary $x$. Every missing demand on another row must equal $x$. The labels $e_i\oplus x$ and $x\oplus f_i$ must both occur among the endpoints of other rows. Failure for every choice of host and temporary raises the lower bound to $r+2$.

**Saturation.** When $|D|=2k$, equality forces exactly $k$ changed hosts with two writes each. Their distinct missing demands account for half of $D$; the remaining labels must occur as their distinct temporaries. For every assignment of hosts and temporaries, the two required control labels of each host must occur on other rows, as endpoints or assigned temporaries. Rejecting every assignment rules out $r+k$ gates. This proof applies at every width. [Proof and pairing census](https://github.com/memo-ozdincer/restriction/blob/658f6a58/research/experiments/alphabound_temporal_20261205/RESULTS.md).

**Two surplus writes without the saturation assumption.** After accounting for one write per changed row, there are only three new possibilities. An unchanged row is written twice, one changed row is written three times, or two changed rows are written twice each. All circuits with fewer surplus writes also need to be admitted. An unchanged row cannot have exactly one write, since its control is nonzero.

1. For a twice-written unchanged host $i$, its temporary has the form $x=e_i\oplus c$ with $c$ an endpoint on another row. All missing demands on single-write rows must equal $x$.
2. For a three-write host $i$, the intermediates satisfy $x=e_i\oplus c$ and $y=f_i\oplus e$, with $c,e,x\oplus y$ all endpoints on other rows. Every other missing demand lies in $\{x,y\}$.
3. For two changed hosts, name the first to create its temporary $i$ and the other $j$. The first birth satisfies $x=e_i\oplus c$ for another row's endpoint $c$. The second satisfies $y=e_j\oplus d$ for another row's endpoint or $d=x$. To finish $i$, the value $x\oplus f_i$ must be an endpoint on another row or $y$; analogously $y\oplus f_j$ must be an endpoint on another row or $x$. Every missing single-write demand lies in $\{x,y\}$.

Each condition follows from the actual sequence of row values. The test permits incompatible lifetimes and is consequently a relaxation. When it rejects all cases, the distance is at least $r+3$. Taking the maximum over both orientations preserves admissibility. Z3 independently verified exhaustiveness of the surplus-count partitions and checked bounded gate satisfiability on two contrasting GL5 examples. The arbitrary-width inference from a circuit to these control constraints is the algebraic proof above.

# All-to-all results

| Cumulative portfolio | Exact GL5 distances |
|---|---:|
| Literal BFJ and missing-control bound | 3,300,218 |
| Add one-host feasibility | 3,677,893 |
| Add saturated pairing | 4,939,753 |
| Add general two-surplus feasibility | **6,129,653** |

Exact unit-edge BFS covered every GL4 and GL5 map with zero overestimates. General two-surplus feasibility adds 1,764 GL4 optima beyond pairing and 1,189,900 GL5 optima. Relative to the one-host portfolio, evaluating every possible first gate closed 2,258,310 GL5 residual states. Pairing and two-surplus feasibility together recover 2,167,580 of these (95.98%) and close another 284,180 outside that one-step backup. For a concrete strict improvement beyond pairing, row masks [10,1,13,8,16] have distance six; pairing gives five and both the backup and the new certificate give six. The width-transfer counterexample [13,14,7,11,19] still has distance seven. SAT at the stated lengths and UNSAT one gate below were independently established for both. The earlier causal-order relaxation reported 7,125 additional GL5 optima against BFJ plus missing-control; its result uses a different baseline and its gain cannot be added to these counts. [Causal-order comparison](https://github.com/memo-ozdincer/restriction/blob/b4875779/research/experiments/quantum_obligations_20261205/RESULTS.md).

**Six-wire exact repair.** All arms returned the same 773 circuits and passed all-input verification. The initial implementation reduced nodes from 389,487 to 265,875 but increased native time. Factoring the single remaining required label out of the inner loop, caching feasibility per direction per draft, and using the exact radius-four lookup at leaves retained the node count. The optimized implementation reduced wall time from 74.15 to 69.87 ms in forward order and from 71.65 to 69.67 ms in reverse order. Native times fell from 50.68 to 46.97 ms and from 49.82 to 47.02 ms. The factored predicate was compared to the original on all GL4 and GL5 matrices. These are paired local measurements on a frozen repair workload. They do not establish a speed ratio for arbitrary exact synthesis.

**Frontier-only backup.** At remaining depth $B=h(M)$, a nonidentity target is excluded if every successor has bound at least $B$. This needs no consistency assumption on $h$. Applied above the exact ball on top of pairing, it reduced the six-wire node count to 290,809 but used 167,778 extra successor checks. It took 73.44 and 72.96 ms versus 70.07 and 69.87 ms for pairing. Frontier restriction alone did not recover its evaluation cost here.

# Exact restrictions and a global compatibility obstruction

Write $s(M)$ for the minimum count. For a full-column-rank $n\times k$ binary frame $P$, let $D(P,MP)$ be the shortest number of row additions in the space of rank-$k$ rectangular matrices. Every elementary gate induces exactly the same labeled row operation on $P$, so
$$D(P,MP)\le s(M).$$
Conversely, every rectangular path starting at $P$ lifts by its gate labels to an invertible $n\times n$ matrix $N$, with $NP=MP$. Thus this distance is precisely the minimum full synthesis cost among all invertible completions of the restriction to the column space of $P$.

**Proposition (projection potential).** Define $F_k(M)=\max_{\operatorname{rank}P=k}D(P,MP)$. Then $F_k(I)=0$, $F_k(M^{-1})=F_k(M)$, and both left and right elementary row-addition multiplication change $F_k$ by at most one.

**Proof.** Inversion follows by replacing $P$ with $MP$ and reversing the path. If $E$ is an elementary row addition, $D(P,EMP)\le D(P,MP)+1$. For right multiplication,
$$D(P,MEP)\le D(P,EP)+D(EP,MEP)\le 1+F_k(M),$$
since $EP$ also has rank $k$. The reverse inequalities follow from $E^2=I$. Transposition turns left into right multiplication; hence maximizing over the two orientations preserves admissibility and consistency. These arguments apply at every width. The exact tables below are finite implementations.

For a hyperplane $H=\ker w^T$ with $w\ne0$, all completions are $N=M(I+vw^T)$ with $w^Tv=0$. Indeed, a linear map that vanishes on $H$ factors through the one-dimensional quotient; the matrix determinant lemma gives invertibility exactly under the displayed condition. There are $2^{n-1}$ completions. Every proper subspace lies inside a hyperplane.

**Theorem (global restriction obstruction).** There exists a five-wire target of exact distance ten such that every proper-subspace restriction of both the target and its transpose has an invertible completion of cost at most eight.

**Certificate.** Use the target with row bitmasks $[2,21,12,15,6]$ (bit $i$ corresponds to input $i$). Starting from identity, the following ordered gate list realizes the target, with each entry encoded as $8c+t$ for control $c$ and target $t$:
$$35,34,20,16,26,1,11,8,4,1.$$
The exact radius-four ball about identity contains 22,531 matrices, and the radius-five ball about the target contains 140,391, with empty intersection. Row additions are involutions, so any path of length at most nine would meet these two balls. The distance is therefore ten. For each of the 31 nonzero hyperplane normals, the certificate in Appendix A supplies a completion path in both orientations. Each path has length at most eight and agrees on every input in the corresponding hyperplane. Every proper subspace inherits a completion via a containing hyperplane. This proves the theorem by an exact finite witness. It rules out exactness of the maximum of individually optimized proper-restriction costs, not algorithms that reason jointly about compatible restrictions.

## Exact table compression

For a fixed coordinate frame, the starting rectangular matrix has $k$ unit rows and $n-k$ zero rows. Joint permutations of the unit rows and their matching columns, and independent permutations of zero rows, are graph automorphisms that fix the starting frame. For any such group, the orbit quotient is exact: an edge between two orbits lifts from every representative by an automorphism, so a shortest quotient path lifts to a genuine path of the same length. In the implementation, the head $k\times k$ block is canonicalized under permutation conjugation; the tail is sorted and canonicalized under the stabilizer of the head. Unlike assuming free wire relabeling in the full synthesis problem, these are isometries of a fixed projected starting state.

Rank-$(n-1)$ frames have a single row-relation line. A permutation puts a nonzero coordinate of that relation last and other nonzeros first. Changing the column basis turns the other rows into the identity, and the final row is the XOR of the first $|\operatorname{supp}w|-1$ rows. The $n$ possible support sizes therefore suffice as starting classes for all hyperplanes. Column basis changes do not alter any row-operation label or cost.

| $(n,k)$ | Raw rectangular slots | Compressed slots | Valid orbits | Build time (s) |
|---|---:|---:|---:|---:|
| (6,4) |16,777,216|413,984|291,206|0.0381|
| (7,4) |268,435,456|2,483,904|1,957,022|0.3134|
| (8,4) |4,294,967,296|11,798,544|9,842,366|2.0939|
| (6,5) |1,073,741,824|9,342,976|5,307,069|1.9642|
| (7,5) |34,359,738,368|154,159,104|114,405,103|70.6867|

Two independently implemented orbit representations match the uncompressed BFS on every projected state through $(6,4)$, including 13,124,160 full-rank frames. Orbit representatives match through $(8,4)$; orbit-stabilizer weighted population counts verify the table coverage. Raw slots are all rectangular bit patterns, including rank-deficient ones. Slots are one byte in the implementation, not total memory: the queue, head index, stabilizers and permutation data add storage.

## Exact census and search

| Distinct lower-bound portfolio | Tight GL(4) | Tight GL(5) |
|---|---:|---:|
| Literal BFJ + missing control |15,844|3,300,218|
| Cheap structural histories (separate family) |19,595|6,129,653|
| Coordinate hyperplanes |13,981|6,298,991|
| All hyperplanes |16,233|7,894,241|
| All hyperplanes + transpose |17,315|8,607,696|
| All hyperplanes + transpose + BFJ/missing control |18,191|8,646,568|
| One Bellman backup of projected portfolio |19,523|9,617,780|
| Two Bellman backups |20,039|9,979,900|

Complete exact BFS over 20,160 and 9,999,360 states gives zero overestimates. The structural and projection rows are separate portfolios: intersections with the full structural hierarchy have not been measured. Full-table projection and subsequent Bellman backup are diagnostic calculations, not evidence of scalable efficiency. The last two rows use ordinary admissible lookahead. The strengthened projection implementation below uses direct coordinate restrictions and symmetry, not the full GL(5) diagnostic table.

![Two complementary lower-bound families on the same complete GL(5) population. Bars are not stacked or added across families.](bound_families.pdf){width=95%}

We compare an unchanged exact IDA* engine with and without quotient bounds on 48 registered targets at each width 6, 7 and 8 (36 public CNOTRL targets and 12 synthetic per width). Both use identical valid incumbent bounds, branch order and radius-four exact tail; a cumulative five-million-node or eight-second cap is charged per target. The incumbent is the best of the same 48 PyZX frames or a cheaper verified generating path for synthetic targets. Lower thresholds are ruled out by admissible bounds or complete exploration before proceeding; unfinished intervals are retained. Every final circuit is independently replayed. The table reports aggregate search durations, not node makespan.

| Width / quotient | Exact roots base / new | Nodes base / new | Warm search s base / new | Setup s |
|---|---:|---:|---:|---:|
|6 / k4|48/48|214,760 / 39,425|0.0410 / 0.0124|0.0381|
|6 / k5|48/48|214,760 / 2,805|0.0373 / 0.00135|1.9642|
|7 / k4|47/48|13,573,258 / 7,374,437|1.9314 / 1.5254|0.3134|
|7 / k5|47/48|13,573,258 / 186,403|1.8168 / 0.0694|70.6867|
|8 / k4|34/36|88,397,048 / 76,227,061|18.3734 / 26.6548|2.0939|

Each exact-roots entry is a pair of counts out of 48, not a fraction. The seven-wire k5 bound reduces warm nodes 72.8-fold and summed warm search time 26.2-fold. The 70.7-second table build dominates on this panel; additive break-even arithmetic would require about 41 repeated panels at these measured rates, not a measured deployment throughput. On eight wires the quotient certifies two additional roots but increases aggregate search time. A separate easy six-wire coordinate k4 panel gives 10,668 to 3,357 nodes but 0.000759 to 0.006565 seconds of warm search plus 1.074 seconds setup. Stronger bounds need not pay for themselves. These are same-engine results, not a claim of superiority over the strongest published exact SAT solver; bounded independent SAT queries on three difficult roots were inconclusive.

![Warm search compared with build-plus-search sums. The latter is additive accounting, not measured serial deployment latency; quotient and baseline certification rates sometimes differ.](search_cost.pdf){width=90%}


# Path topology and the all-cut comparator

For each path cut, allow all within-side changes of row basis at zero cost. The ordered pair of row spans is a quotient state. A single crossing adds a nonzero vector from one side to an arbitrary nonempty selection of basis rows on the other: free basis changes realize any source vector and any nonzero target linear functional. BFS on these states gives the exact per-cut relaxed distance. Every allowed physical gate crosses one path edge, so the sum of these distances is a lower bound.

**Proposition.** The exact fixed-target all-bipartition rank-cover integer program on a path equals the sum of its prefix rank demands. For a wire subset $S$, let $P_S$ denote the binary diagonal projector and write $R(S)=\operatorname{rank}(P_SM+MP_S)$. The two off-diagonal blocks have disjoint row and column supports, so their ranks sum to $R(S)$. In characteristic two, $P_S$ is the sum of prefix projectors at its boundary edges, up to an identity summand. The identity commutes with $M$. Subadditivity of rank implies $R(S)\le\sum_{i\in\partial S}R([i])$. Assigning $x_i=R([i])$ therefore covers all cut demands. Each prefix constraint forces $x_i\ge R([i])$, which proves optimality.

For an exact reversible linear target, this rank demand also equals log-base-two operator Schmidt rank. Its vectorization is uniform on the graph subspace $W=\{(x,Mx)\}$. The dimensions of the two subspaces supported on only one side are $|S|-\operatorname{rank} M_{\bar S,S}$ and $|\bar S|-\operatorname{rank}M_{S,\bar S}$. Quotienting $W$ by their direct sum labels product terms with disjoint supports on each side and gives the claimed Schmidt rank. Morse et al. use edge multiplicities and cut demands for entanglement-aware resynthesis, including approximate, refitted residuals. The proposition concerns the exact fixed linear target with count objective. [Morse et al., Section 2.1](https://arxiv.org/html/2611.03845v2).

On GL5 line distances, rank alone is tight on **10,397** maps. Taking its maximum with BFJ and F29 raises this to **18,032**. Exact crossing distances raise the combined total to **51,802**, an increment of **33,770** above that portfolio. A separate exhaustive sweep checked the covering inequalities for all 15 nontrivial bipartitions up to complement on every GL5 target.

# Line solver timings

A deterministic exact line IDA* search used the same gates, order, all-to-all BFJ/F29 controls and generated targets in both arms. The intervention replaces the per-cut rank by an exact crossing distance computed on demand. Each width had twelve fresh nine-gate constructions touching all wires and twelve disjoint transfer targets. Unrestricted bidirectional BFS balls and the constructing upper bounds verified the exact distances. The table gives cold setup plus the first solve, averaged over the two orders, in the Python reference implementation.

| Wires | Rank nodes | Crossing nodes | Rank ms | Crossing ms |
|---|---:|---:|---:|---:|
| 5 | 429 | 386 | 7.3 | 9.4 |
| 6 | 1,562 | 1,508 | 21.4 | 39.7 |
| 7 | 6,687 | 6,466 | 50.2 | 77.8 |
| 8 | 14,697 | 14,554 | 78.3 | 145.6 |

Replaying the identical targets with populated cut caches favored exact crossings. On disjoint targets with retained caches, crossings were slower at every width in both orders. At eight wires the transfer panel visited 7,685 nodes in either arm. These timings distinguish a stronger bound from a faster fresh-instance solver. Dense line targets and a tuned native implementation remain outside this measurement.


# Discussion and related work

The structural history bounds and projection potentials address different losses of information: missing controls must be produced by legal writes in a common circuit, whereas independent exact restrictions can choose incompatible completions. The ten-versus-eight obstruction provides a concrete way to ask which joint obligations a stronger future relaxation must retain. We do not claim the cheap history hierarchy closes that particular witness, nor that a new unmeasured maximum attains the union of the two census tight sets.

Efficient linear reversible synthesis is established by Patel, Markov and Hayes ([2008](https://arxiv.org/abs/quant-ph/0302002)); exact databases, symbolic circuit templates and exact/heuristic Clifford methods are complementary tools ([Bravyi et al.](https://arxiv.org/abs/2012.06074), [template optimization](https://quantum-journal.org/papers/q-2021-11-16-580/), [Webster et al.](https://quantum-journal.org/papers/q-2026-09-21-2212/)). We build on the link–middle–cut lower-bound framework, distinguishing temporary-write obligations from that comparator. Pattern databases, symmetry quotienting and Bellman lookahead are established search tools; our results are the exact CNOT projection formulation, compatibility obstruction, admissible history family and measured compression. The finite experiments do not establish asymptotic improvements or universal solver dominance. Learned candidate generation and downstream compiler selection are related but distinct research questions; our mathematical conclusions do not require a neural proposer to outperform a classical solver.

# Conclusion

Short exact synthesis certificates arise from both local histories and global linear constraints. The former can give inexpensive obligations while the latter can be strengthened by exact projected distances and symmetry compression. The explicit incompatibility witness delineates a limit of independent projection. These results suggest studying coupled proof obligations, balancing certificate strength against acquisition cost, and testing exact solvers on harder structured tasks. Table construction, search time and correctness are separate outcomes.

# Reproducibility

The [evidence package](https://github.com/memo-ozdincer/restriction/tree/work/coding-state-exposure/research/manuscripts/paper1_compile_before_select) retains the primary proofs, exact census and comparator discrepancy, compiled and reference history implementations, full projection witness, independent replay scripts, frozen root sets, byte-level inventory, scheduler logs and timing controls. Complete GL4/5 predicate agreement and exact path verification support the finite implementations; the admissibility proofs above do not depend on statistical extrapolation. Neither learned construction results nor unfinished jobs are used in the mathematical claims.

\appendix

# Restriction witness certificates

For each hyperplane normal 1 through 31, the following table lists a gate sequence realizing a completion of the target or its transpose, respectively. Gate encoding is $8c+t$ as above, and rows are initialized to the identity. Verification consists of applying the row additions, then testing $Nx=Mx$ (or $Nx=M^Tx$) for every vector $x$ with $w^Tx=0$. The empty-intersection certificate is reproduced by BFS using all ordered distinct control-target pairs and the given radii. Full machine-readable rows and independent replayer accompany the paper.

\begingroup\small

| Normal | Target completion gate list | Transpose completion gate list |
|---:|---|---|
|1|12, 8, 17, 26, 11, 33, 12|24, 19, 8, 4, 34, 33, 12|
|2|35, 34, 20, 16, 26, 1, 11, 8|3, 28, 33, 2, 24, 19, 12, 10|
|3|17, 26, 11, 33, 12, 3|28, 33, 24, 19, 12, 10|
|4|10, 2, 20, 33, 19, 16, 26, 12|34, 10, 20, 16, 26, 25, 1, 8|
|5|33, 20, 12, 32, 26, 3, 1|19, 34, 8, 4, 24, 20, 2, 17|
|6|26, 3, 32, 28, 20, 1, 12, 8|25, 19, 34, 20, 16, 26, 1, 8|
|7|33, 20, 16, 26, 12|19, 34, 28, 33, 24, 2, 20|
|8|35, 20, 12, 32, 28, 3, 1, 8|35, 11, 28, 26, 24, 19, 1, 8|
|9|11, 28, 33, 17, 2, 24, 19, 12|28, 8, 33, 19, 12, 10, 1|
|10|3, 28, 33, 24, 17, 2, 19, 12|25, 35, 34, 28, 24, 19, 1, 8|
|11|33, 28, 26, 24, 19, 17, 12|19, 34, 33, 12, 2|
|12|26, 35, 25, 12, 1, 11, 24, 1|19, 17, 34, 10, 20, 16, 1, 8|
|13|17, 26, 11, 28, 33, 24, 19, 12|19, 10, 20, 33, 16, 26, 12, 10|
|14|26, 35, 28, 24, 3, 1, 8|2, 20, 16, 34, 33, 12, 3|
|15|26, 35, 28, 25, 4, 16, 11, 3|19, 16, 34, 28, 17, 2, 20|
|16|20, 12, 32, 26, 3, 1, 8|12, 1, 24, 19, 8, 2, 1|
|17|17, 26, 12, 35, 4, 24, 16, 1|19, 34, 8, 4, 24, 16, 2, 1|
|18|20, 16, 26, 1, 11, 8|25, 19, 34, 1, 8, 2|
|19|17, 26, 3, 32, 28, 20, 11|25, 19, 34, 4, 24, 16, 2|
|20|16, 26, 1, 11, 8, 4, 33|10, 25, 35, 20, 16, 26, 1, 8|
|21|26, 12, 35, 4, 24, 16, 1|19, 24, 8, 2, 32, 20, 33, 28|
|22|26, 35, 3, 1, 8|20, 19, 16, 26, 17, 1, 8|
|23|26, 35, 4, 24, 16|19, 2, 20, 32, 26, 25, 16|
|24|26, 20, 12, 35, 3, 25, 24, 16|19, 10, 33, 1, 8, 4, 1|
|25|26, 17, 12, 35, 4, 24, 16, 1|8, 3, 2, 32, 28, 33, 19|
|26|26, 35, 16, 3, 1, 24, 20|28, 1, 24, 19, 8|
|27|26, 35, 28, 24, 19, 17, 12|3, 2, 32, 28, 19|
|28|26, 25, 12, 1, 11, 24, 19, 1|25, 19, 10, 20, 16, 26, 1, 8|
|29|1, 11, 28, 8, 25, 19, 10|33, 12, 10, 17, 16, 26, 11|
|30|28, 26, 24, 19, 1, 11, 8|19, 2, 17, 34, 16, 10, 20, 26|
|31|26, 25, 3, 28, 11, 24, 19|19, 17, 34, 28, 4, 16, 2|

\endgroup
