# Tier 2B — Certified lower bounds and exact search

**Disposition:** package as domain-specific algorithm engineering. Owner F29/F32/F33. No new bespoke exact circuit/routing/code searches unless they contribute to packaging or a distinct frontier hypothesis. [Integrated results](../SELECTION_CONSEQUENCES_2026-12-03.md), [open-problem evidence/limits](../OPEN_PROBLEM_CONTRIBUTION_2026-12-03.md).

## Surviving results

- Missing-control bound: counts distinct required intermediate control values absent from initial/final registers; exact complement to published Bu/Fan/Joo transpose-strengthened bound. Exhaustive GL4 20,160 invertible maps: changed-wires bound exact1,797; missing-control exact10,841; published13,684; maximum15,844. No bound violation in census; general proof has its own stated scope. Cached hybrid six-wire kernel0.0570–0.0574s vs published-only0.294–0.299s, all773 final gate sequences equal. Six-wide exact repair with bounded replacement length8 0.095–0.124s vs changed wires2.37–2.89. Timing ratios depend on implementation, not algorithmic asymptotics.
- On three 64-wire maps, safe pruning before frozen model calls: full3294, changed-wire1419, missing-control1087 logical steps, all24 compiled finalists identical under the specified raw ranking. This is exact preservation of that selection rule, not globally optimal compiled output.
- Routing: QASMBench ten-wire fixed-order line adder optimum21 swaps, exact four-wire projected bound reduced A* expansions713,309→810; next 28-wire adder bound loose. Setup outweighs small gains on some instances.
- Open construction boundaries: the 159-word constant-weight code local search and protected-word obstruction do not establish impossibility of a 160-word construction; no record improvement. Sorting-network fixed-prefix certificate does not exclude different prefixes or retiming. Sokoban deadlock certifies a particular state, not full board unsolvability.

### What the missing-control bound adds

The two bounds catch different costs. For the four-wire map with row masks [1, 6, 5, 11], the published bound gives three gates, the missing-control bound gives four, and exhaustive shortest-path search verifies four. Across the complete population the new count certifies 2,160 additional optima. In six-wire search, testing missing controls first and consulting the cached published bound only when needed cut end-to-end time from 0.342–0.346 s to 0.085–0.086 s. The same strong bound saved 11.3% of logical model decisions beyond the earlier changed-wire selector on 128 archived layout comparisons, with every finalist preserved. These were two pivot orders on 64 labeled targets. [Proof, timings and exhaustive census](../experiments/selection_safe_prune/README.md) · [Layout comparisons](../experiments/selection_applications/README.md).

## Reusable source and witnesses

- [Missing-control proof and implementation](../experiments/selection_safe_prune/README.md); [bound.hpp](../experiments/selection_safe_prune/bound.hpp), [published bound](../experiments/selection_safe_prune/lmc.hpp), [six-wire search](../experiments/selection_safe_prune/six.cpp), [validation](../experiments/selection_safe_prune/validate.cpp), [reversal symmetry](../experiments/selection_safe_prune/REVERSAL.md).
- [Routing experiment and exact controls](../experiments/consequence_routing/README.md); [larger control](../experiments/consequence_routing/astar.py).
- [Wider circuit screen and preserved finalists](../experiments/selection_applications/README.md).
- [Open-problem construction census](../OPEN_PROBLEM_CONTRIBUTION_2026-12-03.md), [code](../experiments/open_code_departure/README.md), [sorting](../experiments/open_sort_departure/README.md), [Sokoban](../experiments/open_game_departure/README.md).

## Publish-or-meta-pivot decision

**Preferred:** write a small rigorous engineering package with proofs, pinned source and strongest rivals (including published bound and classical synthesis), independent verification, exact/heuristic claim distinction, cold/warm accounting. Do not assert priority without a primary literature check. No record claim.

**Optional high-risk pivot:** instead of generating candidate solutions, generate *candidate sound pruning functions* in a benign mathematical/combinatorial domain. Distinguish candidate generation from verifier: finite enumeration rejects unsoundness but cannot certify all n; require actual proof or exact SMT for declared finite scope before pruning. Assess complementarity to published bounds, count construction and per-node overhead, verify returned optimum independently, and measure total search cost on heldout tasks. Strong rivals: existing analytic bounds, symmetry, exact classical solvers and hand-derived controls with equal compute. Only proceed after evidence that learned discovery proposes useful sound rules not merely rediscovering known bounds. No exploit/vulnerability or offensive tasks. Not an authorized experiment by this organizational change.
