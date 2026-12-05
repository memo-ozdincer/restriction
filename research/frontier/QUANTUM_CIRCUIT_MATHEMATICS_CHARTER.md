# Quantum Circuit Mathematics — independent research program
2026-12-04 | User-directed separation from [AlphaBound](ALPHABOUND_CHARTER.md).

## Mission

Discover original, consequential mathematics in quantum and reversible circuit synthesis, routing, lower bounds, optimal constructions and computational complexity. AI, RL and learned discovery are optional tools, never requirements. The outcome is a mathematical result, not a demonstration of a learning method.

## Established foundations and open questions

| Finding | Evidence | Priority |
|---|---|---|
| F29 — missing-control bound | r+ceil(d/2); +2,160 GL4 and +924,180 GL5 exact optima over literal published BFJ; six-wire repair ~4× faster in our implementation | Highest: extend the inequality, identify tight/loose families, derive complementary structural constraints, establish stronger exact results |
| F32 — routing timing theorem | Just-in-time moves suffice for all ordered line circuits with ≤4 wires; explicit 5-wire counterexample (4 restricted swaps vs 3 unrestricted) | High: characterize when anticipatory movement is necessary, extend structural theorems to larger circuits/topologies and investigate stronger admissible bounds |
| Projected routing bound (supporting F32) | 10-wire adder 713,309→810 expansions, 3.77→0.12s; 28-wire adder bound only65 vs feasible ordered332 | Real unresolved workload, but additive pattern databases are established; speedup alone not novelty |
| Exact synthesis and construction infrastructure | Full GL4/GL5 tables, exact repair, independently checked certificates and public workloads | Reuse for new conjectures, counterexamples and optimal constructions |

See [originality review](originality_audit_20261204/combinatorial.md), [F29 proof/census](../experiments/selection_safe_prune/README.md), [GL5 extension](../experiments/paper1_gl5_bounds_20261203/RESULTS.md), [F32 theorem](../experiments/consequence_routing/README.md). F29 and F32 are provisional originality candidates, not established world records or priority-cleared results.

## Independent success criteria

A new sound theorem, nontrivial bound, improved optimal construction, exact complexity result or substantial new structural characterization in an important circuit problem. Compare against relevant mathematical literature and strongest applicable methods; specify gate set, topology, order, ancillas, labels and metric. Give formal proof or independently checkable exact evidence within its precise scope. For runtime claims, include preprocessing and bound cost, honest baselines and unchanged solver; for record claims, confirm current records and conditions.

No requirement to train a model, generalize to other mathematical domains, beat ML discovery, or satisfy AlphaBound's evaluation. A human-derived or classically discovered theorem is a complete success. Conversely a faster existing technique may be valuable engineering without satisfying the original-mathematics goal.

## Initial priorities, not mandatory serial gates

1. F29: exploit the exact GL5 residual population to identify structural gaps in the missing-control/BFJ combination. Pursue stronger provable inequalities and tight or separating families, not just a larger census.
2. F32: investigate the sharp width boundary, anticipatory-swap necessity and structural restrictions that restore optimality beyond four wires. Address the loose 28-wire routing bound if a mathematical hypothesis motivates it.
3. New exact or improved constructions and complexity results on consequential benchmarks; neither prior project limits the problem class.

Each new experiment states a concrete discriminating mathematical hypothesis before execution. No training or compute launched by this charter. Preserve existing manuscript scope and evidence; shared tool code and exact tables remain available to both programs.
