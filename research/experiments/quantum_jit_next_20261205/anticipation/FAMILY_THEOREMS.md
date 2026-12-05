# Explicit high-anticipation graph families

Let A(G) denote the least global budget of non-distance-decreasing swaps *before any one gate* needed to retain an exactly optimal route for every ordered stream. The established orbit criterion turns a target-edge obstruction into an actual circuit witness by following it with enough complete repetitions of the target edge list.

## General upper bound

On a connected n-vertex graph of diameter Δ, every permutation is a product of at most n−1 arbitrary transpositions. A transposition of vertices at graph distance d≤Δ is realized along a shortest path by 2d−1 physical swaps (walk forward, restore intermediate vertices in reverse). Thus every layout has actual distance ≤(2Δ−1)(n−1) to its target automorphism orbit. For a violated gate at least one swap strictly decreases its operand distance before adjacency, so

$$A(G)\le (2\Delta-1)(n-1)-1$$

for any connected G with n≥2. If no violated target pair exists A=0. Combined with the exact line formula, arbitrary connected graph maximum grows as Θ(n²). For each fixed diameter the maximum is O(n).

## Diameter-two fan-broom family: linear lower bound

For m≥3, start with m-vertex stem path at physical 0,1,…,m−1. Attach two extra leaf vertices at 0. Add a universal hub adjacent to every vertex of this tree. This connected graph G_m has n=m+3 and diameter2. Its hub is uniquely universal (the tree beneath it has no universal vertex for m≥3). Removing hub leaves an asymmetric stem with unique degree3 branching at0, so the only possible automorphisms are swapping the two extra leaves; stem and hub are fixed.

Initial labels on stem are [1,2,…,m−1,0], with all other labels fixed. The next requested target edge is (0,1), at distance2.

Target identity is distance m−1 in the unrestricted (all-pairs) transposition metric because the stem permutation is a single m-cycle. The other automorphism (leaf exchange) has one more transposition in a disjoint cycle. Identity is achieved by m−1 physical swaps along stem, moving label0 left. Therefore hardware distance to target orbit is exactly m−1, and identity is the unique optimal target.

Every shortest physical route to identity uses exactly m−1 transpositions. Each must split a cycle of its remaining destination permutation, since the free transposition distance also equals m−1. No such swap can touch fixed outside positions (hub or leaf gadget). Within stem, the only inversion in the shifted layout is between 0 and each preceding label, and adjacent inversion swaps must move 0 left one position at a time. Thus the unique geodesic performs m−2 swaps before token0 beside token1. The first m−3 leave physical operand distance2 (a hub shortcut exists but its use would increase optimum swap count); final approach changes 2→1. By forcing-target orbit criterion,

$$A(G_m)\ge m-3=n-6.$$

The family matches the universal fixed-diameter upper bound in order of growth: maximum A among diameter-two graphs is Θ(n), despite the existence of a local two-swap criterion deciding whether A=0 in this class. This distinction is important: a small obstruction certificate does not imply a small budget sufficient for exactly optimal routing.

## Broom tree family: quadratic lower bound

Take just the stem and two leaves, B_m, n=m+2, m≥3. Its only nontrivial automorphism exchanges those leaves. On the stem choose balanced consecutive labels a,a+1 (a=floor((m−2)/2)) with L=a lows and H=m−a−2 highs. Place labels as [a, highs ascending, lows ascending, a+1]. Fix leaf labels. Let K=LH=floor((m−2)²/4). The inversion count along the stem is I=K+L+H.

Every token's inversions are all on one side (lows move left, highs move right, first operand moves right, last operand left), so the sum of absolute displacement to identity equals 2I. This is also the exact sum of physical distances because stem is geodesic and extra labels are fixed. The earthmover lower bound (half sum token distances to destination) therefore certifies I swaps necessary, and ordinary inversion sorting achieves I. Leaf-exchange target increases sum by a positive amount, so identity is the unique optimal orbit destination.

Any optimum must lower token distance by exactly2 every swap. It cannot touch any already-fixed leaf token. Therefore every optimum is stem-only adjacent inversion sorting. As in PATH_THEOREM, each initially preceding high/low pair must cross before operands adjacent; all K are non-distance-decreasing. Thus A(B_m)≥floor((m−2)²/4)=Θ(n²). This family is not the exact maximum for given n; only lower bound established.

## Rectangular grids: quadratic on narrow ladders, linear on near-square

For rectangular grid ℓ×m with ℓ≥2,m≥3,ℓ≠m, permute any single row using the same balanced H-before-L witness, leave other rows fixed. All affected token distances to identity are horizontal. Manhattan-distance lower bound equals I=LH+L+H=floor(m²/4)−1, achieved by ordinary row inversion sorting.

Possible target automorphisms are identity, horizontal mirror (reverse columns), vertical mirror (reverse rows), and their product. Horizontal mirror costs at least floor(m²/4)>I just in one unaffected row (which exists as ℓ≥2), even when combined with vertical mirror. Vertical mirror has exactly the same aggregate horizontal token displacement as identity and strictly positive extra vertical displacement, so identity uniquely optimal.

Every optimal swap must lower sum Manhattan distance by exactly2. All other tokens already at their destinations, so are untouched. Every optimum is thus restricted to original row, where distance-reducing gate swaps are precisely ordinary row approach swaps. The same K crossings are non-distance-decreasing, giving

$$A(Grid_{\ell,m})\ge\lfloor(m-2)^2/4\rfloor.$$

In particular 2×m ladder grids have Θ(n²) budget (n=2m), by general upper bound. Near-square grids m×(m+1) have Ω(n) budget, while general diameter upper bound gives O(n^{3/2}); exact asymptotic for these grids remains open. Square grids would require handling additional diagonal-exchange automorphisms; not asserted here.

All these proofs use explicit optimal witness distances, not extrapolation from finite census. Each target-edge example converts to an ordered stream with length at most 1+(d+1)|E| by forcing orbit as established previously.
