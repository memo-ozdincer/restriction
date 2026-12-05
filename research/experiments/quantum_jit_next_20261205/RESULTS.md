# Quantum mathematics: four independent investigations

December 5, 2026. Baseline b4875779; local CPU. Each subdirectory contains the hypothesis, technical evidence, runnable checks and raw outputs. No manuscript modifications, learned training or cluster allocation. Mathematical priority remains provisional.

## 1. Exact anticipation on arbitrary-width hardware

[Line theorem](anticipation/PATH_THEOREM.md) · [Graph family theorems](anticipation/FAMILY_THEOREMS.md).

For ordered sequential SWAP routing, fixed initial and free final placement, the minimum sufficient per-gate budget of swaps **not decreasing next-pair distance** on a globally optimal route is
\[
A(P_n)=\max(0,\lceil n(n-1)/4\rceil-n+1).
\]
Thus the budget is quadratic (e.g. 14 at width10, 76 at width20, 2376 at width100), even though the competitive ratio of entirely nonanticipatory routing is at most linear. These are different quantities. Exact layout enumeration through width9 verifies the formula on 3,219,686 layout/gate checks. Explicit forcing streams attain it. Diameter-two graphs can require linearly many anticipatory swaps; narrow rectangular grids quadratically many. A stronger [broom theorem](anticipation/BROOM_STRONG.md) gives an explicit witness requiring binom(n−2,2) anticipatory swaps before a single gate. Combined with the spanning-tree upper bound binom(n,2)−1, this determines the sharp leading coefficient 1/2 of the maximum budget over connected n-vertex graphs.

## 2. Changes to the routing model

[Proofs](models/THEOREMS.md) · [Results](models/RESULTS.md).

The universal serial JIT classification is **unchanged** by allowing free initial layout, arbitrary precedence DAGs, or commuting disjoint gates while maintaining same-wire order. Constructive forcing arguments prove both directions at all widths.

Parallel matching layers (unit cost per layer, gates uncharged) genuinely change the class:

| Width | Connected graphs | Serial positive | Whole-layer distance decreases | Every component decreases |
|---:|---:|---:|---:|---:|
| 4 | 6 | 5 | 5 | 5 |
| 5 | 21 | 7 | 8 | 3 |
| 6 | 112 | 11 | 21 | 5 |

Whole-layer JIT allows a useful swap and unrelated simultaneous swaps. All complete multipartite graphs and joins H ∨ K_m with m≥|H| are universally optimal under this definition. C6 joins C5 as positive; cycles of length≥7 and paths of length≥5 fail. Strict parallel JIT already fails on C5. Complete bipartite strict characterization and an additional infinite positive family are proved. Full parallel characterization remains open; neither definition charges actual gate depth.

## 3. Competitive ratio on paths

[Theorems](line_ratio/THEOREM.md) · [Results](line_ratio/RESULTS.md). New decomposition by edges used by an optimal unrestricted route reduces arbitrary-width streams to independent blocks, with binary internal interactions and unary boundary demands. If any optimum uses only contiguous SWAP components of width at most 3, JIT=OPT. If components have width at most 5, JIT≤2OPT (independently verified finite multipath certificates with 28/298 profiles). More generally JIT≤sum_B C_m OPT_B with C_m≤3m−5 for m≥2, and stronger finite-width constants. These guarantees concern actual fixed streams, not merely an adaptive adversary. No fixed-stream ratio above two was established, and the arbitrary-width constant-factor question remains open.

## 4. CNOT algebraic obstruction beyond individual rows

[Exact quotient data and certificate](cnot/RESULTS.md).

| All 9,999,360 GL(5,2) matrices | Bound exact | Total residual gate gap |
|---|---:|---:|
| BFJ + F29 | 3,300,218 (33.00%) | 7,702,202 |
| All proper input hyperplanes + transpose + BFJ/F29 | 8,646,568 (86.47%) | 1,359,412 |
| Two standard Bellman lookahead steps | 9,979,900 (99.805%) | 19,460 |

An explicit matrix with row masks [2,21,12,15,6] requires 10 CNOTs, yet every proper input subspace of it and its transpose admits a completion with at most eight gates. Independent meet-in-the-middle establishes exact distance; every hyperplane completion is independently replayed. This exhibits a global compatibility obstruction invisible even to complete knowledge of **optimal restricted synthesis costs**. It does not rule out arbitrary bounds that use restrictions jointly.

Width6 direct rank4 quotient BFS needs 13,124,160 states instead of 20,158,709,760 full matrices; on 128 paired exact searches nodes fall 10,668→3,357, but search wall time rises 0.000759→0.006565 seconds, excluding table construction. No practical speedup claimed. Quotient pattern bounds and Bellman lookahead are classical tools, not new methods.
