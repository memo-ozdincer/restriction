# Resolve all 17 capped six-vertex graphs

## Results

All 17 formerly capped six-vertex hardware types are resolved:

- 16 counterexamples independently found with random suffix probes (deterministic seed121345, at most 25 calls per negative graph).
- Remaining index99 is **positive**, wheel W6 = C5 joined with one universal vertex. Independent orbit check exhausts all 720 placements, 10 target edges, 2,400 genuinely nonadjacent-placement pairs, zero invalid greedy transitions. Thus earlier conjecture (complete multipartite plus P4/C5) is false.

| Graph index in prior six.jsonl | Random suffix length | Minimized verified witness length | Unrestricted vs JIT |
|---:|---:|---:|---|
|72|7|6|2 vs3|
|74|10|7|2 vs3|
|80|7|5|2 vs3|
|90|12|7|3 vs4|
|94|7|5|2 vs3|
|96|11|10|2 vs3|
|97|14|7|2 vs3|
|98|11|9|2 vs3|
|99|—|—|universally optimal|
|100|5|5|2 vs3|
|101|5|5|2 vs3|
|102|12|6|2 vs3|
|103|12|7|2 vs3|
|104|16|9|2 vs3|
|105|14|6|2 vs3|
|106|23|11|2 vs3|
|107|25|15|2 vs3|

All negative random witnesses are explicitly verified by independent existing 0-1 shortest path routine (verify.py), minimized by deleting interactions while retaining gap. Parent derived exact target-orbit characterization; independent NumPy orbit check over all112 connected unlabeled 6-vertex graphs produces 101 negatives, 11 positives. Pure-Python independent enumeration of all previously capped17 reproduces exact orbit sizes, total failures, and verdicts; see independent_orbit.json. Minimum distance obstruction is2 in 99 of101 negatives,3 in remaining P6 and C6.

## General theorem support

Independent strong-property verifier for C5 uses all120 permutations and exact unconstrained transposition cycle count to automorphism orbit, zero failures over 110 nonzero distance and300 nonadjacent-to-adjacent criterion checks. This supports classification agent's general join theorem (complete joins of C5 blocks and independent blocks). Independently audited proof step: if chosen minimizing orbit permutation has cycle containing operand and another vertex outside its join block, cross-block swap makes next gate adjacent and splits cycle. If cycles of both operands entirely internal, compress all cycle first returns to the block; local automorphism changes global cycle-count by exactly the local compressed difference, permitting lift of local strong property. For realizing the unconstrained distance itself, mixed cycle immediately supplies legal cross-block split; if all cycles internal use local distance realization. No global permutation symmetry premise beyond availability of local automorphisms needed. Distinct isomorphic block exchanges are harmless because optimization uses full orbit.

[Partial converse](CONVERSE.md): every connected nonmultipartite graph with only within-twin-class automorphisms fails. Extends to paw or P4 local obstruction when non-twin automorphisms have transposition length >4 or >6 respectively. Pure paths n≥5 and cycles n≥6 now fail for all n via small explicit tests up to15 plus high automorphism-distance argument. This is not the full necessity theorem for arbitrary symmetric graphs.

## Adversarial graph families

Exact radius2 search on structured graphs beyond full layout enumeration: all22 tested nonfamily graph instances have obstructions at distance2 (complements of paths/cycles n6–12, 3/4-dimensional cubes, Johnson and Kneser graphs on 10/15 vertices, rook graphs on9/16 vertices). Pure cycles n6–12 have no distance2 but explicit distance3 witnesses; C5 join C5 no distance2, consistent with positive join theorem. Full structural converse remains unproved.

## Reproducibility

All experiments local CPU (no cluster). Source baseline at prior quantum branch e29fd84d/baae4a2b; source input copied from six.jsonl. Compile random.cpp with C++17 -O3, run with 20000 cap; random.txt records seed-deterministic output. Python NumPy2.4.2 orbit.py and orbit_min.py; independent_orbit.py and strong_c5.py require stdlib only. verify.py invokes historical replay.py. local_radius.py and path_cycle.py are exact local-ball tests. Negative proof scope: fixed order, unit SWAP, free final placement. No publication or priority claim.

Additional twin blowup probes: all40 configurations (P4 and C5, uniform 2×/3×, one doubled class, two doubled classes, each with all classes true or false twins) failed at orbit distance2. For any uniform blowup size s≥4, a residual non-twin automorphism permutes at least four twin classes (nonidentity automorphisms of either P4 or C5), hence moves ≥4s vertices and has transposition length ≥2s>6. The induced P4 obstruction proof then applies. Alongside exact s=2,3 probes, this establishes that **all nontrivial uniform true- or false-twin blowups of P4/C5 fail**, not arbitrary mixed or nonuniform blowups.
