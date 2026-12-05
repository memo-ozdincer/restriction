# Paper 1A — CNOT synthesis evidence supplement

This provides the circuit-synthesis writers with all quantum-program additions and the historical locked paper evidence. It is neither a replacement manuscript nor a widening of the existing scope lock. [Existing scope lock](../paper1_compile_before_select/SCOPE_LOCK.md) · [Existing complete artifact index](../paper1_compile_before_select/ARTIFACT_INDEX.md) · [Source audit](../paper1_compile_before_select/SOURCE_AUDIT.md) · [Selected evidence](../paper1_compile_before_select/SELECTED_EVIDENCE.md).

## A. F29 exact synthesis lower bound

Model: fixed wire labels, ancilla-free, unit CNOTs, all-to-all unless topology explicitly stated. M invertible over F2. r is number of changed rows; d is number of **distinct** missing controls M_i XOR e_i among the changed-row single-write obligations, with missing meaning absent from both endpoint row sets. Bound r+ceil(d/2); combine with transpose and established Bu–Fan–Joo lower bound by maximum.

| Complete group | Matrices | Literal BFJ tight | Combined tight | Additional exact optima |
|---|---:|---:|---:|---:|
| GL4 |20,160|13,684|15,844|2,160|
| GL5 |9,999,360|2,376,038|3,300,218|924,180|

Full exhaustive distance BFS: no admissibility violations. GL5 tight rate 23.7619%→33.0043%. Published BFJ GL5 count differs (2,313,398); exact distance histogram agrees. Use the stronger literal transcription baseline and explicitly report this reproducibility discrepancy. Do not claim published error.

- [Missing-control theorem and repair data](../../experiments/selection_safe_prune/README.md), [source](../../experiments/selection_safe_prune/bound.hpp), [raw six-wire data](../../experiments/selection_safe_prune/six.json.gz), [reverse-order controls](../../experiments/selection_safe_prune/REVERSAL.md).
- [Exact GL5 census, comparison and discrepancy](../../experiments/paper1_gl5_bounds_20261203/RESULTS.md), [published comparison JSON](../../experiments/paper1_gl5_bounds_20261203/published_comparison.json).
- Matched cached six-wire repair: 4,548,646→1,024,045 nodes, approx 0.344→0.085s, identical 773 circuits. Distinguish certified pruning correctness from empirical speed.

## B. New causal/topology obligations

[Proof, full census and reproduction](../../experiments/quantum_obligations_20261205/RESULTS.md) · [source](../../experiments/quantum_obligations_20261205/bound.hpp) · [raw JSONL and scheduler evidence](../../experiments/quantum_obligations_20261205/).

| GL5 topology | BFJ+F29 tight | Add causal full orbit |
|---|---:|---:|
| Complete |3,300,218|3,307,343|
| Path |12,274|14,576|
| Cycle |65,773|81,063|

Enumerated all 9,999,360 matrices per topology, zero violations. Inverse and transpose-inverse strengthening of original comparator gives zero gain; causal endpoint ordering is an admissible capped relaxation, not a speedup. Topology-constrained results use both CNOT directions, unit costs and no ancillas.

Separate [oriented cut rank path theorem](../../experiments/quantum_cut_ranks_20261205/RESULTS.md) lifts GL5 path tightness 12,274→18,032 and reduces aggregate gate gap81,293,782→47,651,472. Combining causal and cut-rank bounds was not evaluated in that run; no joint result should be invented. Cut rank is established technique.

## C. Global-versus-local CNOT obstruction (new mathematical witness)

[Full report and formula](../../experiments/quantum_jit_next_20261205/cnot/RESULTS.md) · [witness generator](../../experiments/quantum_jit_next_20261205/cnot/witness.cpp) · [10-gate path and 62 completion paths](../../experiments/quantum_jit_next_20261205/cnot/witness.jsonl) · [independent replay](../../experiments/quantum_jit_next_20261205/cnot/replay_witness.py).

`M` has bit-packed rows [2,21,12,15,6] (input column i is bit i, zero-indexed); packed integer 6795938. For proper H⊊F2^5 define b_H(M)=min exact CNOT cost over invertible N agreeing with M on H. Then d(M)=10, yet b_H(M)≤8 and b_H(M^T)≤8 for every proper H.

Certificate:
- Radius-four identity ball has 22,531 matrices; radius-five target ball 140,391. Disjoint intersection excludes every path of length ≤9. Explicit circuit proves ≤10.
- All 31 nonzero normal vectors specify hyperplanes. For each there is a verified ≤8-gate completion in both orientations (62 paths). Every proper subspace lies inside a hyperplane; therefore the statement includes every proper subspace, not only codimension one.
- Complete fiber is N=M(I+v w^T), w^T v=0, where H=ker(w^T). This proves exactly 2^(n−1) invertible completions per hyperplane.
- This is a barrier for taking the maximum of individual exact restriction costs, **not** an impossibility theorem for all algebraic lower bounds or all algorithms using subspaces jointly. The restricted maps collectively determine M; it is independently optimized scalar cost that loses global compatibility. Avoid calling the construction an asymptotically sharp separation.

### Exact census: projection diagnostic, not practical runtime claim

| GL5 (all 9,999,360) | Exact | Residual gap sum |
|---|---:|---:|
| BFJ+F29 |3,300,218|7,702,202|
| Coordinate hyperplanes alone |6,298,991|3,775,717|
| All hyperplanes alone |7,894,241|2,118,087|
| All hyperplanes + transpose |8,607,696|1,399,532|
| All + BFJ/F29 |8,646,568|1,359,412|
| One standard Bellman lookahead |9,617,780|381,580|
| Two standard Bellman lookahead |9,979,900|19,460|

The last techniques are ordinary projection and admissible Bellman closure; no priority claim for pattern databases or lookahead. The original GL5 diagnostic used the full exact table, so this does not establish scalable efficiency. [Census source](../../experiments/quantum_jit_next_20261205/cnot/hyperplane.cpp), [raw](../../experiments/quantum_jit_next_20261205/cnot/hyperplane.jsonl), [coherence source](../../experiments/quantum_jit_next_20261205/cnot/coherence.cpp), [raw](../../experiments/quantum_jit_next_20261205/cnot/coherence.jsonl), [all gap-two GL5 matrices](../../experiments/quantum_jit_next_20261205/cnot/hard5.txt).

### Width6 direct quotient and follow-up boundary

**Important correction for writers:** the existing experiment at width6 was already coordinate-only, using all 15 rank-four coordinate restrictions in each orientation, at most 30 lookups, not all 126 general hyperplanes. It bypasses a full GL6 table. Table has 13,124,160 full-rank frames and setup 1.074s. Projection evaluated only after baseline pruning and only at budget>4; early cut on first exceeding bound. [Implementation](../../experiments/quantum_jit_next_20261205/cnot/quotient6.cpp) · [128 paired records](../../experiments/quantum_jit_next_20261205/cnot/quotient6.jsonl).

| Metric | BFJ+F29 | rank4 coordinate + transpose |
|---|---:|---:|
| Tight roots |91/128|120/128|
| Gate gap sum |38|8|
| Search nodes |10,668|3,357|
| Search wall, setup excluded |0.000759s|0.006565s|

These easy paired roots were generated by 8/10 random gates; exact paths verified. No wall-clock benefit. A possible **new** test (not yet run and not a writing prerequisite): rank-five coordinate hyperplanes (6 per orientation, 12 lookups) on the historical harder six-wire repair panel with separate accounting for table construction, memory and projection overhead; compare lazy frontier checks against the current strongest baseline with identical caching and search order. Rank-five tables require substantially more states (~630M full-rank frames) than rank-four tables, despite fewer lookups. Do not attribute the measured slowdown to exponential all-hyperplane enumeration: it did not happen in this run.

## D. Existing hybrid compilation evidence — preserve the strongest comparator

[Paper 1 locked evidence](../paper1_compile_before_select/SELECTED_EVIDENCE.md) and [artifact index](../paper1_compile_before_select/ARTIFACT_INDEX.md) govern presentation of these results:
- F28: screened 8 neural compiled drafts vs 50 raw-ranked neural drafts: 18.26 vs18.31 gates, 17,982 vs111,379 learned calls (6.2×), 35/100 ranking inversions.
- Strong public classical comparison: PyZX50-top8 reaches18.02 gates and .620–.623s vs neural8 18.26 and .750–.873s on the same targets. The 6.2× result is a within-neural allocation contrast, not a SOTA or wall-clock win over PyZX.
- F34 raw shortlist: 3,294→1,087 learned steps over three 64-wire instances, identical 24 compiled finalists under specified selection rule. Strict postcompile two-stage certificate: 14.169→7.119s, exact finalist preservation only with immutable chunk boundaries. [Raw theorem/data](../../experiments/selection_applications/README.md) · [Postcompile theorem](../../experiments/paper1_postcompile_prune_20261203/THEOREM.md) · [Results](../../experiments/paper1_postcompile_prune_20261203/RESULTS.md).
- Failed compiled-score RL and native CPU XOR controls remain in the locked paper evidence. No general AI/mathematical discovery claim from allocation.
- Exact ordered routing projection engineering (separate from structural JIT): adder10 713,309→810 expansions, optimum21; adder28 lower65, feasible332, optimum unknown. [Evidence](../../experiments/consequence_routing/README.md), [temporal projection negative control](../../experiments/quantum_temporal_projection_20261205/RESULTS.md).

## Writer decisions

Keep Paper 1B pure routing theory. CNOT mathematical statements use different cost and state spaces than SWAP routing; no implication from one theorem to the other. For Paper 1A, the new projection witness and causal bounds are candidate supplementary mathematics; the existing user-approved scope stays unchanged until the authors revise it. Do not silently restore archived stronger claims or assert novelty without checking the cited synthesis literature and exact problem definitions.

[Writer evidence index](README.md)
