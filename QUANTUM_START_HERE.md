# Quantum circuit mathematics — evidence handoff
2026-12-05 | Branch `quantum` | Forked from `708b440f`.

This is an independent mathematical research program. Discover new results about circuit synthesis, routing, lower bounds, optimal constructions and complexity. AI is optional. [Charter](research/frontier/QUANTUM_CIRCUIT_MATHEMATICS_CHARTER.md) · [User steering](research/frontier/thread_amendments_20261204/quantum.md).

The ordering below emphasizes mathematical claims and their direct evidence first; it is not an experimental queue or verdict on future directions. Read original proof and counterexample records before forming hypotheses. No new results or jobs in this handoff.

## 1. Mathematical results

| Finding | Exact result | Primary evidence |
|---|---|---|
| F29 — Missing-control bound | Fixed-label, all-to-all, ancilla-free unit CNOT: distance ≥ r+ceil(d/2), taking max with transpose. r counts changed rows; d counts distinct absent candidate controls M_i XOR e_i. | [Proof and exact search](research/experiments/selection_safe_prune/README.md) · [C++ bound](research/experiments/selection_safe_prune/bound.hpp) |
| F29 — Exhaustive GL5 extension | All 9,999,360 matrices, zero violations; combined bound tight on 3,300,218 vs literal BFJ 2,376,038 (+924,180); GL4 15,844 vs 13,684 (+2,160). Published BFJ GL5 count differs from literal reproduction; exact-distance histogram agrees. | [Full census and discrepancy](research/experiments/paper1_gl5_bounds_20261203/RESULTS.md) · [Published comparison](research/experiments/paper1_gl5_bounds_20261203/published_comparison.json) |
| F32 — Just-in-time routing theorem | For fixed initial placement, prescribed gate order, nearest-neighbor line swaps and free final permutation, next-gate-distance-reducing swaps suffice for optimum at widths ≤4. Finite suffix closure: 7 states at width3, 592 at width4. At width5 gates (0,3),(1,4),(0,2) require 4 restricted swaps vs 3 unrestricted. | [Proof, exact boundary and algorithms](research/experiments/consequence_routing/README.md) · [Counterexample](research/experiments/consequence_routing/boundary.json) · [Independent checker](research/experiments/consequence_routing/check.py) |
| F32 — Projected routing lower bound | Weighted sum of exact four-wire projected suffix costs; pair weights sum ≤1, rational feasibility. Adder10 root bound18 vs distance4 and single subset6; exact optimum21. | [Bound proof and experimental panels](research/experiments/consequence_routing/README.md) · [Rational certificate](research/experiments/consequence_routing/certificates.json) |
| F34 — Admissible raw shortlist | Outer elimination cost + max(nonidentity rows, columns, rank(M−I)) lower-bounds each fixed raw draft. Early stop preserves top-eight raw finalist identities under specified tie order. | [Proof and 64-wire live runs](research/experiments/selection_applications/README.md) |
| Finished shortlist theorem | Immutable chunk boundaries permit certified post-compilation lower keys and exact finished top-eight equivalence; unrestricted compilation not covered. | [Theorem](research/experiments/paper1_postcompile_prune_20261203/THEOREM.md) · [Results](research/experiments/paper1_postcompile_prune_20261203/RESULTS.md) |

## 2. Measurements and boundaries

### Exact synthesis and local optimization

| Comparison | Observed result |
|---|---|
| GL4 exhaustive optima | 20,160 matrices; changed-row tight1,797, missing-control10,841, BFJ13,684, max15,844 |
| GL5 exhaustive optima | 9,999,360 matrices; changed-row48,771, missing-control1,907,851, BFJ2,376,038, max3,300,218 |
| Six-wire cached BFJ → combined | 4,548,646→1,024,045 nodes; approximately .344→.085s; identical 773 circuits |
| Eight-wire radius-eight local search + repeated reverse/forward | mean 18.60→18.09 gates across 100 targets; all outputs verified on 256 inputs |

[GL5 raw summary](research/experiments/paper1_gl5_bounds_20261203/RESULTS.md) · [Six/eight-wire repair and reverse-order controls](research/experiments/selection_safe_prune/README.md) · [Reversal](research/experiments/selection_safe_prune/REVERSAL.md).

### Ordered line routing

| Public circuit | Exact SWAP optimum | Distance A* expansions | Four-wire combined expansions | Seconds distance / combined |
|---|---:|---:|---:|---:|
| Adder10 | 21 | 713,309 | 810 | 3.77 / .12 |
| DNN8 | 19 | 34,298 | 34,275 | .05 / .08 |
| HHL7 | 52 | 183,102 | 147,353 | .17 / .28 |
| SAT7 (benchmark circuit) | 28 | 97,906 | 25,345 | .11 / .08 |
| Ising10 | 0 | 0 | 0 | .009 / .020 |

Adder10 optimized integral projection control 4,363 expansions; fractional 810. Adder28 projected lower bound65, feasible ordered lookahead332, ordered SABRE379, free-scheduling SABRE166 (different objective). No certified optimum for adder28. [Entire routing report, benchmark revision, exclusions and timings](research/experiments/consequence_routing/README.md) · [28-wire measurements](research/experiments/consequence_routing/scale.json).

### Compiler and search portfolio data

| Finding | Observed result |
|---|---|
| F28 GL8 compile before select | 8 drafts compiled:18.26 gates,17,982 learned calls; 50 drafts raw winner compiled:18.31,111,379 calls; 35/100 strict rank inversions |
| Stronger public comparator | PyZX50 top8 compiled18.02 gates, .620–.623s vs neural8 18.26, .750–.873s on same 100 targets |
| Public widths9/12/15 | neural screened8 32.00 gates/13,631 learned steps; neural50 top8 31.93/81,511; PyZX50 top8 31.407 gates |
| Three 64-wire raw shortlist searches | 3,294→1,087 learned steps, all24 compiled finalist sequences identical |
| Strict finished-selection two-stage certificate | 3,162→855 decisions,31,572→7,728 chunks,14.169→7.119s; constrained exact finalist preservation; unrestricted quality difference +0.41% |
| Prospective isolated CPU budgets | joint proposer/finisher allocation wins all3 registered budgets, first two classical PyZX, third neural |
| Direct compiled-score / best-of-K training | best max arm18.590 vs frozen18.605 and mean18.580; max rewards substantially fewer informative groups |

[GL8 original](research/experiments/consequence_circuit/README.md) · [Wider CNOTRL reduction](research/experiments/selection_scale/README.md) · [Public parity](research/experiments/paper1_compiler_parity_20261203/RESULTS.md) · [64-wire screening](research/experiments/selection_applications/README.md) · [Finished selection](research/experiments/paper1_postcompile_prune_20261203/RESULTS.md) · [Isolated scheduling](research/experiments/paper1_prospective_scheduling_isolated_20261203/RESULTS.md) · [Portfolio training](research/experiments/paper1_portfolio_objective_20261203/RESULTS.md).

## 3. Additional circuit evidence and reusable infrastructure

- [AlphaCNOT deep experiments](research/experiments/alphacnot_deep_20261203/README.md): exact small synthesis, inverse/transpose/relabel symmetry, bidirectional interfaces, released models, cross-paper CNOTRL and Clifford comparison. Individual result links include raw rare-action trajectories and gradient audit; none are required for mathematical work.
- [Deadline-dependent shortest paths](research/experiments/departure_circuit_objective/README.md): GL4 root53750, two equally shortest-compatible first gates produce 82.016% vs1.546% shortest completion probability under same frozen policy, but96.177% vs99.996% completion within longer deadline.
- [Hardware XOR comparison](research/experiments/selection_gfni/README.md): universal AMD GFNI kernel beats the profiled classical XOR portfolio on all100 eight-wire maps at each of three batch sizes; separate native CPU objective from quantum gate count. [Native code](research/experiments/selection_native/README.md) · [Classical CPU controls](research/experiments/selection_review/README.md).
- [Paper 1 full artifact index](research/manuscripts/paper1_compile_before_select/ARTIFACT_INDEX.md): source, formulae, proofs, raw records and verification entrypoints. [Selected evidence](research/manuscripts/paper1_compile_before_select/SELECTED_EVIDENCE.md) · [Source audit](research/manuscripts/paper1_compile_before_select/SOURCE_AUDIT.md). Existing manuscript and scope lock preserved.
- [Earlier circuit consequences](research/COMPUTATIONAL_CONSEQUENCES_2026-12-03.md) · [Selection transfer](research/SELECTION_TRANSFER_2026-12-03.md) · [Further consequences](research/SELECTION_CONSEQUENCES_2026-12-03.md).
- [Open combinatorial constructions](research/OPEN_PROBLEM_CONTRIBUTION_2026-12-03.md): adjacent mathematical evidence from codes/sorting (not quantum results). [Full registry](research/frontier/FINDINGS.md) preserves all numbered evidence.

## 4. Provenance and constraints

All tracked files are present in this worktree. Original experiment paths, code, proofs and outputs are unchanged. Untracked large weights and bulk archives are not copied; consult source run inventories for external paths and checksums. Local preflight lacks cluster-only CUDA/Ray/Lean paths; those are not prerequisites for classical quantum mathematics. Use `cluster/TRILLIUM_CPU_QUICKSTART.md` or GPU quickstart if appropriate. No scheduler allocations made.

[Prior-art audit](research/frontier/originality_audit_20261204/combinatorial.md) is available as background, not a binding ranking of questions. Mathematical priority remains provisional. No new claim of record or novelty follows from these measurements alone. Separate fixed-order routing from free scheduling, and ancilla-free unit CNOT from alternate gate models. Start with a fresh hypothesis grounded in the evidence.

## 5. New experiments — December 5

- [Routing graph theorem and complete small-graph classification](research/experiments/quantum_routing_graphs_20261205/RESULTS.md): all complete multipartite graphs JIT-optimal by deductive proof; all 30 connected graphs through width5 classified; width6 85 exact negatives,10 covered by theorem,17 unresolved. [Proof](research/experiments/quantum_routing_graphs_20261205/THEOREM.md).
- [Causal CNOT obligations](research/experiments/quantum_obligations_20261205/RESULTS.md): universal sound extra-write relaxation; GL5 +7,125 exact optima on complete, +2,302 path, +15,290 cycle; inverse alone no gain.
- [Path cut ranks](research/experiments/quantum_cut_ranks_20261205/RESULTS.md): GL5 path tight12,274→18,032; per-target mandatory row combination redundant.
- [Temporal routing projections](research/experiments/quantum_temporal_projection_20261205/RESULTS.md): partitions do not improve 65-swap adder28 lower bound.

These results are new branch-local evidence, not additions to the historical F-number registry. Mathematical priority remains to be checked.

## 6. Universal JIT routing — complete structural classification (December 5, second round)

[Main results](research/experiments/quantum_jit_characterization_20261205/RESULTS.md) · [Complete proof](research/experiments/quantum_jit_characterization_20261205/CLASSIFICATION.md) · [Orbit equivalence](research/experiments/quantum_jit_characterization_20261205/ORBIT_CRITERION.md). All 17 capped six-vertex graphs closed (16 negative, wheel W6 positive); full classification proved: complement disjoint cliques and five-cycles, or P4. Exact census 273,192 connected graph types through width9, 100 positive. Independent local proof checkers and all graph witnesses retained. Additional exact anticipation-budget and disjoint-gate competitive-ratio theorems linked from results. The previous narrower conjecture is superseded; no claim of established literature priority.

## 7. JIT proof refinement and competitive bounds (December 5)

[Research results](research/experiments/quantum_jit_refinement_20261205/RESULTS.md): human local obstruction proofs and hand-checkable 12-row base tables eliminate reliance on executable case enumeration. Lean kernel independently proves the exact 2/2/6 finite repair patterns (no axioms), not the full arbitrary-graph theorem. Multi-C5 joins at 10/15/20 widths pass exact radius2 and independent arbitrary-layout checks. New all-width line bound 2(n−2)OPT (linear, replacing quadratic); factor3 certified through width9, general constant question open. [Closest prior art and terminology audit](research/experiments/quantum_jit_refinement_20261205/multi_join/LITERATURE.md). No manuscript modifications.

## 8. Parallel models, anticipation, line competitiveness and CNOT coherence (December 5)

[Four-thread research results](research/experiments/quantum_jit_next_20261205/RESULTS.md), with independent proof packets, exact finite records and hypotheses. Exact all-width quadratic line anticipation, preservation of universal JIT under free initial layouts and disjoint-gate scheduling, new parallel-layer families, locality-sensitive line competitiveness, and a CNOT global-versus-proper-subspace obstruction. No manuscript work.

## 9. Paper 1 writer handoff (December 5)

[Controlling writer evidence packet](research/manuscripts/paper1_quantum_handoff/README.md) · [Paper 1B scope lock](research/manuscripts/paper1_quantum_handoff/SCOPE_LOCK_1B.md) · [Paper 1A supplemental math and engineering evidence](research/manuscripts/paper1_quantum_handoff/SYNTHESIS_1A.md). The multi-C5 and ≤7 local Lean checks already passed. Positive anticipation budgets remain fixed-initial-only; locality bound is path-specific. No new research or manuscript drafting needed for Paper 1B under the user's scope lock.
