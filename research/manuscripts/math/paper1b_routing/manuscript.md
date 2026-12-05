---
title: "When is just-in-time qubit routing swap-optimal?"
author: Memo Ozdincer
date: December 2026
---

## Abstract

Consider an ordered sequence of logical two-qubit interactions on a fixed, connected hardware graph. A just-in-time router executes an adjacent interaction immediately and otherwise exchanges two adjacent tokens only if the exchange brings the next pair closer. We characterize the graphs on which some such route attains the unrestricted minimum swap count for every initial layout and every sequence. Apart from the four-vertex path, they are exactly the graphs whose complement is a disjoint union of complete graphs and five-cycles. This gives a quadratic recognition algorithm. On a star, an optimal suffix cost depends only on the token at the center and can be evaluated in linear time in the stream length. For the join of two pentagons, a separate exhaustive check covers every initial layout.

## Model and main theorem

There is one token per physical vertex. A hardware edge supports either a unit-cost swap or a requested interaction at zero swap cost. Layouts are bijections, the gate order is fixed, and the final layout is free. The distance in the JIT rule is shortest-path distance between the two current physical positions. Universal optimality is an existence statement about each instance; the choice between two distance-reducing swaps may depend on later gates.

**Theorem 1.** A connected, finite, undirected simple graph has universal JIT optimality exactly when it is the path on four vertices, or each connected component of its complement is a clique or a five-cycle. Thus the latter family is the complete join of independent sets and pentagons.

**Recognition.** Check the four-vertex exception by its degrees and connectivity. Otherwise traverse the complement graph. For each component of size $s$, accept a clique if every internal degree is $s-1$, or accept a pentagon if $s=5$ and all five degrees are two. Connectivity of each inspected component is part of the traversal. Reading an adjacency matrix, traversing its complement, and counting degrees take $O(n^2)$ time.

**Terminology.** Ciardo uses “JIT-exact” for deferred materialization of scheduling prerequisites on a frozen five-qubit IQM Spark star, with a hardware objective incorporating noise and makespan. Here the objective is total edge swaps for an ordered interaction stream. [Ciardo, Politecnico di Torino, October 2026](https://webthesis.biblio.polito.it/42524/).

## A linear-time evaluator on every star

Write $c$ for the logical token at the center. A request $G=\{a,b\}$ can execute exactly when $c\in G$. A single swap moves any desired leaf token to the center. The rest of the leaf order can therefore be discarded. Starting from the empty suffix, maintain its optimal cost from every center position in the form

$$V(c)=k+\mathbf{1}_{c\notin S}.$$

Initially $k=0$ and $S$ is the entire token set. Prepending a request gives the unrestricted Bellman update
$$V'(c)=\min_{t\in G}\bigl(\mathbf{1}_{c\ne t}+V(t)\bigr).$$
Any service of this request has some center $t\in G$ at execution, and the indicated movement cost is attainable. If $S\cap G$ is nonempty, the new minimizing set is $S\cap G$ and the minimum remains $k$. Otherwise the minimum increases by one and the minimizing set becomes $G$. When the current center already belongs to $G$, staying incurs at most the cost of changing center, since the suffix values differ by at most one. When it lies outside $G$, moving a minimizing endpoint to the center reduces the pair distance from two to one. Induction gives both the unrestricted optimum and an optimal JIT choice. After the first backward update, $S$ contains at most two tokens. A backward scan over $m$ requests takes $O(m)$ time and $O(1)$ auxiliary space for the exact value, including the final charge for the supplied initial center. The recurrence is an instance of uniform-metric service with request sets. [Related metrical service systems](https://drops.dagstuhl.de/storage/00lipics/lipics-vol392-approx-random2026/html/LIPIcs.APPROX-RANDOM.2026.11/LIPIcs.APPROX-RANDOM.2026.11.html).

## Proof of the characterization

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

Write induced paw vertices physical 0,1,2,3 with center0, triangle0,1,2, pendant3. Required edges01,02,03,12; nonedges13,23. Layout p=[2,1,3,0], identity elsewhere; next logical gate01 lies at positions3,1 (distance2 via0). Correct with swaps02,03 in that order. Appendix A gives only two repair patterns, swaps03 and14 in either order for an additional vertex4; their common q=(14)(23) is an automorphism. Thus transposition23 is equivalent modulo automorphism to edge14. By symmetry the same holds for nonedge13.

In complement H the paw lemma says every induced P3 with isolated witness a forces both path edges to be replaceable by nonedge transpositions as in the strong-metric lemma. Write path b-d-c. The non-twin edge db has exclusive neighbors c and x (one each) and automorphism f=(db)(cx), where x is adjacent to b but not d or c. Likewise edge dc has exclusive neighbors b,y and automorphism h=(dc)(by), where y adjacent to c but not d or b. Necessarily x≠y, since x adjacent b but not c and y vice versa. Reflection f fixes y and preserves c-y, yielding x-y. These five vertices induce C5 x-b-d-c-y-x (all other pairs forbidden by exclusive-neighbor constraints). The distinct reflections f,h generate a transitive action on the five vertices and fix every outside vertex. Every external vertex is therefore adjacent in H either to all five (type Y) or to none (type X). The original isolated witness a belongs to X.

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

A connected graph of maximum degree two is a path or a cycle. The four-vertex path and pentagon pass the orbit criterion by the explicit certificates in Appendix B; shorter paths and the triangle and square belong to the complete-multipartite family. Appendix B constructs a distance-three obstruction for every path of order at least five and every cycle of order at least six. Together with the preceding cases and the join theorem this proves Theorem 1.

## Exhaustive verification of the two-pentagon join

For ten physical vertices, encode a layout by the ten unordered physical pairs corresponding to the nonedges of the logical target. These form two disjoint pentagons. Two layouts give the same encoding exactly when they differ by a target automorphism. There are $10!/(2!\cdot10^2)=18{,}144$ encodings. Each of the 35 hardware-edge swaps simply permutes the pair bits. Breadth-first search from the target encoding reached all 18,144 states; at distances zero to six the layer sizes were 1, 35, 485, 3,227, 9,285, 5,011 and 100. For each physical nonedge occupied by a desired logical edge, we tested all distance-decreasing successors until finding one that made the pair adjacent. All 141,120 state–interaction checks succeeded. This exhausts all 3,628,800 labeled layouts by symmetry. It independently tests the two-block instance of the join theorem.

The finite support audit also reproduced every saved case on all 32,768 paw support completions, 2,043 claw completions satisfying the exclusions, and 2,177 triangle-free path completions. A separate Lean certificate checks the normalized repair lists by kernel reduction. The support reduction and the graph-theoretic deductions are given above and below. [Lean certificate and scope](https://github.com/memo-ozdincer/restriction/blob/b4875779/research/experiments/quantum_jit_refinement_20261205/lean_certificate/RESULTS.md).


# Appendix A. Local automorphism lemmas

All vertices below are **physical positions**, permutations are image lists for token labels at those positions, and swapping positions s right-multiplies the image map p by s. Write ij for an unordered pair. In all cases p has a correction to identity in at most two legal swaps. If universal JIT holds and the current next pair is at distance two, some first JIT swap s exchanges one operand with a common neighbor; a second edge swap t (possibly omitted) gives q=pst an automorphism.

**Mismatch lemma.** Suppose r=ps maps a known edge ij to a known nonedge, or a known nonedge to a known edge. Any correction by a single transposition t must touch at least one of i,j: otherwise q(ij)=r(ij), impossible. Thus t is a two-vertex cover of the listed mismatches. A nonempty list also excludes t omitted. We need only list *some* mismatches for each s, so the argument is valid regardless of the rest of G.

In the tables, x is an outside common neighbor if used by s, y is any other outside vertex; no other type of t can occur because it must cover the mismatch set. A displayed q(ij)=kl (or q²) maps a known edge to a known nonedge. All contradictions are checkable by directly swapping entries of p, requiring no programmatic enumeration.

## 1. Paw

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

## 2. Induced P4 with endpoints at distance two in a triangle-free graph

Label path0-2-3-1, edges02,23,13; nonedges01,03,12. Layout p=[2,3,0,1], gate23 currently at positions0,1. Correction to identity swaps02 and13. Require distance(0,1)=2 (satisfied for a P4 obtained by deleting a vertex from C5); a common neighbor x must be external to the path. By reversal symmetry assume s=0x, so edges0x,1x are present. Edges2x,3x are absent by triangle-freeness. The mismatches of r=ps include03 and23, so t either touches3 or equals02. Its only legal possibilities are 02,13,23,3y for an external y distinct from x. (3x would form triangle1,3,x.)

| t | elimination |
|---|---|
|13|q(1x)=12, edge to nonedge|
|23|q(13)=03, edge to nonedge|
|3y|q(0x)=2x, forming triangle0,2,x|

Thus t=02 and q=(1 3)(2 x), fixing0. The reversed case gives t=13 and q=(0 2)(3 x), fixing1. These are precisely the two possible reflections used in the C5 module proof.

## 3. Induced claw in triangle-free C5-free graph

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



# Appendix B. Positive base cases and path and cycle obstructions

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
