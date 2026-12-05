# Findings by frontier track

Generated from `findings.json` by `python3 scripts/project/frontier.py markdown`. Edit the registry, not this view.

**Originality audit:** [decision and shortlist](originality_audit_20261204/README.md). Historical dispositions below describe the original experiments, not current novelty.

## Retained originality candidates (6)

### F02 — 15+5D invariant-region certificate

**Originality:** Retain candidate. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Retained claim:** Exact post-training certificate for continuous terminal-RL NAND weights: arbitrary finite DAGs, bounded initialization and disturbances, 15+5D permanent correctness; automated census and native adder proofs extend this contribution.

**Historical disposition:** frozen_evidence (optimizer). One actual trained checkpoint permanently correct by 15+5D under stated bounded error.

**Limit:** Finite DAG semantics; not global contraction or universal noise mechanism.

[CERTIFICATE.md](../../research/experiments/noise_nand_timing_certificate/CERTIFICATE.md)

### F06 — Zero-gradient optimizer-induced forgetting

**Originality:** Retain narrowly, merge evidence from F07; no automatic optimizer relaunch. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Retained claim:** Selected causal witness: five literal zero-gradient Adam steps erase long extrapolation despite matched-norm random controls. Prior optimizer forgetting is established; prospective scale gate failed.

**Historical disposition:** active_gate (optimizer). Five Adam coast steps 98.23→25.03%; relative movement .453%; matched random perturbations ≥97.91%.

**Limit:** One small recurrent witness; scale and precision/decay controls required.

[FRAGILITY_RESEARCH_2026-11-30.md](../../research/FRAGILITY_RESEARCH_2026-11-30.md) · [README.md](../../research/experiments/fragility_weight_geometry/README.md)

### F29 — Complementary missing-control bound

**Originality:** RETAIN — narrow mathematical candidate, provisional priority. Strongest original candidate here.. [Audit](../../research/frontier/originality_audit_20261204/combinatorial.md)

**Retained claim:** Specific missing-control lower bound and complementarity to literal published BFJ: 924,180 additional exact GL5 optima.

**Historical disposition:** package (certificates). A missing-control lower bound certified 2,160 four-wire optima missed by our implementation of the published bound. Together they matched the exact distance on 15,844/20,160 maps. On six-wire repair the combination ran about 4× faster end to end than the cached published bound alone, with identical circuits on all 773 drafts.

**Limit:** The proof assumes unit-cost CNOTs, fixed wire labels, all-to-all connectivity and no ancillas. Timing is specific to these implementations and inputs.

[README.md](../../research/experiments/selection_safe_prune/README.md) · [SELECTION_CONSEQUENCES_2026-12-03.md](../../research/SELECTION_CONSEQUENCES_2026-12-03.md) · [RESULTS.md](../../research/experiments/alphabound_residual_20261205/RESULTS.md) · [RESULTS.md](../../research/experiments/alphabound_guard_20261205/RESULTS.md) · [RESULTS.md](../../research/experiments/alphabound_temporal_20261205/RESULTS.md) · [RESULTS.md](../../research/experiments/alphabound_papers_20261205/RESULTS.md) · [RESULTS.md](../../research/experiments/classical_refutations_20261205/RESULTS.md)

### F32 — Exact projected routing bound

**Originality:** RETAIN only theorem/boundary as narrow mathematical candidate. Archive 881× performance headline as domain application.. [Audit](../../research/frontier/originality_audit_20261204/combinatorial.md)

**Retained claim:** Only the universal just-in-time optimality theorem for at most four wires and explicit five-wire counterexample; the 881x projected-bound speedup is archived as established abstraction technique applied to routing.

**Historical disposition:** package (certificates). Ten-wire adder optimum21 swaps certified in810 expansions versus713309.

**Limit:** Fixed placement, topology and order; 28-wire bound loose.

[README.md](../../research/experiments/consequence_routing/README.md) · [RESULTS.md](../../research/experiments/alphabound_residual_20261205/RESULTS.md) · [RESULTS.md](../../research/experiments/alphabound_papers_20261205/RESULTS.md)

### F33 — Exact local obstructions in open constructions

**Originality:** RETAIN only strong code obstruction as narrow mathematical candidate. Archive generic barrier claim/other local experiments. No record.. [Audit](../../research/frontier/originality_audit_20261204/combinatorial.md)

**Retained claim:** Only the conditional protected-word obstruction for the specific 159-word binary code; no record improvement or new general barrier-crossing mechanism.

**Historical disposition:** frozen_evidence (certificates). Constant-weight code, sorting prefix and Sokoban deadlock exact local obstructions.

**Limit:** No record improvement; local not global impossibility.

[OPEN_PROBLEM_CONTRIBUTION_2026-12-03.md](../../research/OPEN_PROBLEM_CONTRIBUTION_2026-12-03.md) · [RESULTS.md](../../research/experiments/alphabound_residual_20261205/RESULTS.md) · [RESULTS.md](../../research/experiments/classical_refutations_20261205/RESULTS.md)

### F38 — Inherited optimizer momentum reproduces simultaneous tail acquisition and broad forgetting

**Originality:** RETAIN — narrowly distinctive candidate, not cleared. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Retained claim:** Selected authenticated replay: inherited optimizer momentum alone simultaneously unlocks eight greedy solutions and destroys established competence; not a novel general optimizer-forgetting phenomenon.

**Historical disposition:** active_gate (optimizer). Selected actual TAC high-LR signed pre-update13, both original trajectories authenticated bitwise. From same weights/moments, full signed and literal zero gradient immediately broad q92.28→79.93%; after 10 extra zero steps 61.34/63.56% broad and 9.89/10.10% rare vs frozen1.10%. Same seven rare roots cross q≥.9, same eight new greedy solutions. Clear first moment in signed arm retains91.95% broad but rare1.10%; matched random controls preserve broad, opposite improves broad and loses rare.

**Limit:** Selected witness, not prospective generalization or proof of low dimension; current negative term not necessary, earlier negative history causality unresolved. Clearing moments suppresses tail gains; no generic optimizer fix. F01 scale failure remains.

[RESULTS.md](../../research/experiments/frontier_tac_optimizer_replay_20261203/RESULTS.md) · [records.json](../../research/experiments/frontier_tac_optimizer_replay_20261203/results/records.json) · [root_trajectories.npz](../../research/experiments/frontier_tac_optimizer_replay_20261203/results/root_trajectories.npz)

## Archived findings (historical evidence) (43)

### F01 — 22-parameter NAND executor

**Originality:** Archive prior art; keep as F02 empirical supporting evidence. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (optimizer). Terminal reward on ≤8 leaves; frozen supplied large circuits execute exactly.

**Limit:** Supplied graph, not circuit design; noise/CE overlap.

[NOISE_SYSTEMATIC_STUDY_2026-11-30.md](../../research/NOISE_SYSTEMATIC_STUDY_2026-11-30.md) · [RESULTS.md](../../research/experiments/noise_capacity_comparison/RESULTS.md)

### F03 — Conditional independence in learned NAND

**Originality:** Archive prior art. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen (archive). Known zero child forces correct parent within two ticks; actual depth120 gate settles tick3.

**Limit:** No measured work saving; coarse halting only if future motivated.

[historical_arithmetic.md](../../research/experiments/original_method_council/historical_arithmetic.md)

### F04 — Five-bit to 256-bit addition

**Originality:** Archive prior art. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (optimizer). Selected competent checkpoint noisy continuation 99.04% expected at 256 bits; 192/192 exact.

**Limit:** Selected one base; wider ordinary controls weaker, extra inference work.

[NOISE_EXTRAPOLATION_RESULTS_2026-11-30.md](../../research/NOISE_EXTRAPOLATION_RESULTS_2026-11-30.md) · [RESULTS.md](../../research/experiments/noise_direct_long/RESULTS.md)

### F05 — Nonlinear operation extrapolation and limits

**Originality:** Archive prior art / supporting boundary. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen (archive). Minimax 49.47→97.90%, RPS71.93→98.05%, sets67.41→97.39%; 109-table study mixed.

**Limit:** Not universal or RL-exclusive.

[NOISE_SYSTEMATIC_STUDY_2026-11-30.md](../../research/NOISE_SYSTEMATIC_STUDY_2026-11-30.md) · [RESULTS.md](../../research/experiments/noise_composition_discovery/RESULTS.md)

### F07 — Invisible acquisition and loss

**Originality:** Archive standalone / merge as F06 support. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** active_gate (optimizer). One trajectory entered high-performance regime29 times, lost28.

**Limit:** Native checkpoint selection failed; heterogeneity; no generic detector.

[RESULTS.md](../../research/experiments/fragility_acquisition_optimizer/RESULTS.md) · [RESULTS.md](../../research/experiments/fragility_checkpoint_selector/RESULTS.md)

### F08 — Primitive competence vs reuse

**Originality:** Archive prior art. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** active_gate (latent). Qualified 19 checkpoint pairs: frozen61.10%, ordinary54.72%, noise78.00% irregular256.

**Limit:** Only qualified operations; not universal, noise not unique.

[RESULTS.md](../../research/experiments/noise_competent_fork/RESULTS.md)

### F09 — Backbone transport and specialization

**Originality:** Archive prior art / insufficient. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** active_gate (optimizer). Noise backbone + ordinary readout ~99.2%; ordinary specialization damages long execution.

**Limit:** Mixed-depth rescue costs extra active work; not proof of unique separation.

[FRAGILITY_RESEARCH_2026-11-30.md](../../research/FRAGILITY_RESEARCH_2026-11-30.md) · [RESULTS.md](../../research/experiments/fragility_readout_transfer/RESULTS.md)

### F10 — Certified learned address head

**Originality:** Archive as proof primitive. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (latent). Two terminal-CE models exact all1024² queries; certified margins .440216/.273153.

**Limit:** Selected head retrieval only, not native whole network or RL.

[RESULTS.md](../../research/experiments/moonshot_council_20261203/reuse_collision_pilot/RESULTS.md)

### F11 — External repeated squaring

**Originality:** Archive prior art / insufficient. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen (archive). 192/192 n1024 p256; 32/32 through 2^32 with own output refresh + external schedule.

**Limit:** Classical indexed composition cheaper; not native autonomous reasoning.

[RESULTS.md](../../research/experiments/moonshot_council_20261203/reuse_collision_pilot/RESULTS.md)

### F12 — Released looped model carry interface

**Originality:** Archive prior art. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** active_gate (latent). Kohli raw carry87/192, token and soft192/192; all2000 atomic operations exact.

**Limit:** Atoms trained; external schedule, no universal manifold claim.

[RESULTS.md](../../research/experiments/moonshot_council_20261203/reuse_llm_pilot/RESULTS.md) · [RESULTS.md](../../research/experiments/moonshot_council_20261203/reuse_llm_pilot/atomic_transfer/RESULTS.md)

### F13 — Wrong intermediate output, correct next query

**Originality:** Archive prior art / clue. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** active_gate (latent). Native trajectory contains wrong decoded destination but correct subsequent address; query/value roles fail differently.

**Limit:** Not evidence of parallel hypotheses or universal superposition.

[RESULTS.md](../../research/experiments/consequence_council_20261203/latent/RESULTS.md)

### F14 — Lawful random bracketing

**Originality:** Archive failed. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** culled (archive). Joint n64 L16 random39/64 vs left0/balanced12.

**Limit:** All n64 L64 fail; discrete carry stronger; no chooser gate.

[RESULTS.md](../../research/experiments/access_council_20261203/latent/RESULTS.md)

### F15 — Reciprocal task starvation

**Originality:** ARCHIVE — prior art. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen_evidence (tail). p2-only at same 6.03M p2 proposals succeeds128/128 vs mixed0; reciprocal starvation also observed.

**Limit:** Not a universal curriculum benefit.

[RESULTS.md](../../research/experiments/moonshot_council_20261203/reuse_rl_primitive/RESULTS.md) · [RESULTS.md](../../research/experiments/consequence_council_20261203/rl/RESULTS.md)

### F16 — Targeted output reset rescue

**Originality:** ARCHIVE — prior art. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** control_first (tail). Source partial head5904→8191/8192 addresses, reset all n4 128/128 n64 116/128; pristine and continuation fail.

**Limit:** Known partial resets, frozen core fails here, Connect4 negative.

[RESULTS.md](../../research/experiments/consequence_council_20261203/rl/RESULTS.md) · [RESULTS.md](../../research/experiments/consequence_council_20261203/transfer_rl/RESULTS.md)

### F17 — Frozen AlphaCNOT trunk rare action access

**Originality:** ARCHIVE — insufficient. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** control_first (tail). Root14637 q8.13e-18→.2661, output-only pass@128 .8318 vs T4 .4011.

**Limit:** Broad competence collapse; original symmetry frames dominate search.

[RESULTS.md](../../research/experiments/consequence_council_20261203/benchmark/reset/RESULTS.md)

### F18 — Access to success vs useful gradient

**Originality:** ARCHIVE — prior art. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** control_first (tail). Same first correct target update35; native IS norm4.26e-17 vs conditional GRPO .00567, 958 IS hits but no acquisition.

**Limit:** Distinct objectives, known MML and MAPO; native success-only already near matches. Same-hit anchored comparison missing.

[RESULTS.md](../../research/experiments/access_council_20261203/rl/RESULTS.md) · [RESULTS.md](../../research/experiments/access_council_20261203/importance_access/RESULTS.md)

### F19 — Actual AlphaCNOT failure-conditioned learning

**Originality:** ARCHIVE — failed competitive gate. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** control_first (tail). Rare heldout q .19313 vs T8 .13853; all-state .96275; root14603 second gate1.89e-25→.999957.

**Limit:** Strict retention gate narrowly missed; symmetry search dominates inference.

[RESULTS.md](../../research/experiments/access_council_20261203/cnot_failure/training/RESULTS.md) · [RESULTS.md](../../research/experiments/access_council_20261203/cnot_failure/RESULTS.md)

### F20 — Feasible permutation search and first success

**Originality:** ARCHIVE — prior art/insufficient. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen (archive). n8 legal first hit update1 vs full195/T4 445;81018 vs686579 verifier proposals; deterministic n6 stronger than stochastic.

**Limit:** 5.16B score terms, n64 poor; known constrained search.

[RESULTS.md](../../research/experiments/access_council_20261203/permutation_train/RESULTS.md) · [RESULTS.md](../../research/experiments/access_council_20261203/topk_first/RESULTS.md)

### F21 — Self-relabeled latent starts degrade true computation

**Originality:** ARCHIVE — failed. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** culled (archive). 14.18M vs7.51M positive outcomes, native n16 L4 4/64 vs57/64.

**Limit:** Direct matched longer training wins, incorrect pseudo semantics.

[RELABEL_RESULTS.md](../../research/experiments/consequence_council_20261203/latent/RELABEL_RESULTS.md)

### F22 — RRL alternative sharpening

**Originality:** ARCHIVE — insufficient. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen (archive). C3 strongest alternative26.33% vs C2 19.73%; both heldout277/467.

**Limit:** Tactic signatures not semantic variety; RTU broader mode coverage.

[RRL_SELECTIVE_SHARPENING_2026-11-26.md](../../research/RRL_SELECTIVE_SHARPENING_2026-11-26.md) · [CAPABILITY_RETENTION.md](../../research/CAPABILITY_RETENTION.md)

### F23 — Repeated rejected Lean proofs

**Originality:** ARCHIVE — prior art/insufficient. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** control_first (tail). Literal rejected repeats C0 .83%, C1 9.54%, C2 1.11%, C3 2.31%; unsolved C1 19.12%.

**Limit:** Retrospective pass@32 unchanged; no actual generation saving, no test blocks.

[RESULTS.md](../../research/experiments/access_council_20261203/proof_failure_access/RESULTS.md)

### F24 — Near miss recurrence and scaffold loss

**Originality:** ARCHIVE — insufficient. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen (archive). 1114 near misses,408 strict; exact correction rises while broader scaffold recurrence falls.

**Limit:** Finite support not erased mathematical capability.

[NEAR_MISS_TRACKING_2026-11-25.md](../../research/NEAR_MISS_TRACKING_2026-11-25.md)

### F25 — Useful invariant intervention

**Originality:** ARCHIVE — prior art. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen (archive). 27/128 linked nonzero successes vs bare/irrelevant0; all ablations reject.

**Limit:** Authored invariant, no autonomous discovery or learned transfer.

[REPAIRED_LIBRARY_RESULT_2026-11-19.md](../../research/REPAIRED_LIBRARY_RESULT_2026-11-19.md)

### F26 — Delayed random-start pinball breakthrough

**Originality:** ARCHIVE — prior art. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen (archive). User-reported external physical experiments 82.3% switch vs49.4% ordinary,10.1% random.

**Limit:** Separate project; no broad math transfer.

[STATE_EXPOSURE_RLVR_2026-11-26.md](../../research/STATE_EXPOSURE_RLVR_2026-11-26.md)

### F27 — Post-competence racetrack exposure

**Originality:** ARCHIVE — prior art/insufficient. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen (archive). Heldout75→93.75% with exposure, ordinary75%; three retain steering.

**Limit:** Other computational domains negative; four seeds.

[ALCHEMY_DISCOVERY_2026-11-27.md](../../research/ALCHEMY_DISCOVERY_2026-11-27.md)

### F28 — Compile before select

**Originality:** ARCHIVE — known principle / engineering application. No original general reasoning mechanism.. [Audit](../../research/frontier/originality_audit_20261204/combinatorial.md)

**Historical disposition:** package (portfolio). On 100 held-out eight-wire maps, compiling all eight drafts before selection averaged 18.26 gates at 17,982 logical model calls. Generating 50 drafts and compiling the raw winner averaged 18.31 gates at 111,379 calls. On 35 maps, even retaining all ties for raw shortest missed the best compiled draft in the tested portfolio.

**Limit:** Classical rewriting contributes to the result. Training on compiled cost failed to improve on the frozen portfolio.

[COMPUTATIONAL_CONSEQUENCES_2026-12-03.md](../../research/COMPUTATIONAL_CONSEQUENCES_2026-12-03.md) · [README.md](../../research/experiments/consequence_circuit/README.md) · [README.md](../../research/experiments/selection_training/README.md) · [README.md](../../research/experiments/selection_allocation/README.md)

### F30 — Local ingenuity vs global optimization

**Originality:** ARCHIVE — insufficient general consequence, valuable negative controls.. [Audit](../../research/frontier/originality_audit_20261204/combinatorial.md)

**Historical disposition:** package (portfolio). Learned local macros beat the matched classical residual solver on 439/448 cases, while the global scheduler lost to a stronger direct solver. In SAT, the 13 surprising winning starts solved 97/832 fresh continuations versus 131/832 for the raw favorites. In clustered TSP50, first-move racing beat shortest-first on 8/128 and lost on 13/128 at equal work.

**Limit:** A verified finishing trajectory can be worth keeping even when its starting state has little predictive value on replay. The SAT counts come from 13 selected formulas with 64 paired continuations each.

[RESULTS.md](../../research/experiments/moonshot_council_20261203/reuse_construction_pilot/RESULTS.md) · [SELECTION_TRANSFER_2026-12-03.md](../../research/SELECTION_TRANSFER_2026-12-03.md) · [README.md](../../research/experiments/selection_sat_transfer/README.md) · [README.md](../../research/experiments/selection_transfer_tours/README.md) · [README.md](../../research/experiments/selection_racing_tours/README.md)

### F31 — Optimizer precision and tied occurrence controls

**Originality:** Archive failed / correction. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** active_gate (optimizer). Ouro BF16 apparent finite Q loss disappears FP32; Kohli actual hard heldout losses under both objectives.

**Limit:** Not literal large-model zero-gradient coast confirmation; no tied sign reversal.

[LAUNCH_RESULTS.md](../../research/experiments/alphacnot_latent_council_20261203/LAUNCH_RESULTS.md)

### F34 — Larger circuit screening and backend selection

**Originality:** ARCHIVE — engineering and controls. Distinct follow-up constrained certificate is useful, but best-first admissible selection is not a new general algorithm.. [Audit](../../research/frontier/originality_audit_20261204/combinatorial.md)

**Historical disposition:** package (portfolio). Screening eight layouts on 108 public maps averaged 32.00 gates at 13,631 logical model steps versus 31.93 at 81,511. Certified pruning on three 64-wire maps reduced 3,294 steps to 1,087 and preserved all 24 compiled finalists. An AMD affine kernel beat the profiled classical XOR portfolio on 100/100 eight-wire maps at each of three batch sizes.

**Limit:** Only the eight-wire residual uses the frozen model. The certificate preserves the eight raw-shortest finalists under the specified tie rule. Native execution results depend on the CPU and bitsliced interface.

[SELECTION_TRANSFER_2026-12-03.md](../../research/SELECTION_TRANSFER_2026-12-03.md) · [SELECTION_CONSEQUENCES_2026-12-03.md](../../research/SELECTION_CONSEQUENCES_2026-12-03.md) · [README.md](../../research/experiments/selection_applications/README.md) · [README.md](../../research/experiments/selection_review/README.md) · [README.md](../../research/experiments/selection_gfni/README.md)

### F35 — Fixed-bank signed credit survives a locked retention-capped LR grid

**Originality:** ARCHIVE — superseded. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen_evidence (tail). Actual AlphaCNOT archive: 327,680 verified proposals, 15 offline replay arms, three locked LR points. Best eligible anchored signed rare q16.19% / all q96.80% versus anchored root-balanced RFT 8.55% / 96.51% and anchored positive-only 3.14% / 97.84%; signed rescues six q≥.9 held-out roots vs RFT. Preregistered finite-grid pass.

**Limit:** One archive and seed; higher-LR anchored positive-only and RFT obtain 22.59% and 23.90% rare q while narrowly missing retention by 0.34 and 0.61pp. Not a continuous Pareto result, on-policy experiment or proof of general RL superiority. Superseded as an advancement gate by F37; offline general superiority culled.

[RESULTS.md](../../research/experiments/frontier_tac1a_20261203/RESULTS.md) · [paired_roots.csv](../../research/experiments/frontier_tac1a_20261203/paired_roots.csv) · [diagnostics.json](../../research/experiments/frontier_tac1a_20261203/diagnostics.json)

### F36 — Authentic Kohli AdamW coast changes long predictions directionally, but scale gate fails

**Originality:** Archive failed / F06 control. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (optimizer). Four prospectively captured authentic FP32 checkpoints, 172 conditions and 96 structured matched perturbations. Short 139/140 invariant in all conditions. Actual 20-step long counts 97→93,97→88,83→81,97→105; opposite at pre48 97→83. Actual direction changes 15–37 predictions vs 0–2 under matched controls; momentum-only matches actual.

**Limit:** No actual direction reaches registered ≥10pp long loss, so 0/4 scale gate passes. Reused official holdout; no general optimizer pathology or curvature proof. Actual momentum can improve or harm; do not escalate optimizer intervention on these results.

[RESULTS.md](../../research/experiments/frontier_f01_g1a_20261203/RESULTS.md) · [summary.json](../../research/experiments/frontier_f01_g1a_20261203/summary.json)

### F37 — Full fixed-bank retention envelope culls robust offline signed superiority

**Originality:** ARCHIVE — failed. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** culled (tail). 30 anchored arms ×161 checkpoints on identical bank; 6 shared runs exact bitwise replay. Best observed signed/positive/RFT rare q at broad≥96.8%: 16.09/10.65/7.67%; at ≥97.5%: 6.10/5.50/4.65%. All six original hero roots also q≥.9 in positive and RFT LR1.

**Limit:** Both-floors ≥5pp gate fails; looser-floor local advantage remains, not universal tie. Reused test envelopes are retrospective maxima, not deployable selection. No conclusion about online failure-conditioned exploration.

[RESULTS.md](../../research/experiments/frontier_tac1b_20261203/RESULTS.md) · [observed_pareto.png](../../research/experiments/frontier_tac1b_20261203/observed_pareto.png) · [summary.json](../../research/experiments/frontier_tac1b_20261203/summary.json)

### F39 — Native competence boundary for repaired Ouro latent assay

**Originality:** Archive failed. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (latent). Whitespace-safe full-vocabulary decoding on fresh locked arithmetic and REPL fallback panels; all native accuracy <15%. Incomplete equality short prefix192/192 but full28/192; REPL short prefix188/192 but full4/192, 89/96 histories return unchanged intermediate across both suffixes.

**Limit:** Prompt continuation confound (unfinished REPL output), no qualified semantic/native causal swap, no drift inference. Retire this checkpoint/task combination; use pre-existing native competent model/task rather than another prompt lottery.

[RESULTS.md](../../research/experiments/frontier_l0_ouro_repaired_20261203/RESULTS.md) · [summary.json](../../research/experiments/frontier_l0_ouro_repaired_20261203/summary.json)

### F40 — Inherited coast acts through core; positive and negative moment components differ

**Originality:** ARCHIVE as subordinate evidence to F38 — not independent novelty. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen_evidence (optimizer). Actual signed pre13 zero-coast rare10.10/broad63.56%; core-only9.69/64.32, readout-only1.10/88.29. Norm-matched cleared m does not recreate rare gains or immediate collapse. Actual-history positive moment component10.01/82.90; negative1.10/63.08. Full training-gradient projection k32×1.5 gives9.28/89.08, > matched random, fails literal8/91 gate.

**Limit:** Algebraic first moment components along actual signed path, same actual preconditioner; not alternate histories. Selected reused checkpoint; saturated normalized gradients and finite basis. No causal dimension or general optimizer claim.

[RESULTS.md](../../research/experiments/frontier_tac_gradient_projection_20261203/RESULTS.md) · [records.json](../../research/experiments/frontier_tac_gradient_projection_20261203/results/records.json)

### F41 — Combined positive moment and retention projection preserve tail acquisition at selected checkpoint

**Originality:** ARCHIVE — failed prospective successor. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen_evidence (optimizer). 120 locked conditions, exact same training gradient basis. k32×1.5 rare11.7422899%, broad90.9986642%; frozen1.1016/92.2796, actual coast10.099/63.562, positive component10.010/82.902. Keeps all8 original newly greedy roots and adds2; broad greedy net−57 vs actual−6055. 512 unvisited-ID diagnostics retain89.78 vs frozen91.83.

**Limit:** Literal 8/91 gate FAIL by 0.0013358pp broad; no rounding or further selected tuning. All states reused aggregate universe, no independent checkpoint replication. Large partial separation remains; future fixed prospective recipe requires separate registration.

[RESULTS.md](../../research/experiments/frontier_tac_positive_projection_20261203/RESULTS.md) · [projection_frontier.png](../../research/experiments/frontier_tac_positive_projection_20261203/projection_frontier.png) · [records.json](../../research/experiments/frontier_tac_positive_projection_20261203/results/records.json)

### F42 — Disposable optimizer coast harvest loses competitive access gate

**Originality:** ARCHIVE — failed. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** culled (tail). Five prospective checkpoints,64 training roots,15,360 complete proposals/family; coast12 roots vs ordinary21, signed T8 26, symmetry34,kbest40; zero beyond rival union. Matched last-update extrapolation emits exactly same sampled actions on all18,432 paths incl selected witness; identical distill rare13.68/broad96.91 versus best eligible signed T4 17.34/96.49.

**Limit:** Matched complete proposals not matched neural/search work; kbest partial expansions charged. Equal paths under common uniforms, not proven equal weights or logits. Prior RISE and RLVR extrapolation overlap; no GPU/Lean advance.

[RESULTS.md](../../research/experiments/frontier_overcook_20261203/RESULTS.md) · [proposals.npz](../../research/experiments/frontier_overcook_20261203/results/proposals.npz) · [distill.json](../../research/experiments/frontier_overcook_20261203/results/distill.json)

### F43 — Native recurrent state role and commitment distinguish stable execution from reuse

**Originality:** Archive prior art / insufficient. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (latent). Released Kohli 28.52M, short native142/144. Early PAD swap corrected by context. Late loop8 different answer PAD donor92/94 persists; standalone prefix PAD midpoint retained144/144 both suffixes. Early whole causal prefix block differing donor90/94, same semantic93/94 factual, random0/94 donor. Late prefix change ignored; rewinding only PAD to own loop2 at loop8 gives0/144 factual and0/94 donor, norm matched same; random139/144 factual.

**Limit:** Whole block retains token history, not compressed state proof. Long 8+8 native126/144 unqualified; only1 genuine wrong-prefix dual-suffix event. Selective-stability deficiency gate FAIL; simple rewind FAIL, no equivalence training. Age-specific contextual incompatibility, not general architectural impossibility.

[RESULTS.md](../../research/experiments/frontier_kohli_native_stability_20261203/RESULTS.md) · [prefix_block_summary.json](../../research/experiments/frontier_kohli_native_stability_20261203/prefix_block_summary.json) · [reopen_summary.json](../../research/experiments/frontier_kohli_native_stability_20261203/reopen_summary.json)

### F44 — Retrospective Kohli directional portfolio adds complementary correct outputs

**Originality:** Archive insufficient. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (optimizer). No new inference: from F36 archived four FP32 checkpoints, original union at any exit1–16 is119/140 long roots; original+actual coast122, opposite124, both126, all matched random119. At fixed exit16 original116, both124, random116.

**Limit:** Retrospective oracle union; 36 directional+original model passes versus4 original, no inference efficiency or independent generalization. Stronger competitive coast harvest gate F42 failed.

[PORTFOLIO_DIAGNOSTIC.md](../../research/experiments/frontier_f01_g1a_20261203/PORTFOLIO_DIAGNOSTIC.md) · [portfolio_diagnostic.json](../../research/experiments/frontier_f01_g1a_20261203/portfolio_diagnostic.json)

### F45 — Fixed capability-projection recipe fails prospective checkpoint gate

**Originality:** ARCHIVE — failed. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** frozen_evidence (optimizer). Eight fixed LR1/LR3 checkpoints,7 rank-qualified,5 competent; zero competent passes. Broad scores exclude373–1327 anchor closure IDs. Competent LR3 pre5 combined rare6.56/nonanchor96.04 vs frozen.845/97.94, five new greedy; degraded pre15 combined14.30/77.80 vs frozen2.83/75.88, positive alone10.00/74.24; pre25 rivals dominate.

**Limit:** Formal cross-LR gate FAIL. Scored IDs disjoint from anchor closure but strict descendant-disjoint subset empty; reused universe. Useful interference suppression witnesses, not universally effective projection or causal algorithm identification.

[RESULTS.md](../../research/experiments/frontier_tac_projection_validation_20261203/RESULTS.md)

### F46 — Online asymmetric moment variants fail retention/acquisition gate

**Originality:** ARCHIVE — failed. [Audit](../../research/frontier/originality_audit_20261204/tail.md)

**Historical disposition:** culled (optimizer). Six online variants×2 paired seeds,3.93M verified proposals. Signed rare19.31/22.48 broad96.28/96.09; first-only rare23.55/23.51 broad93.50/94.91; dual12.21/17.91,95.15/95.63. No eligible final. Independent dual EMA finds same exclusive training root13609 route [5,11,2,10,8,3] in both seeds, not controls.

**Limit:** Strict original historical bitwise assertion failed in two action slots of one invalid failed proposal; admitted paths/rewards exact and final q deviations <2.1e-7. Actual-run recovery bitwise exact. Online histories differ; not proof of universal cancellation or benefit. Cull particular asymmetric optimizer, no GPU scale.

[RESULTS.md](../../research/experiments/frontier_online_dualmoment_20261203/RESULTS.md) · [summary.json](../../research/experiments/frontier_online_dualmoment_20261203/summary.json)

### F47 — Age compatibility and frozen mean alignment restore much latent chaining

**Originality:** Archive insufficient / prior overlap. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (latent). Kohli same-age prefix donor90/94 vs late→early0/94 changed and1/94 equivalent retained. Full all-slot rewind restores exact native loop10; prefix attention still56% late, norms keep growing. Training-only single handoff 8+8 raw7/144, shift98, align130, align+own argnorm142=hard/soft. Fresh 3×8/4×8 decoder-free unnormalized alignment74/80,66/80; fixed global norm66/80,68/80; raw all-stage0, hard/soft80/80 both, direct native0/80,2/80.

**Limit:** Single handoff argnorm uses own decoded scalar; fresh fixed offset decoder-free but within5pp hard/soft gate fails. Center-only similar to aligned constant norm; not a proven clock vector. External embedding interface, not native recurrence or general reentry proof. Subsequent fresh native cross-age mean correction partially restores transfer (changed67/96 vs raw1/96; equivalent66/96 vs raw3/96), but fails near-native reliability gate. No common-mode universal law.

[RESULTS.md](../../research/experiments/frontier_kohli_phase_20261203/RESULTS.md) · [multistage_result.json](../../research/experiments/frontier_kohli_phase_20261203/multistage_result.json) · [RESULTS.md](../../research/experiments/frontier_kohli_common_mode_20261203/RESULTS.md)

### F48 — Qualified pretrained Ouro transports late prefill premise edits

**Originality:** Archive failed / positive control. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (latent). Official-format BBH Boolean native original and edited22/24 each. Eight changed pairs both native correct: early loop1 and late loop3 native causal question-block donor8/8 correct edited, random/no-op0/8. Unchanged12/12 all arms; late all changed11/12 vs early10/12.

**Limit:** Native prefill before answer generation, subsequent AR computation and mixed cache may recompute. Refutes broad late-prefill edit deficit, not completed-answer latch specifically. No universal claim or architecture training.

[RESULTS.md](../../research/experiments/frontier_ouro_official_edit_20261203/RESULTS.md) · [result.json](../../research/experiments/frontier_ouro_official_edit_20261203/result.json)

### F49 — Native recurrent recall supports fast premise revision with isolated hysteresis

**Originality:** Archive insufficient / preserve boundary witness. [Audit](../../research/frontier/originality_audit_20261204/neural.md)

**Historical disposition:** frozen_evidence (latent). Public Deep Thinking and paired width64 prefix parity models;191/192 settled edit cases recover, all unchanged prefix bits exact at all ticks. Progressive512 late flip median24 vs153 restart loops, ordinary59.5 vs450, public128 late9 vs48. Exceptional progressive128 root2876 flip index64: early age16 persistent22 ticks, reset38, settled ages64/128 keep all64 changed bits wrong across129 ticks with prefix exact.

**Limit:** Known recall architecture accepts updated input each loop; not same task/interface as Kohli. 2 failures on one root, no prevalence claim. Large nonreentry gate fails, counterexample to universal latch; genuine input-dependent hysteresis remains. No training. Subsequent fixed training-only role/age corrections leave root2876 stale across all129 ticks at both late ages; every arm ties settled191/192. Same-age hidden donor transport is unqualified under native input recall. Close calibration hypothesis.

[RESULTS.md](../../research/experiments/frontier_dt_premise_change_20261203/RESULTS.md) · [RESULTS.md](../../research/experiments/frontier_dt_role_age_mean_20261203/RESULTS.md)

