# JIT beyond serial ordered SWAP count

## 1. Parallel matching layers: definition and exact criterion

Hardware finite connected simple graph G. Placement is a bijection of logical labels to vertices. Interactions form a fixed ordered stream, execute at zero cost whenever operands occupy adjacent vertices. A matching (nonempty set of disjoint hardware edges) can simultaneously swap every edge, costing **one layer** regardless of matching size. Gates are executed between layers; this is a SWAP-layer-depth objective, not full circuit depth with interaction gates and SWAPs competing for time.

**Permissive layer-JIT:** every inserted layer strictly decreases graph distance of the next logical pair. Individual component swaps need not reduce distance; anticipatory co-swaps are allowed at zero additional layer cost. No layer permitted while next pair already adjacent.

**Strict layer-JIT:** additionally every component edge swap must individually decrease that pair's distance, measured against the pre-layer layout. Both net and component conditions are required.

The original automorphism-orbit criterion carries over exactly for either definition. Let d_M(p,A) be shortest number of matching layers to the target graph's automorphism orbit A, taking all hardware matchings as edges of the layout graph. Universal JIT iff for every p and violated target logical edge g, there exists an allowed JIT matching layer reducing d_M by one. Sufficiency by choosing the first-gate meeting layout of an optimum, replacing its prefix by a geodesic beginning with the criterion's layer, and maintaining optimal cost. Necessity by forcing target orbit with d_M+1 copies of all target logical edges: any solution of <=d_M layers has a complete round without inserted layers, forcing its layout into A; absent reducing first layer, JIT cannot achieve that cost. Identical argument for serial depth and either strict/permissive layer predicate.

### Complete multipartite graphs remain universally permissive-layer-JIT

Partition vertices into independent parts. The automorphism orbit of an intended target layout contains all within-part relabelings; it may additionally permute equal-sized parts, but suffice to choose a target representative and realize its particular part assignment.

For any starting layout x and desired target part assignment A, select a destination-position permutation pi minimizing arbitrary-transposition distance among all placements realizing A. Every cycle of pi contains at most one position of each part: if two positions i,j in a cycle are in the same part, swapping the intended destinations i,j of their incoming tokens preserves part assignment and splits the cycle, reducing transposition length. Contradiction.

Every k-cycle of positions with distinct parts is realizable in two matching layers: identify positions by indices mod k, factor rotation i→i+1 as two reflections i→a-i and i→a+1-i. Each reflection is involution (disjoint transpositions plus fixed points) and every transposition within that cycle is a hardware edge. Different cycles are disjoint so their reflections execute together. In particular d_M<=2 to any target orbit.

For a violated next pair both operands occupy same part; they lie in distinct pi cycles. Choose target part assignment in which they occupy distinct parts after correction. At least one operand must leave its current part; its cycle is nontrivial. We can choose first reflection on that cycle to send this operand to any other position in the cycle, hence out of the original part. On the other operand's separate cycle choose the first reflection fixing it (a=2i for its index i), keeping it in original part. Complete the other cycles arbitrarily. This first layer makes the pair adjacent; second layer realizes desired assignment. If d_M=1, direct optimal correction already JIT; if d_M=2 this constructed 2-layer route has optimal cost. Therefore orbit criterion holds.

This is an existence theorem for the permissive predicate: reflections may move unrelated tokens, so no strict-layer claim.

### Arbitrary core plus enough universal helper vertices

**Theorem.** Any graph G=H join K_m, where H has h vertices and m>=h, is universally permissive-layer-JIT. H arbitrary, including disconnected; K_m universal clique. Equivalently any graph with at least as many universal as nonuniversal vertices belongs to this sufficient class.

Fix any desired target placement of all labels into the h core slots. Universal labels may be in any order because permuting universal vertices is a hardware automorphism. In first matching layer swap **every core slot** with a distinct universal slot. If the intended token for a core slot currently stands in universal slot, reserve that slot as its partner, placing the intended token already. Match remaining core slots arbitrarily to unused distinct universal slots (enough since m>=h). Thus all original core tokens evacuate into the universal clique; desired core tokens formerly universal are already in their destinations. The second matching layer brings remaining desired core tokens (now in universal slots) into their intended distinct core slots. Both layers legal cross edges; all remaining misplaced universal labels interchangeable. Target orbit reached.

Every currently violated pair must occupy two core slots (universal slots adjacent to all). First layer evacuates both into the clique, making them adjacent. Since d_M<=2, any d_M=2 correction is geodesic; d_M=1 direct target layer always adjacency resolving. Orbit criterion proves universal permissive layer-JIT.

This theorem dramatically broadens the sequential classification: H may encode any non-clique/non-C5 complement component if enough universal helper slots exist. Does not imply a short globally optimal routing algorithm for long arbitrary streams, only permission to prune nondecreasing layers.

### Paths and cycles: exact changed boundary

The exact finite criterion confirms P4, C5 and **C6** permissive positive; P5–P8 and C7/C8 negative. In fact every P_n>=5 and C_n>=7 is negative by the following all-width witness.

Take layout p=[1,3,0,2,4,...,n-1] and desired next edge g=(1,2) (currently at slots0,3). Identity reachable in exactly two layers: middle edge1,2 first, then disjoint endpoints0,1 and2,3. Token3 at slot1 and token0 at slot2 need to move two steps, forcing middle edge1,2 in first layer of any 2-layer correction to identity (unique shortest paths for these displacements). No co-swap may touch the operands: their inward edges touch middle layer, and an outward swap would leave that token two steps from its identity position with only one layer left. Thus every shortest first layer to identity leaves next-pair distance unchanged.

For paths n>=5 reversal target impossible within2 layers (last token must move n-1 steps); identity only target. For cycles use necessary bound max_i circular_distance(p_i,q_i)<=2 for any target q reachable in two layers. Rotations q_i=i+a: the exceptional shifts ±1,±2 constrain a=0 for n>=8 (intersection of circular balls radius2 about ±2 gives only0, except antipodal4 at n8 which fails distance to1). Reflections q_i=a-i: outside positions i=4,...,n-1 impose circular distance(2i,a)<=2 for all these positions, hence residues 2i must fit in one arc of five consecutive labels. For even n>=8, outside positions cover all n/2 same-parity residues (n-4>=n/2), but an arc of five contains at most three of that parity. For odd n>=11 the n-4 residues are distinct and >5; n9 residues {8,1,3,5,7} do not fit any arc of five. Thus only identity possible at n>=8.

For n7 direct circular distance maxima from the exceptional four labels and outside identity labels give only identity rotation and reflection a=3 as possible targets within2 (see explicit table below). Reflection a=3 demands exchange of tokens4 and6 currently at positions4,6; shortest path between these positions goes through5, so both tokens would need occupy slot5 after first layer, impossible. Hence no alternate target within2. This proves negative cycles all n>=7.

| n=7 target rotation/reflection offset a | 0 |1 |2 |3 |4 |5 |6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rotation max token displacement |2|3|3|3|3|3|3|
| Reflection max token displacement |3|3|3|2|3|3|3|

The C6 positive case is an exact orbit proof (720 raw layouts, 12 automorphisms, 17 matchings, orbit diameter3). This family boundary is narrower than general graph classification, which is not solved for the parallel predicate.

## 2. Gates with genuine disjoint commutation or arbitrary precedence

A finite instance consists of interactions on a precedence DAG. A *ready* gate has no unexecuted predecessor. Gates executable between swaps/layers only when ready and operands adjacent. No cost for gates, only serial swaps or matching layers. Eager JIT: repeatedly execute any ready adjacent gate without inserting swaps; if none is executable, a swap/layer must be JIT for at least one ready gate. Strict vs permissive still separate.

**Theorem:** Universal class for arbitrary precedence DAGs equals the ordered universal class, under the same routing cost/predicate. The same equality holds under the restriction that the DAG is induced solely by preserving source order of gates sharing a logical operand (all disjoint gates may commute).

Positive implication: start any current state in optimum unrestricted DAG route. If a ready gate already adjacent, move its execution to now without changing swaps or violating precedence; does not increase optimum. Repeat eagerly. If no ready adjacent, first gate executed by an unrestricted optimum is presently ready and nonadjacent. Choose its meeting layout in optimum; the ordered universal orbit property gives a JIT first swap/layer toward that meeting orbit extending to equally optimal route. Execute this swap/layer and repeat, decreasing remaining optimal cost or gate count. Thus eager JIT reaches optimum.

Negative implication for arbitrary DAG immediate, since chains valid. For genuine disjoint commutation, let p,g be ordered orbit obstruction with target hardware graph E, d its unrestricted orbit distance. Replace one forcing round (listing all E) by a closed edge walk in line graph L(G) starting/ending at g and visiting every edge. Such walk exists since G connected; e.g. doubled traversal of spanning tree of L(G). Append d+1 such rounds after initial g. Every consecutive interaction shares a logical operand, including round boundaries; precedence generated by shared operands imposes entire order, even though all disjoint interactions are permitted to commute. Any route within d swaps/layers has a round with none inserted, so reaches A, contradicting no JIT-geodesic first move. Unrestricted can reach A in d before executing everything. Therefore genuine same-wire disjoint commutation does not enlarge universal graph class.

This is not a claim for additional commutations between operations sharing operands (e.g. some CNOT commutations), nor for interaction gates with positive depth cost or maximizing gate parallelism.

## 3. Free initial placement

**Theorem:** Allowing arbitrary initial placement chosen without cost (with final placement still free) does not change the universal class, for serial/layer predicates and the above precedence models.

Ordered fixed-initial positive implies free-initial positive: choose the optimum unrestricted initial placement and apply result.

For negative converse, choose fixed-initial orbit witness p,g with target graph E and orbit distance d. Let E_p be the labeled logical edges physically executable in p. Prepend d+1 forcing rounds of every interaction in E_p, before initial bad gate g and d+1 target forcing rounds. Unrestricted chooses p as free initial placement, executes prefix without swaps, and routes from p to target orbit in d units, so total optimum <=d. Suppose a JIT free-initial route also costs <=d. At least one full prefix round has no inserted swaps/layers; there its placement realizes all E_p, i.e. lies in p's automorphism-equivalent class. Every remaining prefix gate is therefore already adjacent, and JIT cannot insert a swap/layer while its distance is1. Hence it arrives immediately before g in the same class, with <=d remaining budget. Target suffix still forces reaching A in <=d, impossible for witness JIT first step. Contradiction.

For same-wire precedence, choose prefix forcing rounds as closed edge walks in L(E_p) rooted at an edge incident to either endpoint of g. Such edge exists by connectedness. End prefix walk with that root edge, touching g. Target forcing walks rooted at g. Thus entire stream consists of a chain of same-operand dependencies. All arguments still hold.

This resolves the original classifications against the common concern that arbitrary starting placement or disjoint commutation might remove the obstructions.

## 4. Analytic strict-layer subfamilies

Strict+net-decreasing layer-JIT has a much smaller class than permissive layer-JIT.

**Complete bipartite characterization.** K_{a,b} (a,b positive) is universally strict-layer-JIT iff min(a,b)=1 or a=b<=3.

Every target automorphism orbit specifies token-to-side assignment, with optional side interchange if a=b. A nontrivial correction can be performed in a single matching: swap each misassigned token in one side with a distinct misassigned token in the other. Let k be number of misplaced tokens on either side under the closest allowed target assignment. At most k disjoint swaps needed and at least k necessary. For unequal side sizes, maximal k=min(a,b); for equal sides, k<=floor(a/2) with attainable equality by choosing assignment with that mismatch count, because choosing opposite target side labels complements the mismatch count. If maximal k<=1, every violated pair is corrected by a singleton, strict geodesic JIT.

Conversely, choose k>=2 layout; its orbit distance is1 but it has a violated target edge (not automorphic). Its next pair lies in same side. A strict layer can only swap edges moving one of those two operands, since unrelated swaps cannot decrease their distance. If both operands move, both end in the opposite side, remaining nonadjacent, violating net decrease. Thus any strict resolving layer is a singleton, cannot correct k>=2 side misplacements, and fails the orbit criterion.

**One nonedge.** Complete graph K_n with one edge deleted is universally strict-layer-JIT. Its two special nonadjacent vertices form one double independent part, other vertices singleton universal slots. Any violated pair must occupy the two special slots. Desired target orbit fixes only unordered pair of labels in these slots; all remaining labels interchangeable. If desired pair overlaps current pair once, swap departing operand with desired incoming token. If no overlap, simultaneously swap both current operands with the two desired incoming tokens in distinct universal slots. Each component individually makes the original pair adjacent; combined pair ends in distinct universal slots. These are strict geodesic matching layers of cost1. Complete graphs trivial; a strict claim for all other multipartite graphs does not follow.

## Literature context

[Parallel Token Swapping for Qubit Routing](https://arxiv.org/abs/2411.18581) and [The Time Complexity of Permutation Routing via Matching](https://jgaa-v5.cs.brown.edu/index.php/jgaa/article/view/paper483) establish the matching-layer permutation-routing metric. [On the Qubit Routing Problem](https://drops.dagstuhl.de/storage/00lipics/lipics-vol135-tqc2019/LIPIcs.TQC.2019.5/LIPIcs.TQC.2019.5.pdf) describes distance-decreasing swap routing. The results here concern automorphism-orbit existence of an optimal JIT route for every interaction stream, not arbitrary permutation-routing numbers or already-known matching-layer machinery by itself. Priority not established.
