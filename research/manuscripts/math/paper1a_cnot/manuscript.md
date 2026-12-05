---
title: "Temporary row values as lower bounds for exact CNOT synthesis"
author: Memo Ozdincer
date: December 2026
---

## Abstract

A circuit that changes $r$ rows of a binary linear map in $r+k$ gates has little workspace: extra writes must both produce intermediate control values and finish the rows that hold them. We derive necessary conditions for one and two surplus writes, and for arbitrary surplus when the missing-control count is saturated. Together with a link–middle–cut baseline, these certificates determine the exact distance of 6,129,653 of the 9,999,360 invertible five-wire maps. A six-wire exact repair benchmark verifies identical outputs on 773 drafts and reduces search from 389,487 to 265,875 nodes relative to the saturated-pairing portfolio. On nearest-neighbor paths, exact crossing distances also strengthen rank bounds, but cost more on fresh shallow targets in the tested solver.

## Model

Wires are labeled, ancillas are absent, and each allowed CNOT costs one. The operation $t\gets t\mathbin{\oplus}c$ adds the control row to a distinct target row over $\mathbb F_2$. Initially the rows are the standard basis vectors $e_i$. Write $f_i$ for target row $i$ and $\delta_i=e_i\oplus f_i$. Invertibility prevents zero rows throughout the circuit. Reversing the gates and swapping their controls and targets realizes the transpose with the same gate count on the undirected topologies considered here.

Bu, Fan and Joo's link–middle–cut theorem supplies the algebraic baseline. Jørgensen extends link–middle–cut reasoning to Clifford tableaux. Qin et al. give a complexity separation for circuits of depth two and three; the metric studied here counts individual gates. Historical exact counts use the repository's literal, transpose-strengthened implementation of BFJ. Its GL5 count differs from the distribution in the original publication, as documented in the original census. [Bu, Fan and Joo](https://arxiv.org/abs/2408.07898) · [Jørgensen](https://arxiv.org/abs/2609.16208) · [Qin et al.](https://arxiv.org/abs/2611.40889) · [Census discrepancy](https://github.com/memo-ozdincer/restriction/blob/658f6a58/research/experiments/paper1_gl5_bounds_20261203/RESULTS.md).

## A hierarchy of write-budget obstructions

Let $r$ count the changed rows. The endpoint set contains every $e_i$ and $f_i$. Let $D$ contain the distinct nonzero $\delta_i$ absent from this set. A row written once requires its own $\delta_i$ as a control. If the circuit uses $r+k$ writes, at most $k$ changed rows receive multiple writes. At most $k$ intermediate occurrences exist after deducting the last write on each touched row. Every member of $D$ must be either a multiply written row's demand or an intermediate value. Hence $k\ge\lceil |D|/2\rceil$.

**One surplus write.** If a missing demand exists and there is only one surplus write, exactly one changed row $i$ is written twice. It holds a single temporary $x$. Every missing demand on another row must equal $x$. The labels $e_i\oplus x$ and $x\oplus f_i$ must both occur among the endpoints of other rows. Failure for every choice of host and temporary raises the lower bound to $r+2$.

**Saturation.** When $|D|=2k$, equality forces exactly $k$ changed hosts with two writes each. Their distinct missing demands account for half of $D$; the remaining labels must occur as their distinct temporaries. For every assignment of hosts and temporaries, the two required control labels of each host must occur on other rows, as endpoints or assigned temporaries. Rejecting every assignment rules out $r+k$ gates. This proof applies at every width. [Proof and pairing census](https://github.com/memo-ozdincer/restriction/blob/658f6a58/research/experiments/alphabound_temporal_20261205/RESULTS.md).

**Two surplus writes without the saturation assumption.** After accounting for one write per changed row, there are only three new possibilities. An unchanged row is written twice, one changed row is written three times, or two changed rows are written twice each. All circuits with fewer surplus writes also need to be admitted. An unchanged row cannot have exactly one write, since its control is nonzero.

1. For a twice-written unchanged host $i$, its temporary has the form $x=e_i\oplus c$ with $c$ an endpoint on another row. All missing demands on single-write rows must equal $x$.
2. For a three-write host $i$, the intermediates satisfy $x=e_i\oplus c$ and $y=f_i\oplus e$, with $c,e,x\oplus y$ all endpoints on other rows. Every other missing demand lies in $\{x,y\}$.
3. For two changed hosts, name the first to create its temporary $i$ and the other $j$. The first birth satisfies $x=e_i\oplus c$ for another row's endpoint $c$. The second satisfies $y=e_j\oplus d$ for another row's endpoint or $d=x$. To finish $i$, the value $x\oplus f_i$ must be an endpoint on another row or $y$; analogously $y\oplus f_j$ must be an endpoint on another row or $x$. Every missing single-write demand lies in $\{x,y\}$.

Each condition follows from the actual sequence of row values. The test permits incompatible lifetimes and is consequently a relaxation. When it rejects all cases, the distance is at least $r+3$. Taking the maximum over both orientations preserves admissibility. Z3 independently verified exhaustiveness of the surplus-count partitions and checked bounded gate satisfiability on two contrasting GL5 examples. The arbitrary-width inference from a circuit to these control constraints is the algebraic proof above.

## All-to-all results

| Cumulative portfolio | Exact GL5 distances |
|---|---:|
| Literal BFJ and missing-control bound | 3,300,218 |
| Add one-host feasibility | 3,677,893 |
| Add saturated pairing | 4,939,753 |
| Add general two-surplus feasibility | **6,129,653** |

Exact unit-edge BFS covered every GL4 and GL5 map with zero overestimates. General two-surplus feasibility adds 1,764 GL4 optima beyond pairing and 1,189,900 GL5 optima. Relative to the one-host portfolio, evaluating every possible first gate closed 2,258,310 GL5 residual states. Pairing and two-surplus feasibility together recover 2,167,580 of these (95.98%) and close another 284,180 outside that one-step backup. For a concrete strict improvement beyond pairing, row masks [10,1,13,8,16] have distance six; pairing gives five and both the backup and the new certificate give six. The width-transfer counterexample [13,14,7,11,19] still has distance seven. SAT at the stated lengths and UNSAT one gate below were independently established for both. The earlier causal-order relaxation reported 7,125 additional GL5 optima against BFJ plus missing-control; its result uses a different baseline and its gain cannot be added to these counts. [Causal-order comparison](https://github.com/memo-ozdincer/restriction/blob/b4875779/research/experiments/quantum_obligations_20261205/RESULTS.md).

**Six-wire exact repair.** All arms returned the same 773 circuits and passed all-input verification. The initial implementation reduced nodes from 389,487 to 265,875 but increased native time. Factoring the single remaining required label out of the inner loop, caching feasibility per direction per draft, and using the exact radius-four lookup at leaves retained the node count. The optimized implementation reduced wall time from 74.15 to 69.87 ms in forward order and from 71.65 to 69.67 ms in reverse order. Native times fell from 50.68 to 46.97 ms and from 49.82 to 47.02 ms. The factored predicate was compared to the original on all GL4 and GL5 matrices. These are paired local measurements on a frozen repair workload. They do not establish a speed ratio for arbitrary exact synthesis.

**Frontier-only backup.** At remaining depth $B=h(M)$, a nonidentity target is excluded if every successor has bound at least $B$. This needs no consistency assumption on $h$. Applied above the exact ball on top of pairing, it reduced the six-wire node count to 290,809 but used 167,778 extra successor checks. It took 73.44 and 72.96 ms versus 70.07 and 69.87 ms for pairing. Frontier restriction alone did not recover its evaluation cost here.

## Path topology and the all-cut comparator

For each path cut, allow all within-side changes of row basis at zero cost. The ordered pair of row spans is a quotient state. A single crossing adds a nonzero vector from one side to an arbitrary nonempty selection of basis rows on the other: free basis changes realize any source vector and any nonzero target linear functional. BFS on these states gives the exact per-cut relaxed distance. Every allowed physical gate crosses one path edge, so the sum of these distances is a lower bound.

**Proposition.** The exact fixed-target all-bipartition rank-cover integer program on a path equals the sum of its prefix rank demands. For a wire subset $S$, let $P_S$ denote the binary diagonal projector and write $R(S)=\operatorname{rank}(P_SM+MP_S)$. The two off-diagonal blocks have disjoint row and column supports, so their ranks sum to $R(S)$. In characteristic two, $P_S$ is the sum of prefix projectors at its boundary edges, up to an identity summand. The identity commutes with $M$. Subadditivity of rank implies $R(S)\le\sum_{i\in\partial S}R([i])$. Assigning $x_i=R([i])$ therefore covers all cut demands. Each prefix constraint forces $x_i\ge R([i])$, which proves optimality.

For an exact reversible linear target, this rank demand also equals log-base-two operator Schmidt rank. Its vectorization is uniform on the graph subspace $W=\{(x,Mx)\}$. The dimensions of the two subspaces supported on only one side are $|S|-\operatorname{rank} M_{\bar S,S}$ and $|\bar S|-\operatorname{rank}M_{S,\bar S}$. Quotienting $W$ by their direct sum labels product terms with disjoint supports on each side and gives the claimed Schmidt rank. Morse et al. use edge multiplicities and cut demands for entanglement-aware resynthesis, including approximate, refitted residuals. The proposition concerns the exact fixed linear target with count objective. [Morse et al., Section 2.1](https://arxiv.org/html/2611.03845v2).

On GL5 line distances, rank alone is tight on **10,397** maps. Taking its maximum with BFJ and F29 raises this to **18,032**. Exact crossing distances raise the combined total to **51,802**, an increment of **33,770** above that portfolio. A separate exhaustive sweep checked the covering inequalities for all 15 nontrivial bipartitions up to complement on every GL5 target.

## Line solver timings

A deterministic exact line IDA* search used the same gates, order, all-to-all BFJ/F29 controls and generated targets in both arms. The intervention replaces the per-cut rank by an exact crossing distance computed on demand. Each width had twelve fresh nine-gate constructions touching all wires and twelve disjoint transfer targets. Unrestricted bidirectional BFS balls and the constructing upper bounds verified the exact distances. The table gives cold setup plus the first solve, averaged over the two orders, in the Python reference implementation.

| Wires | Rank nodes | Crossing nodes | Rank ms | Crossing ms |
|---|---:|---:|---:|---:|
| 5 | 429 | 386 | 7.3 | 9.4 |
| 6 | 1,562 | 1,508 | 21.4 | 39.7 |
| 7 | 6,687 | 6,466 | 50.2 | 77.8 |
| 8 | 14,697 | 14,554 | 78.3 | 145.6 |

Replaying the identical targets with populated cut caches favored exact crossings. On disjoint targets with retained caches, crossings were slower at every width in both orders. At eight wires the transfer panel visited 7,685 nodes in either arm. These timings distinguish a stronger bound from a faster fresh-instance solver. Dense line targets and a tuned native implementation remain outside this measurement.
