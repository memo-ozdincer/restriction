---
title: "When Does Optimal Qubit Routing Need to Anticipate? A Structural Characterization"
author: Memo Ozdincer
date: December 2026
---

# Abstract {.unnumbered}

When routing an ordered stream of two-qubit interactions on a hardware graph, swaps that do not bring the next pair closer may be essential to an optimal global route. We characterize exactly when such anticipation is unnecessary for every stream and initial layout: the complement components must be cliques or five-cycles, or the hardware must be the four-vertex path. The proof reduces the unrestricted stream problem to shortest paths to a hardware-automorphism orbit, giving a quadratic recognition algorithm. The classification is invariant under free initial placement, precedence DAGs, and disjoint-gate commutation; it also yields a linear-time exact cost evaluator on stars. For fixed initial placement we determine the exact universal anticipation budget on paths and the sharp leading quadratic coefficient over connected graphs, and derive competitive bounds depending on the swap-support locality of a reference route. Parallel matching-layer costs change the classification. These results concern existential optimality for unit SWAPs and zero-cost interactions, not arbitrary greedy tie choices, or full physical circuit depth.

# Introduction

A sequence of hardware swaps makes a requested interaction executable. Some swaps may rearrange other tokens without bringing the requested pair closer. The question is whether such locally unhelpful swaps are ever necessary to achieve the minimum total SWAP count. Qubit routing is a global combinatorial problem: even on a path, optimizing a sequence is harder than routing a single pair. Lookahead heuristics can anticipate later gates, but their behavior does not characterize when anticipation can be omitted from an optimal search space.

The difficulty of a universal statement is that the number of future interactions is unbounded, and the target is a succession of adjacency constraints rather than one specified final permutation. We instead consider the orbit of a layout under hardware automorphisms. Any two layouts in an orbit enable exactly the same logical interactions and have transferable future routes. Repeated interaction rounds force entry into a chosen orbit, making a local geodesic obstruction equivalent to a failure on a whole finite stream.

This reduction produces an exact graph-theoretic boundary, not a heuristic or a claim that routing becomes easy on every positive graph. Complete joins of independent sets and pentagons admit a globally optimal distance-decreasing route. Small local obstructions force the converse, apart from the four-vertex path. On paths, the absence of universal optimality motivates a quantitative question: how many nondecreasing swaps must an optimum be allowed, and how expensive is the restriction?

We contribute (i) the complete serial graph classification and a finite orbit criterion; (ii) robustness to initial placement and scheduling, with an exact star algorithm; (iii) exact path anticipation and asymptotically sharp graph extremal bounds; and (iv) competitive bounds controlled by local swap support and a contrast with parallel matching layers. Independent finite enumerations verify the local cases and many entire graph populations. The deductive proofs do not extrapolate the classification from those enumerations.

# Model and main theorem

There is one token per physical vertex. A hardware edge supports either a unit-cost swap or a requested interaction at zero swap cost. Layouts are bijections, the gate order is fixed, and the final layout is free. The distance in the JIT rule is shortest-path distance between the two current physical positions. Universal optimality is an existence statement about each instance; the choice between two distance-reducing swaps may depend on later gates.

**Theorem 1.** A connected, finite, undirected simple graph has universal JIT optimality exactly when it is the path on four vertices, or each connected component of its complement is a clique or a five-cycle. Thus the latter family is the complete join of independent sets and pentagons.

![Examples of the serial classification: the exceptional four-vertex path and pentagon are positive; the five-vertex path is negative. The topology, not a specific interaction stream, is classified.](graph_classes.pdf){width=88%}

**Recognition.** Check the four-vertex exception by its degrees and connectivity. Otherwise traverse the complement graph. For each component of size $s$, accept a clique if every internal degree is $s-1$, or accept a pentagon if $s=5$ and all five degrees are two. Connectivity of each inspected component is part of the traversal. Reading an adjacency matrix, traversing its complement, and counting degrees take $O(n^2)$ time.

**Terminology.** Ciardo uses “JIT-exact” for deferred materialization of scheduling prerequisites on a frozen five-qubit IQM Spark star, with a hardware objective incorporating noise and makespan. Here the objective is total edge swaps for an ordered interaction stream. [Ciardo, Politecnico di Torino, October 2026](https://webthesis.biblio.polito.it/42524/).

# A linear-time evaluator on every star

Write $c$ for the logical token at the center. A request $G=\{a,b\}$ can execute exactly when $c\in G$. A single swap moves any desired leaf token to the center. The rest of the leaf order can therefore be discarded. Starting from the empty suffix, maintain its optimal cost from every center position in the form

$$V(c)=k+\mathbf{1}_{c\notin S}.$$

Initially $k=0$ and $S$ is the entire token set. Prepending a request gives the unrestricted Bellman update
$$V'(c)=\min_{t\in G}\bigl(\mathbf{1}_{c\ne t}+V(t)\bigr).$$
Any service of this request has some center $t\in G$ at execution, and the indicated movement cost is attainable. If $S\cap G$ is nonempty, the new minimizing set is $S\cap G$ and the minimum remains $k$. Otherwise the minimum increases by one and the minimizing set becomes $G$. When the current center already belongs to $G$, staying incurs at most the cost of changing center, since the suffix values differ by at most one. When it lies outside $G$, moving a minimizing endpoint to the center reduces the pair distance from two to one. Induction gives both the unrestricted optimum and an optimal JIT choice. After the first backward update, $S$ contains at most two tokens. A backward scan over $m$ requests takes $O(m)$ time and $O(1)$ auxiliary space for the exact value, including the final charge for the supplied initial center. The recurrence is an instance of uniform-metric service with request sets. [Related metrical service systems](https://drops.dagstuhl.de/storage/00lipics/lipics-vol392-approx-random2026/html/LIPIcs.APPROX-RANDOM.2026.11/LIPIcs.APPROX-RANDOM.2026.11.html).

# Proof of the characterization

We first characterize universal optimality by shortest paths to an automorphism orbit, then prove sufficiency under complete joins and necessity by local obstructions. Permutations displayed as lists map physical positions to token labels.

## Orbit-geodesic equivalence

For a connected undirected simple graph G, identify logical token labels with vertices. Let A be the automorphisms of G, viewed as target layouts. Define d(x,A) as minimum physical-edge transpositions to reach A. A logical pair g in E(G) is violated at x if its current positions are nonadjacent. For arbitrary target layout, one can relabel logical vertices to identify it with the identity target, hence the criterion below suffices on this single orbit.

**Criterion:** Universal fixed-order JIT is equivalent to: for every x and violated g in E(G), there exists an edge transposition s with d(xs,A)=d(x,A)-1 that strictly decreases the distance of the current two g operands.

*Necessity:* If none, set D=d(x,A). Execute g followed by D+1 copies of a fixed listing of every edge of G. Unrestricted reaches A in D swaps, then executes all gates. Any solution of ≤D swaps must have at least one full zero-swap edge-list copy; its layout then realizes every logical edge and must be an automorphism (bijection preserves the number of edges). Thus it must reach A with ≤D swaps. A JIT first move cannot do so, by the assumed lack of a d-decreasing JIT swap. This contradicts universal optimality.

*Sufficiency:* For the first unexecuted gate, choose an optimal unrestricted route and its layout y when that gate executes. Relabel by y so the target orbit corresponds to A. If the gate is already executable, execute it at once and retain all intervening swaps before the next gate. Otherwise, the criterion gives a JIT first swap and decreases distance to the orbit of y by one. A shortest route to that orbit followed by the remaining optimal suffix, transported by its physical automorphism, is no longer than the original optimum. Repeat while the next gate is nonadjacent, until executing it; recurse on the remaining sequence.

## Strong metric property and its full characterization

Let D(x,A) be minimum number of *arbitrary* transpositions to reach A (not necessarily physical edges). Necessarily D≤d. Call a graph strong-metric if equality holds for all layouts.

**Lemma:** G is strong-metric iff every nonedge transposition t is an automorphism, or is equivalent modulo a graph automorphism to a single physical-edge transposition s. Necessity follows by testing x=t (D≤1). For sufficiency, choose any D-decreasing transposition; if it is already a physical edge, take it. If it is an automorphism, it preserves D and cannot decrease distance. Otherwise replace with its equivalent physical edge; the resulting layouts differ by an automorphism of the hardware, which preserves D. Induction gives a physical route of length D. This argument uses the physical-position action of swap/automorphism; replace by the inverse equivalent if using opposite composition convention.

**Theorem:** Strong-metric graphs are exactly those whose complement is a disjoint union of cliques and five-cycles.

Proof in the complement H. Every edge uv must either be a true-twin pair (transposition itself an automorphism), or pair with a nonedge xy so that (uv)(xy) is an automorphism. The transpositions cannot overlap: if they did, the product would be a 3-cycle on a triple containing both an edge and a nonedge, inconsistent with automorphism. For a non-twin edge uv, the vertices x,y are uniquely the exclusive neighbors of u,v respectively (excluding the endpoints); all other vertices must have identical adjacency to u,v. As xy is a nonedge, the four vertices induce P4 x-u-v-y, and the paired reflection fixes every other vertex. In particular adjacent vertices always have equal degree, so each component is regular.

True-twin equivalence classes are cliques. If a non-twin edge uv exists, edge u-x is non-twin because v distinguishes its endpoints. Its exclusive neighbor set on u's side contains the whole true-twin class of v; hence v's class is singleton. Symmetrically u's class is singleton. Thus any true-twin class of size>1 has no edges to another equivalence class: each such connected component is a clique.

Now consider a nonclique component (all classes singleton). If uv has a common neighbor w, reflection (uv)(xy) fixes w, making its adjacency to x and y equal. If w is adjacent to neither, u-x has at least two exclusive neighbors v,w, a contradiction. If w is adjacent to both, w-x has at least two exclusive neighbors v,y, also impossible since x is adjacent to neither. Hence the component is triangle-free. Every edge has precisely one exclusive neighbor at each endpoint and no common neighbor, so the component is 2-regular, a cycle. C4 fails because x,y adjacent, and cycles of length ≥6 fail the reflection because x,y differ in their other external neighbors. Only C5 passes (reflection fixes the remaining vertex). Conversely each clique edge is true-twin; each C5 edge admits the stated reflection. These local automorphisms extend trivially across components. QED.

## Arbitrary joins: full positive infinite family

A graph is called **strong JIT** if D=d for every layout and it satisfies the orbit criterion. A singleton and independent graph are treated as strong internally: every internal permutation is automorphism and there are no edges/violations. For C5, exact finite checking establishes both conditions; see the twelve pentagon orbit representatives in Appendix B and the strong-metric characterization above.

**Join theorem:** Suppose G is the complete join of internally strong-JIT blocks B_i, of internal diameter ≤2 when connected (independent blocks allowed). Then G is strong JIT.

The classification of strong-metric graphs already proves D=d for the clique-complement/pentagon family. The following argument additionally proves closure under joins (including D=d in general). Choose a minimizing destination permutation pi, taking each current position to the desired position of its token in any final layout in A. Its unrestricted distance is n minus its cycle count. Any transposition between two positions in the same cycle splits that cycle, hence decreases D by exactly one (lower bound by metric triangle inequality). If pi has a cycle crossing blocks, one can select an edge transposition between two distinct blocks in that cycle. Otherwise pi consists of internal cycles. Since local automorphisms extend globally, each restricted pi must minimize unrestricted distance over its local automorphism choices; use the local equality D_i=d_i to find an internal decreasing edge transposition. Induction yields d=D.

For a violated pair with current positions i,j, both are in the same block B (different blocks adjacent). Their distance in G is two. If either endpoint's pi cycle contains a vertex outside B, swap that endpoint with such a vertex: this legal cross-block swap splits the cycle and makes the pair adjacent. Otherwise both cycles remain within B. The final pair positions pi(i),pi(j) are consequently both in B and are adjacent there, so B is not independent. Let rho be the first-return permutation of pi on B, formed by deleting all vertices outside B from the cycles (discard cycles entirely outside B). It agrees with pi on the two entirely internal operand cycles. For any local automorphism sigma, first-return of sigma*pi on B is sigma*rho: paths outside B are unchanged until their return, then sigma changes that destination. Moreover the cycle count difference globally equals the cycle count difference locally because cycles meeting B correspond bijectively before and after modification, and cycles avoiding B are untouched. Thus rho minimizes unrestricted transposition distance over all local automorphism choices. Treat rho as the local layout of token labels equal to their target positions. Its current operands at i,j are violated, yet their labels rho(i),rho(j) are adjacent. Local strong JIT gives a legal internal transposition between positions u,v that reduces local D and makes the pair adjacent (diameter≤2). Choose a locally optimal destination permutation after that swap; before the swap, its adjusted rho is optimal with u,v in the same cycle (transposition changes cycle count by exactly one, and distance decreases by one). Apply the corresponding local automorphism to pi. It preserves global optimality and its first-return permutation puts u,v in the same cycle, so the global swap also decreases D exactly one. Since the current pair becomes adjacent, this is a JIT swap. QED.

**Corollary:** Every graph whose complement consists of cliques and five-cycles is universally JIT-optimal, at all widths (connected graph assumed). In particular wheels obtained by joining C5 to any clique or independent parts, and joins of multiple C5 blocks, are covered. Conversely, these are exactly universal graphs satisfying d=D. We prove necessity below.



## Why seven vertices suffice for the local lemmas

Fix the four named vertices of a generating motif, with the layout equal to the identity elsewhere. The motif gives a correction in at most two swaps, and supplies a common neighbor of the operands of the violated gate. A successful JIT first swap must move one operand onto a common neighbor. Its support therefore adds at most one new vertex. A remaining correction adds at most two more. The union of the motif and swap endpoints has at most seven vertices, is invariant under the product permutation, and the product fixes every exterior vertex. Restricting a global automorphism preserves every internal edge and nonedge and inherits triangle or pentagon exclusions when imposed. Thus the finite relaxation contains every possible global correction after relabeling. Some locally consistent permutations may fail on exterior adjacency; subsequent arguments use only the necessary survivor patterns and the original global automorphism. Appendix A derives the relevant patterns by hand.

## Case 1: paw lemma, and graphs with an induced paw

Write induced paw vertices physical 0,1,2,3 with center0, triangle0,1,2, pendant 3. Required edges 01, 02, 03, 12; nonedges 13, 23. Layout p=[2,1,3,0], identity elsewhere; next logical gate01 lies at positions3,1 (distance2 via0). Correct with swaps02,03 in that order. Appendix A gives only two repair patterns, swaps03 and14 in either order for an additional vertex4; their common q=(14)(23) is an automorphism. Thus transposition23 is equivalent modulo automorphism to edge14. By symmetry the same holds for nonedge13.

In complement H the paw lemma says every induced P3 with isolated witness a forces both path edges to be replaceable by nonedge transpositions as in the strong-metric lemma. Write path b-d-c. The non-twin edge db has exclusive neighbors c and x (one each) and automorphism f=(db)(cx), where x is adjacent to b but not d or c. Likewise edge dc has exclusive neighbors b,y and automorphism h=(dc)(by), where y adjacent to c but not d or b. Necessarily x≠y, since x adjacent b but not c and y vice versa. Reflection f fixes y and preserves c-y, yielding x-y. These five vertices induce C5 x-b-d-c-y-x (all other pairs forbidden by exclusive-neighbor constraints). The distinct reflections f,h generate a transitive action on the five vertices and fix every outside vertex. Every external vertex is therefore adjacent in H either to all five (type Y) or to none (type X). The isolated witness a belongs to X.

If z of type Y is nonadjacent in H to any w of type X, choose two nonadjacent cycle vertices u,v. Then u-z-v is an induced H P3 with isolated witness w. Paw rule forces edge uz to be replaceable. Impossible: z has at least two exclusive neighbors relative to u among cycle vertices (u has only two internal neighbors while z adjacent to all five). Consequently H has every edge between Y and X and between Y and the cycle, so Y has no G-edge to the cycle or X. Connectedness of G and nonempty cycle imply Y empty. The cycle is a whole H component.

All remaining non-twin H edges have an exclusive neighbor yielding induced P3 in their own component. Any vertex of the isolated C5 component is an isolated witness to the P3. Paw rule makes all such edges replaceable. Edges inside C5 satisfy replacement property, and twin H edges are automorphic transpositions. Thus G has strong metric, whose characterization in the strong-metric characterization above gives H disjoint union of cliques and C5.

## Case 2: paw-free graphs

A connected paw-free graph is triangle-free or complete multipartite (Olariu, [Paw-free graphs](https://www.sciencedirect.com/science/article/abs/pii/0020019088901433)). Elementary proof: if a triangle exists, choose maximal induced complete multipartite vertex set S with at least three parts. Any outside vertex v attached to S has uniform adjacency within each part: otherwise choose adjacent u and nonadjacent w of one part and y,z from two other parts. Triangles u,y,z and w,y,z and paw-freeness force v adjacent to both y,z; then triangle v,u,y and pendant w induces a paw. Given uniformity, v can be nonadjacent to at most one part (one neighbor part and two nonneighbor parts would induce paw). Add v as singleton or into its unique nonneighbor part, contradict maximality. Connectedness forces S to be whole graph. Complete multipartite already covered; assume triangle-free for remainder.

## Case 3: triangle-free graphs containing C5

Every induced P4 on vertices a-c-d-b (physical labels0=a,1=b,2=c,3=d), whose endpoints a,b are distance2, admits witness p=(a c)(b d) physical swaps, layout [c,d,a,b]; next logical gate cd at positions a,b. Two-swap correction to identity, but neither original swap alone makes endpoints adjacent. The local lemma for p4 enforces triangle-freeness and gives only two possible repair pairs: swap a with common neighbor x then a,c; or swap b with common neighbor x then b,d. Resulting automorphisms (b d)(c x) fixing a, and (a c)(d x) fixing b, respectively. Here x and the four vertices form induced C5 (a-x,b-x required; c-x,d-x forbidden by triangle-free).

For a P4 obtained by omitting vertex x_0 from existing C5, endpoints a,b already have common neighbor x_0, hence distance2. Checker requires some common neighbor x and reflection q. Necessarily x=x_0: if a different x used, x_0 fixed by q, which swaps at least one endpoint (say b) with its internal path neighbor d. Then x_0 adjacent both to b and d, forming triangle as b-d edge. Each of five P4s in original C5 therefore requires one of its two endpoint-fixing reflections to extend as automorphism fixing all vertices outside cycle. At least two distinct reflections are required (one fixed vertex cannot be endpoint of every P4). Their compositions generate nonidentity rotation of prime-length C5, hence transitive action. External vertices must be adjacent either to all or none of C5; all would create triangle. Connectedness forces whole G=C5.

## Case 4: triangle-free and C5-free graphs with degree ≥3

Choose induced claw with center b and arbitrary leaves a,c,e (labels a=0,b=1,c=2,e=3). Layout p=[b,c,a,e], identity elsewhere; next logical gate b-e presently at a,e distance2 via b. Two-swap correction exists (b,c then a,b). Appendix A, under the triangle and pentagon exclusions, yields these possibilities for q=p s t:

| n support | q (image list) | Consequence |
|---|---|---|
|4|[2,1,0,3]|(a c) automorphism ⇒ false twins|
|4|[3,1,0,2]|three-cycle on leaves a,c,e ⇒ external adjacencies equal, false twins|
|5|[2,4,0,3,1]|(a c)(b x), both a,c adjacent to both b,x (forced), other vertices fixed ⇒ false twins|
|6|[2,1,0,3,5,4]|(a c)(x y), x-y edge; false twins or impossible|
|6|[1,2,5,4,3,0]|forced K3,3, two nontrivial automorphism cycles lengths4 and2, each contains edge|
|6|[1,2,4,5,0,3]|same K3,3 up to x,y exchange|

Fourth row: if a,c are not false twins, differing adjacencies occur only between them and x,y (all other vertices fixed by q). Since x-y edge and G triangle-free, reflection forces a to one of x,y and c to other, cross adjacencies absent. Then a-x-y-c-b-a is forbidden C5 (swap x,y names if necessary). Thus a,c false twins.

Last two rows: forced K3,3. Every outside vertex fixed by q is adjacent either to all or none of each nontrivial vertex orbit. Both orbits contain a G-edge, so triangle-freeness requires no outside adjacency to either orbit. Connectedness forces whole G=K3,3. Leaves a,c false twins there. Forced complete-bipartite edges exhaust possible edges within support since any within-part edge would form triangle.

Hence for every center b of degree≥3, every pair of neighbors are false twins (identical open neighborhoods). Let T=N(b); vertices in T have identical neighborhood S containing b. Every v in S is adjacent precisely to all T: since |T|≥3, v has degree≥3 and all its neighbors are false twins; any additional neighbor w would satisfy N(w)=S=N(t) for t∈T, implying w adjacent b and belongs to T, contradiction. Vertices in T have neighborhood exactly S by construction. So S∪T is a connected component $K_{|S|,|T|}$; connected G is this complete bipartite graph.



## Paths, cycles and conclusion

A connected graph of maximum degree two is a path or a cycle. The four-vertex path and pentagon pass the orbit criterion by the explicit certificates in Appendix B; shorter paths and the triangle and square belong to the complete-multipartite family. Appendix B constructs a distance-three obstruction for every path of order at least five and every cycle of order at least six. Together with the preceding cases and the join theorem this proves Theorem 1. Moreover, the converse uses obstructions at orbit SWAP distance at most two for non-path/non-cycle negative graphs, and at most three otherwise. These are orbit-distance bounds, not bounds on the length of a forcing interaction stream.

## Exhaustive verification of the two-pentagon join

For ten physical vertices, encode a layout by the ten unordered physical pairs corresponding to the nonedges of the logical target. These form two disjoint pentagons. Two layouts give the same encoding exactly when they differ by a target automorphism. There are $10!/(2!\cdot10^2)=18{,}144$ encodings. Each of the 35 hardware-edge swaps simply permutes the pair bits. Breadth-first search from the target encoding reached all 18,144 states; at distances zero to six the layer sizes were 1, 35, 485, 3,227, 9,285, 5,011 and 100. For each physical nonedge occupied by a desired logical edge, we tested all distance-decreasing successors until finding one that made the pair adjacent. All 141,120 state–interaction checks succeeded. This exhausts all 3,628,800 labeled layouts by symmetry. It independently tests the two-block instance of the join theorem.

The finite support audit also reproduced every saved case on all 32,768 paw support completions, 2,043 claw completions satisfying the exclusions, and 2,177 triangle-free path completions. A separate Lean certificate checks the normalized repair lists by kernel reduction. The support reduction and the graph-theoretic deductions are given above and below. [Lean certificate and scope](https://github.com/memo-ozdincer/restriction/blob/b4875779/research/experiments/quantum_jit_refinement_20261205/lean_certificate/RESULTS.md).




# Robustness and arbitrary tie-breaking

The classification concerns the existence of a globally optimal JIT route. The stronger assertion that every JIT choice is optimal for every stream holds only on complete graphs. Indeed a connected noncomplete graph contains an induced path $u,v,w$. From the identity layout the first request $(u,w)$ can be served by either swap $(u,v)$ or $(v,w)$. Their resulting layouts induce different logical adjacency graphs, since their relative permutation cycles three vertices of an induced path and is not an automorphism. A second request executable in just one layout makes one choice cost one and the other at least two. Completeness gives the converse.

We next show that broadening the scheduling model does not remove the serial obstructions. The following arguments also apply to the matching-layer predicate defined below.


A finite instance consists of interactions on a precedence DAG. A *ready* gate has no unexecuted predecessor. Gates executable between swaps/layers only when ready and operands adjacent. No cost for gates, only serial swaps or matching layers. Eager JIT: repeatedly execute any ready adjacent gate without inserting swaps; if none is executable, a swap/layer must be JIT for at least one ready gate. Strict vs permissive still separate.

**Theorem:** Universal class for arbitrary precedence DAGs equals the ordered universal class, under the same routing cost/predicate. The same equality holds under the restriction that the DAG is induced solely by preserving source order of gates sharing a logical operand (all disjoint gates may commute).

Positive implication: start any current state in optimum unrestricted DAG route. If a ready gate already adjacent, move its execution to now without changing swaps or violating precedence; does not increase optimum. Repeat eagerly. If no ready adjacent, first gate executed by an unrestricted optimum is presently ready and nonadjacent. Choose its meeting layout in optimum; the ordered universal orbit property gives a JIT first swap/layer toward that meeting orbit extending to equally optimal route. Execute this swap/layer and repeat, decreasing remaining optimal cost or gate count. Thus eager JIT reaches optimum.

Negative implication for arbitrary DAG immediate, since chains valid. For genuine disjoint commutation, let p,g be ordered orbit obstruction with target hardware graph E, d its unrestricted orbit distance. Replace one forcing round (listing all E) by a closed edge walk in line graph L(G) starting/ending at g and visiting every edge. Such walk exists since G connected; e.g. doubled traversal of spanning tree of L(G). Append d+1 such rounds after initial g. Every consecutive interaction shares a logical operand, including round boundaries; precedence generated by shared operands imposes entire order, even though all disjoint interactions are permitted to commute. Any route within d swaps/layers has a round with none inserted, so reaches A, contradicting no JIT-geodesic first move. Unrestricted can reach A in d before executing everything. Therefore genuine same-wire disjoint commutation does not enlarge universal graph class.

This is not a claim for additional commutations between operations sharing operands (e.g. some CNOT commutations), nor for interaction gates with positive depth cost or maximizing gate parallelism.

## Free initial placement

**Theorem:** Allowing arbitrary initial placement chosen without cost (with final placement still free) does not change the universal class, for serial/layer predicates and the above precedence models.

Ordered fixed-initial positive implies free-initial positive: choose the optimum unrestricted initial placement and apply result.

For negative converse, choose fixed-initial orbit witness p,g with target graph E and orbit distance d. Let E_p be the labeled logical edges physically executable in p. Prepend d+1 forcing rounds of every interaction in E_p, before initial bad gate g and d+1 target forcing rounds. Unrestricted chooses p as free initial placement, executes prefix without swaps, and routes from p to target orbit in d units, so total optimum <=d. Suppose a JIT free-initial route also costs <=d. At least one full prefix round has no inserted swaps/layers; there its placement realizes all E_p, i.e. lies in p's automorphism-equivalent class. Every remaining prefix gate is therefore already adjacent, and JIT cannot insert a swap/layer while its distance is1. Hence it arrives immediately before g in the same class, with <=d remaining budget. Target suffix still forces reaching A in <=d, impossible for witness JIT first step. Contradiction.

For same-wire precedence, choose prefix forcing rounds as closed edge walks in L(E_p) rooted at an edge incident to either endpoint of g. Such edge exists by connectedness. End prefix walk with that root edge, touching g. Target forcing walks rooted at g. Thus entire stream consists of a chain of same-operand dependencies. All arguments still hold.





# How much anticipation is necessary?


Allow up to $k$ swaps per gate that fail to strictly decrease its current distance, before executing that gate; all other swaps are JIT. Let $J(x,g)$ be the minimum number of such swaps on a geodesic prefix from $x$ toward the identity automorphism orbit $\mathcal A$ until $g$ first becomes adjacent, assuming $g$ is a target edge. Write $\delta_g(x)$ for the pair distance. Then $J=0$ when adjacent; otherwise
$$J(x,g)=\min_{z:\ d(z,\mathcal A)=d(x,\mathcal A)-1,\ z\sim x}
\left(\mathbf 1_{\delta_g(z)\ge\delta_g(x)}+J(z,g)\right).$$ The minimum universal k equals max over x,g of J. Sufficiency uses a geodesic to an optimal first-gate target then executes as soon as adjacent and inducts on future gates; necessity uses the same repeated-edge forcing stream, which requires a shortest path and imposes this budget on the first gate. If the gate is executed later than first adjacency, its count cannot be lower. This is an exact worst-case measure of required anticipatory moves, not online greedy or average overhead.

## Exact anticipation on paths

By definition, A(G) is the least k such that every ordered interaction stream has an optimal route with at most k non-distance-decreasing swaps before each gate, counted relative to its current operand distance.

**Theorem.** For n≥2,
$$
 A(P_n)=\max\{0,\lceil n(n-1)/4\rceil-n+1\}=n^2/4-O(n).
$$

**Proof.** Relabel logical tokens so the target orbit is identity and the reversed line. By the established anticipation orbit criterion, maximize over layouts x and target consecutive-label gate (a,a+1) the minimum number of non-decreasing swaps on an orbit geodesic before the gate first becomes adjacent.

Let T=n(n−1)/2, I the inversion count of x for ascending order. Adjacent swaps to identity have minimum count I (each decreases one inversion); those to reverse have count T−I. Thus any shortest orbit path chooses ascending when I<T/2, descending when I>T/2, either when equal.

Suppose first ascending is chosen. Denote the tokens strictly between the two operands in the initial layout as the interior (length s). Every interior token is either low (<a) or high (>a+1), because labels are consecutive. Define K as the number of high-before-low ordered pairs within that interval. Along a shortest route to ascending order:

- Every swap removes an inversion. A low initially between operands can leave that interval only to the left: leaving to the right would invert its correct relative order with the rightmost operand. Symmetrically a high can leave only to the right. This holds regardless of the operands' mutual order.
- If initially a high precedes a low inside the interval, the two tokens must exchange relative order before the operands become adjacent. In fact they must exchange before either can leave; the high must exit right, the low left. Their exchange is a swap of two nonoperand tokens and is non-distance-decreasing.
- Therefore at least K such swaps are required. Conversely, stable-sorting the interior into lows followed by highs takes exactly K adjacent high/low inversion swaps. Then move lows left across the left operand and highs right across the right operand, each an inversion-removing and gate-distance-decreasing swap. These moves lead to adjacency and each lies on an ascending geodesic, because they all reduce the inversion count by one. Thus the exact minimum anticipation before adjacency on ascending geodesics is K.

Write s=L+H for the numbers of low and high interior tokens (possibly both zero). Applying the same argument to descending order reverses the class roles: its exact anticipation is LH−K. The minimizing orientation rule above gives
$$
 J(x,a)=\begin{cases}
 K & I<T/2,\\
 LH-K & I>T/2,\\
 \min(K,LH-K) & I=T/2.
 \end{cases}
$$
For I<T/2, let B=ceil(T/2)−1 be the maximal integer allowed I. Each interior token contributes at least one distinct inversion with an operand, and the K high-low pairs are additional distinct inversions. Hence I≥K+s and
$$
 K\le\min(\lfloor s^2/4\rfloor,B-s).
$$
If s=n−2 this is at most B−n+2 = ceil(T/2)−n+1. If s≤n−3 it is at most floor((n−3)^2/4), no larger than B−n+2 for n≥5 (real difference (n−5)/4≥0; n=4 direct). Descending uniquely optimal is symmetric. On an orientation tie, J≤floor((n−2)^2/8), again at most B−n+2 for n≥6; n=2..5 direct. The budget is zero when n≤4 by the classification.

For tightness at n≥5, set s=n−2, choose a,a+1 balanced in label order so L=floor(s/2), H=ceil(s/2). Place a at the left endpoint, a+1 at the right endpoint, all other tokens inside; sort within low and high classes individually. A binary word with L lows, H highs realizes any integer inversion count in [0,LH], e.g. via adjacent swaps taking all-low-before-high to all-high-before-low. Choose K=B−s=ceil(T/2)−n+1, which lies in [0,LH] for n≥5. Then I=K+s=B<T/2 exactly, so ascending is unique nearest orientation; preceding calculation gives J=K. The general forcing-orbit stream consisting of gate(a,a+1) and B+1 copies of all consecutive logical pairs realizes this necessary per-gate budget, with unrestricted optimum B. This constructs a family of actual ordered streams, not merely a distance obstruction. QED.

**Interpretation.** Although earlier competitive-price result gives a linear *ratio* bound for line routing, the number of anticipatory swaps required by an exactly optimal route can be quadratic in hardware width. This is an absolute per-gate minimum; it does not mean JIT-only route cost ratio is quadratic.

**Example:** n=10, A=14; n=20, A=76; n=100, A=2376. The minimum unrestricted cost of the explicit forcing witness is B, approximately n²/4, with most of those swaps relating two nonoperand tokens before the first interaction.

## Extremal anticipation: a broom witness

Let B_m consist of path vertices 0,...,m−1 and two extra leaves at vertex0 (m≥3), n=m+2. Its target automorphism group swaps the two extra leaves, fixes stem. Write the leaf labels L_1=m and L_2=m+1. Consider initial stem layout

[ m−3, m−4, ..., 1, L_1, L_2, 0 ]

(the descending positive prefix is empty at m=3), and leaf labels m−2,m−1 in either order. Requested gate is (0,L_1). We prove its exact orbit distance and minimum anticipation are

$$d(x,A)=m(m+1)/2-1,\qquad J(x,(0,L_1))=m(m-1)/2=\binom m2.$$

### Weighted-list quotient

Represent layout as a list [two leaf slots, stem0,...,stem(m−1)]. Leaves may be reordered in the representation at zero cost, since physical leaf identities are symmetric and target orbit accepts either final order of L_1,L_2. A physical root-leaf swap is represented by reordering leaves if necessary then swapping slots1,2; physical stem swaps are usual adjacent list swaps. Thus any physical route gives a weighted adjacent-swap sequence with cost1 at every edge except edge(0,1) of the list, cost0. Conversely any such list sequence can be simulated with exactly its paid cost in the physical broom by tracking which real leaf is in each abstract slot. Cost-free list swaps are representation reorderings, not physical movements. Target list is [L_1,L_2,0,1,...,m−1] with arbitrary initial pair order of the leaf labels.

Projection deleting any token from every intermediate list turns a swap between two retained tokens into an adjacent transposition at either the same or a smaller index; its cost never increases (free swaps remain free, paid may become free). Swaps involving deleted tokens disappear.

### Exact distance, equality consequences

Choose any list route to target. Delete positive stem labels in decreasing order m−1,m−2,...,1, one at a time. At stage k, retained labels are L_1,L_2,0,1,...,k and initial list has k among first two slots (because original order of positives is decreasing except free order of initial leaf pair). Its final slot is k+2. It must traverse all unit-cost edges from slot1 through slot k+2, so its own paid swaps at this stage cost at least k+1. Deleting it leaves a valid smaller weighted-list route, whose retained operations cannot cost more than their corresponding pre-deletion operations. The remaining trio has minimum cost0 since its initial and target order both L_1,L_2,0. Hence full cost ≥ sum_{k=1}^{m−1}(k+1)=m(m+1)/2−1.

The bound is attained by repeatedly bubbling the largest remaining positive label rightward to its final slot (free-reorder to bucket slot1 if necessary), leaving that suffix fixed. Every stage costs exactly k+1. Thus the formula for orbit distance is exact.

For ANY optimum the preceding additive lower bound must be equality at every deletion stage. Three important consequences:

1. No paid event swapping two retained tokens may become free at deletion; otherwise at that stage cost would strictly exceed own-paid-largest plus projected cost, making the full lower bound strict.
2. In the projection deleting all labels greater than k, every paid swap involving the largest remaining k moves k one slot to the right (its initial and final positions require net k+1 paid rightward moves; equality gives no paid leftward moves). Free swaps only exchange slots0,1. In particular once k has at least two smaller labels before it in the full list, or equivalently lies at index≥2 in this projection, its projected position can never decrease thereafter.
3. No paid swaps can occur between two members of the distinguished trio L_1,L_2,0: all would remain paid in the trio projection by item1, whose route must have cost0. A paid swap of any positive k with a trio member must move k right, because after deleting larger labels it remains paid by item1 and item2 applies. Consequently the trio member moves left. The same holds for a paid swap of positive k with another smaller positive.

These properties concern every optimum, not only the explicit bubble-largest solver.

### First adjacency forces target orbit

Represent the initial two leaf slots in descending positive-label order, inserting a cost-free representation swap if necessary before following any optimal physical route. Then each positive label k initially precedes every smaller positive and all three distinguished labels. The trio starts in relative order L_1,L_2,0.

First observe that 0 never enters leaf bucket during an optimum: before its first entry no free swap can involve it; since no paid trio crossings, both L_1,L_2 must still precede it, so they would occupy both bucket slots if 0 entered from root. Such entry would swap two trio labels with positive cost, forbidden. Thus 0 always lies after both L labels. Moreover once a leaf label enters bucket, it cannot leave: swapping it out with a positive would move that positive left in a paid swap with a smaller label, forbidden; swapping with another trio member is forbidden as well.

Gate(0,L_1) cannot become adjacent while L_1 lies on the stem: it would then never have entered bucket, so still precedes L_2 in the list (their only possible relative-order exchange is free in the bucket). L_2 lies between L_1 and 0. The only remaining way for adjacency is 0 at root and L_1 in a leaf. Since L_2 precedes 0, L_2 is then the other leaf. At first adjacency the trio therefore occupy precisely the first three list slots.

Now prove all positive labels must be sorted by that time. Fix any k>0. At first gate adjacency it is after all three trio labels, whereas initially it was before every smaller label. Thus there has been a first crossing of k with a smaller label (positive lower than k or any trio member). Project out all labels larger than k. Immediately before this first crossing, k is at projected slot0, and immediately after at slot1, so the crossing is free in the projected weighted list. Item1 above implies that the original crossing was free too: k and the smaller label occupy the two actual leaf slots at that time. Every larger label ell>k lies outside bucket, to the right of both k and that smaller label. In the projection deleting labels larger than ell, ell now has at least two smaller labels before it, and its position can never decrease by item2. Therefore ell can never return to the physical leaf bucket (then it would have projected position≤1); reversing its order with k would require a paid swap moving ell left in its projection, also forbidden. Thus k permanently precedes each ell>k from this first crossing onward. Applying to each k shows all positives ascending by first adjacency.

Together with the trio occupying their target region, this says **the entire target orbit must already be reached at the first gate adjacency** on every optimal geodesic. All d paid swaps precede or include the first resolving move.

### Count anticipation

Label 0 moves left along stem on any optimum, since any swap with positive moves that positive right and no paid trio swaps allowed. It moves exactly m−1 times from far endpoint to root; all m−1 swaps strictly decrease distance to L_1 (which always lies earlier in stem or in a leaf). L_1 moves monotonically left on stem until it enters a leaf (again only paid swaps with positives, moving those right); each of its physical swaps strictly *increases* its distance to 0, which always lies further along stem. All other paid swaps leave both operands stationary. No effective physical swap between operands occurs. Exactly m−1 swaps decrease pair distance. Hence minimum nondecreasing count is d−(m−1)=binom(m,2).

By the forcing-target theorem, append d+1 complete ordered edge lists to initial requested gate to obtain an actual stream requiring this budget. Therefore

$$ A(B_m)\ge \binom{m}{2}=\binom{n-2}{2}. $$

For the extremal maximum over all connected graphs on n vertices, choose any spanning tree and fix target tokens one leaf at a time, removing each fixed leaf before routing the next. At m' remaining vertices, placing the chosen leaf's desired token costs at most m'−1 swaps. Inductively yields total ≤binom(n,2) for reaching any exact target permutation (a standard simple upper bound); reaching the target orbit cannot cost more. A violated gate's prefix has at least one decreasing move, so A(G)≤binom(n,2)−1. Thus

$$ \binom{n-2}{2}\le \max_{|V(G)|=n}A(G)\le\binom n2-1, $$

and the extremal asymptotic leading coefficient is **1/2**, i.e. max A(G)=n²/2−O(n). This is strictly stronger than the line coefficient $1/4$. The exact extremal additive term remains open.

![Exact path anticipation and extremal lower and upper bounds. The broom curve is the proved lower bound on the graph-wise maximum, not an assertion that it is the exact budget of every broom.](anticipation.pdf){width=82%}



## Other graph families

### General upper bound

On a connected n-vertex graph of diameter Δ, every permutation is a product of at most n−1 arbitrary transpositions. A transposition of vertices at graph distance d≤Δ is realized along a shortest path by 2d−1 physical swaps (walk forward, restore intermediate vertices in reverse). Thus every layout has actual distance ≤(2Δ−1)(n−1) to its target automorphism orbit. For a violated gate at least one swap strictly decreases its operand distance before adjacency, so

$$A(G)\le (2\Delta-1)(n-1)-1$$

for any connected G with n≥2. If no violated target pair exists A=0. Combined with the exact line formula, arbitrary connected graph maximum grows as Θ(n²). For each fixed diameter the maximum is O(n).

### Diameter-two fan-broom family: linear lower bound

For m≥3, start with m-vertex stem path at physical 0,1,…,m−1. Attach two extra leaf vertices at 0. Add a universal hub adjacent to every vertex of this tree. This connected graph G_m has n=m+3 and diameter2. Its hub is uniquely universal (the tree beneath it has no universal vertex for m≥3). Removing hub leaves an asymmetric stem with unique degree3 branching at0, so the only possible automorphisms are swapping the two extra leaves; stem and hub are fixed.

Initial labels on stem are [1,2,…,m−1,0], with all other labels fixed. The next requested target edge is (0,1), at distance2.

Target identity is distance m−1 in the unrestricted (all-pairs) transposition metric because the stem permutation is a single m-cycle. The other automorphism (leaf exchange) has one more transposition in a disjoint cycle. Identity is achieved by m−1 physical swaps along stem, moving label0 left. Therefore hardware distance to target orbit is exactly m−1, and identity is the unique optimal target.

Every shortest physical route to identity uses exactly m−1 transpositions. Each must split a cycle of its remaining destination permutation, since the free transposition distance also equals m−1. No such swap can touch fixed outside positions (hub or leaf gadget). Within stem, the only inversion in the shifted layout is between 0 and each preceding label, and adjacent inversion swaps must move 0 left one position at a time. Thus the unique geodesic performs m−2 swaps before token0 beside token1. The first m−3 leave physical operand distance2 (a hub shortcut exists but its use would increase optimum swap count); final approach changes 2 to 1. By forcing-target orbit criterion,

$$A(G_m)\ge m-3=n-6.$$

The family matches the universal fixed-diameter upper bound in order of growth: maximum A among diameter-two graphs is Θ(n), despite the existence of a local two-swap criterion deciding whether A=0 in this class. This distinction is important: a small obstruction certificate does not imply a small budget sufficient for exactly optimal routing.

### Rectangular grids: quadratic on narrow ladders, linear on near-square

For rectangular grid ℓ×m with ℓ≥2,m≥3,ℓ≠m, permute any single row using the same balanced H-before-L witness, leave other rows fixed. All affected token distances to identity are horizontal. Manhattan-distance lower bound equals I=LH+L+H=floor(m²/4)−1, achieved by ordinary row inversion sorting.

Possible target automorphisms are identity, horizontal mirror (reverse columns), vertical mirror (reverse rows), and their product. Horizontal mirror costs at least floor(m²/4)>I just in one unaffected row (which exists as ℓ≥2), even when combined with vertical mirror. Vertical mirror has exactly the same aggregate horizontal token displacement as identity and strictly positive extra vertical displacement, so identity uniquely optimal.

Every optimal swap must lower sum Manhattan distance by exactly2. All other tokens already at their destinations, so are untouched. Every optimum is thus restricted to original row, where distance-reducing gate swaps are precisely ordinary row approach swaps. The same K crossings are non-distance-decreasing, giving

$$A(Grid_{\ell,m})\ge\lfloor(m-2)^2/4\rfloor.$$

In particular 2×m ladder grids have Θ(n²) budget (n=2m), by general upper bound. Near-square grids m×(m+1) have Ω(n) budget, while general diameter upper bound gives O(n^{3/2}); exact asymptotic for these grids remains open. Square grids would require handling additional diagonal-exchange automorphisms; not asserted here.

All these proofs use explicit optimal witness distances, not extrapolation from finite census. Each target-edge example converts to an ordered stream with length at most 1+(d+1)|E| by forcing orbit as established previously.

# Competitive price of nonanticipation

Here the comparator is the total cost of an unrestricted optimum for a fixed stream. An absolute per-request anticipation budget is not a competitive ratio.

## Exact best-JIT formula for disjoint interactions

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



## A linear competitive bound

Consider arbitrary finite fixed-order two-token requests on an n-vertex line, unit adjacent SWAPs, arbitrary common initial layout and free final layout. JIT requires every SWAP before the next requested interaction to strictly decrease the operand distance. Best JIT knows the entire stream.

**Theorem.** For n≥3,

$$\mathrm{JIT}\le 2(n-2)\,\mathrm{OPT}.$$

The factor is at most linear in hardware width, independent of stream length and arbitrary overlapping/repeated gates. This improves the earlier quadratic weighted-Kendall result. Widths≤2 have zero routing cost trivially.

**Proof.** Fix an optimal unrestricted reference route. Let q denote the reference layout and p the layout of our JIT route. Give each token its rank in q. For an unordered set of three tokens, inspect their ranks when listed in physical order in p. Call the triple nonmonotone if that sequence is neither increasing nor decreasing. Define the nonnegative potential

    Φ(p,q) = 2 × number of nonmonotone triples.

Initially p=q, so Φ=0.

Advance the reference to its layout immediately before the next requested interaction. Under each adjacent reference SWAP, the two tokens' ranks are consecutive; only their relative rank comparison changes. Every triple not containing both tokens has exactly the same pattern as before. Only n−2 triples contain both tokens, so Φ can increase by at most 2(n−2) per reference SWAP.

Now the requested tokens have consecutive ranks in q. If already adjacent in p, execute immediately. Otherwise let L,R be their left and right physical tokens in p (their target rank orientation may be either direction), with exactly g>0 intermediate tokens. Consider the two extreme JIT outcomes p_L (move L all the way right until adjacent to R) and p_R (move R all the way left until adjacent to L). Both cost exactly g and use only strictly distance-reducing SWAPs. Neither exchanges L with R. We claim the exact identity

    [Φ(p,q)−Φ(p_L,q)] + [Φ(p,q)−Φ(p_R,q)] = 2g.

Partition triples into three groups:
- **Neither operand:** physical relative order is untouched in both routes, so each contributes zero.
- **Exactly one operand:** group two corresponding triples {L,x,y} and {R,x,y}. Since L,R have consecutive target ranks, their relative rank comparisons to x,y coincide when substituted for one another. Moving L all the way right makes its physical position relative to x,y the same as R's; the latter's order relative to x,y is unchanged. Thus their new contribution in p_L is twice the original R-triple contribution. Symmetrically their new contribution in p_R is twice the original L-triple contribution. The combined potential changes cancel exactly.
- **Both operands and third token x:** if x is exterior to the original interval between L,R, its relative order with both operands is unchanged, contributing zero. If x is interior, its rank is either below both operands or above both (their ranks are consecutive). Its initial physical order is L,x,R, necessarily nonmonotone. The two extreme meetings give x,L,R or L,R,x. Exactly one of these is monotone (increasing or decreasing, depending on the operands' original orientation). Thus this triple contributes two to the summed potential decrease, once per interior x.

The claim follows. At least one extreme meeting therefore decreases Φ by at least g, paying all its SWAPs. Choose it and execute the gate in both layouts, which changes no token positions. Repeat for all requested interactions. The total JIT SWAP count is at most the sum of these potential decreases. Since Φ begins at zero and stays nonnegative, this sum is bounded by the potential increases from reference SWAPs, at most 2(n−2) OPT. QED.

This is an existence bound using the optimum reference, not an algorithm for finding OPT efficiently. The exact disjoint-gate subproblem has stronger tight uniform factor two (the disjoint-request result). Whether an absolute constant upper bound holds for arbitrary fixed-order streams remains unresolved.

## Finite stronger certificate: factor three through nine vertices

Represent our layout by its permutation p of token ranks in the reference q. A reference adjacent SWAP corresponds to relabeling consecutive ranks in p (not physically swapping our adjacent positions). Let f≥0 on permutations, f(identity)=0, satisfying:

1. For every such rank relabeling p to r, f(r)≤f(p)+C.
2. For each consecutive-rank pair currently separated by g>0 intermediate tokens, there is a valid JIT meeting layout p' with f(p')+g≤f(p).

The same telescoping argument above immediately gives JIT≤C OPT for *all* fixed streams at that width. A finite maximization/minimization game was solved by integer value iteration, starting f=0, repeatedly taking the maximum of zero, all f(r)−C, and all g+min_meets f(p'). A finite unchanged iterate with f(identity)=0 is a certificate. Saved exact potentials for width3–5 with C=2 and width6–9 with C=3. No claim that these are sharp offline constants.

A positive value at identity for C=2 in width6–9 refutes this stronger adaptive comparison game: it lets reference/adversary choose future swaps and gates after observing the JIT meeting choices. It is not a counterexample for a single fixed offline gate stream.

# Locality of the reference route

All claims concern fixed ordered two-token interactions on a line, fixed common initial placement, unit neighboring SWAPs, free final placement. The comparator is an arbitrary feasible unrestricted reference route, in particular any optimum.

## Component decomposition

Given the reference route, cut the physical line at each edge that is never swapped by that route. Its connected intervals are blocks B; each token remains within its initial block throughout the reference route. Write m_B for block width and K_B for the number of reference swaps internal to B, so sum_B K_B is reference cost.

Construct an independent request stream for every block. An interaction between two tokens of the same block is an ordinary internal pair request. An interaction between two blocks is possible in the reference only when the blocks are consecutive and the two tokens lie exactly on the respective touching boundary positions. Translate that interaction into a unary endpoint demand in each of its two blocks (move the left-block token to its rightmost slot and the right-block token to its leftmost slot). No block not involved receives a request. The reference restricted to each block is feasible for the resulting mixed stream of pair and unary endpoint requests.

A JIT solution for each block's translated stream combines into a global strict-JIT route: retain each token in its initial block; for a cross-boundary request, slide the two demanded tokens toward the common boundary, independently in their blocks. Every such neighboring swap shortens their full-line distance, and they meet across the boundary. Internal pair requests are solved entirely inside their block. Schedule all block movements in the original gate order. Costs add, and no prohibited inter-block swap is needed.

Therefore **any competitive guarantee C_m for the mixed anchored block problem gives a global bound**

$$\mathrm{JIT}\le\sum_B C_{m_B}K_B.$$

for arbitrary total width and arbitrarily long gate streams. The block reference is merely feasible, not necessarily optimum. No knowledge of how to find the reference efficiently is claimed.

## All-width anchored-block potential and exact small-component criterion

A block of width m has reference rank order q and JIT rank-order permutation p. Use Kendall inversion count K(p,q), and T(p,q), the count of nonmonotone triples (their ranks in physical p-order are neither increasing nor decreasing). For m≥2 define

    Φ = 2T + (m−1)K.

Each reference neighboring SWAP changes only one pairwise rank comparison; it changes K by at most one and T by at most m−2 (only triples containing the swapped labels can change). Thus Φ increases by at most 3m−5.

For an internal pair request adjacent in the reference, consider the two extreme JIT meetings (slide left operand all way right or right operand all way left). As proved in the preceding linear triple theorem, the sum of decreases of 2T over these two choices is exactly twice their gap g. The sum of Kendall decreases is zero: each intermediate token's rank is below both or above both consecutive requested ranks; exchanging it with one endpoint removes one inversion, while with the other creates one. Thus one extreme decreases Φ by at least g.

For a unary left-endpoint demand, the requested token has reference rank0. Moving it left to position0 crosses exactly g tokens, removing g inversions. For triples involving this moved token and two crossed tokens, at most one nonmonotone triple can be added per such triple, giving increase at most binomial(g,2). If exactly one of the other two tokens is crossed, that other token lies to the left before movement, the uncrossed token lies to the right; the minimum-rank moved token was physically in the middle, so the triple was initially nonmonotone and cannot increase. If neither crossed, its pattern is unchanged. Other triples are unchanged. The right-endpoint demand is symmetric (maximum rank). Consequently the decrement in Φ is at least (m−1)g−g(g−1)≥g.

Telescoping from zero nonnegative potential gives C_m≤3m−5. A singleton incurs zero cost. More strongly for m=2 or3 the ordinary Kendall potential alone proves C_m=1: an internal pair has at most one intermediate token, and a distance-reducing meeting can remove that unique inversion; a unary endpoint slide removes every crossed inversion. Each reference SWAP adds at most one inversion.

**Corollary (exact optimality).** If some optimum reference swaps only on physical edge components of at most three vertices (equivalently, there is no run of three consecutive physical edges used anywhere in that route), then **JIT=OPT**, regardless of the total hardware size or the stream length. This is sufficient, not necessary.

The full-line unanchored bound 2(n−2)OPT from preceding section remains applicable; choose the smaller certified bound.

## Multipath fixed-stream certificate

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

For m=4 with endpoint demands, C=2,D=2,S=8 certificate of 28 profiles exists. For m=5 with endpoint demands, C=2,D=4,S=16 certificate of 298 profiles exists. A certificate generator enumerates reachable truncated debt profiles, keeping only pointwise maximal profiles; the independent checker verifies the three inductive conditions directly using dense vectors, explicit monotone SWAP BFS for pair-gate destinations, and independent direct rank relabeling. These finite machine-checked proofs are in antichain4.jsonl, antichain5.jsonl, verified_antichain.jsonl.

**Corollary (arbitrary physical width, factor two).** If some optimal unrestricted reference route has swap-support connected blocks all of width≤5, then best JIT≤2OPT, for all finite gate streams. For blocks width≤3 use the stronger exact factor1. This goes beyond the previous width-five result because the full circuit may have arbitrarily many blocks and qubits.

The anchored single-history certificates further give C_m≤3 for m=6,7 and C_m≤5 for m=8,9, independently verified. Larger m and arbitrary-width constant factor without swap-support restriction remain open; neither a failure of conservative debt truncation nor failure of adaptive single-history comparison constitutes an offline lower bound.

# Parallel matching layers


Hardware finite connected simple graph G. Placement is a bijection of logical labels to vertices. Interactions form a fixed ordered stream, execute at zero cost whenever operands occupy adjacent vertices. A matching (nonempty set of disjoint hardware edges) can simultaneously swap every edge, costing **one layer** regardless of matching size. Gates are executed between layers; this is a SWAP-layer-depth objective, not full circuit depth with interaction gates and SWAPs competing for time.

**Permissive layer-JIT:** every inserted layer strictly decreases graph distance of the next logical pair. Individual component swaps need not reduce distance; anticipatory co-swaps are allowed at zero additional layer cost. No layer permitted while next pair already adjacent.

**Strict layer-JIT:** additionally every component edge swap must individually decrease that pair's distance, measured against the pre-layer layout. Both net and component conditions are required.

The automorphism-orbit criterion carries over exactly for either definition. Let d_M(p,A) be shortest number of matching layers to the target graph's automorphism orbit A, taking all hardware matchings as edges of the layout graph. Universal JIT iff for every p and violated target logical edge g, there exists an allowed JIT matching layer reducing d_M by one. Sufficiency by choosing the first-gate meeting layout of an optimum, replacing its prefix by a geodesic beginning with the criterion's layer, and maintaining optimal cost. Necessity by forcing target orbit with d_M+1 copies of all target logical edges: any solution of <=d_M layers has a complete round without inserted layers, forcing its layout into A; absent reducing first layer, JIT cannot achieve that cost. Identical argument for serial depth and either strict/permissive layer predicate.

## Complete multipartite graphs remain universally permissive-layer-JIT

Partition vertices into independent parts. The automorphism orbit of an intended target layout contains all within-part relabelings; it may additionally permute equal-sized parts, but suffice to choose a target representative and realize its particular part assignment.

For any starting layout x and desired target part assignment A, select a destination-position permutation pi minimizing arbitrary-transposition distance among all placements realizing A. Every cycle of pi contains at most one position of each part: if two positions i,j in a cycle are in the same part, swapping the intended destinations i,j of their incoming tokens preserves part assignment and splits the cycle, reducing transposition length. Contradiction.

Every k-cycle of positions with distinct parts is realizable in two matching layers: identify positions by indices mod k, factor rotation i to i+1 as two reflections i to a-i and i to a+1-i. Each reflection is involution (disjoint transpositions plus fixed points) and every transposition within that cycle is a hardware edge. Different cycles are disjoint so their reflections execute together. In particular d_M<=2 to any target orbit.

For a violated next pair both operands occupy same part; they lie in distinct pi cycles. Choose target part assignment in which they occupy distinct parts after correction. At least one operand must leave its current part; its cycle is nontrivial. We can choose first reflection on that cycle to send this operand to any other position in the cycle, hence out of the original part. On the other operand's separate cycle choose the first reflection fixing it (a=2i for its index i), keeping it in original part. Complete the other cycles arbitrarily. This first layer makes the pair adjacent; second layer realizes desired assignment. If d_M=1, direct optimal correction already JIT; if d_M=2 this constructed 2-layer route has optimal cost. Therefore orbit criterion holds.

This is an existence theorem for the permissive predicate: reflections may move unrelated tokens, so no strict-layer claim.

## Arbitrary core plus enough universal helper vertices

**Theorem.** Any graph G=H join K_m, where H has h vertices and m>=h, is universally permissive-layer-JIT. H arbitrary, including disconnected; K_m universal clique. Equivalently any graph with at least as many universal as nonuniversal vertices belongs to this sufficient class.

Fix any desired target placement of all labels into the h core slots. Universal labels may be in any order because permuting universal vertices is a hardware automorphism. In first matching layer swap **every core slot** with a distinct universal slot. If the intended token for a core slot currently stands in universal slot, reserve that slot as its partner, placing the intended token already. Match remaining core slots arbitrarily to unused distinct universal slots (enough since m>=h). Thus all original core tokens evacuate into the universal clique; desired core tokens formerly universal are already in their destinations. The second matching layer brings remaining desired core tokens (now in universal slots) into their intended distinct core slots. Both layers legal cross edges; all remaining misplaced universal labels interchangeable. Target orbit reached.

Every currently violated pair must occupy two core slots (universal slots adjacent to all). First layer evacuates both into the clique, making them adjacent. Since d_M<=2, any d_M=2 correction is geodesic; d_M=1 direct target layer always adjacency resolving. Orbit criterion proves universal permissive layer-JIT.

This theorem dramatically broadens the sequential classification: H may encode any non-clique/non-C5 complement component if enough universal helper slots exist. Does not imply a short globally optimal routing algorithm for long arbitrary streams, only permission to prune nondecreasing layers.

## Paths and cycles: exact changed boundary

The exact finite criterion confirms P4, C5 and **C6** permissive positive; P5–P8 and C7/C8 negative. In fact every P_n>=5 and C_n>=7 is negative by the following all-width witness.

Take layout p=[1,3,0,2,4,...,n-1] and desired next edge g=(1,2) (currently at slots0,3). Identity reachable in exactly two layers: middle edge1,2 first, then disjoint endpoints0,1 and2,3. Token3 at slot1 and token0 at slot2 need to move two steps, forcing middle edge1,2 in first layer of any 2-layer correction to identity (unique shortest paths for these displacements). No co-swap may touch the operands: their inward edges touch middle layer, and an outward swap would leave that token two steps from its identity position with only one layer left. Thus every shortest first layer to identity leaves next-pair distance unchanged.

For paths n>=5 reversal target impossible within2 layers (last token must move n-1 steps); identity only target. For cycles use necessary bound max_i circular_distance(p_i,q_i)<=2 for any target q reachable in two layers. Rotations q_i=i+a: the exceptional shifts ±1,±2 constrain a=0 for n>=8 (intersection of circular balls radius2 about ±2 gives only0, except antipodal4 at n8 which fails distance to1). Reflections q_i=a-i: outside positions i=4,...,n-1 impose circular distance(2i,a)<=2 for all these positions, hence residues 2i must fit in one arc of five consecutive labels. For even n>=8, outside positions cover all n/2 same-parity residues (n-4>=n/2), but an arc of five contains at most three of that parity. For odd n>=11 the n-4 residues are distinct and >5; n9 residues {8,1,3,5,7} do not fit any arc of five. Thus only identity possible at n>=8.

For n7 direct circular distance maxima from the exceptional four labels and outside identity labels give only identity rotation and reflection a=3 as possible targets within2 (see explicit table below). Reflection a=3 demands exchange of tokens4 and6 currently at positions4,6; shortest path between these positions goes through5, so both tokens would need occupy slot5 after first layer, impossible. Hence no alternate target within2. This proves negative cycles all n>=7.

| n=7 target rotation/reflection offset a | 0 |1 |2 |3 |4 |5 |6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rotation max token displacement |2|3|3|3|3|3|3|
| Reflection max token displacement |3|3|3|2|3|3|3|

The C6 positive case is an exact orbit proof (720 raw layouts, 12 automorphisms, 17 matchings, orbit diameter3). This family boundary is narrower than general graph classification, which is not solved for the parallel predicate.


## Strict-layer subfamilies

Strict+net-decreasing layer-JIT has a much smaller class than permissive layer-JIT.

**Complete bipartite characterization.** K_{a,b} (a,b positive) is universally strict-layer-JIT iff min(a,b)=1 or a=b<=3.

Every target automorphism orbit specifies token-to-side assignment, with optional side interchange if a=b. A nontrivial correction can be performed in a single matching: swap each misassigned token in one side with a distinct misassigned token in the other. Let k be number of misplaced tokens on either side under the closest allowed target assignment. At most k disjoint swaps needed and at least k necessary. For unequal side sizes, maximal k=min(a,b); for equal sides, k<=floor(a/2) with attainable equality by choosing assignment with that mismatch count, because choosing opposite target side labels complements the mismatch count. If maximal k<=1, every violated pair is corrected by a singleton, strict geodesic JIT.

Conversely, choose k>=2 layout; its orbit distance is1 but it has a violated target edge (not automorphic). Its next pair lies in same side. A strict layer can only swap edges moving one of those two operands, since unrelated swaps cannot decrease their distance. If both operands move, both end in the opposite side, remaining nonadjacent, violating net decrease. Thus any strict resolving layer is a singleton, cannot correct k>=2 side misplacements, and fails the orbit criterion.

**One nonedge.** Complete graph K_n with one edge deleted is universally strict-layer-JIT. Its two special nonadjacent vertices form one double independent part, other vertices singleton universal slots. Any violated pair must occupy the two special slots. Desired target orbit fixes only unordered pair of labels in these slots; all remaining labels interchangeable. If desired pair overlaps current pair once, swap departing operand with desired incoming token. If no overlap, simultaneously swap both current operands with the two desired incoming tokens in distinct universal slots. Each component individually makes the original pair adjacent; combined pair ends in distinct universal slots. These are strict geodesic matching layers of cost1. Complete graphs trivial; a strict claim for all other multipartite graphs does not follow.



# Verification and scope

The structural iff proof uses the elementary local lemmas and base-case tables below, independent of a finite graph-size extrapolation. A complete census of connected unlabeled graphs through nine vertices contains 273,192 graphs, of which 100 are serial-positive. The ten-vertex complete join of two pentagons was independently verified on all 18,144 automorphism-orbit representatives; additional radius-two audits of three and four joined pentagons used 24,735 and 94,380 violated-edge queries without failure. The path anticipation law was independently checked in 3,219,686 layout-edge cases at widths two through nine. The factor-two mixed-block certificate was checked by an independent dense transition verifier (3,204 transitions). These are finite cross-checks of the precise structural or inductive certificates, not evidence of performance on arbitrary workloads.

| Vertices | Connected graphs | Serial positive | Permissive parallel positive | Strict parallel positive |
|---:|---:|---:|---:|---:|
|2|1|1|1|1|
|3|2|2|2|2|
|4|6|5|5|5|
|5|21|7|8|3|
|6|112|11|21|5|
|7|853|16|—|—|
|8|11,117|24|—|—|
|9|261,080|34|—|—|

The proofs use fixed initial placement for positive anticipation budgets, unweighted undirected hardware, one token per vertex and free final placement. The classification does not imply a polynomial-time algorithm for finding a globally optimal route on each positive graph. A global constant-factor bound for arbitrary fixed streams on paths, the exact finite-n maximizing anticipation budget among all graphs, and a full parallel classification remain open. No claim is made for directed or weighted hardware, ancillas, holes, or positive-duration interaction depth.

# Related work

Ordered and partially ordered routing and its computational complexity are established by Ito et al. ([Algorithmic Theory of Qubit Routing](https://arxiv.org/abs/2305.02059)); their disjoint-request optimal SWAP formula is used in our competitive result. De Meijer, Gijswijt and Sotirov ([Exploiting Symmetries in Optimal Quantum Circuit Design](https://arxiv.org/abs/2401.08262)) employ layered Cayley graphs and automorphism symmetry to optimize routing, including symmetric architectures. Our orbit criterion asks a different question: preservation of optimality under a strict next-request monotonicity restriction, universally across streams and layouts. Algorithms based on front-layer or lookahead distances include [SABRE](https://arxiv.org/abs/1809.02573) and [tket routing](https://arxiv.org/abs/1902.08091); our theorem is not an optimality guarantee for their tie rules. [Lazy synthesis](https://arxiv.org/abs/2012.09663) defers a different class of subgroup operations, and [parallel token swapping](https://arxiv.org/abs/2411.18581) concerns a specified final permutation rather than repeated interactions with free terminal layout. The star evaluator uses a uniform-metric service-system recurrence. We distinguish these existing methods from the specific graph classification and extremal statements above.

# Reproducibility

The source artifact package is available at [the research repository](https://github.com/memo-ozdincer/restriction/tree/work/coding-state-exposure/research/manuscripts/paper1b_jit_qubit_routing), with pinned quantum and AlphaBound source revisions, the independent case and graph checkers, exact witness streams, finite certificate files, and a file-level checksum inventory. The Lean checks establish the local survivor lists and propagation conflict, not a formalization of the entire proof.


\appendix

# Local automorphism lemmas

All vertices below are **physical positions**, permutations are image lists for token labels at those positions, and swapping positions s right-multiplies the image map p by s. Write ij for an unordered pair. In all cases p has a correction to identity in at most two legal swaps. If universal JIT holds and the current next pair is at distance two, some first JIT swap s exchanges one operand with a common neighbor; a second edge swap t (possibly omitted) gives q=pst an automorphism.

**Mismatch lemma.** Suppose r=ps maps a known edge ij to a known nonedge, or a known nonedge to a known edge. Any correction by a single transposition t must touch at least one of i,j: otherwise q(ij)=r(ij), impossible. Thus t is a two-vertex cover of the listed mismatches. A nonempty list also excludes t omitted. We need only list *some* mismatches for each s, so the argument is valid regardless of the rest of G.

In the tables, x is an outside common neighbor if used by s, y is any other outside vertex; no other type of t can occur because it must cover the mismatch set. A displayed q(ij)=kl (or q²) maps a known edge to a known nonedge. All contradictions are checkable by directly swapping entries of p, requiring no programmatic enumeration.

## Paw

Use center0, triangle0,1,2, pendant3. Edges01,02,03,12; nonedges13,23. Layout p=[2,1,3,0], gate01 currently at positions1,3, distance2. Correction to identity is swaps02 then03. The common neighbors of1,3 may be0 or an external x (not2). Thus there are exactly four first swap types.

| first swap s | mismatches of r=ps | remaining possible edge swaps t |
|---|---|---|
|01|02,12,13,23|12|
|03|12,13|01,12,1x|
|1x|02,23|02,03,12,2x,2y|
|3x|02,12,13,23|12|

For instance the first mismatch set has only two size-two vertex covers {1,2} and {2,3}, and 23 is a nonedge. For s=1x, covering 02 and23 requires either touching2 or choosing03. The other two rows follow identically. Each omitted candidate t is either a nonedge or fails to cover one displayed mismatch.

Now the pair mappings below eliminate every remaining candidate except the two orders of swaps03 and1x.

| s | t | forbidden image |
|---|---|---|
|01|12|q(01)=13|
|03|01|q(02)=13|
|03|12|q(12)=13|
|1x|02|q(02)=23|
|1x|12|q(01)=23|
|1x|2x|q(2x)=13 (2x must be edge to be t)|
|1x|2y|q²(12)=13|
|3x|12|q(01)=23|

The survivor q=(1 x)(2 3) is an automorphism, and 1x is an edge. This proves the paw lemma: nonedge23 is equivalent to one edge transposition modulo automorphism. Interchanging1 and2 proves the same for nonedge13. No triangle-freeness assumption is used.

## Induced P4 with endpoints at distance two in a triangle-free graph

Label path0-2-3-1, edges02,23,13; nonedges01,03,12. Layout p=[2,3,0,1], gate23 currently at positions0,1. Correction to identity swaps02 and13. Require distance(0,1)=2 (satisfied for a P4 obtained by deleting a vertex from C5); a common neighbor x must be external to the path. By reversal symmetry assume s=0x, so edges0x,1x are present. Edges2x,3x are absent by triangle-freeness. The mismatches of r=ps include03 and23, so t either touches3 or equals02. Its only legal possibilities are 02,13,23,3y for an external y distinct from x. (3x would form triangle1,3,x.)

| t | elimination |
|---|---|
|13|q(1x)=12, edge to nonedge|
|23|q(13)=03, edge to nonedge|
|3y|q(0x)=2x, forming triangle0,2,x|

Thus t=02 and q=(1 3)(2 x), fixing0. The reversed case gives t=13 and q=(0 2)(3 x), fixing1. These are precisely the two possible reflections used in the C5 module proof.

## Induced claw in triangle-free C5-free graph

Label center1, leaves0,2,3. Edges01,12,13, nonedges02,03,23. Layout p=[1,2,0,3], gate13 currently at positions0,3, distance2. Correction to identity swaps12 then01. Common neighbor of0,3 is center1 or external x (never leaf2). We show leaves0,2 have identical open neighborhoods in every successful one- or two-swap correction.

### First case s=01

Here r=(0 2). If t omitted, r itself is an automorphism, so leaves0,2 are twins. If an edge t meets {0,2}, product rt is a 3-cycle on a triple containing an edge and a nonedge, hence not an automorphism (3-cycle invariance requires all three pairs same edge status). Otherwise t=(x y) is disjoint and is an edge. Automorphism (0 2)(x y) fixes every vertex except these four, so differences between neighborhoods of0,2 can occur only on x,y. If there is a difference, symmetry forces one leaf adjacent to x but not y and the other adjacent to y but not x. Triangle-freeness excludes any simultaneous adjacency to both endpoints of edge xy. Center1 is distinct from x,y (were it one endpoint, both leaves see both endpoints by reflection and form triangles). Therefore 0-x-y-2-1-0 or its reversed version is a forbidden C5. Thus leaves0,2 must be twins.

### Remaining first-swap types

| s | mismatches of r=ps | possible edge swaps t |
|---|---|---|
|0x|02,03,12,13|01|
|13|02,03,12,13|01|
|3x|02,12,23|12,2x,2y|

For the first two rows the only size-two covers are {0,1} or {2,3}, with 23 forbidden. The third row has three edges sharing center2, so t must touch2; 02 and23 forbidden.

- For s=0x,t=01, q=(0 2)(1 x) fixes every other vertex. Leaves0,2 are adjacent to1 by hypothesis and to x by symmetry (0x is the first swap edge). All other adjacency identical; they are twins.
- For s=13,t=01, q cycles the three leaves0,2,3 and fixes every outside vertex, so leaves are twins.
- For s=3x,t=12, q(12)=02 edge-to-nonedge. For s=3x,t=2x, q(12)=23 edge-to-nonedge.
- Finally s=3x,t=2y gives q=[1,2,y,x,3,0] in order0,1,2,3,x,y, with cycles (0 1 2 y) and (3 x). Use known edges01,12,13, common-neighbor edges 0x and3x, and edge t=2y. Under q these edges force the complete bipartite graph with parts {0,2,3} and {1,x,y}: orbit01 gives 12,2y,0y; orbit13 gives 2x,y3,0x; orbit3x is fixed, and orbit0x also gives13. In total these are all nine cross edges. Both nontrivial vertex orbits of q contain an edge. Any outside vertex adjacent to one member of either orbit is adjacent to the entire orbit, making a triangle. Hence by connectivity the graph is exactly K3,3, where leaves0,2 are twins.

This establishes the claw lemma for arbitrary choices of three neighbors of any degree≥3 center. Its propagation to complete bipartite follows the existing full converse.



# Positive base cases and path and cycle obstructions

## P4 and C5 positive base cases

A layout on a path is the sequence of its logical labels in physical path order; identify it with its reverse (the hardware automorphism). On a cycle, rotate until label0 first, then identify forward with reverse orientation. Use the lexicographically earlier representative. Swapping adjacent entries of the sequence (including wraparound for cycles) gives all legal swaps, paying one unit. Each table contains exactly 12 representatives, namely 4!/2 or 5!/10, so exhausts the entire layout orbit graph.

The columns give:
- representative p;
- claimed exact orbit distance d to identity;
- sorted distances of **all** legal swap neighbors, including repeats if any;
- for each target edge g not presently adjacent, a witness swap s of the two displayed **logical labels** in p, written g:s. These two labels are adjacent in p; after swapping, d decreases by one and the operands of g move closer in the physical graph.

All entries are checkable by swapping two adjacent sequence entries and re-canonicalizing. The distance proof is inductive: neighbor distances differ by at most one and unique zero is identity, so every route to identity takes at least d swaps; every d>0 has a neighbor d-1, giving equality. The final column checks the orbit criterion for every violated target edge, proving universal JIT.

### Four-vertex path (target edges 01,12,23)

| p | d | all neighbor d | violated gate : JIT geodesic swap |
|---|---:|---|---|
|0123|0|1,1,1|—|
|0132|1|0,2,2|12:23|
|0213|1|0,2,2|01:12; 23:12|
|0231|2|1,3,3|01:13; 12:13|
|0312|2|1,3,3|01:13; 23:13|
|0321|3|2,2,2|01:03|
|1023|1|0,2,2|12:01|
|1032|2|1,1,3|12:01|
|1203|2|1,3,3|01:02; 23:02|
|1302|3|2,2,2|01:13; 12:13; 23:03|
|2013|2|1,3,3|12:02; 23:02|
|2103|3|2,2,2|23:12|

### Five-cycle (target edges 01,12,23,34,04)

| p | d | all neighbor d | violated gate : JIT geodesic swap |
|---|---:|---|---|
|01234|0|1,1,1,1,1|—|
|01243|1|0,2,2,2,2|23:34; 04:34|
|01324|1|0,2,2,2,2|12:23; 34:23|
|01342|2|1,1,1,1,3|12:01; 23:34; 04:24|
|01423|2|1,1,1,1,3|12:14; 34:24; 04:01|
|01432|1|0,2,2,2,2|12:01; 04:01|
|02134|1|0,2,2,2,2|01:12; 23:12|
|02143|2|1,1,1,1,3|01:02; 23:02; 04:34|
|02314|2|1,1,1,1,3|01:14; 12:23; 34:13|
|02413|3|2,2,2,2,2|01:13; 12:24; 23:02; 34:14; 04:02|
|03124|2|1,1,1,1,3|01:03; 23:13; 34:03|
|03214|1|0,2,2,2,2|01:04; 34:04|

The strong-metric condition D=d on C5 follows independently from the nonedge-transposition replacement lemma: every nonedge uv on C5 is swapped by the reflection fixing their common neighbor, whose other transposition exchanges adjacent vertices. This verifies the hypothesis of the join theorem.

## Obstructions on longer paths and cycles

Witness layout p=[1,3,0,2,4,5,...,n-1], with logical next pair1,2 at physical positions0,3. Identity reachable in exactly three swaps: swap middle physical positions1,2, then endpoint edges0,1 and2,3 in either order. For any n≥5 on a path, this is the only optimal first swap toward identity: Kendall inversion count is three, only adjacent inversion at positions1,2; all other first swaps increase inversion count. Reversal target has inversion distance C(n,2)-3>3. The middle swap touches neither operand of gate1,2; it is not JIT. Therefore the orbit criterion fails.

On a cycle of length $n\ge6$, the same three swaps reach the identity.

Let c(u,v) be circular distance on n positions. For a target automorphism q, the potential
$$
L_q(p)=\sum_{i=0}^{n-1} c(p_i,q_i)
$$
is zero at target and changes by at most two per hardware swap because q is an isometry: this sum is exactly the sum over tokens of their distances to their target positions. Thus a target reachable within three swaps must have L_q≤6.

For q=identity, L=6 (displacements of first four entries:1,2,2,1). Any three-swap route to identity must reduce L by two every step. First swap of physical1,2 reduces both token distances, hence by two. First swap of0,1 or2,3 does not; every other edge swap involves a token already correctly positioned (including wraparound n-1,0) and cannot reduce L by two. Therefore only first swap is1,2, not JIT.

Every nonidentity automorphism is a rotation q_i=i+a or a reflection q_i=a-i, modulo n.

**Rotations.** For n≥8 and a≠0, four exceptional entries contribute
c(1,a)+c(-1,a)+c(2,a)+c(-2,a)≥c(1,-1)+c(2,-2)=2+4=6,
by triangle inequality. All n-4 other entries each contribute c(0,a)≥1, so L_q>6. The remaining n=6,7 are in the table below.

**Reflections.** For any n, triangle inequality gives
$$
L_q(p)\ge\sum_i c(i,a-i)-L_{\mathrm{id}}(p)=\sum_i c(0,2i-a)-6.
$$
If n is odd, 2i-a covers every residue once, so the first sum is floor(n²/4); for n≥9 it exceeds12. If n=2m is even, 2i-a covers each residue of its parity twice. For even a, the sum equals 4*floor(m²/4), since c(0,2k)=2c_m(0,k). For odd a, opposite-parity residues all have odd distances; their sum is equal to m² if m is even or m²+1 if m odd (pair residues k and 2m-k, and count distances to zero). In both cases the first sum is ≥m²-1, exceeding12 for m≥4. Thus n≥8 reflections cannot be attained in three swaps. Only n=6,7 remain:

| n | L for rotations a=0,...,n-1 | L for reflections a=0,...,n-1 |
|---:|---|---|
|6|6,8,10,12,10,8|10,10,8,8,8,10|
|7|6,9,13,17,17,13,9|14,12,11,10,11,12,14|

Substitution gives the two rows above. Every nonidentity target exceeds six. The sole shortest first swap toward identity touches neither operand, proving failure for every $n\ge6$.
