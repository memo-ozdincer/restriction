# Paper 1B — Just-in-Time Qubit Routing Theory
**Owner:** Paper 1B, independent of Paper 1A CNOT synthesis. **Evidence source:** quantum branch commit `21e03b13`, imported unchanged except this paper-owned index and copied scope lock. **Status:** theory scope locked, manuscript not yet drafted; awaiting math's star evaluator supplement. No new routing computation is required to draft.

## Read in this order
1. [Scope lock: exact claims, assumptions and numerical checks](SCOPE_LOCK.md).
2. [Canonical quantum handoff — proof/implementation/certificate index](../paper1_quantum_handoff/README.md).
3. [Orbit criterion](../../experiments/quantum_jit_characterization_20261205/ORBIT_CRITERION.md), [classification](../../experiments/quantum_jit_characterization_20261205/CLASSIFICATION.md), [preferred elementary proof](../../experiments/quantum_jit_refinement_20261205/human_proof/PROOF.md), [base tables](../../experiments/quantum_jit_refinement_20261205/human_proof/BASE_CASES.md).
4. [Model invariance and parallel layer contrast](../../experiments/quantum_jit_next_20261205/models/THEOREMS.md), [path anticipation](../../experiments/quantum_jit_next_20261205/anticipation/PATH_THEOREM.md), [broom](../../experiments/quantum_jit_next_20261205/anticipation/BROOM_STRONG.md), [locality](../../experiments/quantum_jit_next_20261205/line_ratio/THEOREM.md).
5. [Full finite evidence](../../experiments/quantum_jit_characterization_20261205/RESULTS.md), [Lean local checks](../../experiments/quantum_jit_refinement_20261205/lean_certificate/RESULTS.md), [multi-pentagon audit](../../experiments/quantum_jit_refinement_20261205/multi_join/RESULTS.md), [literature positioning](../../experiments/quantum_jit_refinement_20261205/multi_join/LITERATURE.md).

## Proposed paper narrative
**Working title:** When Does Optimal Qubit Routing Need to Anticipate? A Structural Characterization of Just-in-Time Routing.

- **Problem:** Is anticipation of future interactions required to minimize SWAP count? Define existential optimum, distinguish arbitrary tie-breaking, fix unit SWAPs and uncharged interactions.
- **Main theorem:** for every fixed layout and ordered stream, an optimal JIT route exists iff complement components are cliques or five-cycles, or the graph is P4. Recognition O(n²).
- **Proof architecture:** reduce streams to automorphism-orbit geodesics, establish sufficient join structure, deduce converse from bounded-support obstructions. Two small elementary tables and kernel-checked local survivors are supporting proof artifacts, not a claim of fully Lean-formalized theorem.
- **Model invariance:** same universal zero-anticipation class for free initial placement, precedence DAGs and disjoint commutation. Do not extend positive-budget formula to free placement.
- **Quantify anticipation:** exact path A(P_n) and asymptotically sharp maximum coefficient via broom witnesses; fixed initial placement. Distinguish absolute budget from competitive ratio.
- **Path-locality competitive bound:** (3m−5)OPT with reference-route interval decomposition and stronger finite factors; path-specific. Factor two for disjoint interactions, no universal constant-factor conclusion.
- **Parallel:** unit matching-layer objective changes class; proved families and finite census, not complete characterization or actual positive-duration gate depth.
- **Practical appendix only:** historical ordered routing projection and Adder10 result belong here as optional supporting algorithm engineering, not part of classification proof. [F32 source](../../experiments/consequence_routing/README.md), [temporal projection negative](../../experiments/quantum_temporal_projection_20261205/RESULTS.md).

## Figure plan (no new runs needed)
1. Small positive/negative graphs and P5 witness, distinguish existential JIT and greedy.
2. Orbit-geodesic reduction and complete join of pentagons; original exact layouts from multi-join.
3. Path formula and broom construction; fixed-placement assumption in labels.
4. Locality interval decomposition and serial/parallel classification table.

The original complete-multipartite conjecture and initial finite unresolved census remain archived in [early graph exploration](../../experiments/quantum_routing_graphs_20261205/RESULTS.md), superseded by the all-width theorem. Do not cite as current mathematical limitations. New source review and manuscript drafting remain; no novelty priority or venue acceptance claim.
