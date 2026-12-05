# Hand-checkable positive base cases and all-length path/cycle obstructions

These tables and inequalities replace the remaining executable finite checks in the original full JIT classification. They use the orbit-geodesic characterization from the original proof. No claim that tests through some width prove the theorem.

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

The strong-metric condition D=d on C5 follows independently from the nonedge-transposition replacement lemma: every nonedge uv on C5 is swapped by the reflection fixing their common neighbor, whose other transposition exchanges adjacent vertices. (Thus the join theorem applies.) No explicit table of 120 permutations required.

## Every longer path and cycle is negative

Witness layout p=[1,3,0,2,4,5,...,n-1], with logical next pair1,2 at physical positions0,3. Identity reachable in exactly three swaps: swap middle physical positions1,2, then endpoint edges0,1 and2,3 in either order. For any n>=5 on a path, this is the only optimal first swap toward identity: Kendall inversion count is three, only adjacent inversion at positions1,2; all other first swaps increase inversion count. Reversal target has inversion distance C(n,2)-3>3. The middle swap touches neither operand of gate1,2; it is not JIT. Therefore the orbit criterion fails.

For cycles C_n with n>=6, the same identity route is available. We give a new all-length argument excluding every nonidentity automorphism target within three swaps, replacing finite cycle checks on lengths6..12.

Let c(u,v) be circular distance on n positions. For a target automorphism q, the potential
\[
L_q(p)=\sum_{i=0}^{n-1} c(p_i,q_i)
\]
is zero at target and changes by at most two per hardware swap because q is an isometry: this sum is exactly the sum over tokens of their distances to their target positions. Thus a target reachable within three swaps must have L_q<=6.

For q=identity, L=6 (displacements of first four entries:1,2,2,1). Any three-swap route to identity must reduce L by two every step. First swap of physical1,2 reduces both token distances, hence by two. First swap of0,1 or2,3 does not; every other edge swap involves a token already correctly positioned (including wraparound n-1,0) and cannot reduce L by two. Therefore only first swap is1,2, not JIT.

Every nonidentity automorphism is a rotation q_i=i+a or a reflection q_i=a-i, modulo n.

**Rotations.** For n>=8 and a≠0, four exceptional entries contribute
c(1,a)+c(-1,a)+c(2,a)+c(-2,a)>=c(1,-1)+c(2,-2)=2+4=6,
by triangle inequality. All n-4 other entries each contribute c(0,a)>=1, so L_q>6. The remaining n=6,7 are in the table below.

**Reflections.** For any n, triangle inequality gives
\[
L_q(p)\ge\sum_i c(i,a-i)-L_{\mathrm{id}}(p)=\sum_i c(0,2i-a)-6.
\]
If n is odd, 2i-a covers every residue once, so the first sum is floor(n²/4); for n>=9 it exceeds12. If n=2m is even, 2i-a covers each residue of its parity twice. For even a, the sum equals 4*floor(m²/4), since c(0,2k)=2c_m(0,k). For odd a, opposite-parity residues all have odd distances; their sum is equal to m² if m is even or m²+1 if m odd (pair residues k and 2m-k, and count distances to zero). In both cases the first sum is >=m²-1, exceeding12 for m>=4. Thus n>=8 reflections cannot be attained in three swaps. Only n=6,7 remain:

| n | L for rotations a=0,...,n-1 | L for reflections a=0,...,n-1 |
|---:|---|---|
|6|6,8,10,12,10,8|10,10,8,8,8,10|
|7|6,9,13,17,17,13,9|14,12,11,10,11,12,14|

These arrays follow by substituting the first four exceptional labels into the displayed formula, leaving other labels equal to their positions. Every nonidentity target exceeds six.

Thus for all n>=6 the only target in a three-swap budget is identity; unique permissible optimal first swap touches neither next-gate operand. This proves every longer cycle negative without executable state-space search or any n-specific automorphism support cutoff. Together with positive tables and human local lemmas, the entire characterization now rests on explicit elementary proofs and two 12-row hand-checkable tables.

Independent table audit: `python3 audit_tables.py` checks completeness of all 12 orbit representatives per table, every neighbor-distance entry, all 18/30 violated-edge witnesses and both short-cycle arithmetic arrays. Results in table_audit.json. The audit is corroboration, not required to follow the proof.
