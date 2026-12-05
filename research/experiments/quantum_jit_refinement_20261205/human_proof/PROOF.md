# Human proof of the three local automorphism lemmas

This replaces the executable support enumeration in [the full converse](../../quantum_jit_characterization_20261205/theory/CONVERSE.md) by elementary mismatch arguments and ten short automorphism contradictions. All vertices below are **physical positions**, permutations are image lists for token labels at those positions, and swapping positions s right-multiplies the image map p by s. Write ij for an unordered pair. In all cases p has a correction to identity in at most two legal swaps. If universal JIT holds and the current next pair is at distance two, some first JIT swap s exchanges one operand with a common neighbor; a second edge swap t (possibly omitted) gives q=pst an automorphism.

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

This establishes the claw lemma for arbitrary choices of three neighbors of any degree>=3 center. Its propagation to complete bipartite follows the existing full converse.

## Conclusion

The local checker is no longer needed for the *logical deductions* in the converse: the mismatch table covers each repair type by at most two vertices of disagreement, and the few survivors are explicit automorphisms or contradictions. The finite P4 and C5 positive base cases and cycles6–12 negative base checks in the full characterization are still separate finite computations; this refinement addresses the three requested local lemmas only.
