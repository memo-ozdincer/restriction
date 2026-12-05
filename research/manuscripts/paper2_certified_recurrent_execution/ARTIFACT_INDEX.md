# Reproducibility index — frozen Paper 2 manuscript

Original source directories, registrations and checkpoint identities are preserved. Numerical proposal trajectories are not proof premises; the serialized exact certificate endpoints are.

| Manuscript section | Evidence / reproduction |
|---|---|
| NAND 15+5D | [Theorem, checker and arithmetic assumptions](../../experiments/noise_nand_timing_certificate/CERTIFICATE.md); [certificate endpoints](../../experiments/noise_nand_timing_certificate/certificate.json) |
| NAND automatic certification census | [Results and complete panel](../../experiments/paper2_automated_certification_20261203/RESULTS.md); [source checker](../../experiments/paper2_automated_certification_20261203/synthesize.py); [capacity archive restoration](../../experiments/noise_capacity_comparison/ARCHIVES.md) |
| Adder training and finite evaluation | [Paired frozen results](../../experiments/noise_addition_selected/RESULTS.md); [first native proof and counterexamples](../../experiments/paper2_automated_certification_20261203/adder_entry_diagnostic/RESULTS.md) |
| Homogeneous wave, wrong invariant regions and Figure 2 | [Exact theorem and replay](../../experiments/paper2_native_transient_induction_20261203/RESULTS.md) |
| Mixed bounded carry propagation | [Proof, exact verifier and replay](../../experiments/paper2_relational_trace_20261203/RESULTS.md); [artifact SHA256 manifest](../../experiments/paper2_relational_trace_20261203/SHA256SUMS) |
| Hybrid proof obstruction | [Exact native switching witnesses and failed numerical screens](../../experiments/paper2_hybrid_wave_20261203/RESULTS.md) |
| Progressive benchmark and Figure 3 | [Matched active-work comparison](../../experiments/paper2_deep_thinking_w2_20261203/RESULTS.md); [released-model frozen control](../../experiments/paper2_deep_thinking_w2_20261203/frozen_recovery/RESULTS.md) |
| Deep Thinking finite native entry | [Four input exact proof](../../experiments/paper2_progressive_native_invariants_20261203/RESULTS.md) |
| Deep Thinking arbitrary-length conditional and native tie | [Exact results and scripts](../../experiments/paper2_dt_window_20261203/RESULTS.md); [source hashes](../../experiments/paper2_dt_window_20261203/SHA256SUMS); [raw traces and bounds](../../experiments/paper2_dt_window_20261203/) |
| Final attention bridge | [Registered proof sprint](../../experiments/paper2_looped_transformer_cert_20261203/PLAN.md); [outcome and exact replay](../../experiments/paper2_looped_transformer_cert_20261203/RESULTS.md); [serialized verifier outcomes](../../experiments/paper2_looped_transformer_cert_20261203/replay.json) |
| Training-negative boundaries | [Operation census](../../experiments/noise_finite_operation_tables/RESULTS.md); [negative control summary](../../experiments/noise_supervised_negative_controls/RESULTS.md) |
| Prior art and exact claim audit | [Source audit](SOURCE_AUDIT.md); [positioning](analysis/POSITIONING.md) |

Figures are copied byte-for-byte from their already tracked source PDFs, except the Deep Thinking geometry figure, which is reproduced with `python3 figures/make_geometry.py` from archived JSON (Matplotlib and NumPy, no model calls). Use originals' source scripts for the three archived diagrams. The trained width64 Deep Thinking dyadic weights are in the compact window-certificate artifact; bulk model archives for earlier studies may remain in prior release or scratch inventories. The links document what is required and where it lives, not a promise that all bulk files have been uploaded. Upstream software and datasets retain their respective licenses. 

## Targeted 2026-12-05 proof sprint

| Result | Reproducible artifacts |
|---|---|
| Exact nested coarse/fine certificate separation | [definition, proof, independent replay and endpoints](../../experiments/paper2_abstraction_separation_20261205/RESULTS.md) |
| Genuine permanent native adder error and semantic-equivalent edit | [full exact proof and replay, numerical geometry controls](../../experiments/paper2_adder_geometry_20261205/RESULTS.md) |
| OOD and arbitrary-width periodic learned continuous attention, nonconvergent native computation | [full exact proofs, trained weights, serialized replay and phase audit](../../experiments/paper2_attention_upgrade_20261205/RESULTS.md) |
| Proof-directed scheduling | [schedule theorem, actual work and corrected timing control](../../experiments/paper2_certified_scheduling_20261205/RESULTS.md) |
| Deep Thinking moving-front sprint | [exact directional lower bound, finite native entry and proof artifacts](../../experiments/paper2_dt_front_20261205/RESULTS.md) |

All experiment directories contain source identities, exact proof objects, checker scripts, negatives, and SHA256 manifests. Use the reproduction commands in their result files. The public repository file index is available at https://github.com/memo-ozdincer/restriction/tree/work/coding-state-exposure/research/manuscripts/paper2_certified_recurrent_execution.

## Paper 1 handoff, retained under Paper 2 ownership

[Handoff](HANDOFF_FROM_PAPER1_20261205.md) maps the original commits and exact proof/checker objects. [Progressive learned attention](../../experiments/paper2_progressive_transformer_20261205/RESULTS.md) supplies both the native arbitrary-length reset-zero theorem and separate permanent-wrong 011 prefix theorem, plus negative CEGAR controls. [Native selective local reset](../../experiments/paper2_stuck_local_reset_20261205/RESULTS.md) supplies selected, historical and fresh prospective raw trajectories and fixed-trigger outcomes. Both SHA256 manifests pass. Existing files and authorship provenance preserved, no duplicated experiments or new compute. Manuscript integration deferred to next deliberate revision; current PDF remains its prior snapshot.

## Portfolio F12/F13 handoff

[Portfolio Paper 2 handoff](../../handoffs/portfolio_20261205/PAPER_2.md) links [native wrong-readout recovery](../../experiments/consequence_council_20261203/latent/RESULTS.md), [external latent reuse](../../experiments/moonshot_council_20261203/reuse_llm_pilot/RESULTS.md), [atomic competence](../../experiments/moonshot_council_20261203/reuse_llm_pilot/atomic_transfer/RESULTS.md) and [native cross-age control](../../experiments/frontier_kohli_native_stability_20261203/RESULTS.md). Complementary empirical evidence, not a new formal certificate or a fresh experiment. Use original traces and interface qualifications.
