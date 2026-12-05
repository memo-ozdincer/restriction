# Artifact index — historical checkpoint v1

For the active organization across Papers 1A and 1B, including quantum/AlphaBound additions, use [master inventory](../PAPER_1_ARTIFACTS.md) and [1A evidence ledger](EVIDENCE_LEDGER.md).

All claims are scoped to [SCOPE_LOCK.md](SCOPE_LOCK.md). Original source and verification paths are retained below; large externally recovered weights and raw archives are not implicitly published by this index.

| Manuscript component | Source / protocol |
|---|---|
| Locked GL8 and wider screening | [selected evidence §§1–2](SELECTED_EVIDENCE.md), [GL8](../../experiments/consequence_circuit/README.md), [wider](../../experiments/selection_scale/README.md) |
| Classical parity | [public parity protocol and result](../../experiments/paper1_compiler_parity_20261203/RESULTS.md) |
| Order statistics and counterexample | [theory](analysis/THEORY.md), [analysis](analysis/RESULTS.md) |
| Prospective scheduling and Fig. allocation | [shared-host](../../experiments/paper1_prospective_scheduling_20261203/RESULTS.md), [isolated](../../experiments/paper1_prospective_scheduling_isolated_20261203/RESULTS.md) |
| Missing-control proof and GL4/5 census | [GL4](../../experiments/selection_safe_prune/README.md), [GL5](../../experiments/paper1_gl5_bounds_20261203/RESULTS.md), [reversal](../../experiments/selection_safe_prune/REVERSAL.md) |
| Finished shortlist proof and Fig. pruning | [theorem](../../experiments/paper1_postcompile_prune_20261203/THEOREM.md), [results](../../experiments/paper1_postcompile_prune_20261203/RESULTS.md) |
| Negative controls | [selected evidence §5](SELECTED_EVIDENCE.md), [portfolio objective](../../experiments/paper1_portfolio_objective_20261203/RESULTS.md) |
| Scientific scope/related literature | [source audit](SOURCE_AUDIT.md) |

The linked run directories contain the pinned inputs, commands, verification and provenance records where tracked. Consult their recovery inventories before reproducing; local-only checkpoint and raw-candidate files are not guaranteed publicly retrievable. Dependencies and licenses are inherited from the respective upstream packages, not relicensed in this manuscript. Full public artifact release and venue-specific metadata remain separate editorial work.

The [AlphaBound writer handoff](ALPHABOUND_HANDOFF.md) maps the later CNOT bounds, JIT routing results and classical priority corrections to pinned proofs, raw runs, and replay instructions.
