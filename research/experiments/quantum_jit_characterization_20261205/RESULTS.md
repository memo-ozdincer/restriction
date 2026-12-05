# Universal JIT quantum routing — full classification
2026-12-05 | Registered probes in theory/, unresolved/, families/, extensions/, proof_audit/. No learned model.

## Main theorem

**A connected hardware graph is universally JIT-optimal for fixed ordered interactions, unit edge SWAPs and free final placement iff its complement is a disjoint union of cliques and five-cycles, or it is P4.**

[Full structural proof](CLASSIFICATION.md), [independent theory converse](theory/CONVERSE.md), [orbit-geodesic equivalence](ORBIT_CRITERION.md), [strong-metric and join theorem](theory/THEOREM.md). The finite support proof uses only three local motifs (paw, claw, P4 at endpoint distance2); all possible corrections have support≤7. Primary finite checker and independent C++ exhaustive graph-completion checker agree on all ten patterns. A third direct Python enumeration is in proof_audit/. The all-width theorem does not follow from the large census; census corroborates the proof. External literature priority has not been established. Scope is fixed-order and unweighted, not arbitrary scheduling or greedy tie breaking.

## Resolved graph counts

| Vertices | Connected nonisomorphic graphs | Universal JIT | Negative | Unresolved |
|---:|---:|---:|---:|---:|
|2|1|1|0|0|
|3|2|2|0|0|
|4|6|5|1|0|
|5|21|7|14|0|
|6|112|11|101|0|
|7|853|16|837|0|
|8|11,117|24|11,093|0|
|9|261,080|34|261,046|0|
|Total|273,192|100|273,092|0|

Original 17 capped width6 cases: 16 independently replayed negative streams, one positive W6 (C5 joined with a universal vertex). The previous simple conjecture was false. Corrected family matches all enumerations. n9 radius-two scanner returns 261,044 direct negatives, 34 proven diameter-two positives and two no-radius2 cases identified as P9/C9 and excluded by explicit radius3 theorem. No cap remains.

## Additional mathematical results

- **Finite orbit characterization:** all infinite possible ordered streams reduced to one target automorphism orbit BFS and a local geodesic criterion. Necessity constructs a finite forcing stream.
- **Polynomial bounded witness:** any negative graph has an orbit obstruction at distance≤3; non-path/non-cycle negative graphs at distance≤2. Diameter-two graph recognition by local radius2 criterion also proved independently of structural theorem. Structural recognition O(n²).
- **All-pairs transposition metric:** hardware and unrestricted transposition distances to the automorphism orbit are identical for all placements iff complement components are cliques/C5. P4 is the universal-JIT exception lacking this stronger property.
- **Arbitrary greedy tie breaking:** guaranteed optimal on every fixed-order stream iff complete hardware.
- **Anticipation budget:** exact minimum number of non-distance-decreasing swaps allowed before each gate to guarantee existence of an optimal route. Width7 full census: 16 require0,24 require1,42 require2,128 require3,209 require4,245 require5,124 require6,44 require7,15 require8,3 require9,3 require10. Three maximizers independently checked and shortest-prefix paths saved. [Orbit proof](ORBIT_CRITERION.md), [raw values](families/anticipation7.txt), [witnesses](families/anticipation_witnesses.json).
- **Line routing with pairwise disjoint ordered interactions:** exact best-JIT cost formula, worst-case factor2 asymptotically tight, independently audited 120,000 words (251 exact 0-1 BFS). Free scheduling of disjoint gates removes overhead. For arbitrary repeated ordered gates, best JIT≤(2n²+4n)OPT, proof by weighted inversion potential; general factor2 conjecture remains open. [Proofs](extensions/THEOREMS.md).
- **Additional adversarial families:** 22 structured nonfamily graphs and 40 P4/C5 blowup configurations all have distance2 obstructions; paths n≥5 and cycles n≥6 excluded at all widths. [Independent report](unresolved/RESULTS.md).

## Provenance

Local CPU and Trillium CPU only. Job3025434 (def-zhijing, elapsed8s) full width8 BFS criterion. Job3025440 (def-zhijing, elapsed7s) minimum-radius scan. Source hashes and Slurm records in families/scheduler-*.txt. Width7 atlas NetworkX3.4.2; width8/9 corpora Brendan McKay CC BY 4.0 ([graph data](https://users.cecs.anu.edu.au/~bdm/data/graphs.html)); raw graph6 inputs plus exact witness outputs retained. Width9 text losslessly compressed; uncompressed hashes recorded. No active jobs. No optimizer/AI training. Literature sources include [Ito et al. routing](https://arxiv.org/abs/2305.02059), [Olariu paw-free graph theorem](https://www.sciencedirect.com/science/article/abs/pii/0020019088901433), [parallel token swapping](https://arxiv.org/abs/2411.18581); none establish priority for our result. Earlier conjectures are historical, superseded by this proof.
