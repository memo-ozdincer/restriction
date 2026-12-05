# Checkpoint v1 → moonshot discovery round (2026-12-05)
The original checkpoint tag and manuscript scope remain unchanged. This is exploratory evidence, not an expanded manuscript or an assertion of novelty. The five user-requested probes were pursued in parallel, with separate research questions and controls; no entire direction is culled by one failed realization.

## Confirmed observations
| Thread | Observation | Boundary / consequence |
|---|---|---|
| Exact circuit bounds | [Mathematical discovery artifacts](../../experiments/paper1_obligation_discovery_20261205/) | See standalone report for proof scope, census, search and construction costs. |
| Shared mathematical evidence | [Archived oracle](../../experiments/paper1_shared_evidence_20261205/RESULTS.md) and [100-root scale](../../experiments/paper1_shared_evidence_scale_20261205/RESULTS.md) | Small archive oracle 14% proxy improvement vs outer; at 256 wires shared frequency saves 38% additive cost proxy, oracle 2.70x vs outer. |
| Actual runtime | [16 fresh roots](../../experiments/paper1_shared_evidence_live_20261205/RESULTS.md) | Exact top1 sequence 16/16; 256w 95% wall is preparation. Shared query work falls but wall 7.743s vs 7.588s outer. New bottleneck: producing evidence, not selecting it. |
| Solver-friendly learned edits | [100 roots](../../experiments/paper1_solver_friendly_constructions_20261205/RESULTS.md) | Random equivalent edits improve 18 roots, learned 5; public next-frame baseline stronger on GL8. Neutral edits are valid opportunities, learned predictor not yet useful. |
| Learned elimination | [32 roots](../../experiments/paper1_learned_elimination_20261205/RESULTS.md) | Training improvement does not transfer vs structural greedy. |
| Hardware frontier | [Pareto](../../experiments/paper1_hardware_pareto_20261205/RESULTS.md), [steering](../../experiments/paper1_hardware_steering_20261205/RESULTS.md) | Raw top8 retains 46.67% mean frontier, but topology-aware KMS decisively beats AlphaCNOT candidates on line. Adaptive commute gains disappear with fresh route seeds. The downstream objective matters; current proposer cannot claim superiority. |
| Coordinated departures | [Exact witness audits](../../experiments/obstruction_guided_departure_20261205/RESULTS.md) | Pair obligations sharply reduce repair calls at n19 but not wall; n25 single blockers improve 11/24 vs 2/24 random, matched time. Local obstructions provide signal but do not yet yield 10x or a new record. |
| Native latent repair | [Stuck reset](../../experiments/paper2_stuck_local_reset_20261205/RESULTS.md) | Seven-site reset resolves historical surgical failure. On fresh qualified edits 213/216→216/216; one unnecessary trigger causes 3 transient prefix errors. Late 512-width revision 23 vs 156 cold ticks, not wall. Real-model 3–10x salvage unestablished; separate existing [GAR recombination](../../experiments/track_i_gar_recombination_20261204/RESULTS.md) has a rare oracle-selected success, not a deployable method. |
| Trained attention certificates | [H100 training, exact proof and CEGAR](../../experiments/paper2_progressive_transformer_20261205/RESULTS.md) | 633 parameters, exact native all-zero arbitrary length with first reset only after max(104,L+40); distinct permanently wrong 011-prefix theorem; general mixed input unresolved. CEGAR fails tested settings. Longer structured stress overturns H16 reset-progressive finite gate. |

## Open questions, not manuscript promises
- Can exact learned proof/abstraction discovery yield substantially stronger bounds where cold table and query costs are counted?
- Can preparation be skipped, transported or reused across frames without changing the compiler objective?
- Can a learned construction policy discover genuinely topology-friendly inputs to an unchanged downstream compiler, outperforming strong topology-aware direct synthesis? Current neutral edit prediction and adaptive fixed-seed steering fail.
- Can blocking structures guide multi-element coordinated departures cheaply enough for real wall improvement on established hard instances?
- Can native computation be repaired using an observable trigger rather than a verifier-selected or retrospectively chosen state? Can the proof abstractions cover nonzero arbitrary words?
- Keep composition-aware unrestricted evaluation, placement-aware synthesis, cross-domain allocation and new bound families open. No universal theory, published-record improvement or generalized certification claim follows from these pilots.

Substantial training and scale experiments use Trillium allocations under the specified account where available; local work limited to source editing, small smoke tests, artifact checks and analysis. Actual scheduler logs and compact result data live in the linked folders.
