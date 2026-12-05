# Exact characterization by automorphism-orbit geodesics

Let G be a finite connected simple hardware graph with exactly one logical token per vertex. Layout x is a bijection from physical vertices to token labels. Unit-cost swaps on edges; ordered two-token interactions; any initial layout, free final layout. A swap is JIT for next requested pair g if it strictly decreases their graph distance. A graph is *universally JIT-optimal* if for every finite stream an optimal route exists using only such swaps.

For a desired layout y, write A_y for all layouts inducing the same logical adjacency graph as y (equivalently, the orbit of y under hardware automorphisms). Let d(x,A_y) be ordinary minimum hardware swaps to that orbit. All layouts in A_y admit exactly the same interactions, and subsequent routes can be transported by relabeling physical vertices via the automorphism.

## Theorem (finite iff characterization)

G is universally JIT-optimal iff, for every x, y and pair g adjacent in y but nonadjacent in x, some hardware swap x→z both strictly decreases g's physical distance and satisfies d(z,A_y)=d(x,A_y)-1.

It suffices to take y=identity, by renaming logical tokens. Thus one multi-source BFS from all automorphisms in the permutation graph, followed by a finite scan of all placements and target edges, decides the entire unbounded-stream property.

Proof of sufficiency: take an optimal route for a nonempty stream. If the first gate is executable now, execute immediately and move its preceding swaps after it (or omit them at termination); this cannot increase cost. Otherwise let y be its placement at execution. The criterion yields a reducing first swap on a shortest route to A_y. Replacing the original pre-gate route by this path and transporting the suffix by a hardware automorphism cannot increase cost. Apply the same argument at each remaining decision; induct on the sum of remaining optimum swaps and gates. This yields an optimal JIT route.

Proof of necessity: suppose the criterion fails at x,y,g, with d=d(x,A_y). Construct a stream beginning with g, followed by d+1 copies of a list containing every logical edge of y. An unrestricted route of cost d exists: move directly to A_y and execute everything. Any route using ≤d swaps has a whole copy of that edge list with no internal swaps (take disjoint intervals from first to last gate within each copy). Its placement enables every edge of y, hence belongs to A_y because the logical adjacency graph has exactly |E(G)| edges. Therefore it must reach A_y in exactly d swaps. Its first swap would have to lie on a shortest path to A_y. No JIT first swap does, so JIT cannot achieve cost d. For n=2 the condition is vacuous. QED.

Quantitative witness length: at most 1+(d+1)|E(G)| interactions. This is constructive, and does not rely on a cap on suffix-state closure.

## Diameter-two reduction

If G has diameter at most two, it suffices to check the criterion at orbit distance **≤2**. Necessity is trivial. For sufficiency, fix x,y,g as above and take a shortest route from x to A_y. Choose one in which g first becomes adjacent as early as possible. If the first resolving move is not the first swap, consider the two swaps immediately preceding and including that first resolving move. Their start u has g nonadjacent; their final layout v has g adjacent. Distance from u to A_v must be exactly two: a shorter route to that orbit, followed by the automorphism-transported remaining route to A_y, would contradict shortestness. The local criterion at distance two supplies a first swap decreasing g's distance. Since diameter≤2, this makes g adjacent immediately. Complete the remaining geodesic step to A_v and transport the suffix. The result is an equally short route to A_y where g becomes adjacent earlier, contradiction. Therefore there is a geodesic first move resolving the pair. QED.

This proves a bounded-distance obstruction for all diameter-two graphs but not a complete structural classification of which graphs satisfy that local condition. For larger diameters, no analogous bounded-distance theorem is proved here.

## Anticipation budget extension

Allow up to k swaps per gate that fail to strictly decrease its current distance, before executing that gate; all other swaps are JIT. Let J(x,g) be the minimum number of such swaps on a geodesic prefix from x toward A_identity until g first becomes adjacent, assuming g is a target edge. Its exact recurrence is J=0 when adjacent; otherwise J(x,g)=min over orbit-distance-decreasing moves x→z of [1{dist_g(z)≥dist_g(x)}+J(z,g)]. The minimum universal k equals max over x,g of J. Sufficiency uses a geodesic to an optimal first-gate target then executes as soon as adjacent and inducts on future gates; necessity uses the same repeated-edge forcing stream, which requires a shortest path and imposes this budget on the first gate. If the gate is executed later than first adjacency, its count cannot be lower. This is an exact worst-case measure of required anticipatory moves, not online greedy or average overhead.

The unrestricted transposition (all-pairs) metric characterization and the structural join-family theorem are separate results in theory/. The explicit graph-family conjecture remains subject to necessity proof.
