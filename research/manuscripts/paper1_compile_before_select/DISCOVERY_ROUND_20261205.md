# Checkpoint v1 → moonshot discovery round (2026-12-05)
The original checkpoint tag and manuscript scope remain unchanged. This is exploratory evidence, not an expanded manuscript or an assertion of novelty. The original discovery round pursued five probes in parallel. This paper-owned view retains only circuit synthesis and compiler-aware construction. Other results have been explicitly handed off; no entire direction is culled by one failed realization.

## Confirmed observations
| Thread | Observation | Boundary / consequence |
|---|---|---|
| Exact circuit bounds | [Mathematical discovery artifacts](../../experiments/paper1_obligation_discovery_20261205/RESULTS.md) | GL5 tightness 33.00%→86.47%, zero violations; 184 proof-bearing grammar templates. n7 warm search nodes 13.57M→186403 (72.8x), setup 70.7s; n8 34→36/48 certified. Not a learned discovery or SOTA comparison. |
| Shared mathematical evidence | [Archived oracle](../../experiments/paper1_shared_evidence_20261205/RESULTS.md) and [100-root scale](../../experiments/paper1_shared_evidence_scale_20261205/RESULTS.md) | Small archive oracle 14% proxy improvement vs outer; at 256 wires shared frequency saves 38% additive cost proxy, oracle 2.70x vs outer. |
| Actual runtime | [16 fresh roots](../../experiments/paper1_shared_evidence_live_20261205/RESULTS.md) | Exact top1 sequence 16/16; 256w 95% wall is preparation. Shared query work falls but wall 7.743s vs 7.588s outer. New bottleneck: producing evidence, not selecting it. |
| Solver-friendly learned edits | [100 roots](../../experiments/paper1_solver_friendly_constructions_20261205/RESULTS.md) | Random equivalent edits improve 18 roots, learned 5; public next-frame baseline stronger on GL8. Neutral edits are valid opportunities, learned predictor not yet useful. |
| Learned elimination | [32 roots](../../experiments/paper1_learned_elimination_20261205/RESULTS.md) | Training improvement does not transfer vs structural greedy. |
| Hardware frontier | [Pareto](../../experiments/paper1_hardware_pareto_20261205/RESULTS.md), [steering](../../experiments/paper1_hardware_steering_20261205/RESULTS.md) | Raw top8 retains 46.67% mean frontier, but topology-aware KMS decisively beats AlphaCNOT candidates on line. Adaptive commute gains disappear with fresh route seeds. The downstream objective matters; current proposer cannot claim superiority. |
| Actual logic synthesis | [EPFL ABC](../../experiments/paper1_abc_logic_20261205/RESULTS.md) | 9/11 roots complete; 238/243 CEC verified, 5 timeout, 2 censored. Exact observed Pareto recall raw top8 62.96%, fixed three 31.48%. Bounded local pilot only; future execution Trillium. |

## Open questions, not manuscript promises
- Can exact learned proof/abstraction discovery yield substantially stronger bounds where cold table and query costs are counted?
- Can preparation be skipped, transported or reused across frames without changing the compiler objective?
- Can a learned construction policy discover genuinely topology-friendly inputs to an unchanged downstream compiler, outperforming strong topology-aware direct synthesis? Current neutral edit prediction and adaptive fixed-seed steering fail.
- Keep composition-aware unrestricted evaluation, placement-aware synthesis, cross-domain allocation and new bound families open. No universal theory, published-record improvement or generalized certification claim follows from these pilots.

Substantial training and scale experiments use Trillium allocations under the specified account where available; local work included source editing, small smoke tests, artifact checks, capped SAT audits and one bounded ABC pilot. User clarified subsequent substantive experiments must run on Trillium. Actual scheduler logs and compact result data live in the linked folders.

## Second-wave followups
- [Exact preparation optimization](../../experiments/paper1_shared_evidence_prep_20261205/RESULTS.md): Trillium jobs 3027698/3027704 complete. Packed rank-one updates preserve whole portfolio digest and exact outputs, reduce wall 1.90x/1.89x at128/256w. Cross-frame transition cache slower on every root; reuse only7.42%/3.99%. This is implementation improvement, not an evidence-sharing breakthrough.
- [Solver-feedback construction on held-out EPFL](../../experiments/paper1_compiler_constructive_20261205/STATUS.md): CPU job3027709 pending, six new circuits × two seeds × four matched arms; original job3027705 failed before pilot on compiler cache permission; retry changes cache path only.
- [Projection-guided construction](../../experiments/paper1_projection_construction_20261205/LAUNCH.md): CPU job3027713 pending, 96 held-out roots and matched classical controls. No local experiment execution or results claimed.

## Cross-paper handoff (ownership, not additional evidence)
- Trained recurrent attention and premise revision have been transferred to [Paper 2 handoff](../paper2_certified_recurrent_execution/HANDOFF_FROM_PAPER1_20261205.md). They are no longer Paper 1A evidence. Original artifact directories and commit provenance are immutable.
- [Coordinated departures](../../experiments/obstruction_guided_departure_20261205/RESULTS.md) is retained as a separate exploratory optimization artifact, not a Paper 1A claim or a routing-theory result.
- F32 and other JIT routing theory belong to Paper 1B; the historical checkpoint remains intact. See [routing map](PAPER_CONTAINER_ROUTING.md).

**Subsequent consolidation:** [Quantum integration (deduplicated bounds, witness and timing)](QUANTUM_INTEGRATION_1A.md) is the controlling shared numerical analysis; the discovery round is retained for own-run provenance. [Paper 1B](../paper1b_jit_qubit_routing/README.md) owns JIT routing.
