# Paper 1B scope lock — exact graph characterization of nonanticipatory qubit routing

**User decision, December 5, 2026:** freeze new routing research as a prerequisite for this paper. Universal constant ratio and full parallel characterization are open problems, not submission blockers. No manuscript drafting or submission by the research worker; this document is the writer's controlling evidence handoff.

## Model (state before theorem)

Finite connected simple undirected hardware graph; exactly one logical token per vertex; prescribed finite stream of two-token adjacency interactions; edge SWAPs unit cost; interactions uncharged; fixed initial layout (arbitrary but specified), free final layout. JIT swaps strictly decrease the graph distance of the operands of the next interaction. Existential optimality allows globally informed tie decisions: there exists an optimum satisfying that restriction. It is not a claim about online greediness, runtime, noise, physical latency, CNOT direction, ancillas, holes, or positive gate-duration depth.

## Locked mathematical spine, in proof order

1. **Orbit-geodesic equivalence.** Universality iff for every layout x and violated target edge there exists a distance-decreasing first swap lying on a shortest path to the target layout's hardware-automorphism orbit. Relabel target to identity. Necessity via d+1 repetitions of every target logical edge after the first obstructed gate. Sufficiency by replacing optimal prefixes and transporting suffixes. This is the key reduction from unlimited stream length to finite structure.
2. **Main classification.** Universal JIT iff complement components are complete graphs or five-cycles, or the hardware is P4. Recognition O(n²) given adjacency matrix. Establish the stronger all-pairs transposition orbit-metric property for joins of independent sets and C5; handle P4 separately. Converse via local paw/claw/P4 obstructions and paths/cycles. Every negative graph has an orbit obstruction at distance ≤3; non-path/non-cycle negatives have distance ≤2. Prefer elementary local lemmas plus the two 12-row hand-checkable tables over the historical program-enumerated proof. Clarify that negative radius refers to orbit SWAP distance, not number of circuit gates.
3. **Robustness of universal class.** Free initial placement, arbitrary precedence DAGs, and the restriction allowing every disjoint gate to commute while preserving same-wire order do not change the universal class. For disjoint commutation, forcing rounds become closed walks visiting all edges in the logical line graph; consecutive gates share an operand. For free initial placement, repeated forcing prefixes recover the initial-layout orbit before the bad gate. Same model and zero-cost interactions. Not arbitrary commutation of gates sharing an operand.
4. **Anticipation extremal theorems.** Define A(G) as least universal budget per gate of swaps not strictly decreasing the current pair distance while retaining an optimum. For **fixed initial layout** (universally quantified):
   - A(P_n)=max(0,ceil(n(n−1)/4)−n+1), n≥2; proof via high/low interior inversions in nearest ascending/reversed target orbit.
   - For connected n-vertex graphs n≥5, binom(n−2,2) ≤ max_G A(G) ≤ binom(n,2)−1. Broom lower has explicit all-optimum witness; upper from spanning-tree leaf placement. Sharp leading coefficient 1/2, not exact extremum at each n.
   - Diameter-two family extremum Θ(n), ladder extremum Θ(n²); near-square grid lower Ω(n), upper O(n^{3/2}), no exact grid law.
   - **Free placement scope:** the zero-budget characterization extends to free placement by item 3; positive-budget formula and broom bound were proved for fixed initial placement only. The prefix argument for k=0 cannot be automatically reused for k>0, since such routes may anticipate even before a prefix interaction already adjacent. Do not claim arbitrary positive-budget invariance. No new proof required for the locked paper.
5. **Competitive ratios.** For paths and fixed ordered streams, pairwise disjoint interactions have best JIT≤2 OPT with factor two asymptotically tight. For general streams on P_n (n≥3), best JIT≤2(n−2)OPT (n=2 trivial). The earlier quadratic bound is superseded. Independently verified finite potentials certify factor 3 through width9; adaptive failures are not fixed-stream lower bounds.
   - **Path-specific locality theorem:** fix any feasible reference route, partition physical line at edges never used by it. For used connected intervals B of width m_B and reference cost K_B, JIT≤sum_B C_{m_B} K_B, where singleton contributes zero; C_m≤3m−5 for m≥2; C_2=C_3=1 (as sufficient factors), C_4,5≤2, C_6,7≤3, C_8,9≤5. Choose an optimum reference. Thus if some optimum has all components ≤3, JIT=OPT; if all ≤5 then JIT≤2OPT. Factor-two finite multipath certificates cover all finite streams, independently checked 3,204 transitions; not a finite-length extrapolation. **This bound is proved on paths, not arbitrary hardware graphs.** Combine with global-width bound by taking the smaller applicable bound.
   - Arbitrary JIT tie-breaking is universally optimal iff the hardware is complete. Distinguish this from existential optimality throughout.
6. **Parallel layer contrast.** Unit cost per matching of disjoint SWAPs; interaction gates still uncharged. Permissive JIT requires the whole layer strictly decrease next-pair distance; strict requires every component separately decrease pre-layer distance AND net decrease. These differ from complete circuit depth. Exact small census and partial family theorems belong here, not a full parallel characterization. Complete multipartite positive permissively; H joined with clique K_m when m≥|V(H)| also positive; C6 positive, C7+ negative; P5+ negative; strict complete bipartite iff star or equal side sizes≤3; K_n minus one edge strict positive. No general strict characterization.

## Verified tables and sanity checks (already completed)

| n | Connected graphs | Serial positive | Parallel permissive positive | Parallel strict positive |
|---:|---:|---:|---:|---:|
|2|1|1|1|1|
|3|2|2|2|2|
|4|6|5|5|5|
|5|21|7|8|3|
|6|112|11|21|5|
|7|853|16|—|—|
|8|11,117|24|—|—|
|9|261,080|34|—|—|

Serial census: 273,192 graphs, 100 positive, zero unresolved. Width9 radius-two negatives 261,044 plus two path/cycle cases excluded by radius-three theorem. Census corroborates the deductive proof, not a proof by finite extrapolation.

**Previously requested n=10 C5 join check is already done:** C5∨C5, 641 radius-two layouts, 3,290 violated edge cases, zero failures. Additional joins of three and four pentagons: 3,986/14,056 layouts and 24,735/94,380 queries, zero failures. Separate arbitrary-layout strong-orbit audit: 8,381 exact descending states, 68,198 edge queries, zero failures. Full all-width proof treats cross-block automorphisms; no assertion of exhaustive 10! or 20! search. See [multi-join](../../experiments/quantum_jit_refinement_20261205/multi_join/RESULTS.md).

**Previously requested ≤7-vertex local audit is already done:** 2 paw, 2 P4, 6 claw repair patterns. Independent Python/C++ checkers and Lean 4.9.0-rc1 kernel checks (no axioms for the checked statements). Lean proves exact survivor lists and generic propagation conflict, not the whole theorem. Elementary argument and two 12-row base tables now remove dependence on the original exhaustive program. See [Lean results](../../experiments/quantum_jit_refinement_20261205/lean_certificate/RESULTS.md) and [human proof](../../experiments/quantum_jit_refinement_20261205/human_proof/PROOF.md).

**Exact path formula independently checked:** 3,219,686 layout/edge pairs, n=2..9, zero mismatches. Budgets 0,0,0,1,3,5,7,10. n=10/20/100: 14/76/2376 by formula. Broom witnesses n=5..9 exact J=3,6,10,15,21 with earliest first adjacency at the last swap of an orbit geodesic.

## Writing / review sequence

- Main theorem and model immediately; distinguish existential choice from arbitrary greedy.
- Orbit criterion, proof of structural classification, then robustness theorem.
- Extremal anticipation and line competitive bounds are separate notions: a quadratic absolute anticipation budget does not establish an unbounded competitive ratio.
- State finite evidence in one compact table; relegate full data and kernel-level checks to supplements. Include a visual P5 obstruction, multi-C5 join picture, and broom witness if useful; underlying exact layouts and paths are in the linked evidence.
- Literature audit identifies exact symmetry/automorphism quotient prior art (De Meijer et al.), token swapping, classical path-routing complexity (Ito et al.), lazy SWAP insertion, SABRE and parallel matching routing. Cite the true distinctions, not invention of the individual tools. [Detailed audit](../../experiments/quantum_jit_refinement_20261205/multi_join/LITERATURE.md). No formal guarantee of priority; avoid first/only or venue-caliber claims.
- Leave universal constant factor on paths and full parallel characterization open. No fixed-stream >2 found, but bounded beam/certificate failure is neither proof nor disproof. Fixed-stream vs adaptive and charged-vs-uncharged gate depth matter.
- No new computation needed to draft; author proof review, literature priority review, venue decision and paper writing remain author tasks.

[Original quantum writer evidence index](../paper1_quantum_handoff/README.md)

## Imported AlphaBound supplement (2026-12-05)
[Exact star evaluator and stronger independent ten-vertex audit](ALPHABOUND_EVIDENCE.md). Include the linear-time star value algorithm as a constructive corollary of the universal class, with fixed initial-center charge and free terminal layout. Independent full C5∨C5 enumeration covers 18,144 orbit representatives / 141,120 violated target queries; use this stronger count for ten vertices, retain 15- and 20-vertex finite radius audits separately. [Editable mathematical draft](../math/paper1b_routing/manuscript.md) supplies the theorem proof skeleton but must be joined with the later locked quantum results. These are evidence integration changes only; no new routing research prerequisite.
