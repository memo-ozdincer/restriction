# Swap-support locality and fixed-stream multipath certificates

All claims concern fixed ordered two-token interactions on a line, fixed common initial placement, unit neighboring SWAPs, free final placement. The comparator is an arbitrary feasible unrestricted reference route, in particular any optimum.

## 1. Component decomposition

Given the reference route, cut the physical line at each edge that is never swapped by that route. Its connected intervals are blocks B; each token remains within its initial block throughout the reference route. Write m_B for block width and K_B for the number of reference swaps internal to B, so sum_B K_B is reference cost.

Construct an independent request stream for every block. An interaction between two tokens of the same block is an ordinary internal pair request. An interaction between two blocks is possible in the reference only when the blocks are consecutive and the two tokens lie exactly on the respective touching boundary positions. Translate that interaction into a unary endpoint demand in each of its two blocks (move the left-block token to its rightmost slot and the right-block token to its leftmost slot). No block not involved receives a request. The reference restricted to each block is feasible for the resulting mixed stream of pair and unary endpoint requests.

A JIT solution for each block's translated stream combines into a global strict-JIT route: retain each token in its initial block; for a cross-boundary request, slide the two demanded tokens toward the common boundary, independently in their blocks. Every such neighboring swap shortens their full-line distance, and they meet across the boundary. Internal pair requests are solved entirely inside their block. Schedule all block movements in the original gate order. Costs add, and no prohibited inter-block swap is needed.

Therefore **any competitive guarantee C_m for the mixed anchored block problem gives a global bound**

    JIT ≤ sum_B C_{m_B} K_B

for arbitrary total width and arbitrarily long gate streams. The block reference is merely feasible, not necessarily optimum. No knowledge of how to find the reference efficiently is claimed.

## 2. All-width anchored-block potential and exact small-component criterion

A block of width m has reference rank order q and JIT rank-order permutation p. Use Kendall inversion count K(p,q), and T(p,q), the count of nonmonotone triples (their ranks in physical p-order are neither increasing nor decreasing). For m≥2 define

    Φ = 2T + (m−1)K.

Each reference neighboring SWAP changes only one pairwise rank comparison; it changes K by at most one and T by at most m−2 (only triples containing the swapped labels can change). Thus Φ increases by at most 3m−5.

For an internal pair request adjacent in the reference, consider the two extreme JIT meetings (slide left operand all way right or right operand all way left). As proved in the preceding linear triple theorem, the sum of decreases of 2T over these two choices is exactly twice their gap g. The sum of Kendall decreases is zero: each intermediate token's rank is below both or above both consecutive requested ranks; exchanging it with one endpoint removes one inversion, while with the other creates one. Thus one extreme decreases Φ by at least g.

For a unary left-endpoint demand, the requested token has reference rank0. Moving it left to position0 crosses exactly g tokens, removing g inversions. For triples involving this moved token and two crossed tokens, at most one nonmonotone triple can be added per such triple, giving increase at most binomial(g,2). If exactly one of the other two tokens is crossed, that other token lies to the left before movement, the uncrossed token lies to the right; the minimum-rank moved token was physically in the middle, so the triple was initially nonmonotone and cannot increase. If neither crossed, its pattern is unchanged. Other triples are unchanged. The right-endpoint demand is symmetric (maximum rank). Consequently the decrement in Φ is at least (m−1)g−g(g−1)≥g.

Telescoping from zero nonnegative potential gives C_m≤3m−5. A singleton incurs zero cost. More strongly for m=2 or3 the ordinary Kendall potential alone proves C_m=1: an internal pair has at most one intermediate token, and a distance-reducing meeting can remove that unique inversion; a unary endpoint slide removes every crossed inversion. Each reference SWAP adds at most one inversion.

**Corollary (exact optimality).** If some optimum reference swaps only on physical edge components of at most three vertices (equivalently, there is no run of three consecutive physical edges used anywhere in that route), then **JIT=OPT**, regardless of the total hardware size or the stream length. This is sufficient, not necessary.

The full-line unanchored bound 2(n−2)OPT from preceding research remains applicable; choose the smaller certified bound.

## 3. Multipath fixed-stream certificate

For a fixed reference event prefix, maintain a sparse debt vector d(p): each finite entry is an upper bound on the actual swap cost of *some* JIT history ending in the relative layout p, minus C times reference swaps paid. Absent entries are infinity. Initially the identity has debt0 and no other states present.

Transitions are deterministic, monotone coordinatewise:
- Reference SWAP between consecutive ranks relabels the relative layout accordingly, subtracts C from each finite debt, and conservatively clips below at −S.
- Internal gate request applies min-plus transition across **all** legal JIT meeting cuts, adding their actual gap costs. Unary demand has a unique slide. Discard any debt above D (replace by infinity).

The upper-bound/actual-history semantics is preserved (clipping only worsens debt; min picks one valid history). If min_p d(p)≤0 after every event, then some JIT history completes the prefix within C times reference cost, hence the entire stream whenever it ends. This is an offline existence guarantee: the final path can be selected retrospectively from multiple histories, and does not claim an irrevocable single-history online controller.

A finite collection A of debt vectors is an inductive safety certificate if:
1. Each A has min≤0 and dominates only bounds of the same state space.
2. Some A pointwise dominates initial identity debt (dominates = worse = larger entries, including infinity).
3. For every A, every gate/unary/reference transition T(A) is pointwise dominated by some B in A.

Proof: monotonicity means for any actual maintained d≤A, T(d)≤T(A)≤B. Thus after each event d min≤B min≤0. By induction every fixed finite reference sequence is safe. No finite-depth or finite-cost assumption. The certificate need not contain *reachable* profiles; domination/closure alone suffices.

For m=4 with endpoint demands, C=2,D=2,S=8 certificate of 28 profiles exists. For m=5 with endpoint demands, C=2,D=4,S=16 certificate of 298 profiles exists. The generator enumerates reachable truncated debt profiles, keeping only pointwise maximal profiles; the independent checker verifies the three inductive conditions directly using dense vectors, explicit monotone SWAP BFS for pair-gate destinations, and independent direct rank relabeling. These finite machine-checked proofs are in antichain4.jsonl, antichain5.jsonl, verified_antichain.jsonl.

**Corollary (arbitrary physical width, factor two).** If some optimal unrestricted reference route has swap-support connected blocks all of width≤5, then best JIT≤2OPT, for all finite gate streams. For blocks width≤3 use the stronger exact factor1. This goes beyond the previous width-five result because the full circuit may have arbitrarily many blocks and qubits.

The anchored single-history certificates further give C_m≤3 for m=6,7 and C_m≤5 for m=8,9, independently verified. Larger m and arbitrary-width constant factor without swap-support restriction remain open; neither a failure of conservative debt truncation nor failure of adaptive single-history comparison constitutes an offline lower bound.
