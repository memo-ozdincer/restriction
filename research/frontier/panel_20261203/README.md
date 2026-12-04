# Frontier experiment selection panel — December 3, 2026

**Status: design council complete; no experiments submitted.** User requested an extremely diverse and focused panel and supplied the proposed TAC-1 → F01-G1 → L-0 sequence. Three independent reviewers and the chair challenged each gate; feasibility/source audit only. Tier-2 engineering and Tier-3 frozen witnesses remain parked. This is not a new compute queue of every idea.

**Superseding pre-launch revision:** [REVISION.md](REVISION.md). The original design below is retained as historical context; use revised gates for execution.

## Verdict

Keep the three-gate ordering, with important changes. Run **TAC-1a** and **F01-G1a** in parallel on CPU after authenticating evidence; run **L-0a** as a bounded inference-only GPU qualification, not architecture training. Do not launch the larger optimizer race, Lean training, or split-stream training before the relevant gate qualifies.

| Rank | First gate | Why selected | Cost estimate (not allocation) | Decision |
|---|---|---|---|---|
| 1 | TAC-1a — same-hit signed vs positive-only factorial | Directly resolves whether negative reward pressure adds anything beyond self-generated likelihood, rather than expected-return IS straw baseline | CPU minutes to tens of minutes, replay/extraction first | ≥5pp rare native q improvement over matched anchored positive-only and ≤2pp all-state loss; otherwise cull special signed update claim or mark inadequate bank BLOCKED |
| 2 | F01-G1a — prospective Kohli optimizer-state coast | Actual 28.52M released recurrent model with authentic moments and existing real losses; avoids unqualified Ouro scale | CPU node ~10–40 min estimate after timing smoke | ≥10pp selective long loss, ≤2pp short loss in ≥2 eligible predesignated checkpoints, FP32 and decay=0, beyond structured displacement controls; else revise/cull or BLOCKED |
| 3 | L-0a — actual Ouro external interface qualification | Cached real 1.4B model, exact causal composition task, no training | one H100 bounded ≤30min after qualification smoke | Short and oracle segmented controls qualify; ≥20pp own soft/hard over raw and norm controls on paired long bank. Only external interface gap → L-0b, not architecture launch |

The proposal's cost estimates are not timings of new runs. Authentication and smoke gates precede allocation; preserve existing scheduler/account rules. No additional GPU work until these decisions settle.

## Panel designs — diverse but contracted

| Research question | Experiment | Disposition |
|---|---|---|
| Does negative pressure add useful learning beyond the same positive gradient? | TAC-1a positive coefficient × signed failure term × competence anchor factorial; root-balanced RFT rival | **First** |
| What did historical update actually teach or erase? | TAC-1b / chair cross-track: exact positive-only, negative-only, full, zero-current-gradient counterfactual update on same state | Conditional raw autopsy if TAC-1a exposes tradeoff |
| Does correct behavior-policy correction matter? | TAC-1c reconstruct true logged conditional/tempered likelihood; clipped surrogate vs native score on fixed bank; separate online paired check | Only after provenance and informative fixed-hit result |
| Is genuine proof duplicate concentration an exploitable bottleneck? | TAC-2 exact complete-token first-hit frozen Lean gate, no prefix ban, caching/k-best/temp controls, charge tokens | Only after TAC-1a passes, not Lean training |
| Can new skills be excavated without disturbing source? | TAC-3 disposable adapter, direct matched hit distillation + anchor rival | Only if retention tradeoff established |
| Can optimizer state alone destroy depth competence? | F01-G1a authentic prospective Kohli pre-update snapshots, strict FP32, coast | **First** |
| Does production zero-advantage actually produce zero effective gradients? | F01-production audit accumulation, KL, decay, skipped steps and actual state displacement | CPU metadata audit in parallel; real model replay contingent |
| Is destructiveness recurrence-specific instead of output-margin sensitivity? | F01-geometry finite displacement dose-response, actual core/readout partitions, virtual single-use/all-use controls | Only if G1a qualifies |
| Can we avoid collapse without abandoning useful learning? | F01-G2 optimizer intervention vs matched ordinary, moment/decay isolates, Muon and core/readout | Only after selective causal effect |
| Is external state carry unreliable on a real model? | L-0a frozen Ouro own raw/hard/soft vs oracle, norm, direct context and matched actual work | **First GPU gate** |
| Is it an actual native interface failure? | L-0b same-boundary postnorm native swaps plus no-op/wrong-semantic controls | Only after L-0a, before architecture |
| Does hard decoding erase usable information? | L-0c wrong-top1 paired changed suffixes, soft top-k and matched mixture controls | Piggyback qualified L-0a; adequate wrong-case denominator required |
| Can nuisance differences shrink without erasing mathematical distinctions? | L-0d equal-norm semantic vs nuisance direction propagation in native state | Only if native hook qualifies; no global contraction claim |
| Can acquisition and retention be separated on an identical actual update? | Chair D combines TAC-1 hit bank and literal optimizer replay | Conditional, no fourth immediate job |

## Crucial corrections to the supplied three experiments

1. **TAC-1:** the existing archive is an adaptive trajectory bank, not automatically a frozen-policy likelihood log. All actions/validity/rewards/residual masses exist; complete behavior likelihoods require deterministic replay. Authenticate archived bank first; if exact logged behavior cannot be recovered, use a new frozen-source training-only bank for likelihood-ratio comparison, or mark that arm BLOCKED. Matched positive-only coefficient is required to isolate negative reward pressure; plain RFT with different normalization is another strong control. Anchor state distribution must use training-admitted roots only. A fixed-bank update is offline learning, not on-policy GRPO.
2. **F01-G1:** do not start at 1.4B just for scale. Existing Ouro long task q~.14 versus chance .10 and previous selected BF16 losses vanished in FP32; adapter warmup does not authenticate full mid-GRPO Adam. Start with actual qualified Kohli moments, prospective checkpoints and fixed exact exit (ever-correct diagnostic is oracle). Match perturbations *per tensor* and in preconditioner geometry, not global L2 alone. A zero-advantage group is not necessarily a global zero-gradient optimizer step.
3. **L-0:** semantic sequence depth is not native recurrence count. Ouro cache-disabled native forward parity must be checked; raw last-prefix contextual state injection into an embedding slot is an external interface change. External handoff success alone does not prove native recurrent drift. Hard/soft carry must be paired with oracle segmented ceiling, full native direct matched active work, context/position controls, actual token-layer calls and vocabulary cost. No architecture training without L-0b native deficit. Soft carry does not establish superposed hypotheses; existing DiscoLoop overlaps generic split-stream idea.

## Sources and implementation notes
- [Tail review](tail.md) — five designs, actual CNOT archive and exact probability accounting.
- [Optimizer review](optimizer.md) — four designs, prior replay, FP32 and strong perturbation controls.
- [Latent review](latent.md) — four designs, cached Ouro code provenance and explicit native/external distinction.
- [Chair cross-track review](chair.md) — causal controls and integration.
- [Frontier queue](../QUEUE.md) · [Registration template](../EXPERIMENT_TEMPLATE.md)

No claim of methodological novelty from the proposals. Known partial resets, MML, systematic exploration, Jacobian stabilization and discrete/continuous latent bridges are serious predecessors, not straw controls. A successful gate is a causal experimental consequence within its declared scope, not a paper claim of general reasoning breakthroughs.
