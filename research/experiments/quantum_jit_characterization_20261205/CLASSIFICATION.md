# Full structural characterization of universally just-in-time routing graphs

**Theorem.** Let G be a finite connected simple graph, one logical token per vertex, legal unit SWAPs on its edges, arbitrary initial placement, fixed ordered sequence of two-token interactions and free final placement. Say G is universally JIT-optimal when every such instance has an optimal route in which every swap strictly decreases the distance of the next unexecuted interaction.

Then G is universally JIT-optimal **if and only if** either

1. its complement is a disjoint union of cliques and induced five-cycles, or
2. G is the four-vertex path P4.

This is an existence theorem for an optimal route, not a theorem that arbitrary JIT tie-breaking is optimal. It is a deductive proof with small exact finite combinatorial checks, independent of the census through nine vertices. Literature priority is provisional.

## 1. Sufficiency and metric tools

Use the [orbit criterion and bounded-radius reduction](ORBIT_CRITERION.md). The [strong-metric classification and join theorem](theory/THEOREM.md) prove all graphs in case 1 positive. In particular, each independent block is trivial and C5 is checked on every one of 120 layouts; arbitrary complete joins of these blocks preserve strong JIT. Independently checked C5 in [strong_c5.json](unresolved/strong_c5.json). P4 is positive by exact finite suffix closure (592 states), also by the direct 24-layout orbit criterion in [theory/result.jsonl](theory/result.jsonl).

We also use the following equivalence from the strong-metric proof: if H=the complement of G, an edge uv of H is *replaceable* when the physical transposition (uv) is an automorphism or is equivalent modulo an automorphism to a physical-edge transposition (xy) of G. If uv is not a true-twin edge in H, then x,y are distinct from u,v, with (uv)(xy) an automorphism. Indeed overlapping transpositions would give a 3-cycle containing both an H-edge and an H-nonedge. Consequently u,v each have exactly one exclusive H neighbor (x,y respectively after relabeling), and xy is an H-nonedge. If all H edges replaceable, its components are cliques or C5, as proved in theory/THEOREM.md.

## 2. Three finite-support repair lemmas

All three use the following argument. Prescribe four induced hardware vertices and a starting permutation p on them, fixing every other vertex. Each constructed placement reaches identity by at most two hardware swaps. The requested target edge is currently at distance two (for the P4 lemma require that premise). If no orbit obstruction exists at distance≤2, its first JIT swap must make the target operands adjacent, and zero or one further swap reaches the target automorphism orbit. This yields q=p s t, an automorphism (t may be the identity). The support of p,s,t has at most seven vertices: p uses four, s touches an operand so adds at most one, t adds at most two. All remaining vertices are fixed by q.

We enumerate complete local possibilities modulo relabeling additional support vertices. For each candidate first swap s, require it be an edge and the new operand positions adjacent; require second swap t (if present) an edge. Force known edges and nonedges of the induced motif. Propagate these constraints under q, discarding a contradiction, and discard forced triangles or five-cycles where prohibited. The exhaustive short program [local_checker.py](theory/local_checker.py) and [local_repairs.json](theory/local_repairs.json) list every surviving case. A second implementation [proof_audit/check.py](proof_audit/check.py) enumerates all 32,768 completions on seven labeled vertices before explicitly testing automorphism preservation (including triangle/C5 constraints where appropriate); [results](proof_audit/results.json). Padding with isolated unused vertices is harmless. These checks cover arbitrary graph size because every candidate automorphism fixes outside its at-most-seven-vertex support. The finite checks give necessary candidate patterns, not an assumption that every surviving pattern extends to the graph.

### Lemma A — paw implies replaceable edges in the complement

Let G induce a paw with center a, triangle vertices b,c, and pendant d; edges ab,ac,ad,bc. In layout p=(c,b,d,a) on (a,b,c,d), request logical pair (a,b), at physical d,b. Unrestricted two swaps suffice. The only surviving repairs are q=(b x)(c d) for an additional vertex x with bx a physical edge (the two possible swap orders of the repair). Thus H-edge cd is replaceable. Exchange b,c to obtain replaceability of bd as well.

### Lemma B — induced P4 in a triangle-free graph, with endpoints distance two

Let G be triangle-free and induce a-b-c-d with endpoints a,d at graph distance two. Layout p=(ab)(cd), request logical (b,c), now at a,d. The surviving repairs force an extra common neighbor x of a,d, producing induced C5 a-b-c-d-x-a, and q is one of its two reflections fixing endpoint a or d. It fixes all other graph vertices. (The P4 checker uses reordered vertex labels.)

### Lemma C — induced claw in triangle-free, C5-free graph

Let center b have leaves a,c,e, layout (b,c,a,e) on (a,b,c,e), request logical (b,e), now at a,e. The surviving repair patterns in the checker's labels a=0,b=1,c=2,e=3 are:
- q=(0 2): a,c are twins.
- q=(0 3 2): all three leaves have equal neighborhoods outside the orbit, hence twins.
- q=(0 2)(1 x), with forced adjacency of 0 and2 to both 1 and x: 0 and2 twins (outside fixed).
- q=(0 2)(x y) with xy an edge. If 0 and2 are not twins, one is adjacent to x and the other to y, with crossed nonedges. The common neighbor1 together with 0,x,y,2 forms a C5, forbidden. Hence twins.
- Two patterns of q with a 4-cycle and a disjoint 2-cycle force a K3,3 on six support vertices. Each q orbit contains adjacent vertices. Any fixed outside vertex adjacent to one support vertex must see the entire orbit, creating a triangle. Thus the connected graph is precisely K3,3, again 0 and2 twins.

By arbitrary relabeling of leaves, every pair of leaves of any induced claw are twins under the no-radius-two-obstruction assumption.

## 3. Necessity: graphs containing a paw

Work in H=complement. A paw in G means H contains induced P3 b-d-c and a vertex a isolated to this triple. Lemma A forces edges bd and dc replaceable. Neither is a true-twin edge (the third vertex distinguishes them). Their unique exclusive-neighbor pairs imply automorphisms (db)(cy) and (dc)(bx), where y is an exclusive neighbor of b relative to d, and x an exclusive neighbor of c relative to d. In particular y is not adjacent to c, x is not adjacent to b; x≠y, both distinct from a (a sees none of b,c,d in H). The automorphism swapping b,x sends edge b-y to x-y. The automorphisms and exclusive-neighbor constraints give precisely the induced five-cycle b-d-c-x-y-b. These are two distinct reflections of this C5, each fixing every vertex outside it. They generate its transitive dihedral group. Therefore every outside vertex is adjacent to all or to none of its vertices: the cycle is a module.

Let S denote this C5, X outside vertices H-anticomplete to S, Z outside vertices H-complete to S. X contains the original a. If z in Z and x' in X are H-nonadjacent, choose nonadjacent u,v in S. Then u-z-v is induced P3 with x' isolated to the triple; Lemma A forces H-edge uz replaceable. But z has at least two exclusive neighbors in S relative to u (u has only two neighbors in the other four S vertices), violating the unique-exclusive-neighbor condition. Hence all Z-X pairs are H-edges. All Z-S pairs already H-edges, so Z nonempty would disconnect G. Thus Z empty and S is a whole component of H.

In particular H is disconnected: X is nonempty. Now for **any** non-twin edge uv of H, a distinguishing neighbor in its component extends uv to induced P3. Any vertex in another H component is isolated to that P3. Lemma A forces uv replaceable; twin edges already replaceable. Therefore all H edges replaceable and the strong-metric classification puts G in case 1.

## 4. Necessity: paw-free graphs

A connected paw-free graph with a triangle is complete multipartite (Olariu, [Paw-free graphs](https://www.sciencedirect.com/science/article/abs/pii/0020019088901433), 1988). For completeness, take a maximal induced complete multipartite subgraph S with at least three parts (start with the triangle). If S is proper, connectedness gives an outside vertex v touching S. It cannot have mixed adjacency in a part: for a neighbor u and nonneighbor w in that part, choose y,z in two other parts. Triangle u,y,z forces v adjacent to at least one of y,z (otherwise paw). Triangle w,y,z then forces adjacency to both (otherwise paw). But triangle v,u,y with w pendant is a paw. Thus adjacency is uniform per part. v can miss at most one part, since choosing one adjacent and two missing parts otherwise creates a triangle with v pendant. Add v to the unique missing part or as a singleton, contradicting maximality. This proves case 1.

It remains to consider triangle-free G.

**If G contains an induced C5:** for each of its five induced four-vertex paths, the endpoints are graph distance two via the omitted vertex w. Lemma B forces a reflection on a five-cycle formed by that path and common neighbor x. Necessarily x=w: if x≠w, the reflection fixes w but swaps a neighbor of w (one path endpoint) with a nonneighbor (an interior path vertex), contradicting automorphism. For each omitted-vertex path the reflection fixes one of its endpoints. A single reflection cannot serve every path, so at least two distinct reflections on the original C5 fix all outside vertices. Their group is transitive on C5, making it a module. In a triangle-free connected graph no outside vertex can be complete to a C5 (it would form triangles); a proper module would therefore be disconnected. Thus G=C5, case 1.

**If G is triangle-free and C5-free with a vertex b of degree ≥3:** every triple of neighbors induces a claw; Lemma C forces all neighbors of b to be twins. Put S=N(b), T=N(a) for any a in S (same T for every member of S). S,T are disjoint independent sets and all S-T edges present. Every t in T has at least |S|≥3 neighbors, so by the same claw argument all N(t) twins. If x in N(t) lies outside S, it has the same neighborhood as every a in S and hence is adjacent to b, contradicting x outside S. Therefore N(t)=S. No edges leave S∪T, and connectedness says G is complete bipartite, case 1.

**If maximum degree ≤2:** connected G is a path or cycle (singleton trivial). P2/P3/C3/C4 are complete multipartite, P4 is case 2, C5 already covered. P_n for n≥5 and C_n for n≥6 admit the explicit three-swap orbit obstructions proved in [unresolved/CONVERSE.md](unresolved/CONVERSE.md), [path-cycle checker](unresolved/path_cycle.py). In brief, use layout [1,3,0,2,4,...] and requested pair (1,2). Identity is three swaps away and must uniquely begin with the central swap of the induced path support, which does not move either operand. For paths n≥5 the reversal target is farther; for cycles n≥13 nonidentity automorphisms after composition move more than six positions, thus need >3 transpositions; cycles 6–12 are exhaustively checked over the at-most-three-swap neighborhood and all dihedral automorphisms. This excludes the remaining graphs. QED.

## Consequences

- **Linear-in-matrix-size recognition (O(n²)):** test for P4, otherwise inspect connected complement components for clique or C5.
- **Bounded witness theorem:** every negative connected graph has an orbit obstruction at distance at most three. In fact the proof of sections 2–4 uses only the criterion at distance≤2 until the path/cycle case, so every negative graph other than a path or cycle has a distance≤2 witness. The forcing stream gives length at most 1+4|E(G)| gates. The polynomial radius-two signature scan in families/local2.cpp is exact for diameter≤2 and yields rigorous negative certificates for all graphs. Radius-three scan is enough in general, without factorial BFS.
- **Count of positive nonisomorphic connected graphs:** for n≥2, sum of partition numbers p(n−5k) for k=0,...,floor(n/5), minus 1 (the disconnected graph with complement K_n), plus 1 if n=4 (P4), with p(0)=1. Predicts 49 at n10, where joins of multiple C5 first appear. This count follows from uniquely decomposing the complement into cliques and pentagons, not fitting the finite observations.

## Proof audit and scope

The local finite enumeration is part of this proof. It is not a numerical extrapolation to arbitrary graphs; it enumerates all possible supports of the two-swap repair. The positive P4/C5 checks and finite cycle exceptions are exact integer finite checks. See independently implemented enumeration in proof_audit/, and independent route witnesses in unresolved/. The larger atlas census is corroborating evidence only. The result does not concern weighted, directed or partially ordered routing, fixed final layouts, ancillas, or arbitrary greedy tie-breaking policies.

**Arbitrary tie-breaking corollary.** Every JIT choice is optimal on every stream iff G is complete. In a connected noncomplete graph choose induced P3 u-v-w; initial identity and first gate(u,w) admit two JIT swaps (u,v),(v,w). The resulting layouts are not automorphism-equivalent, since their relative permutation is a 3-cycle on an induced path. Hence their logical adjacency sets differ. Pick a second gate executable in one layout but not the other. One first choice yields optimum1, the other needs ≥2. The existential theorem above is therefore not an online greedy-optimality guarantee.
