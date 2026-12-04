# Tier 1C — Tail-capability acquisition and retention

**Active execution override:** [December 3 pre-launch revision](panel_20261203/REVISION.md) supersedes earlier proposed thresholds and sequencing below. Historical evidence is unchanged.

**Status: ACTIVE, CONTROL-FIRST.** This is a potentially valuable RLVR frontier, not a validated new learning primitive. It owns findings 15–19 and 23 from the 30-finding synthesis; findings 16–17 also inform the optimizer/readout and latent-interface tracks. The frozen Lean benchmark and original RRL/RTU implementation remain controlled historical evidence. No training was launched as part of this triage.

## North-star question

Can a model convert a verified but genuinely inaccessible successful behavior into **unassisted held-out capability**, without suppressing previously competent behaviors, better than ordinary successful-example learning and established replay/exploration methods at the same physical cost?

Separate four phenomena throughout:

1. **Discovery/access:** does the native policy ever generate the complete verified success? Distinguish absolute success mass, likelihood rank, first-hit probability and distinct successful trajectories.
2. **Acquisition:** do actual update rules increase native success on fresh problems? A correct sample alone is not evidence of learning.
3. **Retention:** does the old policy's broad competence survive? Track native pass@1 and pass@k, not only a targeted hard panel.
4. **Reuse:** does acquired computation transfer to wider/deeper tasks? A small-domain success is not general mathematical or algorithmic competence.

The preferred first experiment is a **fixed verified-hit, matched-update control**, not another sampler or toy scale sweep. Only after an update rule survives that control should it be deployed online on formal mathematics.

## What we actually know

| Finding | Strongest controlled result | Critical boundary |
|---|---|---|
| 15 — Competing task blocks acquisition | Removing p1 updates while holding the same p2 stream and 6,033,408 proposals fixed changes successful p2 proposals 124,053→5,686,523 and native p2 cycles 0/128→128/128. | One source/branch; reciprocal starvation occurs. Not evidence that easy tasks universally cause interference. [Original report](../experiments/moonshot_council_20261203/reuse_rl_primitive/RESULTS.md). |
| 16 — Interface restart | From failed p1-mastered/p2-starved seed43, reset output then train all gives n4 p2 128/128 and n64 cycles 116/128; matched continuation, pristine and frozen-core conditions remain zero. Retained partial head addresses 5,904/8,192→8,191/8,192. Fresh policy found more early nonidentity correct samples (117 vs 53) and nevertheless failed. | Opposite staged source fails recovery; freezing the core cannot explain the pointer rescue on its own. Not proof of universal reusable stored skill. [Exact chronology](../experiments/consequence_council_20261203/rl/RESULTS.md). |
| 17 — Frozen-core access on actual AlphaCNOT | Retraining only 3,084 output parameters gives held-out native pass@128 .8318 vs temperature-continuation envelope .4011; process wall 5.61 vs 74.59s. Root14637 exact-six-gate mass ~8.13e−18→.2661, first action ~1.29e−19→.509. | Native coordinate access, not superior search: original random legal frames pass@4 .9962, all-state competence drops .9844→.2356. No matched frozen-trunk temperature training comparator. [Released model test](../experiments/consequence_council_20261203/benchmark/reset/RESULTS.md). |
| 18 — Same verified target, radically different learning signal | At update35 both conditional samplers find target [0,2,5,3,4,1], exactly one nonidentity p2 success; IS norm 4.257e−17 vs conditional GRPO .0056699. Unbiased estimator sees 958 successes and never learns native p2 cycles, conditional GRPO n6 all128/128. | Not identical logits or optimizer trajectory, and estimators optimize different objectives. This is an illustration of absolute native gradient scale, not proof that conditional GRPO beats ordinary verified-hit learning. [Raw and exact gradient audit](../experiments/access_council_20261203/rl/RESULTS.md). |
| 19 — Actual released solver transfer | Failure-conditioned native-score training: rare held-out q .19313 vs T8 .13853, native greedy exact 18 vs13/91; all-state .96275 vs T8 .97337, original .98436. Strong raw witness root14603: second action T8 probability 1.89e−25→.999957, exact six-gate native trajectory. | Registered retention limit breached by .161 percentage points; no scale passed. Original algebraic-frame inference still wins. Same fixed proposals but fewer valid hard samples (77,844 vs T8 146,900), all invalid charged and never put in exclusion trie. [Training and full raw verification](../experiments/access_council_20261203/cnot_failure/training/RESULTS.md). |
| 23 — Real Lean concentration | C0 .83%, C1 ordinary GRPO 9.54%, C2 RTU 1.11%, C3 RRL 2.31% already-verified literal rejected repeats. C1 unsolved128 roots 19.12%; raw accepted draw118→55 retained. | Retrospective filtering does not reduce already-generated tokens and produces essentially no confirmed aggregate pass@32 improvement. C1 optimizer differs from C2/C3; do not interpret all differences causally. Only exact extracted proof bodies, not complete generation token paths. [Matched 467-root audit](../experiments/access_council_20261203/proof_failure_access/RESULTS.md). |

### Raw witnesses worth carrying, not polishing

- **Pointer acquisition:** same-update first successful event, same target, different estimator weighting; original native success mass is astronomically low. Preserve the actual [frozen witness](../experiments/access_council_20261203/rl/raw_witness.json), [independent mass arrays](../experiments/access_council_20261203/importance_access/raw.npz) and optimizer histories. The target identity is a retrospective diagnostic, never a training oracle.
- **AlphaCNOT delayed bottleneck:** actual held-out state sequence 14603→6723→2041→438→64→6→0 and action IDs [0,5,11,9,7,5]. The *second* gate was suppressed, not merely a rare opening move. [Exact posthoc trajectories](../experiments/access_council_20261203/cnot_failure/training/posthoc.json).
- **Lean lost support:** numbertheory_notequiv2i2jasqbsqdiv8 has 61 repeated C1 failures and no C1 success in128; C0, C2, C3 first accepted at draws48,76,13 respectively. The most repeated C1 body specializes h 2 4 and h 2 6 then tauto; correct C3 variant specializes h 2 4, h 2 0, h 4 0 then omega. This is one concrete example, not proof of wholesale capability loss. [Matched raw witnesses](../experiments/access_council_20261203/proof_failure_access/cross.json).
- **Negative control:** Connect4 repeated failure98.15%, yet uniform legal exploration 286/296 first wins vs failure-only280/296 at64 proposals. Literal repetition alone is not enough to identify a valuable intervention. [Actual game gate](../experiments/access_council_20261203/connect4_failure/RESULTS.md).

## Critical correction to the supplied strategic memo

The proposed “missing RFT control” is **partially completed**, not absent. The pointer deployability test actually included *success-only native maximum likelihood* on self-generated verified samples, alongside native GRPO without conditional-normalizer derivative. Same frozen source, roots/uniforms, 2,048,000 physical proposals per arm:

| Arm | n6 cycle/random/changed pair /128 | n16 /128 | n64 /128 |
|---|---|---|---|
| Conditional-score GRPO | 128/128/128 | 123/123/123 | 50/44/26 |
| Conditional sampler + native-score GRPO | 127/128/127 | 121/122/119 | 29/27/24 |
| Conditional sampler + native success-only ML | 127/128/127 | 120/123/121 | 25/25/17 |
| Targeted output reset + ordinary learning | 128/128/128 | 127/128/125 | 110/103/107 |

All preserve p1 on this panel. Thus success-only learning already recovers the small primitive; exact conditional score is **not necessary**. The existing success-only arm pools hits over physical proposals, weighting roots by success frequency. It is not a replay of the identical successful trajectories on an identical weight path and not KL-anchored. **Exact hit-matched, anchored RFT vs GRPO vs clipped off-policy learning remains missing, particularly on AlphaCNOT and Lean.** That narrower question is the Tier-1 gate.

The unbiased IS result is not an unexpected numerical pathology: for native p(a), deterministic reward R and excluded failures F, Z=p(Fᶜ), q_F=p/Z on the allowed set, let g=R(a)∇log p(a) and G=Zg. Then
$$
E_{q_F}[Z R(a)\nabla\log p(a)] = \nabla E_p R,qquad
E_{q_F}[GG^T]=Z E_p[gg^T].
$$
It reduces the second moment but does **not** enlarge the native expected gradient. If successes have original mass near zero, the true expected-return gradient is tiny. The same first-hit success has native distribution p(a|R=1), irrespective of excluded failures; its native log-likelihood score is a sample for the *log-success mass* derivative, conditional on finding a hit. Bounded discovery omits unfound roots, so it is not overall equal-root MML. See [complete derivation/verified masses](../experiments/access_council_20261203/importance_access/RESULTS.md).

Do not describe the 10¹⁴ ratio as 10¹⁴ times more information, or claim the two samples were identically weighted comparable gradients. The useful observation is acquisition after different weighting; now isolate whether the negative part of RL updates actually matters beyond self-generated positive likelihood.

## Culls and boundaries (do not rerun)

- Failure-only first-success and ordinary unique sampling have exactly the same law until the first hit. Once a hit exists, failure-only is a mixture of unseen unique exploration and known-success replay, with mixing weight determined by native probability mass. [Harsh critique and algebra](../experiments/access_council_20261203/CRITIQUE.md).
- Stop-first saves verifier calls but not proportional neural forwards. Stochastic228,489 vs T4 879,149; deterministic descending-likelihood search134,666 with comparable n6 competence. [K-best control](../experiments/access_council_20261203/topk_first/RESULTS.md). No stochastic uniqueness or end-to-end speed claim.
- Legal-output grammar is a stronger n8 constraint: 81,018 proposals vs unrestricted k-best686,579, first useful update1 vs195, n8 native127/127/128 vs123/125/126, but factorial scoring work5.16B terms and weak n64 transfer. [Feasible-output control](../experiments/access_council_20261203/permutation_train/RESULTS.md). Preserve as problem-specific engineering/diagnostic; freeze further toy scale.
- Frozen AlphaCNOT failed-output sampling improves native search (at128, path86/91, terminal-state89/91 vs T8 38/91), but cheap legal frame symmetry dominates. End-state equivalence is stronger than path equality; it is not a general tractable proof-language equivalence. [Frozen audit](../experiments/access_council_20261203/cnot_failure/RESULTS.md).
- Do not resurrect standalone RRL/RTU tuning, authored invariant scaffolds or generic random starts to manufacture positive outcomes. RRL supports selective sharpening but C2/C3 heldout pass128 remains277/467; exact tactic signatures are not semantic diversity. See [selective sharpening](../RRL_SELECTIVE_SHARPENING_2026-11-26.md), [paired heldout](../CAPABILITY_RETENTION.md) and [near-miss audit](../NEAR_MISS_TRACKING_2026-11-25.md).

### Prior-art vetoes

Primary sources are already recorded and inspected in the [prior-art critique](../experiments/access_council_20261203/CRITIQUE.md). Do not rebrand them:

- MAPO (Liang et al., NeurIPS 2018): systematic unexplored paths plus successful memory/replay and mass clipping; strong required comparator when proposing a new explorer.
- UniqueRandomizer (Shi et al., ICML 2020), stochastic beams / Gumbel top-k: exact incremental sampling without replacement.
- Guu et al. (ACL 2017) MML: success-normalized gradient; PQT and ReST-EM: verified-self-sample likelihood.
- Primacy Bias (Nikishin et al., ICML 2022): final-layer/network resets.
- Existing experience replay in RLVR and decoupled exploration/distillation already overlap the excavator concept.

The surviving research question is whether a new *combination with a real retention or acquisition consequence* beats these controls. No priority/novelty claim on sampling arithmetic, reset, success conditioning, or negative proof caching alone.

## Next execution gates (proposed, not run)

### TAC-1 — Freeze the hits; compare update rules

**Priority first.** Use the existing actual rare-task AlphaCNOT root split to establish the ablation rapidly, then one small formal-math panel with real verifier support.

- Fix the source checkpoint, disjoint training/heldout root identities and pre-update discovery stream. Record the full candidate sequences, native and actual behavior log-probs, exact terminal verifier results, all failures, valid/invalid flags, and RNG. Only training data is allowed to influence subsequent optimization.
- Build one immutable stream of verified successes and paired failures. Ensure each proposed learning rule sees the same admitted training hits, identical root occurrence weighting where applicable, and a separately budgeted shared competent replay archive. Never silently equate a different hit count with better gradient use.
- Compare **success-only native likelihood** (RFT/MML-like), **the same with KL/reference and competent replay**, **native-score group-relative update** on that same success/failure bank (explicit off-policy bias), and **off-policy clipped likelihood-ratio GRPO** with known behavior probabilities. Match anchors/replay for all relevant arms; include no-negative-term and no-anchor discriminators as budget permits. On a *separate paired online stage*, compare exact conditional GRPO against native-score GRPO and strongest ordinary T4/T8/matched first-hit alternatives; the fixed data control is not itself on-policy rollout optimization.
- Charge generated tokens/model calls, verifier calls, backprop/replay, invalid and discarded proposals, actual optimizer updates, anchor compute, wall and memory; record extraction costs separately. Fixed-hit comparison has matched unique training outcomes, not necessarily matched gradient norms; retain norm and drift trajectories to diagnose but do not add human designed process rewards.
- Primary endpoint: held-out **native** success/pass@k and broad competence, same prompts/verifier/settings, fixed predeclared continuation/checkpoint rule; preserve non-sampled hard/easy splits. No conditional sampler at main evaluation. Require measurable tail acquisition gain over strongest anchored success-only and ordinary strategy at matched cost **and** retention within a predeclared cap (existing AlphaCNOT cap2pp). Require exact raw trajectory evidence of a novel unassisted acquired decision, not repeated known successful outputs.
- Kill gate: if RFT/anchored replay matches or beats the conditional update, record the causal simplification, cull conditional-GRPO as a new RL primitive, and move on. If a shared-hit bank cannot be obtained without test contamination or oracle labels, stop rather than switch to an easier task after looking at outcomes.

### TAC-2 — Real Lean rollout gate, only after TAC-1

The primary released Lean actor/ref remains DeepSeek-Prover-V1.5-SFT and only the existing Lean checker defines correctness. Current original intervention must not be silently altered. A new research track needs a separate registered config/flag and pristine controlled comparator.

1. Authenticate actual training theorem/context identities and raw **complete generated token sequences** including end conditions and sampling settings, not just extracted proof bodies. Evaluate frozen baseline cheaply across a predeclared training-only discovery panel; only launch optimizer work if exclusion has a material *matched-token* first-hit gain over tuned ordinary generation, deterministic k-best/beam or other feasible established exploration, plus replay/RFT. Include test-set untouched evaluation and ordinary duplicate verifier caching.
2. Exact failed-complete-token identity can be excluded only after definitive deterministic Lean rejection under identical context/verifier configuration. Never exclude a failed prefix or all its continuations because one complete extension failed; no timeouts/infrastructure errors treated as known failures. Exact proof-body caching cannot justify generation-level bans over arbitrary equivalent token strings. No test-derived blocklist, no learned judge, no altered correctness checker.
3. Implementation distinction: exact conditional normalization over already failed complete sequences versus post-generation rejection/caching versus approximate logit masks. Document algorithm, probabilities and generated-token work. If exact normalization cannot be done within useful budget, stop or register an explicitly approximate exploratory control; never silently assert an exact conditional sampler.
4. Apply TAC-1 winning objective only if the frozen online gate demonstrates meaningful access. Compare strongest ordinary, anchored RFT, MAPO-style successful memory + unique exploration, and conditional/native score training at same physical proposal and token budgets. Main native heldout measure covers pass@1, pass@k and correct mode coverage, original competence and length distribution. Retain raw accepted/rejected proof bodies, exact verifier judgments, weight update and policy log-probs. No semantic proof-mode claims from lexical signatures.
5. Gate: actual native held-out acquisition plus retained competence and an end-to-end improvement not explained by cheap verifier caching or increased proposal budget. Abort if observed history concentration is too diffuse, duplicate avoidance merely reduces checks, or strong hit-learning controls win.

### TAC-3 — Disposable excavator, only if TAC-1 shows genuine retention tradeoff

The memo's decoupled head/LoRA is **not** a cleared design: the earlier frozen-core reset failed to restore missing p2; the GL4 head-only recovery lost broad competence and ordinary legal frames won; generic reset/replay has direct precedent.

If TAC-1 shows negative/positive updates can acquire rare skills but damage existing competence, test a disposable trainable policy interface (e.g. LoRA limited to a registered subset) to generate verified **training-only** successes, never teacher-provided paths. Transfer successful complete outputs to the native model with shared competent replay and same anchor; compare equal-cost direct RFT from ordinary search, full/pristine restart, ordinary LoRA without reset and MAPO-style memory. The final unassisted native model—not the excavator, checker or broad inference portfolio—must deliver meaningful held-out improvement while maintaining original competence. If it merely discovers extra paths that ordinary search finds at lower cost, cull. Do not assume an output-head swap preserves a language model's semantics or is useful with tied weights.

## Code and evidence entrypoints (preserve historical paths)

| Purpose | Existing code / artifact |
|---|---|
| Original locked release seams | [generation/verification + advantages](../../verl/trainer/ppo/ray_lean_trainer.py), [proof parser](../../verl/lean/utils.py), [preflight](../../scripts/project/preflight.sh), [primary report](../RESULTS.md). Do not refactor release trainer before registering a separate experimental variant. |
| Prior proof run tooling | [training dynamics](../../scripts/project/analyze_training_dynamics.py), [training admission](../../scripts/project/analyze_training_admission.py), [registered evaluations](../../scripts/project/compare_registered_evaluations.py), [finalize Lean eval](../../scripts/project/finalize_lean_evaluation.py). |
| Lean exact repeated failure audit | [audit.py](../experiments/access_council_20261203/proof_failure_access/audit.py), [cross.py](../experiments/access_council_20261203/proof_failure_access/cross.py), [root records](../experiments/access_council_20261203/proof_failure_access/root_records.json.gz), [manifest](../experiments/access_council_20261203/proof_failure_access/SHA256SUMS). Raw source archives authenticated by existing inventory; do not add bulk data to Git. |
| Pointer exact sampler and score | [sampler.cpp](../experiments/access_council_20261203/rl/sampler.cpp), [wrapper](../experiments/access_council_20261203/rl/sample.py), [original trainer](../experiments/access_council_20261203/rl/train.py), [IS/conditional trainer](../experiments/access_council_20261203/rl/followup.py), [native/success-only trainer](../experiments/access_council_20261203/rl/deploy.py), [stop-first](../experiments/access_council_20261203/rl/stop.py), [source checkpoint](../experiments/access_council_20261203/rl/source.pt), [sampler independent verification](../experiments/access_council_20261203/rl/verify_sampler.py). Local .so is generated, not source. |
| Exact mathematical diagnostics | [mass audit](../experiments/access_council_20261203/importance_access/audit.py), [deterministic rank](../experiments/access_council_20261203/importance_access/rank.py), [k-best trainer](../experiments/access_council_20261203/topk_first/run.py). These are finished toy evidence, not a new frontier training target. |
| Actual AlphaCNOT four-wire paired panel | [prepare.py](../experiments/access_council_20261203/cnot_failure/training/prepare.py), [train.py](../experiments/access_council_20261203/cnot_failure/training/train.py), [baseline training snapshot](../experiments/access_council_20261203/cnot_failure/training/base_train.py), [evaluate.py](../experiments/access_council_20261203/cnot_failure/training/evaluate.py), [posthoc.py](../experiments/access_council_20261203/cnot_failure/training/posthoc.py), [input archive](../experiments/access_council_20261203/cnot_failure/training/train.npz), [source hashes](../experiments/access_council_20261203/cnot_failure/training/source.sha256), [result hashes](../experiments/access_council_20261203/cnot_failure/training/RESULT_SHA256SUMS). Subdirectory arms T1/T4/T8/failure contain final weights/proposals; use fixed source identity and inspect plan. |
| Earlier output reset / raw gradient source | [pointer fork chronology](../experiments/consequence_council_20261203/rl/RESULTS.md), [frozen GL4 reset result](../experiments/consequence_council_20261203/benchmark/reset/RESULTS.md), [Connect4 transfer](../experiments/consequence_council_20261203/transfer_rl/RESULTS.md). |

**Operational rule:** use new isolated experiment directories with signed configuration/provenance, no moving archived code or rewriting established results; run local preflight before any new launch. For primary released Lean experiments preserve AGENTS.md work order, baselines, seed and verifier. Check cluster account association and prefer def-zhijing, charge every proposal including discarded, and archive compact replay evidence. The current task is consolidation, not authorization to start the above proposed experiments.

## Judgment

TAC-1 earns Tier 1 because it resolves a real empirical ambiguity with fast controls at native acquisition and retention endpoints, not because the sampler is novel. A win on the pointer witness alone would not qualify. If RFT wins, the scientific observation survives but the proposed RL-method strand contracts; focus instead on mechanisms that improve the usefulness of a verified sample without destroying previously acquired capabilities, and on the higher-priority optimizer and latent-interface tracks. No claim of a general breakthrough in NP-hard search or open mathematics follows from the present evidence.

## Revised TAC-1a — completed, finite-grid PASS
[Registered result and raw trajectories](../experiments/frontier_tac1a_20261203/RESULTS.md). F35: signed+anchor 16.19% held-out rare native q / 96.80% all-state, strongest eligible RFT 8.55% / 96.51%, positive-only 3.14% / 97.84%. At LR1 controls exceed rare acquisition but narrowly breach retention. Six new q≥.9 roots vs RFT and none lost; structural dependence possible. Next discriminating test should distinguish true signed advantage from an intermediate-LR positive-only/RFT retention match using training-only calibration and disjoint test, not immediately scale Lean training. Online sampling remains unresolved.

[Cross-frontier raw update note](../experiments/frontier_tac1a_20261203/CROSS_FRONTIER.md): signed 3× unanchored training-panel q falls 28.60→23.96% during literal zero gradient step29 (positive 89.28→88.58%); active signed losses preceded it, so differing moments and weights prohibit causal attribution. Replay trigger satisfied; no extra job submitted.

## Second revision — offline signed claim culled
[F37 full Pareto result](../experiments/frontier_tac1b_20261203/RESULTS.md): 4,830 observed checkpoints, exact shared-run replay. Signed exceeds matched positive by5.45pp at 96.8% broad, only .60pp at97.5%; fails both-floors gate. All six hero roots from F35 already solved by stronger controls. Preserve local advantage, retire general offline signed claim; next tail direction is online failure-conditioned exploration vs matched positive update, with equal physical proposals and strong search/unique-sampling controls. No Lean training justified by offline evidence.

## Third round: disposable coast harvest culled (F42)
[Equal complete-proposal access/distillation](../experiments/frontier_overcook_20261203/RESULTS.md): zero incremental roots, all18,432 coast vs last-update-extrap actions identical under shared random quantiles, best eligible T4 distill beats coast. Strong search rival advantage; no Lean weight-excavator escalation. Online rejected-proof exploration remains separate.

## Fourth round — online optimizer memory variants culled (F46)
[Actual online trials](../experiments/frontier_online_dualmoment_20261203/RESULTS.md) independently sampled3.93M verified proposals, two paired seeds. Asymmetric variants fail rare/retention gate; dual independent EMA uniquely discovers same root13609 six-action route in both seeds but worse finish. Online access remains distinct from optimizer memory.
