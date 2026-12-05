# Ordered line routing: exact disjoint formula and general competitive upper bound

*Model:* fixed initial placement, free final placement, prescribed order of logical two-qubit interactions. SWAPs along neighboring physical vertices have unit cost. JIT permits only SWAPs strictly reducing the current requested pair's physical distance; thus a requested gate executes as soon as its tokens become adjacent. JIT denotes the **best** route with that restriction (with full knowledge of future requests), not an arbitrary online tie rule.

## Theorem 1: exact best-JIT formula for disjoint interactions

Suppose each token occurs in at most one requested pair. Let pairs be numbered by request order, with their initial positions a_i<b_i. Let G=sum_i(b_i-a_i-1), and C be the number of crossing interval pairs (alternating endpoints, e.g. a_i<a_j<b_i<b_j). For each request i define

m_i = min over integer cuts a_i <= c < b_i of the number of j>i such that a_j<=c<b_j and NOT (a_j<a_i<b_i<b_j).

Then

    unrestricted OPT = G-C,
    best JIT = G-C + 2 sum_i m_i.

This yields an O(k² n) direct formula for k pairs on n wires, and an explicit route by choosing a minimizing cut for each pair.

**Proof.** Every strictly distance-reducing SWAP for pair i moves its left endpoint right over one intervening token or moves its right endpoint left over one intervening token. Hence it crosses each initially intervening token exactly once (at the time i starts), preserves the order of all other tokens, and meets at an arbitrarily chosen gap in their order. In particular, just before i starts, the relative order of all yet-unserved tokens equals their original order: earlier SWAPs always involved an earlier pair's token. The meeting gap can therefore be specified by a cut in the original interval [a_i,b_i), with arbitrary positions of previously served or dummy tokens ignored.

Charge each SWAP by the pair memberships of the two tokens exchanged (or an unused dummy). A requested pair and a dummy contribute exactly one SWAP if the dummy was originally between the pair endpoints, and zero otherwise. Indeed, the relative order of the pair and that dummy cannot change until the pair is served.

For two requested pairs i<j, erase all other tokens. Their relative order cannot change until i is served. During i the number of i-j exchanges is zero for separated intervals and for j containing i, one for crossing intervals, and two for i containing j. Once i meets, its two adjacent endpoints either both lie inside j's interval, or both lie outside. Intervening requests do not alter this four-token relative order. When j is served it must cross both endpoints of i in the inside case, and neither otherwise. Thus the final i-j contributions are precisely:

| Initial relation | During i | During j | Baseline contribution |
|---|---:|---:|---:|
| Separated | 0 | 0 | 0 |
| j contains i | 0 | 2 | 2 |
| Crossing | 1 | 2 if meeting cut in j, otherwise 0 | 1 |
| i contains j | 2 | 2 if meeting cut in j, otherwise 0 | 2 |

Summing baselines, including dummy crossings, gives G-C. Additional costs precisely count the specified later intervals straddling each chosen cut, multiplied by two. All choices of meeting cut are feasible independently: any preceding requests alter only the placement of already served tokens, not the unserved-token ordering. This proves the JIT formula and its attainable optimum.

For completeness the same G-C unrestricted optimum is Proposition 2 of Ito et al., [Algorithmic Theory of Qubit Routing](https://arxiv.org/abs/2305.02059) (2023). It also has a direct argument here. Erasing other tokens gives pairwise lower bounds: at least one exchange for every crossing, at least two for every nested pair (to meet the enclosing pair across both inner endpoints), and one for each dummy initially inside a pair. These disjoint swap categories sum to G-C. To realize that sum, consider the leftmost active endpoint, move its partner left adjacent to it, and treat the resulting adjacent block as permanently inactive, strictly to the left of the remaining active region. Repeat, skipping any unused dummy or completed block outside remaining active intervals. This simultaneously makes every pair adjacent using exactly the counted baseline swaps, after which requests can be executed in arbitrary order. QED.

## Corollary: tight factor two over all widths for disjoint requests

Each i can meet at either original extremal cut (a_i or b_i-1). A later interval strictly inside i misses both extremal cuts; a crossing interval contains exactly one. The better cut counts at most half of all later crossing intervals. Therefore 2 sum_i m_i <= C, and JIT<=OPT+C<=2 OPT.

For asymptotic sharpness let the initial word be 1,2,...,k,1,2,...,k with each symbol denoting a pair of distinct tokens; choose requests by successively removing a median of remaining ranks. All interval pairs cross. When m pairs remain, the selected pair has L=floor((m-1)/2) smaller and R=ceil((m-1)/2) larger remaining ranks. In the selected pair's interior the starts of all larger pairs precede the ends of all smaller pairs. So the straddle count starts at L, increases to L+R then decreases to R; its minimum is L. Consequently

    OPT = k(k-1)/2,
    JIT = OPT + 2 sum_{m=1}^k floor((m-1)/2).

For odd k this ratio equals 2-1/k; for even k it equals 2-1/(k-1). It approaches 2. At k=3, six wires already attain 5/3; at k=5, ten wires attain 18/10. If disjoint gates are allowed arbitrary scheduling, choose the leftmost active pair each time and the simultaneous-pairing construction above becomes JIT, so the restriction is cost-free. Thus the lower-bound family concerns **prescribed order**, not all physically commutative scheduling.

## Theorem 2: width-dependent competitive upper bound for arbitrary ordered streams

For arbitrary finite ordered requests on the n-vertex line, including repeated/overlapping pairs, best JIT <= (2n²+4n) OPT. This is not a sharp factor claim, but excludes unbounded degradation as stream length increases at any fixed n.

**Proof.** Fix an optimal unrestricted route as reference. Let q be its current layout, p our JIT layout. Define a weighted inversion potential Phi(p,q): for each unordered pair of tokens whose relative order differs between p and q, count weight B-min(r_x,r_y), where B=n² and r_x,r_y in {0,...,n-1} are their ranks (positions) in q. Initially Phi=0, always Phi>=0.

Advance the reference route to just before the next gate; it is adjacent in q. An OPT adjacent SWAP changes the inversion status of exactly the swapped token pair in the potential, changing its contribution by at most B. Every other affected pair contains one of the two exchanged tokens; the weight changes by at most one since their ranks change by one, and the inversion status is unchanged. The resulting potential increase is at most B+2(n-2) <= B+2n.

Suppose the requested endpoints in p are separated by g>0 intermediate tokens. Every intermediate token has target rank either below both requested endpoints or above both, since the endpoints are adjacent in q. Let the low/high counts be L,H with L+H=g.

Move the left endpoint across all intermediates to meet the right endpoint. Every low-token crossing removes an inversion with weight B-r_low; every high crossing adds one with weight B-r_left. If L>=H, each low weight exceeds the high weight by at least one. Pair H lows with the H highs; the total decrease is at least H+(L-H)(B-n+1) >= g/2. This argument applies regardless of whether the endpoint orientation in p matches q.

If H>L, instead move the right endpoint left through all intermediates: each high crossing removes an inversion of weight at least B-(n-1), each low crossing adds an inversion of weight at most B. Decrease is at least B(H-L)-(n-1)H >= n²-(n-1)(n-2) >= g/2. Either entire endpoint meeting path is strictly distance-reducing and uses exactly g SWAPs.

Execute the gate in both p and q (no layout change). Repeat for every gate. Thus the sum of our JIT swaps is at most twice the sum of potential decreases, which cannot exceed the potential added by OPT's swaps since the initial value is zero and final value nonnegative. Hence cost <=2(B+2n)OPT as claimed. QED.

The reference optimum is used only to establish an existence bound, not as an efficient JIT algorithm. Whether the width-independent tight factor two extends to repeated/overlapping gates remains open. The finite searches in RESULTS.md did not establish it.
