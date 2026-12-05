# Project State

Last updated 2026-12-03

**Active frontier (start here):** [research/frontier/README.md](research/frontier/README.md). Three Tier-1 tracks, two engineering packaging tracks, explicit frozen/cull register, and next gates. This file is the chronological evidence ledger, not the active queue.

The frontier registry now links the paired SAT replays, equal-work tour and allocation controls, native CPU comparisons, and exact circuit certificates under [F28–F30 and F34](research/frontier/FINDINGS.md#f28--compile-before-select).

## Certifying which circuit proposals deserve compute

Counting missing intermediate control values complements a published CNOT lower bound on 2,160 four-wire optima and reduces frozen policy decisions from 3,294 to 1,087 on three 64-wire problems, with all 24 compiled finalists identical. Combining the two bounds sped up the six-wire search kernel about fivefold relative to the cached published bound alone. Held-out SAT replays and tour selection limit generalization of a racing strategy. [Results, individual trajectories and baselines](research/SELECTION_CONSEQUENCES_2026-12-03.md).

## When compiler-aware selection pays off on a physical CPU

On Trillium's EPYC 9655 a universal eight-wire affine kernel beat selecting from eight classical XOR programs on every one of 100 maps at all three tested batch sizes. On wider public maps the specialized affine kernel beat the available XOR families on 45/52 labels at both batch sizes. A separate repair-based tour selector lost to shortest-draft-first on fresh clustered TSP50 under the same number of 2-opt evaluations. [CPU results and timed candidates](research/experiments/selection_gfni/README.md) · [Tour trajectories and controls](research/experiments/selection_racing_tours/README.md).


## Consequences of allowing alternative moves and schedules

The circuit deployment, routing bound, and coding-theory exclusion each produce a measurable consequence. The sorting-network result failed a stronger general-synthesis control. Two Trillium CPU jobs finished the open-code coordinate and word-release sweeps. [Results across four domains, including strong controls](research/COMPUTATIONAL_CONSEQUENCES_2026-12-03.md).

## Which parts of compiler-aware selection transfer?

Screening 50 larger layouts by their known outer-gate cost, then invoking the eight-wire frozen model on eight residuals, nearly matched compiling eight finalists after all fifty neural proposals. On the held-out 9/12/15-wire public panel the two averaged 32.00 and 31.93 gates at 13,631 and 81,511 learned steps. Frozen POMO tours showed strict reversals on 6/64 native uniform instances and 22/64 clustered instances; LKH remained stronger on average. Training a root selector with compiled reward and allocating future proposals by early consensus failed against ordinary controls. [Scaled circuits](research/experiments/selection_scale/README.md) · [Tours](research/experiments/selection_transfer_tours/README.md) · [Terminal reward](research/experiments/selection_training/README.md) · [Budget allocation](research/experiments/selection_allocation/README.md).

## Compacting neural circuit proposals before selection

On a locked panel of 100 fresh eight-wire matrices, eight AlphaCNOT proposals compiled before selection achieved 18.26 CNOTs per matrix with 17,982 model calls. Fifty raw proposals used 111,379 calls and averaged 18.83 CNOTs; compiling only their final winner brings them to 18.31. With the same eight drafts, choosing first then compiling averages 18.90. Every returned circuit passed all 256 binary inputs. The transferable benefit is saved inference and a better selection among equal-size portfolios. [Method and complete timings](research/experiments/consequence_circuit/README.md).

## Using timing freedom to certify real routes

Exact four-wire routing costs can lower-bound the swap cost remaining in a larger circuit. On QASMBench’s ten-wire adder the method certified the 21-swap optimum in 810 A* expansions, against 713,309 with the same search and a geometry bound. The SAT circuit also benefited; setup outweighed the smaller pruning gains on the DNN and HHL examples. On the next published adder, width 28, the bound was loose. All counts use fixed input placement, a line and a prescribed gate order. [Study, exact paths and controls](research/experiments/consequence_routing/README.md).

## Open problems and solver weak points

A complete 95-schedule sorting-network census revises the earlier necessity claim. A single retiming recovers the gate lost by pruning. On the published 159-word constant-weight code, two-word exchanges opened 14 new components with 211,756 states, all exhausted without an immediate improvement. An independently certified Sokoban deadlock precedes the apparent 25/27 near miss by 80 pushes. The native solver recreated the four-box trap in all eight fresh seeds. Pruning yielded zero solves, as did 20 alternatives from immediately before the certified failure. Blind action voting in the frozen circuit policy improved on greedy decoding, but full-rollout portfolios and ordinary beam search found more optimal circuits. [Cross-domain evidence and limits](research/OPEN_PROBLEM_CONTRIBUTION_2026-12-03.md).

## Learning a departure from the empty start

On the 40-word code, terminal feedback alone selected when and where in the ordinary heuristic ranking to depart once. The empirical arm sweep and Thompson sampling selected step seven, second quartile in all three fits. Independent fresh attempts yielded 1,121/6,144 optimums for that selected arm, 823 for REINFORCE, 34 for an untimed uniform move and zero for ordinary greedy. A classical symmetry-based solver already attains this optimum cheaply. [Clean-root experiment and controls](research/experiments/departure_root_policy/README.md).

After proxy practice, returning to the full 40-word reward yielded seven wins across 262,144 continuation episodes from the four 36-word policies. One 33-word policy showed delayed recovery to 55.54% final access. [Matched-budget forks](research/experiments/departure_recovery/README.md). Widening a 27-channel sorting network also exposed a cost to deleting a gate that was redundant at the original width. The constructive searches on published sorting networks yielded no record improvement. [Allowed changes, exhaustive witnesses and limits](research/experiments/departure_sort_construct/README.md).

## Practice objectives and exact departures

On the ten-bit code, actual first-action REINFORCE at a fixed sixth-word prefix learned four distinct moves with essentially 55.55% optimum access under full reward. Training to 36 drove every seed below 0.002% strict success. The capped gradient initially improved strict access. [Training curves and exact evaluations](research/experiments/departure_censored/README.md). The trained GL4 circuit policy exhibits a related strict-length versus loose-reliability trade with an independently reconstructed one-extra-gate witness. [Circuit audit](research/experiments/departure_circuit_objective/README.md) · [Independent critique](research/experiments/departure_review/README.md).

On a published 28-coordinate constant-weight code, no legal configuration obtainable by donating up to one point per block to a fresh coordinate admits an extra block. A verified 42-block code exists in the larger space. [Exact construction boundary](research/experiments/departure_code_frontier/README.md). On held-out SATLIB the tested one-flip interventions failed to outperform ordinary probSAT. [Native control and replays](research/experiments/departure_native/README.md).

## Two exact barriers in construction search

On the ten-bit distance-four code, unrestricted tie-breaking under the native maximum-degree rule loses every optimal completion at choice eleven. A single uniformly timed random legal choice followed by ordinary greedy produced 23 optimal codes in 4,096 attempts, even as mean size fell. [Replay](research/experiments/code_blind_timing/README.md) · [Isometry census and exact action probabilities](research/experiments/code_trade_probe/README.md).

Wang's published 28-channel sorting network requires all five remaining layers after its first eight. Twenty-five original inputs witness the obstruction on one output. Every tested single edit of layer eight also fails. Cut seven remains open. At widths six and eight, states differing in one word can have incompatible completions, and small classical checks resolve the matched hard eight-wire panel. [28-channel search](research/experiments/sort28_window/README.md) · [Independent audit](research/experiments/sort_completion_audit/README.md) · [Small-width controls](research/experiments/sort_completion_probe/README.md).

## Exact code-construction calibration

On the classical ten-bit distance-four code, incumbent-ranked symmetry selection stalled at 24 words and direct greedy reached 36. An orbit-based depth-first search recovered the known optimum of 40 in 448 calls. Cut the conjugate-ranking proposal. [Runs and verified witness](research/experiments/code_orbits/README.md).

## Trained Ouro workspace comparison

Two matched terminal-RL arms finished on Trillium. With ordinary source access the trained model solved 69/70 held-out edited pairs, up from 7/70. Under the hard seal it solved 0/70 despite receiving 6,949 verified rewards. Six-line programs in this panel require at most three copy dependencies. Gradually removing access did not rescue the hard-sealed policy. By 384 steps its workspace reliably tracked the last written numeral (48/48 edited pairs) but solved 0/10 earlier effective writes. Ordinary RL transferred to some new binding and depth cases, with an important simple-heuristic control. [Raw outputs, controls, scope and GPU history](research/experiments/latent_workspace_train/README.md).

## Looped language-model applications

Frozen Ouro-1.4B H100 pilots separated reading an answer, using it after source attention is removed, and preparing for later questions about a program. Exact final registers yielded 288/288 on the attainable three-register suite. A self-authored note changed which complete suites were solved. [Results, raw trajectories and next training design](research/experiments/latent_applications/README.md). GPU workers use [ssh trillium](cluster/TRILLIUM_GPU_QUICKSTART.md).

## Standard benchmark follow-up council

The council followed every standard-domain lead outside the parallel AlphaCNOT investigation. Exact SAT barriers, a root-local Connect Four search failure, and an exhaustive error-correcting-code trap survived narrower controls. Classical continuations explained the strongest learned CNOT, Boxoban and MaxCut interpretations. See the [current survivor tally and individual trajectories](research/experiments/standard_followup/TALLY.md).


## Native Lean feedback versus restart

Four existing fixed MiniF2F roots × Luna Low/Medium and Terra Low/Medium.
44 valid tool-free CLI sessions: 2/16 first successes, feedback 6/14 vs
restart 3/14 on paired initial failures. Three feedback-only recoveries
preserve mathematical structure with tiny formal edits; no restart-only
case; Luna Low 0/4 either way. No training. See [pilot](research/experiments/lean_retry_20261126/README.md)
and [simple experiment agenda](research/SIMPLE_LEAN_RLVR_PILOTS_2026-11-26.md).

## Joint Lean delegation and discovery synthesis

117 CLI sessions across two distinct panels (not pooled). One checked
nonterminal reverse lemma enables Low 2/3 with omission dependence; direct
root delegation dominates primary HELP. Other checked facts, even the
entire tree goal, can fail to be consumed. Low-generated plans can retain
Terra's success set but do not establish acceleration or causal idea use.
The combined evidence motivates separating discovery, execution and
consumption, and testing optional cost-accounted routing under terminal
Lean verification with separate unassisted transfer evaluation.
See [joint synthesis](research/LEAN_DELEGATION_AND_DISCOVERY_SYNTHESIS_2026-11-26.md).

## Lean mathematical speculation pilot complete

Eight fixed MiniF2F statements, pinned Lean 4.9.0-rc1, verified selective
Mathlib environment: Luna Low and Medium 0/8 each, Terra High 4/8. Terra
from Low ideas (whether extracted from full attempts or generated alone)
solves exactly the same four roots, with no acceleration after charging
student generation. Three verified teacher facts yield Low 0/3. Direct
examples reveal mathematical-plan versus formal implementation failures,
not an inference about prior GRPO causality. 54 CLI sessions, no training.
See [Lean pilot report](research/MATHEMATICAL_SPECULATION_LEAN_2026-11-26.md).

## Frozen Luna Low/Medium verified HELP pilot complete

On four native Lean core roots, bare Low 0/12, Medium direct 1/12;
Medium HELP verifies 3/12 objects, all the entire original theorem.
Low isolated 2/12 and bundle 6/12, all direct exact handoffs; no
multi-object composition possible on this bank. Low fails 4/4 despite
receiving the exact tree theorem, independently usable by exact help0.
A single genuinely intermediate reverse-accumulator lemma was rejected
for a schema formatting prefix; removing only that prefix verifies the
unchanged Medium term. Separate registered post-hoc Low test reaches 2/3
with just that lemma against bare/empty 0/5; both exact continuations fail
when it is omitted. 63 CLI sessions tool-free; all 75 Lean judgments
independently replay. No training or claim of improved autonomous ability.
See [full report](research/FROZEN_HELP_LUNA_2026-11-26.md).


## Mathematical speculation pilot (isolated branch)

Codex CLI Luna Low vs Terra High on eight frozen independently exact-checked
math tasks: 1/8 vs 7/8. Terra qualifies without escalation. Seven valid
teacher non-answer insights and prewritten controls yield 1/7 each for
Luna; no baseline failures recovered. Two sharper teacher-derived objects
also fail (0/2); however the correct alternating-cycle factor fixes a
previously inconsistent derivation whose answer field was already correct.
Six of seven baseline solutions share Terra's broad mathematical method.
This finite pilot distinguishes execution difficulty from missing discovery
and does not establish hybrid acceleration. Natural-math exact answer
checks, not Lean proof correctness; no new RL training. See
[report](research/MATHEMATICAL_SPECULATION_2026-11-25.md).

## New direction: deduction versus witness construction

User-designated November 25. Retrospective evidence separates witness selection,
conditional proof closure, symbolic transport, function synthesis and witness
admissibility. The sharpest internal intervention is the right-triangle screen:
0/16 original proofs, 64/64 repairs by replacing only the witness with valid
pairs, 0/16 invalid controls. At fixed pass@128 on identical 467 statements,
nine outer-existential roots yield 86/105/119/102 accepted proposals in
C0/C1/C2/C3, but only two roots are solved in each arm. This lexical cohort
is not a matched deduction-only control. On factorial-square, two exact valid
witness expressions occur 43/58/54/35 times, with 9/29/27/19 accepted,
suggesting both selection and conditional closure can change under RL.
Earlier same-formulation invariant C0/C1 experiment remains floor-limited.
Related ECP, AMBER and formal counterexample research distinguishes construction
from verification; actual public rollout files and a 14-root browser reader
are catalogued. No new model samples, Lean calls or training. See
[research direction and evidence](research/DEDUCTION_WITNESS_CONSTRUCTION_2026-11-25.md).

## Near-miss fate tracking: correction and retention separate

Frozen 1,114 distinct pre-RL one-line near misses (408 with at least two
unchanged lexical lines). C1 reobserves an exact known accepted neighbor
for 451/1,114; C2 282/1,114; C3 455/1,114. The equal-64-draw split control
discovers 486 units; exact accepted recurrence C0 87, C1 119, C2 74, C3 112.
Among 149 strict multi-line scaffolds, unobserved rates are 33.6% C0,
43.0% C1, 46.3% C2, 40.9% C3. Thus GRPO can concentrate on exact corrected
forms while broader syntactic families become less observable. C3 has
greater body-weighted coexistence of correct/failed variants in the full
panel but equal-root weighting qualifies its retention advantage.
Public V1.5-RL four-sample bank matches 467 statements exactly but sparse
overlap and protocol mismatch limit comparison. Independent public
compiler-labelled 4B/7B/8B banks confirm 30 literal and 70 canonical strict
near misses across MiniF2F/ProofNet, with one concrete cross-prover
corrected scaffold in ProofNet. The external directional training effect
is not independently established.
See [tracking report](research/NEAR_MISS_TRACKING_2026-11-25.md).

## New direction: recoverable work in failed trajectories

User-designated November 25 direction. Four authenticated pass@128 banks
(239,104 registered attempts) reveal 1,144/786/671/807 resolved rejected
attempts with an independently accepted same-target one-line sibling in
C0/C1/C2/C3 respectively. This is descriptive candidate discovery, not a fresh
repair verifier result. Six external small-prover/benchmark corpora (18,628 rows)
were locally downloaded and pinned; two unlabelled banks need provenance
confirmation. Related work includes APOLLO, Baldur and APRIL.
See [research direction and evidence](research/FAILED_PROOF_KNOWLEDGE_2026-11-25.md).
No model sampling, learning or new Lean checks occurred.

## New failure-experience join screen prepared

Freeze 32 C0 training theorems with 32 unsuccessful archived attempts each.
All selection uses authenticated training data; no validation/test outputs.
The new CPU screen tests 3,484 byte-preserving cross-attempt joins and 3,100
unique original/fragment/deletion controls (some complete bodies overlap across
roles). It supplies no authored mathematical repair or new proof step. Require
four fully resolved roots and eight verified joined bodies with all simple
controls rejecting before considering a learning comparison. This is acquisition
feasibility, not training or generalization. See
`research/FAILED_EXPERIENCE_JOIN_2026-11-24.md`. Slurm requires a GPU reservation even for CPU work; use one bounded persistent
allocation and report that resource cost, with no model sampling or training.

## Native-boundary crossover completes; small closure curriculum branch closed

All 960 responses and 610 unique checks audit. Native executable training yields
five accepted new-target responses; the exact legacy executable adapter yields
seven under the same native evaluation. Both transport adapters solve zero new
targets. All three registered gates fail, even under optimistic timeout resolution.
Six response judgments remain unresolved (five unique timeouts), with two parse
failures. The best native-minus-legacy cell gain is +2/16, below the registered
margin. Preserve the concrete programs, but stop extending this curriculum.
Job 1400728 releases its def-zhijing H100 after 31m58s. All three new adapters, both reused adapters and
the full crossover evidence are published; all 191 freshly downloaded members
verify against the inventory. See
[the complete result](research/experiments/native_closure_20261124/README.md).
The broader research goal remains open; a next experiment must change the learning
mechanism and define a new observable result, rather than polish this null.

## Native C1 interface corrected; decoding concealed a training-boundary change

All 128 saved C1 training prompts reconstruct with proof-boundary BOS and no
leading BOS. Standalone prompts reversed that placement. A frozen four-format
control still scores 0/16 on every task (256 proposals, 87 resolved checks), so
the discrepancy does not explain away those construction failures.

Raw IDs reveal C1 generated the missing BOS in all 128 responses lacking it;
text decoding hid the token. Prior standalone training omitted it, and all 480
trained-adapter responses stopped emitting it (versus 160/160 unchanged C1).
That changes the adaptation interface and qualifies mechanism interpretations.
Use explicit native formatting for new C1 work; retain old artifacts unchanged.
Job 1400589 released its H100 after 9m23s. See
[the full audit and control](research/experiments/prompt_boundary_20261124/README.md).

## Contract initiation diagnostic rejects a selection-only explanation

Supplying the unfinished local-lemma start does not unlock reliable construction:
transport reaches only 1/16 on each renamed arbitrary-function sign with the
trained name, and zero with the unseen name. The two accepted proofs restate
the target locally and solve it directly, rather than specializing the learned
source contract. The registered conditional gate fails. All 384 new continuations
and 192 saved natural comparisons audit; three new verifier timeouts remain
unresolved. Job 1400389 releases its H100 after 22m05s. No model update occurred.
See [the full result](research/experiments/contract_entry_20261124/README.md).

## Contract-closure learning completes with two isolated transfer examples

Executable training produces one verified quartic wrapper (1/16); abstract-contract
training produces one verified arbitrary-function constructor with renamed inputs
(1/16). Both controls score zero on those cells. Neither registered closure nor
abstraction criterion passes. All 640 responses and 453 unique checks audit;
two hindsight proofs time out and remain unresolved, with two parse errors in
other arms. Three adapters are saved. Job 1400174 releases its def-zhijing H100
after 20m15s. See
[the full comparison](research/experiments/contract_closure_20261124/README.md).

## Contract transport constructs all eight targets

The compiler reuses one unchanged failed model function under its verified
hindsight contract. Inferred argument substitutions produce 8/8 valid executable
constructors and 8/8 proofs using the abstract source contract, including all four
original-sign targets. Identity binding accepts the expected 2/8; wrong-sign
binding rejects all eight. The final 34 checks resolve and the independent audit
passes. An earlier attempt had one unfinished propositional proof; both attempts
are preserved (68 checks total), with byte-identical inputs and binding plans.
This is compiler construction on inspected specifications, not learned transfer.
No GPU was allocated. See
[the complete result](research/experiments/contract_transport_20261124/README.md).

## Verified hindsight learning comparison complete

Hindsight mining accepts 46 unchanged proofs under a nearby contract. Replay
training reaches 16/16 on that familiar law; context contrast reaches 11/16 and
3/16 on its unseen scaled-coefficient variant, versus zero for both controls.
All original-sign targets remain 0/16. Both registered target and retention
criteria fail. The 384 proposals and 261 unique evaluation judgments audit with
no parse errors or unresolved results. Both adapters are saved; job 1399987
released its H100 after 12m10s. See
[the complete result](research/experiments/hindsight_contracts_20261124/README.md).

## Fixed-certificate audit complete

Zero of 221 extracted unchanged functions satisfy their contracts, even with a
fixed external certificate generator. Three of 224 proposals remain unclassified.
All 17 unique Lean checks, including four controls, resolve; symbolic residuals
and Lean agree throughout. The supported candidates contain algorithm errors,
so proof formatting alone cannot rescue them. No GPU was allocated. See
[the audit](research/experiments/constructor_certificates_20261124/README.md).

## Checked constructor feedback comparison complete

Failure notice, numerical counterexample and symbolic residual each produce 0/16
verified constructors on both tasks. The 96 proposals, 37 unique Lean judgments
and eight fixture checks audit successfully; two parse errors stay in denominators,
with zero unresolved judgments. No successful repair examples exist for training.
Job 1399674 released its H100 after 5m11s. See
[the full result](research/experiments/constructor_feedback_20261124/README.md).

## Universal-constructor reward screen complete

Unchanged C1 produces no verified universal constructors: quadratic composition
0/64 and Bezout transport 0/64. All 128 proposals and 64 unique Lean checks are
audited with zero unresolved results; four positive/negative fixtures pass.
The reward-support gate fails, so no sparse-reward training is launched.
Job 1399519 released its H100 after 5m27s. See
[the result](research/experiments/universal_constructor_20261123/README.md).

## Bounded Pell generator study complete

The generator adapter produced one verified program reaching (1351,780) after
five state changes, versus at most two in training. This was D=3, a training
discriminant. All unseen-discriminant cells failed; C1 and literal supervision
scored zero throughout. The registered generalization and mechanism criteria
both fail. All 384 proposals, 280 unique Lean judgments and 48 fixture checks are
audited with zero unresolved results. Job 1399388 released its H100 after 12m29s.
See [the complete result](research/experiments/pell_generator_20261123/README.md).
The broad research goal remains active; no paradigm claim follows from this pilot.

## Learning the Pell recurrence

Eight symbolic recurrence demonstrations yielded 15/16 and 13/16 verified deeper solutions on two held-out discriminants with familiar coordinate names. Literal-answer supervision scored zero. Renaming alone gave 0/16 on both; reordering alone gave 2/16 and 14/16. The crossed 64-proposal audit passes, with 32 unique resolved checks. Job 1399296 released its H100 after 5m58s. See the [training report](research/experiments/pell_training_20261123/README.md) for the name and order tests, bare-equation results and verified adapters.

## Executing the Pell recurrence

A forward-coordinate proof interface yielded 6/16 accepted proofs, versus zero in direct, callable-menu and inverse interfaces. A one-sign repair rescued 10/16 inverse attempts. Lean verified transport to the original theorem. [Experiment and audit](research/experiments/pell_coordinates_20261123/README.md)

## Recursive witness exclusion on ordinary GRPO

A training-only screen found two historically recurrent Pell solutions. The final C1 policy generated (5,2) on all 32 fresh unblocked attempts. Excluding both known absolute first coordinates reduced verified solutions to zero, including after supplying a correct recurrence in the prompt. [Matched experiment and raw records](research/experiments/grpo_witness_panel_20261123/README.md)

## Proof completion and witness discovery

On the finite-sum bridge, providing two instantiated identities made six saved model proof bodies verify. The general identity alone produced zero verified bodies. [Proof-state replay](research/experiments/collision_state_replay_20261123/README.md)

On the four-witness hypotenuse-65 problem, zero of 16 original proofs verified and discovery stopped before exclusion. Replacing just the proposed numbers with any valid pair repaired every proof. [Witness experiment](research/experiments/numeric_witness_blocking_20261123/README.md)

## Collision-key prompt experiment

[Job 1398627 checkpoint](research/experiments/collision_hint_20261123/README.md) contains all 64 proposals and final Lean verdicts. Neither the collision-key hint nor the pointwise-identity hint yielded a verified completion (0/16 in each of four groups). Both positive controls passed.

## Witness-level follow-up

All 116 accepted sampled proofs on workbook theorem 11649 chose two empty sets. The [witness experiment](research/experiments/witness_blocking_20261123/README.md) records all 128 replays and a Lean-checked pigeonhole proof of a stronger workbook target requiring two nonempty subsets inside the original interval. The reference proof was constructed during analysis.

## Recursive blocking and held-out proof diagnosis

Job 1398215 on trig0032 started the one-seed online pilot at revision c0904e8. All 24 allocated-node Lean fixture checks passed before discovery. An earlier cold login-node fixture check timed out on four calls. The job completed 1,152 proposals. Both actors solved all four transfer problems with 45/64 accepted samples. The only changed transfer response added an unnecessary square hint, confirmed by Lean ablation. Full results and the release receipt are in the experiment directory below.

The [miniature experiments](research/experiments/recursive_blocking_20261123/README.md) freeze an eight-theorem panel and identify one recurring C3-exclusive test solve. GRPO frequently sampled the right arithmetic counterexample but failed to close the Lean proof.

## Compiler source-map evaluation complete

Job 1374137 finished training and evaluation before the allocation was released.
The independent audit reproduced all 176 evaluation cells and the registered
outcome. Full likelihood had the most accepted composition proposals (129/384),
followed by mapped (71/384), rotated (0/384) and base (0/384). One mapped verdict
remains unresolved. No root met the registered mapped-specific criterion.

The [November 23 recovery notes](research/recovery/2026-11-23/README.md) index
the final evaluation, adapters, partial workspaces and original protocol.

The trace of the earlier depth-four search reaches the expected component chain;
the pinned search engine checks fuel before checking its empty goal list. Its
failure is not evidence for a deep representation defect. No depth tuning was
performed. Trace evidence is in `research/experiments/typed_composition_trace_20261119/`.

## Typed procedure composition: explicit chains succeed; bounded search fails

All four witness roots accept the same explicit connection between the repaired
invariant and the existing model-sampled local constructor. The fixed depth-four
search finds none of these connections (0/4); omission/irrelevant search controls
are also 0/12. All 22 corrected checks resolve and the independent audit passes.
The registered automatic-composition outcome is false. These are inspected-root
compiler proofs, not learned transfer, and earlier two-schema gates remain unmet.

The initial runtime attempt is preserved, including syntax/subprocess failures.
The corrected run changes only pinned-version configuration syntax and runtime
setup, with unchanged depth, cases and correctness checks. No GPU was allocated.
See `research/TYPED_PROCEDURE_COMPOSITION_RESULT_2026-11-19.md`. Both attempts
and all complete proofs are published in release `typed-composition-2026-11-19`;
the downloaded archive and all 33 members match their checksums.
Next inspect the actual failed search trace
before choosing a new representation; do not tune the depth to chase success.

## Repaired prerequisite composition complete

The repaired invariant enables 27/256 linked consumer proofs (27/128 nonzero,
0/128 witness), versus zero in both bare and irrelevant-fact conditions.
Every accepted continuation fails both exact-body dependency controls. Only
pt_05 reaches the registered >=8/32 threshold; the two-schema criterion fails.
All 768 proposals, 651 distinct Lean checks and the independent audit complete
without unresolved verdicts. This is inference composition on inspected roots,
not learning, held-out transfer or passage of the earlier repair-training gate.

Job 1373856 released its H100 after 20m13s; no allocation remains active.
See `research/REPAIRED_LIBRARY_RESULT_2026-11-19.md` and its complete proof examples.
The full source/proposal/verdict archive is published in release
`repaired-library-2026-11-19`; its archive and all 40 members passed downloaded
checksum verification. The next
mechanism to register is typed composition with the model's existing successful
local witness constructor, without another sampling sweep on these roots.

## November 19 causal repair: one scope edit closes 43 failed proofs

Adding only `generalizing a b c d` to a saved induction line makes 43/64
previously unsuccessful invariant proofs correct; all remaining proof bytes
are unchanged. The complete fixed pool was 256 base samples, of which 201
supported the registered edit. The other twelve roots still have zero successes.
Every one of 172 leave-one-state-variable-out controls rejects. All 341 distinct
primary/ablation checks are resolved, and the independent audit passes.

This is a strong within-proof causal example, not model learning. The repair is
human-specified, the roots are inspected, and all successes share one schema.
The two-schema training-feasibility gate fails. Do not start the planned broad
repair-training study or resample to chase that gate. The next question is
whether these repaired invariant procedures can become intermediate components
for the other tasks, with a separately registered composition experiment.

No new model sampling, weight update or GPU allocation was used. See
`research/CAUSAL_STATE_REPAIR_RESULT_2026-11-19.md` for exact before/after proofs,
all denominators, limits and recovery evidence. Release
`causal-state-repair-2026-11-19` is uploaded; its downloaded archive and all 21
members match the inventory. The research goal remains active.

## November 19 policy update complete; length control matches cross-context credit

Four real LoRA adapters completed 40 optimizer steps each from the same pristine
7B model and fresh 320-trajectory batch. All frozen-reference and adapter-reload
checks passed. The complete 3,200-proposal evaluation and independent audit passed
with no unresolved Lean judgments. Job 1373310 released its H100 after 32m59s;
no GPU allocation remains active at the completion audit.

Cross-context and length-matched credit both achieve 34/320 correct composition
samples, or 17.7083% when macro-averaged over the six registered schemas. Base
has 27/320 (14.0625% macro), local correctness 28/320 (14.5833%), and replay
29/320 (15.1042%). All five policies fail every original October composition
root. The four fresh product/tree roots account for every success. No task meets
the cross-context-only success criterion. This is not the hoped-for distinctive
training result, and the broader research goal remains active and unachieved.

The exact nested-induction examples, complete table and decision are in
`research/CROSS_CONTEXT_POLICY_UPDATE_RESULT_2026-11-19.md`. Do not scale or
resample this version to chase a gain. A next mechanism needs a credit contrast
beyond brevity and a way to address recursive-state composition.

The first bf16 attempt (1373078) stopped before training on a probability
consistency failure. All available evidence is retained. D-129 re-froze uniform
float32 computation with unchanged tolerances, tasks, seeds and update budgets;
all 320 replacement trajectories passed. Source commit: `87d64fe`. Replacement
panel manifest: `dd2250492190e9d12f2d45e7026b731a967c6a1994795be2c279adafa76e95b0`.

All four adapters and exact training evidence are backed up in GitHub release
`policy-update-2026-11-19`. The 59,043,341-byte training archive was downloaded and
all 83 members verified. Complete evaluation evidence is a separate 406,809-byte archive on
the same release; its 27 members also passed downloaded checksum verification. Base weights and optimizer state are excluded explicitly.
See `CONTINUE_ELSEWHERE.md`; compact receipts, metrics and standalone proofs are
in `research/experiments/policy_update_20261119/fp32/`.

## Earlier November 19 reward screen: gate passed before policy updates

All 320 base samples and 1,280 logical cross-context checks completed (540 unique
Lean sources, no missing verdicts or system errors). The registered signal gate
passes in induction, rational cancellation and shear identities. Three source
tasks have all 16 proofs correct locally but varying cross-context rewards.
The full matrix and independent audit are preserved. Job 1372689 automatically
released its H100 after 12m55s; no research weights changed.

A length-rank permutation reproduces these rewards for 19/20 source groups.
The next training comparison therefore needs a length-matched reward control
alongside local and cross-context credit; a local-versus-cross gain alone would
not isolate semantic utility. Exact sampled token IDs were not retained in this
screen, so a new trace-preserving collector is required for actual on-policy
updates. Freeze fresh composition evaluation and the update budget first.
See `research/CROSS_CONTEXT_CREDIT_RESULT_2026-11-19.md`.

An isolated PEFT 0.10.0 overlay fixes the pinned environment's adapter import
mismatch. A tiny CPU fixture passes update/reference/reload/merge checks; no
research model was loaded. Full-size GPU training and loss verification remain
pending. See `research/ADAPTER_RUNTIME_2026-11-19.md`. Old study gates remain
unchanged, and inspected November tasks are excluded from held-out claims.

## November 19 local-context probe complete; exact proof reuse found

All 512 follow-up samples are saved and independently audited. Base and GRPO
each produce one quadratic2 nonzero proof (1/32 local-oracle); every other cell
is zero. Eight base checks timed out, all in that oracle cell; GRPO has no
system errors. The registered 4/32 criterion was not met. No weights changed.

An exact-byte, post-hoc transport check shows the successful GRPO continuation
also proves quadratic3 nonzero, where fresh GRPO sampling scored zero. It fails
with the irrelevant lemma in both worlds. Both targets were already inspected
and the invariants are human supplied: this is a concrete reusable procedure,
not learned abstraction, held-out transfer, or a new training paradigm.
See `research/INTERFACE_MATERIALIZATION_RESULT_2026-11-19.md` for all counts,
the standalone proofs, and two additional CPU transport timeouts.

Job 1371859 automatically released its H100 after terminal output; accounting
shows 11m19s under def-zhijing. No job was active at the terminal audit. Code,
protocol, launch receipt, raw-evidence archive and publication receipts are
preserved. The next research priority is learning to produce/invoke reusable
procedures on fresh withheld families; no additional run is queued.

## November 19 completed interface-discovery result

The resumed pilot completed: 2,048 downstream proposals, zero accepted proofs
for either base or C1 GRPO, including all authored-invariant conditions. All
1,024 bare samples reached Lean; 20 assisted samples were parser-rejected.
There were no missing verdicts, verifier system errors, or timeouts. The exact
request/source audit passes for all 2,112 proposals including reused producers.
See `research/INTERFACE_DISCOVERY_RESULT_2026-11-19.md` and its complete matrix.
This is a null instrument result, not evidence for useful learned abstraction.

The separately registered local-context probe passed six Lean preflight checks
but generated nothing: its launcher refused insufficient remaining allocation
time. Job 1360929 subsequently timed out and released the GPU; no job was active
at the November 19 audit. The user has requested continuation and regular GitHub
publication. Historical pending/running descriptions below are superseded.

## November 18 interface-discovery continuation

Job 1359079 was cancelled at the user's stop, after 31m39s; the user has now
explicitly authorized continuation. Sixty-four producer samples survive.
After correcting a parser bug affecting legitimate local bindings, base has
2/32 checked lemmas and C1 GRPO 7/32. The eight retained candidates are mainly
tautologies and a recurrence restatement; no useful quadratic invariant has
been discovered yet. No downstream sample exists: an n=128 request exceeded
the original engine's 64-sequence admission capacity. Corrected source admits
128 and reuses all producer work in a separate bounded allocation. Full details
and original records are in the registered protocol and its experiment directory.

## November 18 small interface-discovery pilot

A newly authorized, bounded inference experiment is registered in
`research/INTERFACE_DISCOVERY_PILOT_2026-11-18.md` (D-122). The desired artifact
is a model-discovered lemma, produced without the downstream targets, that
unlocks two targets ordinary GRPO fails at 0/128. Two cached 7B checkpoints,
four targets, first-four-valid lemma selection, and oracle/irrelevant controls
are frozen before sampling. Eight real Lean validity/control checks and four
protocol tests pass. No model outcome or training result exists at registration.
Original failed instrument checks and the frozen panel are tracked under
`research/experiments/interface_discovery_20261118/`.

## November 18 recovery and migration handoff

Start with [CONTINUE_ELSEWHERE.md](CONTINUE_ELSEWHERE.md) to restore this project
from GitHub. The research branch is `work/dominant-mode-rejection`; the default
branch is older. The recovered SSH launcher changes were pushed in `e5f6e39`.
The [recovery audit](research/RECOVERY_AUDIT_2026-11-18.md) records recovered
session evidence, missing transcripts, preserved artifacts, and excluded weights.

**The October base screen stopped before model generation.** The SSH PATH
recovery succeeded, but fresh Lean validation found four already-complete
training prefixes among 536 otherwise valid full witnesses (1,072 Lean calls).
Neither practice nor diagnostic sampling ran, and no new training occurred.
Job 1176227 ended with allocation state `TIMEOUT` on October 27. The historical
pending-job entries below are superseded. No job was active at this audit.

The proposed four-row panel repair and v2 panel were not recovered. Implement
and register that validity repair before any fresh screen; keep the original
panel and failure evidence. See
[the recovered result](results/execution_screen_20261026_recovered.json).
Conditional training remains gated on a valid successful screen.

The recovery archives preserve 1,524 files, including raw proof records,
frozen panels, run/configuration/failure evidence, operational scripts,
environment locks, and selected session extracts. Their actual payloads and
an independent Git-history bundle are distributed with the
[recovery release](https://github.com/memo-ozdincer/restriction/releases/tag/recovery-2026-11-18).
Large weights and installed runtime/toolchain trees remain local, explicitly
inventoried. This is not a ready-to-run GPU environment or a complete backup
of every missing Codex session. All seven release assets were downloaded back
and their checksums verified. A separate checkout restored from the Git bundle
passed all 197 tests, including restored contract-evidence checks, using the
existing pinned cluster runtime. Publication hashes and URLs are in
`research/recovery/2026-11-18/github-publication-receipt.json`.

## October 28 recovered-session documentation

The historical research and the September 21 recovery model's contribution are
documented with commit and artifact evidence in
[`research/RECOVERED_MODEL_WORK_2026-10-28.md`](research/RECOVERED_MODEL_WORK_2026-10-28.md).
The recovery published the late verifier benchmark result in `c785aeb`; it did
not complete C5 or repair Codex's history database. This is a documentation-only
milestone and does not change the current experiment gates or queue.

## October 26 primary-source follow-up

The frontier research note now includes a negative OpenAI result on midtraining
persistence, Anthropic's distinction between production SFT+RL and an SFT-only
scaling study, on-policy teacher feedback, and evidence that transfer can depend
on evaluation cues. A direct Noam Brown interview is labeled as researcher
testimony rather than a causal ablation. These sources strengthen the existing
final-pipeline, same-information, and statement-only evaluation requirements;
they do not change the queued experiment. The worktree and live job/launcher
were revalidated while waiting. No fresh model result exists yet.

## October 26 checked interfaces and production-validation correction

CPU instruments now support persistent exact-source Lean replay and explicit
closed theorem/adapter certificates. The replay demonstration reconstructs a
pre-tactic state in a fresh session and rejects foreign handles, mismatched
environments, and tested multiple-goal/shared-metavariable boundaries. It
deliberately refuses all arbitrary proof cuts. The closed-contract check accepts
an atomic integer shear and compatible adapter, preserves renamed binders,
distinguishes changed types/values, and rejects missing premises, incompatible
outputs, `sorryAx`, and a fresh untrusted axiom. These are instrument results,
not learned procedures. No contract training bank or new model run exists.

Independent production verification found an authoring mismatch: the four
rational witnesses used `ne_of_gt`, which becomes ambiguous under production's
`open Nat`. The frozen combined authoring file did not open that namespace.
An explicit witness-only erratum qualifies those three names per proof as
`_root_.ne_of_gt`; every original task statement, model input, and verifier
byte remains unchanged. All sixteen repaired-or-original witnesses and the
atomic contract now pass individually; the `sorry` control is rejected. Both
the initial failure and corrected run are preserved. This validation used 41
Lean calls including diagnosis and failures, with no model generation.

All 196 project tests pass, including actual closed-contract evidence readback.
Evidence is in `results/procedure_repl_instrument_20261026.json`,
`research/contracts/check_results_2026-10-26.json`, and
`results/procedure_transfer_production_check_20261026.json`. Operational source
snapshots and the witness erratum are under `research/instrument_snapshots/`.

Decision D-120 distinguishes learning to create useful interfaces from learning
to finish supplied interfaces, and distinguishes frontier-guided data acquisition
from the RL update. The pending `57b2d30` base screen and its gate are unchanged.
Job1176227 and its one-shot launcher were revalidated live; the job was still
pending. The next learning decision requires that screen's actual evidence.

## October 26 conditional training and transfer preparation

The next-stage implementation is ready, conditional on a successful authenticated
base screen. No real training panel, training run, or trained-model evaluation has
been launched. `research/EXECUTION_TRAINING_PROTOCOL_2026-10-26.md` fixes 1,024
fresh rollout tasks / 32,768 proposals per arm, with identical per-theorem
exposure. The practice arm reserves half its tasks for eligible weak prefixes;
the root arm receives only theorem starts. Diagnostic outcomes cannot select
training rows. Both arms restart from the pinned pristine base.

Explicit optional telemetry now distinguishes actual optimizer updates from
gradient skips, and records admitted groups, optimized tokens, and residual
buffered samples. A completed step-64 actor must pass full checkpoint and runtime
authentication before the new diagnostic runner accepts it. That runner supplies
the original 168 diagnostic root/prefix tasks with 32 attempts each, authenticates
sample-only execution, and records zero updates. The paired comparison reports
theorem-balanced effects and uncertainty with the existing practical thresholds;
it does not infer model identity from statistics or claim compositional OOD.
All 179 project tests pass in the pinned bundle environment. The queued base
screen continues to use its unchanged, read-only `57b2d30` snapshot.

For the subsequent higher-upside composition track,
`research/PROCEDURE_TRANSFER_DESIGN_2026-10-26.md` specifies checked procedure
contracts and same-information RL, replay/SFT, and retrieval controls. Sixteen
evaluation-only tasks are frozen at `../runs/procedure-transfer-panel-20261026`.
Their authored witnesses compile together in the pinned Lean environment, and
their exact model inputs contain no witnesses or proof prefixes. The tasks have
four correlated schemas in two domains: repeated integer updates/invariant
consequences and rational-iteration side conditions. They are a small synthetic
stress probe, not sixteen independent discoveries or a replacement for the
original 64-theorem primary diagnostic. No model has run on them. Compact
preparation evidence is `results/procedure_transfer_panel_20261026.json`.

## October 26 procedure-execution research program

The user authorized a new, ambitious research track focused on major training
mechanisms and transfer, with a persistent `def-zhijing` GPU workspace and
continued attention to current OpenAI/Anthropic RL evidence. The priorities and
prospective gates are in `research/PARADIGM_PROGRAM_2026-10-26.md`; this replaces
the immediate-work ordering in the older roadmap without redefining past runs.
Protected practice from verified partial proofs is first, checked subproof
contracts/composition second, and competence-preserving updates conditional on
observed interference. Another C5 retry or diversity-cap sweep is not queued.

Workspace job `1176227` requests four H100s, 96 CPUs and 24 hours under
`def-zhijing`. It remains pending at this update. A Python keeper holds the
allocation for manually launched work; no scientific experiment has run yet.
See `research/GPU_WORKSPACE_2026-10-26.md` for submission provenance.

The frozen panel has 256 practice and 64 disjoint diagnostic theorem identities,
432 practice prefixes and 104 diagnostic prefixes, all from the historical C0
training archive. The initial screen requests 16 attempts per practice prefix
and 32 per diagnostic root/prefix: 12,288 generated attempts, with no weight
updates. Fresh full-witness and prefix-alone Lean checks precede generation.
The panel is local at `../runs/execution-pilot-panel-20261026`; its manifest
SHA-256 is `c5513992dc40cda4f62896c2b53b5c4509f2d5934b245b2477da71b2a17fc0b8`.
Compact preparation evidence is `results/execution_pilot_panel_20261026.json`.
No conditional-execution, transfer, or breakthrough result exists yet.

An optional `proof_prefix` path preserves generated suffixes as the only action
tokens, verifies the assembled proof, and records conditioning and sample
identity. Missing/empty prefixes preserve the original path. Pilot padding is
explicit in sample-only accounting and refused during training. The new panel
builder and analyzer authenticate source proofs and keep diagnostic outcomes
out of the train-only signal gate. Historical verifier correctness and frozen
C0–C5 definitions remain unchanged.

Bundle-environment project tests passed: 142 tests. Initial test discovery
without `DEEPSEEK_PROVER_ROOT` could not import the external verifier; rerunning
with the pinned bundle verifier and Lean environment resolved that setup
failure. The tests validate code paths and accounting, not GPU execution or
the scientific hypothesis.

Implementation commit `57b2d3013e6888dee4a4ad7520252ae4c47791e2` is pushed to
GitHub. The one-shot screen waiter is running on `trig-login01`, PID 3116796,
with a read-only snapshot of that commit. Its durable state is
`../runs/execution-workspace-watch-20261026-1176227/status.json`; the expected
screen output is `../runs/execution-base-screen-20261026-1176227`.
At October 26 20:28 EDT it is waiting for the pending allocation, with no
launch attempted. It will SSH into the assigned node once, verify allocation
membership and the frozen inputs, run witness checks and the base screen, then
analyze complete outputs. It starts no training and does not retry uncertain
launches. The scheduler's then-current start estimate was 23:36 EDT, which can
change. Continuation requires reading the saved status and evidence, not
launching a duplicate watcher or allocation.

## October 4 actor-loaded C5 feasibility result

The authorized `def-zhijing` full-node workspace `1018446` ran on `trig0012`
from October 2 22:15 to October 3 22:15 EDT. Its bounded C5 diagnostic loaded
the actor and reached completed step 20 at the registered stop boundary in
2,863 seconds. Slurm marked the later 24-hour `sleep infinity` workspace
TIMEOUT as expected; this is not the diagnostic outcome. The diagnostic sent
SIGTERM after step 20; the child ended with an abort code during teardown.

The frozen operational evaluator passed proposal, blocking, and memory
integrity: 512 proposals accounted for at each step, every blocked correct
proposal reward-rejected, no detected OOM or worker death, at least 559.648
GiB node memory available, and peak sampled GPU use 62,337 MiB. It failed the
predeclared throughput screen: 64-worker verification totaled 1,646.096
seconds versus 1,562.274 seconds in the historical 32-worker C5 first-20
prefix, a 0.949x ratio. The rough 604-step timing screen gives 26.097 logged
hours, above the 22-hour margin target; it is not a full-run forecast.

Post-hoc decomposition shows that 18 of 20 batches together verified 1.441x
faster, while steps 3 and 6 took 331.573 and 339.086 seconds and erased the
gain. These two tails are consistent with the verifier's 300-second timeout
scale, but the partial run saved no proof-level verdicts, so their cause cannot
be established. The trajectories and physical nodes differ. The result
supports actor-loaded memory feasibility but does not support a 24-hour C5
restart or an exact worker-speedup claim. The compact frozen gate output is
`results/c5_actorloaded64_feasibility_1018446.json`; full logs and samples
remain local in `../runs/c5-actorloaded64-feasibility-20261002-1018446`.
See `research/C5_NEXT_GATE_2026-10-02.md` for source checksums and the next
discriminating question. Exact checkpoint recovery also remains unimplemented.

## October 2 continuation audit

The active branch matched its remote tip after a fresh fetch. Before new
submission, the Slurm queue was empty and no new Restriction-RL run appeared in
accounting or top-level run directories since the September 23 recovery audit.
Pinned bundle preflight and all 93 project unit tests passed. The user then
authorized a full-node `def-zhijing` workspace. Current job `1018446` was
submitted for four H100 GPUs and 24 hours, with `sleep infinity`, persistent
resource monitoring, and an automatic bounded actor-loaded C5 64-worker
diagnostic. It is pending at this update; the diagnostic has not started.
Initial job `1018353` was canceled at zero runtime to make the diagnostic
automatic because the login shell blocks `srun`. The
question, approximate runtime-margin calculation, limits, and execution
details are recorded in `research/C5_NEXT_GATE_2026-10-02.md`. Exact
checkpoint recovery remains unimplemented, so a full C5 restart is still
premature.

## September 23 recovery and no-new-run audit

The previously unresumable Codex project's raw JSONL transcript is intact:
13,853 records parse successfully, with SHA-256
`06265991a7f0081264cee8a4da61c56316b4042563d4c3559965572c8c449720`.
The direct-resume failure is confined to malformed Codex SQLite stores. The
main transcript ended while benchmark `918556` was pending; the separate
September 21 recovery session captured its successful completion in `c785aeb`.

After a fresh remote fetch, both local branches exactly match GitHub. The active
`work/dominant-mode-rejection` branch at `c785aeb` is a strict 117-commit
descendant of default historical branch `dominant-mode-blocking` at `db54771`;
there is no divergent commit to recover from the old branch. The default branch
was not changed. The Slurm queue is empty, accounting since September 21 shows
only the already-documented completed benchmark, and no new non-Git project
artifact exists after the recovery commit. No run or result was missed.

The remaining work is gated rather than active: C5 has no eligible full result;
64 verifier workers still require a separately authorized actor-loaded
feasibility check; exact checkpoint recovery remains unimplemented; and the
admission-aware soft comparator and ProofNet validation remain conditional
research directions, not queued jobs. See
`research/RECOVERY_AUDIT_2026-09-23.md` for transcript provenance, branch and
scheduler evidence, and the recovered unfinished-work inventory.

## September 21 verifier-concurrency benchmark result

Approved benchmark `918556` completed successfully in 19m36s. On four fixed
512-proposal C2/C3 panels, 64 verifier workers averaged 54.486 seconds per pass
versus 75.445 seconds for 32 workers: a 1.385x aggregate speedup, with panel
speedups from 1.303x to 1.464x. All counterbalanced repeats produced identical
verdict and failure-class outputs, with no parse failures or timeouts. Sampled
model-free node memory retained substantial headroom, but does not establish
actor-loaded training safety. The outcome supports a separately authorized
model-loaded feasibility check; it does not authorize or guarantee a full C5
restart. See `research/VERIFIER_CONCURRENCY_BENCHMARK.md` and the compact
artifact `results/verifier_workers_918556_summary.json`. Full outputs remain
local under `../runs/verifier-workers-benchmark-20260914-918556/results`.

## September 21 admission exposure in completed C2/C3 logs

The predeclared follow-up found 275 C2 and 347 C3 all-correct groups with both
frozen-archive blocked and alternative modes. These are 27.12% and 34.22% of
the 1,014 archive-eligible theorems, or 2.85% and 3.59% of all 9,655 groups.
On the saved samples, rejection would admit those groups while zero-advantage
blocking would discard them. Relative to soft admission, rejection also loses
14 C2 and 32 C3 groups containing only blocked correct proofs plus incorrect
proposals. These are same-sample admission counterfactuals, not C5 trajectory
or performance predictions. Archive, source proof/metric/config hashes, dataset
equality and C3 block counts were validated; one padding group per run is
excluded. No partial C5 proof-quality outcomes were analyzed. The compact
artifact and interpretation are in `results/training_admission_c2_c3_seed42.json`
and `research/SATURATED_PROMPT_MECHANISM.md`. All 93 tests pass. This motivates
admission-stratified interpretation of a future C5 result, not a new training
launch or a claim of superiority over soft exploration.

## September 21 saturated-prompt mechanism diagnostic

A hypothesis-first CPU diagnostic found a concrete admission difference:
under the registered advantage filter, C1/C2/C3 discard all-correct groups
before rank weighting; C5 admits them when blocked and alternative proofs
coexist, creating negative/positive advantages respectively. However, synthetic
C2 with the filter disabled also learns from unequal likelihood ranks on an
all-correct group. This is an implementation-order distinction, not proof of
blocking's superiority. Five tests execute the actual source selection block
and advantage method with synthetic archive/verifier inputs. No production
training code, frozen configuration, or queued job changed. See
`research/SATURATED_PROMPT_MECHANISM.md` for provenance, scope and the conditional
follow-up: distinguish reward rejection from newly admitted training groups
before attributing any eventual C5 benefit to exclusion itself.
All 89 project tests pass, including the five new mechanism tests.

## September 21 pristine-restart override guard

Recovery follow-up found a separate initialization safeguard gap: the parent
trainer accepts `override_resume_checkpoint` even when ordinary resume is
false, while the hard-blocking guard previously checked only the configured
base path, ordinary resume and buffer resume. The Lean trainer now forwards
checkpoint/step overrides to that guard, which rejects any non-None override
for non-control hard-block runs. Explicit controls and disabled blocking retain
their previous behavior. Helper regression tests cover both override routes,
including empty/zero values; an AST wiring test checks the real trainer call.

This is a fail-closed initialization fix, not checkpoint recovery support.
No archived experiment revision or runner was changed. A search of project
scripts and tracked operational runners found no use of either override; no
claim is made that the bypass affected the recorded results. The registered
pristine-base requirement remains unchanged. Benchmark 918556 was rechecked
pending under def-zhijing, zero runtime; no new job was submitted.
Bundle-environment preflight and all 84 project tests passed. This validation
does not establish distributed resume safety or training runtime feasibility.

## September 20 checkpoint recovery source audit

Read-only inspection confirmed additional recovery hazards: latest-checkpoint
selection does not check save completion; absent buffers are treated as empty;
actor, buffer and proof saving have no shared commit boundary; generation has
a separate stored RNG stream. The audited source files match frozen C5 code.
`research/CHECKPOINT_RECOVERY_AUDIT.md` records source locations, a proposed
recovery contract, and crash-consistency/distributed trajectory/runtime gates.
These are requirements, not implemented or validated recovery. No training
code or queued job was changed. Benchmark 918556 remains pending under
def-zhijing with zero runtime at this audit.

## September 20 scheduler estimate

At the 16:23 EDT scheduler evaluation, job 918556 remains PENDING (Priority),
zero runtime, under def-zhijing. Slurm now projects a September 20 20:07 start
on trig0054, with a two-hour time limit. This is a mutable scheduler estimate,
not an allocation or a guaranteed completion time. No benchmark result exists
yet. The same job remains queued; no restart or resource change was made.

## September 20 equal-theorem overlap diagnostic

Benchmark 918556 was rechecked live: PENDING (Priority), def-zhijing, zero
runtime. No duplicate or full training retry was submitted. While waiting,
an exploratory CPU-only analysis tested whether the earlier C3 > C2 observed
base-overlap ordering was only a correct-sample weighting artifact. The
hypothesis and analysis definition were written before execution.

On 275 common solved theorems, macro tactic overlap is C1 72.23%, C2 61.31%,
C3 66.92%; exact-proof overlap is 14.88%, 7.70%, 10.83%. Both splits retain
the ordering. This strengthens the descriptive distinction, not a retention
or application benefit: C1 still overlaps most. Source hashes and finalized
metrics were revalidated; no new proof attempts. All 82 tests pass. See
research/BASE_OVERLAP_WEIGHTING.md and the compact per-theorem result artifact.

## September 20 documentation and account audit

User explicitly authorized continuous GitHub documentation, commits and pushes
under their name, with preservation of others' work. The standing workflow is
recorded in AGENTS.md. New commits use Memo Ozdincer's GitHub noreply identity;
old pinned commits retain their hashes and have a canonical .mailmap mapping.
Do not rewrite experiment commits just to change their author email.

Benchmark `918556` is still pending with zero runtime. Its account was changed
in place to rrg-zhijing September 16 with permission, and back to def-zhijing
September 20 per renewed user preference. The experiment and job ID are
unchanged. There are no benchmark results to report.

Publication verified: commit `c0d3d7471538789db407f7e704a1b143e9b5bc8d`
and the four earlier local commits were pushed to
`work/dominant-mode-rejection`, with no force push or default-branch change.
GitHub identifies the new commit's author and committer as `memo-ozdincer`.
All local research reports, comparison JSON, analysis code/tests, and eight
byte-checked operational runner snapshots are included. All 79 tests passed.

The [September 20 release](https://github.com/memo-ozdincer/restriction/releases/tag/audit-2026-09-20)
is published by `memo-ozdincer`. Its 47,703,750-byte archive contains 626
small run-evidence files; the 242,959-byte inventory identifies 320 excluded
run files. Both remote asset SHA-256 digests match the local files, and every
archived member's checksum was checked. Large checkpoints, datasets, raw
proposal logs, separate model weights and software environments remain local;
an inventory is not a backup. See `cluster/operational_snapshots/README.md`.
The first release-create request rejected a short target SHA without creating
a release; using the already-pushed branch target succeeded.

The user subsequently clarified that really large files need not be backed
up. Their exclusion is intentional and not a publication blocker. Continue
documenting their locations/provenance without uploading bulk model weights,
checkpoints or datasets solely for completeness.

## September 15 cautious continuation

At 13:22 EDT benchmark `918556` remains PENDING (Priority), zero runtime,
with no start estimate. No new training is submitted. The queued frozen
benchmark is unchanged. Four added integration tests run the actual driver
with a simulated verifier: identical inputs and counterbalanced scheduling,
retention of a completed pass after a subsequent backend exception, rejection
of input-log corruption before verification, and refusal to overwrite output.
All 79 tests pass. These are not real Lean throughput or OOM tests.

Before another full C5 attempt, require a demonstrated runtime margin and
checkpoint recovery validation. Saving only model weights is not validated
exact resumption: preserve/validate optimizer, scheduler, RNG, buffered data,
rollout state, proof logs, and step accounting as applicable. Do not silently
replace the uninterrupted comparison with a weight-only restart. The prior
final-only save schedule must not be reused for another long attempt without
an explicitly justified recovery plan.

## September 14 approved verifier benchmark

User approved the bounded 32/64-worker fixed-proof diagnostic, not another
full training run. Job `918556` submitted under `def-zhijing` with a two-hour
cap, pinned benchmark commit `26a8628a1f41be7586ec526ab5bb23acfb406b99`.
Uses C2/C3 training steps 100 and 550 (2,048 distinct proposals; 8,192
verification attempts in counterbalanced passes), identical verifier limits,
and per-pass durable results. Expected output directory:
`../runs/verifier-workers-benchmark-20260914-918556/results`.
No actor is loaded: replay memory headroom is not a full-training guarantee.
75 tests pass, selected batches each contain 512 unique proposal IDs, and
bundle-environment preflight passed. Initial pending job `918543` was canceled
at zero runtime to correct the preflight path before resubmission; no duplicate
benchmark is running. Pending replacement `918546` was also canceled at zero
runtime after finding the upstream lake path used a nonexistent home location.
The final runner applies an audited path-only patch to resolve lake through
the pinned ELAN_HOME, identically for both worker counts. See
`research/VERIFIER_CONCURRENCY_BENCHMARK.md`.

## September 14 terminal outcome and runtime diagnosis

Scheduler-confirmed: C5 `909982` TIMEOUT at 11:31:57 EDT after 24:00:24;
last completed step 571/604. Dependent comparison `910004` was CANCELLED
at 11:32:02 with zero runtime. No actor checkpoint, proof snapshot, finalized
metrics, or eligible C5 result exists. All user jobs were absent from the queue
at the 19:56 EDT audit. The running-job descriptions below are historical.

Timing-only analysis of steps 1–571 (hours, summed logged timers):

| Condition | Total step time | Generation | Verification | Actor updates |
|---|---:|---:|---:|---:|
| C5, 32 workers | 23.708 | 1.802 | 17.958 | 3.137 |
| C2, 64 workers | 21.824 | 1.314 | 15.638 | 3.881 |
| C3 | 18.827 | 1.298 | 13.664 | 3.069 |

Verification accounts for about 76% of C5 logged step time and is the main
runtime issue, not actor updates. These runs differ in generated proofs and
nodes; this is not causal evidence that worker count explains the difference.
C3's remaining-step schedule scaled by C5's prefix ratio estimates another
70 minutes, before finalization/checkpoint overhead. A plain repeat has no
demonstrated runtime margin and was not submitted.

Proposed next operational test, requiring a deliberate restart decision:
benchmark 32 versus 64 verifier workers on the same fixed existing proofs,
same node, memory limits, and timeout policy; compare latency, peak memory,
and pass/failure outcomes. C2's successful 64-worker run makes this plausible,
not proven. Do not shorten timeouts or change the proposal budget to fit.
Separately, exact resumable checkpointing requires optimizer/scheduler/RNG
and rollout-state validation, not just more frequent weight exports.

## September 14 runtime risk audit (10:17 EDT)

C5 `909982` remains RUNNING at step 544/604 after 22h45m; dependent
comparison `910004` is pending normally. Recent-window estimates require
133–147 more minutes, versus approximately 74 minutes until the 11:31:33
deadline. Matched-C3 prefix scaling estimates 139 minutes. These are timing
projections, not terminal-state evidence; do not restart or cancel as if the
job already failed.

Read-only scheduler inspection confirms a 24-hour maximum on all production
partitions listed, so there is no ordinary longer partition to switch to.
The frozen run saves its actor/proof snapshot at step 604 and no intermediate
checkpoint is currently present. No supported signal-triggered checkpoint
handler was found in the trainer. Do not inject code into the live process,
silently change its scientific settings, or substitute a partial model for
the registered result. An administrator-approved extension would require
external coordination; no such request has been sent by the agent.

Checkpoint-continuation audit: the frozen actor worker's `save_checkpoint`
in `verl/workers/fsdp_workers.py` saves model weights and tokenizer, not
optimizer/scheduler/RNG state. The trainer separately saves the pending train
buffer. Thus merely increasing checkpoint frequency in a future attempt
would not establish exact uninterrupted-equivalent resumption. A resumable
training change would need explicit implementation and validation, rather
than silently treating a weight reload as continuation of this comparison.
The inspected worker/trainer files match the live frozen commit.

## Authorized C5 restart — September 12, 17:14 EDT

The user explicitly approved restarting C5 and the C2 comparison. Fresh jobs
under `def-zhijing`: training `909982` (pending priority), then pass@128,
C2/C5 comparison and preserved C5/C3 training analysis in `910004`
(`afterok:909982`). Initial follow-ups `910001` and `910002` were canceled
at zero runtime to consolidate analysis and avoid a separate GPU allocation
for CPU-only analysis. No separate matched-control restart.
This supersedes the C5-awaiting-approval statements below.

Training uses the untouched registered retry-7 directory and frozen runner
SHA `317be131c461f698c29915856b0aa4e4556868678f8fc8de019e39a25362d990`.
Analysis/evaluation condition support is pinned at local commit
`a51fff96ce424773bec594c9ab1a893a2bc9837c`; 73 tests pass. Training C5/C2
parquet hashes match (`502d3216ced1829a996869fe31400cece726ac83e0fb469bda0cd9d79961382a`),
and C5 evaluation matches the frozen panel
(`f9fb4d92b529499fa684f81a01a51249a2b9e1736cf50412ca374f11dbf4d840`).
The evaluation runner is `/scratch/memoozd/rrl/run_eval128_c5_and_compare_20260912.sh`,
SHA `89e63ea01781df08c00f569fa570896a354d15040c2fe1c739bffd6caac5987f`.
It finalizes real C5 metrics before loading C0/C1/C2/C5 into the comparison;
no relabeling of a C3 result substitutes for C5. Training/analysis must finish
and pass validation before any C5 performance claim is eligible.

Monitor the existing registered C5 runtime feasibility gates; earlier retries
did not establish reliable completion within 24 hours. Queue estimates are
not guarantees. The optional `--kill-on-invalid-dep` flag was rejected by the
cluster wrapper before job creation; dependencies were submitted without it.
If training fails, inspect/cancel these exact dependent jobs as appropriate
rather than leaving `DependencyNeverSatisfied` entries indefinitely.

## September 12 live audit

C5 readiness audit: D-112 requires explicit restart authorization. The old
dependent analysis covers C5/C3 training only, not C5/C2 held-out comparison;
the latter still needs an authorized run and analysis chain. Existing C5 and
C2 launchers share principal optimizer settings but use 32 versus 64 Lean
workers. Details are in `research/C2_C3_PROOF_CHARACTERISTICS.md`.

Future scheduler submissions should prefer `def-zhijing`, per the user's
September 12 instruction. Existing running evaluation remains uninterrupted.
The symmetric training-support audit in `research/CAPABILITY_RETENTION.md`
finds complementary C3 patterns, but more C2-only recoveries at every checked
base-frequency threshold; it does not establish superior retention by C3.

C2 training job `902537` completed September 11 after 23:11:43; all 604 steps
and 308,960 registered proposals finalized. Its pass@128 evaluation `902538`
completed on `trig0026` September 12 at 15:52:29 EDT, elapsed 08:31:13,
Slurm exit 0. Both frozen comparisons completed and the allocation ended.
Matched control `875440` and C5 `876746` remain canceled, with no eligible full
result. The historical zero-runtime C2 status below is superseded here.

The frozen training comparison, executed to a separate run-local audit file,
favors C2 over C3: 75,180 versus 53,825 correct modes, and 7.4585 versus
5.4732 expected modes at 16 correct draws. This result concerns C3's zero-
advantage blocking, not C5 reward rejection. The capability-retention
application, focused literature evidence, preliminary dataset-overlap audit,
and next discriminating comparisons are documented in
[`research/CAPABILITY_RETENTION.md`](research/CAPABILITY_RETENTION.md).

## Completed

The proof-level follow-up is documented in
[`research/C2_C3_PROOF_CHARACTERISTICS.md`](research/C2_C3_PROOF_CHARACTERISTICS.md).
C3 has more observed base overlap than C2, but C1 has more still; inspected
recovery examples include redundant arithmetic steps. C2 has a shorter minimum
correct proof on 132 common-solved theorems versus C3's 84 (60 ties).
Neither singleton exclusive solve was observed in base or C1. These findings
do not identify a C3-specific semantic capability-retention benefit.

Final held-out comparison favors C2: 12,006 versus 10,444 modes;
10.9667 versus 10.1568 expected modes at 16 correct draws on 259 common
eligible theorems. Both solve 277/467, with one exclusive single-observation
solve each. Symmetric recovery reveals representation-sensitive complementarity:
C3 recovers more singleton-inclusive exact base strings missing from C1,
but C2 recovers more tactic modes and more repeated-support patterns overall.
The new symmetric held-out analyzer and its tests bring the suite to 71
passing tests. The final-evaluation section of the capability report records
details and artifact hashes; this is not evidence about C5 reward rejection.

- [x] Provisioned and validated the Lean, veRL, Ray, and DeepSeek-Prover
  environment on H100 nodes.
- [x] Verified unchanged base-model inference and standard-GRPO training.
- [x] Implemented deterministic proof canonicalization and tactic signatures.
- [x] Implemented a persistent, checksummed dominance archive.
- [x] Integrated hard dominant-mode blocking behind a configuration flag.
- [x] Enforced pristine actor and reference restart for Restriction-RL.
- [x] Added proposal-level block decisions and complete physical compute
  accounting.
- [x] Added behavioral coverage for canonicalization, archive persistence,
  threshold boundaries, blocked advantages, incorrect advantages, all-blocked
  prompt skipping, disabled-feature equivalence, and restart enforcement.
- [x] Built the C0 archive from all 9,655 training theorems and 308,960
  proposals.
- [x] Completed full standard-GRPO and Restriction-RL training runs.
- [x] Completed fresh pass@32 evaluation on registered-valid and miniF2F-test.
- [x] Completed the frozen C0/C1/C3 pass@128 evaluation and deep accumulation
  analysis.
- [x] Completed paired theorem-level, rarefaction, concentration, training
  momentum, and base-mode recovery analyses.
- [x] Completed an exploratory symmetric concise-novel-proof and sampled-
  recovery analysis with auditable proof examples.
- [x] Assembled and relocation-tested a self-contained transfer directory with
  repository history, datasets, base/C1/C3 weights, run evidence, Lean and the
  built verifier, and the exact PyTorch/CUDA Python environment.

## Headline result

At the same 308,960-proposal training budget, Restriction-RL produced 53,825
distinct correct tactic signatures versus 34,336 for standard GRPO, a 56.8%
increase. It also produced 111,570 exact correct proofs versus 66,515, a 67.7%
increase.

Across 467 held-out theorems at pass@128, Restriction-RL produced 10,444
correct tactic signatures versus 8,468 for standard GRPO (+23.3%). It solved
277 theorem/split pairs versus 275.

At exactly 16 correct held-out draws, Restriction-RL has 10.18 expected tactic
modes per theorem versus 8.95 for standard GRPO (+13.7%, paired
`p = 1.79e-29`). The advantage grows to 17.1% at 32 correct draws and 20.4% at
64. Its C3-over-C1 coverage direction is positive at every frozen
representation resolution, from first tactic head through exact normalized
proof; this does not make tactic signatures semantic proof strategies.

The exploratory concision panel finds a real but metric-dependent qualitative
signal. C3 has fewer parsed top-level tactic heads in its shortest sample on 44
common-solved theorems versus 24 for C1, with 207 ties; C1 has the shorter
minimum generated-token proof on 123 versus 88, with 64 ties. The strict symmetric `CNP@128`
metric is essentially even at 25 C3-over-C1 versus 24 C1-over-C3. C3 alone
solves `aime_1983_p1` and `numbertheory_notequiv2i2jasqbsqdiv8` in the frozen
128-draw sample. These are concision and sampled-support findings, not an
automatic judgment of mathematical elegance.

The 25 C3-favored CNP theorems contain 26 qualifying tactic modes absent from
both C0 and C1, plus 21 C0 modes absent from C1 and recovered by C3. Eleven of
the recovered concise modes appeared at least twice under C0, five at least
four times, and two at least eight times. These mode counts must not be
reported as theorem counts.

Restriction-RL recovered 42.9% of base-policy tactic signatures observed at
least twice but absent from the standard-GRPO pass@128 sample. Recovery reached
70.9% for signatures observed at least four times and 82.1% at least eight
times in the base distribution.

Machine-readable results are in:

- `results/registered_c0_c1_c3_seed42.json`
- `results/registered_c0_c1_c3_seed42_pass128.json`
- `results/registered_c0_c1_c3_seed42_pass128_accumulation.json`
- `results/proof_elegance_c0_c1_c3_seed42_pass128.json`
- `results/theorem_selection_c1_vs_c3_seed42.json`
- `results/training_dynamics_c1_vs_c3_seed42.json`
- `results/registered_c0_c1_c3_seed42_pass32_accumulation.json`
- `results/c0_crossfit_blocking.json`
- `results/reward_rejection_replay.json`
- `results/c5_reward_rejection_smoke_seed42.json`

## Completed pass@128 campaign and execution history

Fresh matched pass@128 evaluations evaluate 467 theorems with 128 proposals per
theorem, or 59,776 proposals per condition.

- Jobs `20173754` and `20173755` received allocations on August 27 but stopped
  before model-worker creation because the reusable launcher omitted the
  sample-only `algorithm.adv_estimator=grpo` override recorded in D-033. They
  produced no proof snapshots or scientific results.
- Their finalizers `20173757` and `20173758` failed closed as designed.
- The matching pending C3 job `20173756` and finalizer `20173759` were
  cancelled before allocation on August 31.
- D-035 records the fix, regression test, and requirement for fresh C0/C1/C3
  retry directories.
- Source-cluster retry jobs `20914996`, `20914997`, and `20914998` and their
  finalizers did not transfer as live scheduler state; their IDs are historical
  only on this destination.
- D-045 originally split C0 from a sequential C1/C3 pass@128 workbench.
  D-047 now assigns C1, C3, and C0 separate full-node allocations after the
  destination memory ceiling made 64-worker verification unsafe. Every fresh
  condition uses the same frozen scientific payload and 32 verifier workers,
  finalizes and validates independently, and retains its allocation with
  `sleep infinity` for visible adjustment.
- D-046 records an operational failure at the start of job `868001`: the
  transferred Ray `gcs_server` and `raylet` lacked execute bits. The first C1
  attempt failed during `ray.init`, before model-worker creation or any proof
  snapshot, and is permanently excluded. Their original hashes were preserved
  while restoring user execute permission; a node-local Ray smoke passed.
  Fresh `retry2-rayexecfix` then loaded both models but exposed the same
  transfer defect on Triton's `ptxas` at the first forward pass, again before
  any proof snapshot, and is also excluded. A complete standalone-ELF audit,
  explicit permission restoration, and compiled GPU smoke pass. Fresh
  `retry3-nativeexecfix` generated successfully but exposed the frozen
  launcher's missing legacy Lean-home path: three batches produced only
  verifier system errors and were stopped. Linking that absent path to the
  pinned bundled Elan runtime made the verifier's known-correct upstream smoke
  pass completely. Fresh C1 `retry4-verifiersmoke` then confirmed healthy
  generation and verification for three batches, but 64 verifier workers
  exhausted the 755-GiB node during batch 4 and Ray killed all four model
  workers. It was stopped without a final proof snapshot and is permanently
  excluded. Repository and pending-workbench preflights cover Ray, Triton,
  PyTorch's native helper, the compiler boundary, and the frozen verifier-home
  contract.
- D-047 records the memory recovery before another scientific retry. A
  32-worker replay of the exact 128 frozen proofs around the failing batch
  reproduced all four historical correctness counts exactly, raised no
  verifier exception, and peaked at 461.2 GiB, leaving 294.3 GiB available.
  The remaining C1, C3, C0, and matched-control runs therefore use the same
  validated 32-worker infrastructure setting in separate allocations.
- C1 `retry5-workers32` crossed the old batch-4 boundary but is excluded. At
  step 32, Ray reported 754.64/755.57 GiB used and killed the main task; its
  inherited verifier workspace occupied 566 GiB in tmpfs despite the sparse
  source occupying only 4.3 GiB. Retry6 passed sparse staging at 4.34 GiB but
  failed before worker creation on an overlong Ray socket path. Retry7 fixed
  both startup defects and completed nine batches, but was proactively stopped
  when independent C0 retry2 proved that an initially 4.4-GiB verifier
  workspace can grow to 566 GiB during access: C0 completed step 31 and then failed
  step 32 at 718.46/755.64 GiB plus tmpfs `No space left on device`. D-053
  therefore places verifier workspaces on disk-backed `/tmp`, retains the
  validated 32-worker cap by default, and keeps only Ray IPC/caches in short
  `/dev/shm` paths. C1 retry8 subsequently completed 86 batches, but batch 87
  drove 32 concurrent Lean
  REPLs to about 21--22 GiB RSS each; Ray killed the main task at
  739.19/755.57 GiB. The immutable finalizer produced no result, and all 44,032
  partial proposals are permanently excluded. D-073 uses the still-retained
  job `868001` for a fresh C1 retry9 with only verifier concurrency reduced to
  16. Observed memory projects near 350 GiB for the pathological batch, and
  measured timing projects 10.83 hours against 15.15 hours remaining. No prior
  proposal is reused. Its first five steps then matched retry8 exactly on every
  scientific field. The batch-4 stress case completed all proposals at a
  334.93-GiB peak; the observed 1.5689 verifier-time ratio updates the full-run
  projection to 8.57 hours with about 6.5 hours of hard-limit margin. C0 retry3
  independently failed at 739.24/755.64 GiB in the same batch 87 after 86
  complete batches. D-075 excludes that partial, proactively stops C3 retry2
  at 82 complete batches before the now-predictable boundary, and applies the
  validated 16-worker containment to fresh C0 retry4 and C3 retry3. C3 retry3
  is live in retained job `868228`; complete-node 23-hour C0 job `870055`
  allocated on `trig0045` under `rrg-zhijing`. C0's first five batches match
  retry3 exactly; C3's generated mode totals match retry2, while two borderline
  batch-4 Lean timeout outcomes differ. Peaks were 329.17 and 344.18 GiB and
  projected totals are 9.22 and 7.89 hours. D-067 and D-068 make 24-hour
  matched-control retry `869225` eligible. D-078 replaces its zero-runtime
  32-worker evaluation job with dependency-bound 16-worker job `870226`,
  matching C3 for the held-out panel. D-066 makes 24-hour C5 retry `869132` eligible.
  All fresh directories refuse reuse.
- D-056 refines the operational diagnosis: the authoritative verifier is only
  about 4.3 GiB by both allocated and apparent size, so sparse holes alone
  cannot explain a 566-GiB destination. The nodes instead allowed unlimited
  multi-gigabyte core dumps from repeatedly terminated Lean REPL processes,
  using the job-local `core.<host>.<exe>` pattern. The failed expanded trees
  were already removed, so this mechanism is strongly indicated rather than
  directly proven. Core size is now zero for all live C0, C1, and matched-
  control process trees and is inherited by every pending launch; disk-backed
  verifier staging remains as independent containment.
  Both recovered evaluations subsequently crossed batch 4: C1 reproduced its
  historical 273-error and 1,659-cumulative-mode counts exactly at a
  583,052,864-KiB peak, while C0 reproduced 1,998 cumulative modes with one
  timing-sensitive verifier error differing (323 versus 324) at a
  545,911,400-KiB peak. Both returned to about 110 GiB used and continued.
  They have now also crossed the exact batch-32 boundary where the preceding
  C0 retry exhausted tmpfs and the preceding C1 retry was stopped to avoid the
  same failure. C1 batch 32 completed in 534.5 seconds with 395 verifier errors
  and 12,501 cumulative unique modes at a 530,529,524-KiB peak; C0 batch 32
  completed in 545.7 seconds with 499 verifier errors and 15,830 cumulative
  unique modes at a 474,690,440-KiB peak. Both returned near 110 GiB used,
  both disk-backed verifier trees remain exactly 4,555,536 KiB, all sampled
  live Lean workers retain zero core limits, and neither log contains a fatal,
  space, or OOM signature. They continued through batches 40 and 32
  respectively; final registered results do not yet exist.
- C3 pass@128 job `868228` started on H100 node `trig0016` at
  2026-09-01T01:32:05-04:00. Its persistent watcher launched immutable runner
  `dc4090d4...`, staged the verifier at 4,555,536 KiB on disk-backed `/tmp`,
  and verified a zero inherited core limit in both the runner and Ray main
  task. The first complete 512-proposal batch recorded 304 verifier errors,
  208 correct proposals, 487 unique tactic signatures, zero evaluation-time
  blocks, and 367.9 seconds including the startup tail. Node use returned to
  about 114 GiB and no error signature appeared; no finalized C3 result exists
  yet.
- D-042 records the destination memory adaptation: `compute_full_node` grants
  the complete 770,000-MiB physical node, which is the largest available on
  this cluster rather than the source cluster's 1-TB request. Jobs `868001`,
  `868049`, `868076`, and `868228` each request all 770,000 MiB, 96 CPUs, and
  four H100s; memory use and OOM state must be monitored and any incomplete run
  remains excluded. D-047 supersedes the unsafe 64-worker destination setting
  with the targeted 32-worker replay.
- D-038 freezes the pass@128 accumulation, correct-draw rarefaction,
  concentration, suppression/recovery, and proof-representation sensitivity
  panel before any destination pass@128 result exists. The implementation
  reproduces the finalized pass@32 metrics and registered paired test exactly.
  D-043 materializes that pass@32 baseline as a checksummed result before the
  pending pass@128 payload starts.
- D-057 binds completion of all three finalized pass@128 runs to the unchanged
  D-038 analysis at execution snapshot `8dc7563`. A persistent result watcher
  writes `registered_c0_c1_c3_seed42_pass128.json` and
  `registered_c0_c1_c3_seed42_pass128_accumulation.json` atomically only after
  all proposal, proof-log, parquet, classification, and completion gates pass.
  Its pre-result smoke failed closed and produced no output. D-065 corrects
  only its orchestration status gate to recognize the upstream registered
  post-completion sentinel exit `1`. D-073 reroutes that unchanged frozen
  analysis from excluded C1 retry8 to eligible retry9; runner `a48dee62...`
  and watcher `28030377...` retain every scientific validation gate.
  D-069 adds a separate resource-release watcher: only after both registered
  pass@128 outputs reproduce every eligible source path, completion marker,
  metrics hash, and proof-log hash will it cancel the three otherwise-idle
  retained workbenches. This cannot alter an evaluation or analysis and may
  free complete H100 nodes for the pending C5 and matched-control retries.
  D-070 supersedes that conservative waiting rule before any release: each
  node may now be freed immediately after its own finalized metrics, sentinel,
  proposal accounting, parquet, proof-log, manifest, and hardware hashes pass
  independently. D-073 reroutes only its C1 source path to retry9. It also
  waits for the finalizer's terminal log record and
  completion appendix, preventing a metrics-write race and correcting only the
  stale `running` metadata status after completion. The joint D-038 analysis
  still waits for all three durable sources and is unchanged.
- D-039 registers the full seed-42 C3-matched no-blocking control needed to
  isolate blocking from C1/C3 optimizer differences. Its launcher is tested to
  match every non-blocking C3 trainer argument. Destination job `868049` is
  queued for a separate 23-hour four-H100 full-node allocation from execution
  snapshot `8dc7563`; it has not yet produced data. Its fresh runner SHA-256 is
  `2fe8bdf5564481fffb513922498f4f6ea042a3949cfc07c9de3b76c420145609`
  and records the complete native-runtime checks and shared 32-worker verifier
  setting. Its frozen scientific payload is unchanged.
- D-040 freezes the paired training, correct-draw rarefaction, concentration,
  C0-recovery, and archive-eligibility analysis before control data exists.
  Its end-to-end surrogate validation reproduces the existing C1/C3 artifact.
  D-058 now binds finalized control training to that immutable panel and writes
  `c3_vs_matched_control_training_seed42.json` atomically.
- D-064 protects the matched-control training result without changing the live
  trajectory. At step 116, the control had used 4.63 compute hours; scaling the
  completed C1/C3 remaining-step schedules by the observed destination
  32-worker slowdown projected only about 10--20 minutes of margin in job
  `868049`. Actor-only checkpoints cannot preserve optimizer/scheduler state,
  so resume was rejected as scientifically ineligible. Fresh 24-hour job
  `869225` is dependency-bound by `afterany:868049`: after the retained
  workbench ends, it first validates any complete primary with the frozen
  training loader and exits without retraining; only incomplete/ineligible
  primary artifacts start the identical pristine retry in a new directory.
  Immutable runner SHA-256 is
  `2120c329c85ffa12bc0b43a50dfc9bc8069771b90c2e3631e0221e256dd06430`.
  D-064 also corrects the training-analysis execution gate: successful upstream
  completion is the registered sentinel exit `1`, not zero. Sentinel-aware
  runner `da060659...` and watcher `bb1babac...` now wait for finalized metrics
  before executing the unchanged D-040 panel; the stale watcher was stopped.
  At step 130, D-067 supersedes continuation of the 23-hour primary: its
  cumulative 1.176 destination/C3 schedule ratio projected about 23.36 total
  allocation hours, roughly 21 minutes beyond the hard limit. Slurm denied a
  scheduler-only extension without changing job state. Primary `868049` is
  therefore stopped before any final metric, its partial trajectory is
  permanently excluded, and the already-frozen pristine 24-hour job `869225`
  is released and eligible. No partial optimizer, actor, rollout, or proof
  state is reused. D-068 reroutes the unchanged D-040 training analysis and
  D-041 held-out evaluation/analysis to that single eligible retry. The stale
  delayed primary-evaluation allocation is cancelled before runtime; its
  replacement job `869396` was dependency-bound by `afterok:869225` and used a
  fresh run directory with the same registered parquet and evaluation payload.
  D-078 cancels it at zero runtime after timeout evidence showed verifier
  concurrency must be matched, replacing it with 16-worker job `870226` and a
  new fresh directory while preserving the dependency and scientific payload.
  Retry-aware D-040 and D-041 watchers are live; the primary-bound watchers and
  obsolete evaluation launcher were stopped.
  D-071 restores the frozen finalizer-recognized prepared status line in the
  pending control and C5 retries and retry-derived control evaluation metadata,
  while retaining queue and eligibility state as separate bullets; finalized
  metadata will therefore transition cleanly without changing any artifact or
  runner.
- D-044 hardens the registered analyzers before either destination job starts.
  Training and evaluation inputs must now reproduce finalized condition,
  classification, completion, proposal, padding, parquet, and proof-log hash
  invariants; the matched control must additionally have zero intervention
  counters and no archive. All 36 project tests pass, and the stricter loaders
  reproduce the completed training and pass@32 findings exactly.
- D-041 freezes the matched C3-versus-control held-out accumulation,
  rarefaction, theorem-selection, concentration, and representation panel.
  Evaluation preparation/finalization now accepts the control as a distinct
  no-update condition; no matched held-out data exists yet. D-049 supersedes
  the attached evaluator after observed control timing projected only about
  3.5 hours remaining, below D-045's ten-hour gate. A separate delayed 23-hour
  workbench will wait fail-closed for finalized training, validate the zero-
  intervention control, and run the identical 32-worker pass@128 payload. Job
  `868264` is eligible from September 1 at 17:00. Its
  runner SHA-256 after the D-053 disk-staging hardening is
  `2dbc8208e357cd3dd6cdd48e69cec2f98ee2752cacacaca3652eb4de21f39eff`.
  A separate D-058 result watcher binds finalized C3 and control evaluations to
  the unchanged held-out panel and writes
  `c3_vs_matched_control_heldout_seed42_pass128.json` atomically. D-065
  corrects only that watcher's orchestration status gate to require the exact
  upstream sentinel exit `1`; sentinel-aware runner `3e7b7e91...` and watcher
  `8f86fbfe...` are live and continue to fail closed until both registered
  evaluations finalize.
- The completed control and evaluations will determine whether the smallest
  decisive follow-up is replication, mechanism diagnosis, the registered
  StableTopBlock-Restart ablation, or a workload with richer proof variation.

## Experimental work branch: C5 reward rejection

Branch `work/dominant-mode-rejection` implements a stronger, separately named
exploration intervention. Lean correctness remains unchanged and is persisted
as `correct`. When a correct rollout matches the archived dominant tactic
signature, C5 marks it `training_accepted_correct=false`, assigns it binary
training reward zero, and lets ordinary group-relative normalization make it a
negative example whenever an alternative correct rollout is present. C3's
existing `zero_advantage` behavior remains the default.

The pre-run counterfactual replay is frozen in
`results/reward_rejection_replay.json`. Of 917 C3 training theorems with a
blocked rollout, 859 also had an alternative correct rollout. Those groups
contained 12,405 blocked correct and 11,598 alternative correct rollouts; the
proposed reward rule would assign mean standardized advantages -0.686 and
+0.913 respectively. This demonstrates a usable intervention signal but is not
an on-policy C5 result.

The implementation passes all 44 project tests and the complete destination
preflight. The frozen high-signal 16-theorem smoke passed its complete D-048
gate in H200 backfill job `868506`. All 512 proposals were accounted for: 230
blocked Lean-correct rollouts were reward-rejected, 254 alternative correct
rollouts retained positive reward, and 28 were Lean-incorrect. Their mean
group-relative advantages were respectively -0.968, +0.981, and -0.950. The
run performed a real 512-sample optimizer update, saved `global_step_1`, and
finalized in 438.8 seconds. Metrics and proof-log SHA-256 values are
`5d3e79e06f5f87829749f54e16f7a98370873ac623734dd9fd14e3a21b9ab98d`
and `2790fb3c64db5dbce300166d0ca1616b5348f66168c0f9c0b196faaf643acccd`.
This is engineering evidence that the intervention works on policy; it is not
a full C5 scientific result. D-051 authorizes a fresh 604-step C5 run only as a
secondary exploratory condition, preserving the primary matched-control and
pass@128 priorities.

The first full-scale attempt on H200, job `868541`, was stopped after two steps
because the transferred vLLM stack took 153 seconds to generate each of the
same first two seeded batches that took 22 and 16 seconds in the destination
H100 control. Its projected runtime was about 40 hours, beyond the 23-hour hard
ceiling. The partial directory is permanently excluded and contains no proof
snapshot, actor checkpoint, or finalized metrics. Duplicate pending H200 job
`868543` was cancelled without allocation.

Fresh matched-H100 job `868636` started on H100 node `trig0008` at
2026-09-01T01:32:17-04:00 from clean directory
`c5-reward-reject-full-20260901-seed42-a0f1235-h100-workers32`. It retains the
complete 9,655-theorem, 308,960-proposal seed-42 C3 payload and restarts from
the pristine base actor at execution snapshot `a0f1235`. Its fail-closed runner
SHA-256 is
`0683a7c6eb8b97b0713015027f61d39d5328188c7f9a7085288e497a0c56b07b`.
The first 20 optimizer steps completed without an error signature. Across all
20, blocked-correct and reward-rejected counts agree exactly, telemetry
category sums reproduce every update volume, every nonempty blocked-correct
mean advantage is negative, and every alternative-correct mean advantage is
positive. The checkpoint contains 7,840 update rollouts and 418 blocked
correct rollouts. Its 131.46-second mean step time projects another 21.33
compute hours against 22.18 allocation hours remaining, including C5's
137.1-second traversal of the batch position where the matched control took
357.6 seconds. The partition permits 24 hours, but Slurm denied extending the
already-running 23-hour job; no job state changed. D-060 therefore keeps the
valid run unchanged and monitors its rolling completion margin. The runner,
Ray main task, and sampled live Lean REPL workers all report zero soft and hard
core-file limits. The watcher's earlier isolated `unlimited` probe was a
pattern-matching false positive rather than a workload process: exact PID and
executable-name probes confirm the inherited limit. The disk-backed verifier
tree remains 4.4 GiB, the node has about 587 GiB available, and `/dev/shm` is
nearly empty.
Step 25 subsequently exercised the registered 300-second Lean timeout tail and
took 385.8 seconds, while preserving complete intervention accounting. D-061
keeps the primary run unchanged and pre-registers a fail-only operational
retry. D-062 corrects an operational validation assumption discovered from
live buffering: hard-blocking summaries are emitted per optimizer update, not
per dataloader step. Step 28's 224 retained proofs were therefore correctly
buffered into step 29's 704-proof update, producing 29 data-step records and 28
intervention summaries. The tested validator now reconstructs every buffer and
update event, requires each summary to equal its optimizer-update volume, and
separately accounts for any final sub-threshold residual. Replacement 24-hour
job `869132` remains `afternotok:868636`. If released, it first recovers a
scientifically complete primary that failed only at the stale wrapper check;
only a genuinely incomplete primary starts the pristine retry. Dynamic
analysis job `869143` is `afterok:869132` and selects only that
prevalidated primary or the fresh retry. The superseded jobs `869096`,
`869097`, and `869133` were
cancelled with zero runtime. Primary analysis job `868700` remains bound by
`afterok:868636` for the normal success path.
At the step-40 runtime gate, all 39 optimizer updates and 14,912 optimized
proofs reconciled exactly with intervention telemetry. The cumulative mean
advantages were -0.656 for 808 blocked correct proofs, +0.543 for 9,280
alternative correct proofs, and -0.935 for 4,824 incorrect proofs. The full
40-step mean fell to 134.68 seconds and the last-ten mean to 124.43 seconds,
projecting roughly 18 minutes and 1.9 hours of allocation margin respectively.
D-063 therefore continues the unchanged primary while retaining the fail-only
recovery/retry path.
Step 44 then incurred a second registered 300-second verifier tail and took
346.38 seconds. After step 45, the observed mean projected the 23-hour primary
past its hard limit. A stronger schedule-matched estimate composed the measured
destination slowdown and C5 overhead with the exact completed C3 step schedule,
projecting about 23.38 hours total: roughly 23 minutes beyond the primary but
37 minutes inside the prepared 24-hour retry. D-066 therefore stopped primary
job `868636` at 03:22:50 based only on runtime, before any full metric existed.
Step 46 completed and logged while cancellation propagated, so all 46 partial
steps are permanently excluded with no final checkpoint, proof snapshot, or
metrics. Retry job `869132` became eligible at 03:22:57 and remains pending;
analysis job `869143` remains dependency-blocked. The released node `trig0008`
was independently drained by Slurm's health check for unresponsive
`nvidia-smi`, recovered at 03:25, and was immediately allocated to a
higher-priority job. While the retry was still unallocated, D-072 changed only
its Slurm billing account in place from `def-zhijing` to the authorized and
currently underused `rrg-zhijing` association. Job ID `869132`, its dependency,
immutable runner, inputs, run directory, requested hardware, and every
scientific setting remain unchanged. Its multifactor priority rose from about
582,824 to 1,126,546 and Slurm's estimated start advanced from 10:46 to 06:25
on `trig0008`; the live scheduler state, rather than that estimate, remains
authoritative. Slurm subsequently allocated retry `869132` on complete H100
node `trig0033` at 05:36:52. Startup retained the frozen input and runner
hashes, base-model initialization with resume disabled, seed 42, all 604 steps,
32 proposals per theorem, four H100s, 32 Lean workers, and `reject_reward` hard
blocking. The resolved configuration passed its built-in checks; analysis job
`869143` remains dependency-bound until successful finalization. At the D-077
step-22 gate, all 8,608 optimized proofs reconciled exactly across 22 updates:
464 blocked correct, 5,417 alternative correct, and 2,727 incorrect. Their
weighted mean advantages were respectively -0.709, +0.557, and -0.986; every
nonempty per-update category had the registered sign. All 465 physically
blocked proofs were reward-rejected, with one excluded from optimization only
because its prompt had no accepted alternative. Three 300-second verifier
tails occurred, but cumulative timed-step cost was only 9.45 minutes above the
excluded primary through the same 22 batches. Adding that measured excess to
the frozen 23.38-hour schedule projection gives about 23.54 hours total, or
roughly 27 minutes inside the retry's 24-hour limit. The unchanged run therefore
continues under later runtime gates. At D-079's step-40 gate, all 14,944
optimized proofs reconcile across 40 updates: 738 blocked correct, 9,516
alternative correct, and 4,690 incorrect, with weighted advantages -0.730,
+0.539, and -0.978. All 739 physically blocked proofs were reward-rejected;
one all-blocked prompt proof was correctly omitted from optimization. Timed
step cost is 15.81 minutes above the excluded primary through the same batches,
giving a 23.64-hour schedule-matched projection and about 21 minutes of retry
margin. Peak recorded node use is 171.03 GiB, so the run continues unchanged.
At D-080's tail-sensitive gate, evaluated immediately after step 61, all 21,696
retained proofs reconcile across 59 optimizer updates with zero residual:
1,322 blocked correct, 13,778 alternative correct, and 6,596 incorrect, with
weighted advantages -0.733, +0.532, and -0.964. All 1,324 physically blocked
proofs were reward-rejected; exactly two all-blocked-prompt proofs were
correctly omitted from optimization. The complete shared 46-step prefix gives
a 23.58-hour projection and roughly 25 minutes of margin. A more conservative
adaptive C3-schedule projection, which includes the consecutive verifier tails
at steps 56--58, gives about 23.90 hours and only about six minutes of margin.
Peak use is 171.14 GiB with no fatal signature, so the eligible run continues
unchanged under close monitoring.
At D-081's step-80 gate, mechanism accounting remains exact: 27,680 retained
proofs reconcile across 77 optimizer updates with zero residual, all 1,608
physically blocked proofs were reward-rejected, and every nonempty advantage
category has the registered sign. Runtime feasibility, however, is no longer
positive. Retry 1 used 12,619.066 timed-step seconds versus 9,995.476 for the
same C3 positions; scaling C3's exact remaining schedule by that 1.262478 ratio
projects 25.03 allocation hours, about 62 minutes outside the hard 24-hour
maximum. No complete C5 artifact exists. The retry-1 partial is therefore
permanently excluded on a runtime-only gate. Pristine retry-2 job `870750` is
registered `afternotok:869132`, and frozen analysis job `870751` is
`afterok:870750`; both had zero runtime and unfulfilled dependencies before the
transition. Retry 2 preserves the exact base actor, inputs, seed, optimizer,
proposal budget, 32-worker verifier, timeout, and `reject_reward` condition with
resume disabled.
Retry 1 was canceled at 09:17:37 after 3:40:45 and 83 visible excluded steps,
still without metrics or a final checkpoint. Retry 2 allocated the freshly
released `trig0033` node at 09:18:08; superseded analysis job `869143` was
canceled at zero runtime and replacement analysis `870751` remains
dependency-bound. A first-five-batch timing gate will test whether the same-node
runtime failure repeats without altering the condition.
That gate admits retry 2 in D-082. Its first five steps cost 608.530 seconds,
versus 893.026 in retry 1 and 681.364 in the primary; the adaptive exact-C3
schedule projection is about 23.39 hours, leaving roughly 37 minutes. Four
optimizer updates reconcile all 1,792 retained proofs with zero residual, all
106 physically blocked proofs were reward-rejected, every advantage category
has the registered sign, peak use is 172.72 GiB, and no fatal signature exists.
Step 1 matches both excluded predecessors scientifically, but later optimizer
and rollout records diverge despite the same seed; this is a matched stochastic
execution, not a bitwise replay. Eligibility derives only from the pre-result
runtime gate, never from selecting scientific outcomes.
At D-083's step-20 gate, 19 updates reconcile all 7,872 retained proofs with
zero residual; all 404 physically blocked proofs were reward-rejected and the
weighted advantages remain signed -0.664/+0.545/-0.983. Retry 2 is 429.987
timed-step seconds faster than retry 1 and only 149.813 seconds slower than the
primary through the same positions. Runtime estimators disagree: direct-prefix
and all-step projections are 23.42 and 23.36 hours, while a C3-ratio projection
is 24.70 hours because C3's steps 11--20 are unusually fast. The live last-ten
mean is 127.199 seconds. With mechanism and resources healthy and two current
estimators positive, retry 2 continues unchanged to a preselected step-40 gate.
The step-40 local observer was lost during a login-node Munge outage, but the
allocation and telemetry remained live and Slurm access later recovered. D-084
reconstructs the exact step-40 prefix and evaluates the live step-66 gate.
Retry-2/C3 timing ratios improve from 1.210 at step 40 to 1.134 at 60 and 1.126
at 66, giving a conservative exact-schedule projection of 22.40 hours; the
frozen shared-prefix projection remains 23.42 hours. Uniform all-step and
last-20 extrapolations are pessimistic at 24.52 and 25.69 because they smear
observed timeout clusters across the future. Mechanism accounting remains
exact: 22,912 retained, 22,720 optimized, a valid 192-proof residual, all 1,398
physical blocked proofs reward-rejected, and weighted advantages
-0.724/+0.528/-0.950. Peak use is 183.10 GiB with no fatal signature, so the
run continues unchanged to step 80.
At D-085's exact step-80 gate, retry 2 remains scientifically sound but fails
the predeclared runtime requirement. Its 80 timed steps cost 12,470.058 seconds
versus 9,995.476 for the same seeded C3 positions, a ratio of 1.247570. Adding
the measured allocation prefix to that ratio times C3's exact remaining
schedule projects 24.70 hours, about 42 minutes outside the hard limit. All
27,104 retained proofs reconcile across 73 optimizer updates with zero
residual: 1,634 blocked correct, 17,298 alternative correct, and 8,172
incorrect, with weighted advantages -0.751/+0.526/-0.963. Every physically
blocked proof was reward-rejected, peak use is 183.10 GiB, and no fatal event
exists. Retry 2 was therefore canceled at 12:49:39 after 3:31:31, without
metrics, finalization, or a checkpoint, and is permanently excluded.
Pristine fail-only retry-3 job `871169` briefly received the released
`trig0033` node, but the scheduler canceled it before its batch runner executed
and drained that node for `prolog.chk.nvidia-smi.unresponsive`. The retry-3
directory remained untouched. Identical job `871184` is now pending a healthy
four-H100 node, and frozen analysis job `871185` is dependency-bound to its
successful completion. The failed-node event changes no scientific setting.
D-086 supersedes that scheduler routing after Slurm automatically returned
`trig0033` to service and allocated job `871184` there. The allocation was
canceled after 2:17 of startup and before any completed step, metrics, or final
checkpoint; analysis `871185` had zero runtime. Separate pristine job `871191`
is pending with authoritative `ExcNodeList=trig0033`, and frozen analysis job
`871192` is `afterok:871191`. All scientific settings and the complete H100
hardware class remain unchanged. Superseded jobs `871187`--`871190` had zero
runtime and no artifact; only `871191` is eligible to start.
Job `871191` allocated the node-excluding `trig0031` request at 13:15:02 in
D-088. Its first five batches preserve exact C5 mechanism accounting across
1,856 optimized proofs: 113 blocked correct at mean advantage -0.649, 1,064
alternative correct at +0.615, and 679 incorrect at -0.856, with zero residual
and every physical block reward-rejected. Timed cost is 840.692 seconds,
dominated by one 355.882-second verifier tail. That prefix is faster than
excluded retry 1 but slower than retry 2; because prior five-step ratios were
not predictive, the unchanged run continues to an exact step-20 gate.
That longer D-090 gate is positive. Through 20 steps, all 7,840 optimized
proofs reconcile with zero residual: 443 blocked correct, 4,826 alternative
correct, and 2,571 incorrect, with weighted advantages -0.618/+0.558/-0.942.
Every physical blocked proof was reward-rejected. The prefix cost 2,664.161
seconds, only 35.059 seconds above the excluded primary and faster than both
long-node retries. The frozen schedule projection is 23.39 hours; a
tail-sensitive exact-C3 projection using the conservatively later 48:22
allocation observation is 23.70 hours, still about 18 minutes inside the hard
limit. Peak use is 173.02 GiB with no fatal signature, so the run continues
unchanged to step 40.
The D-094 step-40 gate remains positive. Forty updates account for all 15,008
optimized proofs: 801 blocked correct, 9,474 alternative correct, and 4,733
incorrect, with weighted advantages -0.691/+0.534/-0.952 and zero residual.
All 801 physical blocks were reward-rejected. Timed cost is 5,636.892 seconds,
249.764 seconds above the excluded primary but faster than both long-node
retries at the same positions. Frozen-schedule and exact-C3 projections agree
at 23.45 hours; even uniform live-prefix extrapolation is 23.75 hours. Peak use
is 180.30 GiB with no fatal signature, so the unchanged run continues to the
exact step-80 gate.
At D-096's exact step-80 gate, retry 3 remains mechanism-valid but narrowly
fails the hard runtime rule. Its first 80 timed steps cost 12,135.690 seconds
versus 9,995.476 for C3, a ratio of 1.214118. The frozen remaining-schedule
projection is 24.0527 hours, 3.16 minutes outside the limit. All 27,424
optimized proofs reconcile with zero residual: 1,623 blocked correct, 17,413
alternative correct, and 8,388 incorrect, with weighted advantages
-0.750/+0.524/-0.942; all 1,623 physical blocks were reward-rejected. Job
`871191` and zero-runtime analysis `871192` were canceled without a final
checkpoint or metrics and are permanently ineligible. Pristine retry-4 job
`871725` allocated `trig0058` at 16:56:02 EDT with both empirically infeasible
nodes (`trig0031` and `trig0033`) excluded. Its frozen configuration validates
`reject_reward`, 32 proposals, 32 Lean workers, 604 steps, the pristine base
restart, and resume disabled; analysis `871726` is dependency-bound to it.
Every scientific setting is unchanged.
No full C5 result exists until all 604 steps finalize and validate.

D-098 admits retry 4's startup and first five batches. All 1,856 optimized
proofs reconcile with zero residual: 119 blocked correct at weighted mean
advantage -0.612, 1,043 alternative correct at +0.625, and 694 incorrect at
-0.834. Its first optimizer step matches retry 3 on all 47 recorded non-timing
fields, and every physical block was reward-rejected. Correctness is 1,322/2,560
versus C3's 1,324/2,560 and raw unique proofs are 2,165 versus 2,180. The
prefix cost 703.308 seconds and has no fatal signature. Because prior
five-step runtime ratios were not predictive, the unchanged run continues to
the exact step-20 gate; these partial outcomes are diagnostic only.

D-101 admits C5 retry 4 through its exact step-20 gate under conflicting
runtime projections. Nineteen updates reconcile all 7,712 optimized proofs
with zero residual: 399 blocked correct, 4,948 alternative correct, and 2,365
incorrect, with weighted advantages -0.671/+0.537/-1.010. All 420 physical
blocks were reward-rejected; one all-blocked prompt containing 21 proofs was
correctly omitted from optimization. Timed cost is 2,794.836 seconds. Direct
primary-adjusted and uniform projections remain inside at about 23.43 and
23.52 hours, while the volatile early C3-ratio estimate is 24.87 hours. The
same conflict improved materially by step 40 in retry 2, so the unchanged run
continues to an exact step-40 gate with no partial performance claim.

The D-095 matched-control gate also resolved operationally. Retry 1 completed
exactly 80 visible steps with 12,441.829 timed seconds versus C3's 9,995.476,
a ratio of 1.244746. Applying that ratio to C3's exact remaining schedule and
adding the first visible step-80 allocation prefix projects 24.6669 hours,
about 40 minutes beyond the hard limit. Job `869225` was therefore canceled
without a final checkpoint or metrics and is permanently ineligible as the
registered full control. Pristine retry-2 job `871853` excludes only
runtime-infeasible `trig0044`; frozen training analysis `871854` is
dependency-bound. Its account moved in place to authorized `rrg-zhijing` for
queue priority only. Fresh 16-worker pass@128 evaluation `871859` is bound by
`afterok:871853` with immutable runner SHA-256
`d166f33419e962bbde1dc3bb083bdd06dd12bedbb7b1522bb96a3d47227312ff`.
All scientific settings are unchanged.
At D-099, retry 2 allocates eligible `trig0036` and passes first-batch replay.
All 46 non-timing fields match excluded primary `868049`: 416 accepted and
trained, 96 rejected, 187 verifier errors, 437 cumulative unique proofs, zero
blocks, and zero skipped prompts. Step 1 costs 152.397 seconds versus 138.232
in the primary; peak use is 176.71 GiB with no fatal signature. The unchanged
run continues to the exact step-20 runtime gate with partial diversity sealed.
At D-100, the same eligible control reaches step 5 with 2,560 physical
proposals, 1,301 correct proofs, 2,188 cumulative raw unique proofs, and all
1,728 retained samples trained, with zero blocks or skipped all-blocked
prompts. It costs 667.525 seconds and has no fatal signature. At the same five
batches C5 retry 4 has 1,322 correct and 2,165 raw unique proofs, so the small
raw-uniqueness direction from the excluded step-80 panel is not stable at
shallow depth. Both unchanged runs continue; this prefix is diagnostic only.

D-102 replaces matched-control retry 2 at its exact step-20 runtime gate.
All 7,584 retained samples are trained from 10,240 physical proposals, with
zero blocks or skipped all-blocked prompts. Timed cost is 3,409.699 seconds,
including three verifier tails above 250 seconds versus one in each comparator.
The primary-adjusted frozen projection remains inside at about 23.60 hours,
while uniform and current/C3 projections are 28.68 and 30.32 hours. More
decisively, across 16 paired non-tail positions the current node remains 15.46
seconds per step slower than the primary, enough to erase the direct estimate's
24-minute margin. Job `871853` was therefore canceled without finalized
metrics; step 21 completed during replacement validation but remains ineligible.
Zero-runtime jobs `871854` and `871859` were canceled. Pristine retry-3 job
`872222` excludes `trig0036` and `trig0044`; frozen training analysis `872223`
and 16-worker pass@128 evaluation `872224` are dependency-bound. No partial
scientific outcome entered the decision.

D-104 permanently excludes C5 retry 4 at its exact step-40 runtime gate.
Thirty-eight optimizer updates
reconcile all 14,752 optimized proofs with zero residual: 747 blocked correct,
9,386 alternative correct, and 4,619 incorrect, with weighted advantages
-0.715/+0.538/-0.977. All 768 physical blocks were reward-rejected; the
21-proof difference is exactly the one all-blocked prompt correctly omitted
from optimization. Timed cost is 6,239.379 seconds. Uniform and exact-C3
projections are about 26.2 and 25.9 hours, and the run is already slower at
this gate than retries 2 and 3, both of which subsequently failed exact
step-80 feasibility. Although non-tail steps are healthy and a direct
primary-prefix estimate remains narrowly inside, that estimator was already
optimistic on the two closer predecessors. Job `871725` and zero-runtime
analysis `871726` were canceled; step 41 flushed while the replacement was
being staged but remains ineligible. Pristine retry-5 job `872448` excludes
the three nodes rejected by pre-result gates (`trig0031`, `trig0033`, and
`trig0058`); frozen analysis `872449` is bound by `afterok:872448`. Duplicate
requests `872446` and `872447` were canceled at zero runtime during submission
reconciliation. No partial performance outcome entered this runtime decision.

D-105 admits C5 retry 5 on `trig0048` through its deterministic startup replay.
Its first update matches retry 4 on all 46 recorded non-timing fields. Through
step 5, all 1,856 retained proofs are optimized with zero residual: 103 blocked
correct, 1,070 alternative correct, and 683 incorrect, with weighted advantages
-0.753/+0.616/-0.852. Every physical block is reward-rejected. The prefix costs
700.028 seconds and has no fatal signature; the unchanged run proceeds under
the already registered exact step-80 feasibility rule.

D-106 replaces C5 retry 5 at the reconstructed exact step-80 gate. Its 80
timed steps cost 12,500.609 seconds versus 9,995.476 in C3, a ratio of
1.250627 that projects 24.708 hours even before allocation startup. All 27,904
optimized proofs reconcile exactly: 1,572 blocked correct, 17,984 alternative
correct, and 8,348 incorrect, with weighted advantages -0.767/+0.519/-0.974;
all physical blocks were reward-rejected. Job `872448` was canceled after
step 89 flushed during the delayed overnight observation, and zero-runtime
analysis `872449` was canceled. Pristine retry-6 job `875430` excludes the
four nodes rejected by pre-result gates; frozen analysis `875431` is
dependency-bound. No partial performance result was inspected or admitted.

D-107 replaces matched-control retry 3 on decisive long-prefix runtime
evidence. Through 387 steps it trains all 104,864 retained samples from
198,144 physical proposals, with zero blocks or skipped prompts. Timed cost is
57,926.124 seconds versus 48,017.425 for C3; scaling C3's exact remaining
schedule projects another 7.743 hours, or about 24.02 allocation hours before
finalization. Across 105 paired non-tail positions the node remains 18.614
seconds per step slower than the excluded primary. Job `872222` and its
zero-runtime analysis/evaluation dependencies were canceled. Pristine retry-4
job `875440` excludes the three runtime-rejected control nodes; frozen training
analysis `875441` and pass@128 evaluation `875442` are dependency-bound.

D-108 admits C5 retry 6 on eligible `trig0011` after its first
blocking-bearing update. The allocation, immutable runner, pristine base
lineage, frozen inputs/archive, proposal budget, verifier concurrency, and
`reject_reward` intervention all match registration. Step 2 reward-rejects all
eight blocked Lean-correct proofs (mean advantage -0.521), while 227
alternative correct proofs remain positive (+0.509) and 85 incorrect proofs
remain negative (-1.311). The first two steps cost 142.750 and 113.357 seconds;
peak node use is 172,572,028 KiB with no fatal signature. Job `875430`
continues unchanged under the registered exact step-80 feasibility gate; this
prefix is not a performance result.

D-109 continues C5 retry 6 unchanged after its step-20 audit. All 7,968
retained samples reconcile to 381 blocked correct, 5,051 alternative correct,
and 2,536 incorrect optimizer samples, with weighted advantages
-0.710/+0.542/-0.973. All 411 physical blocks were reward-rejected; the
30-proof difference is exactly one correctly skipped all-blocked prompt. The
prefix costs 2,999.666 seconds. Uniform and exact-C3 projections are 25.16 and
26.61 hours, while a direct original-C5-prefix schedule remains around 23.48
hours. Because two verifier tails dominate this short prefix and prior early
ratios moved materially, the run continues to the predeclared exact step-80
gate. Peak use is 180,387,828 KiB and no fatal signature exists; no partial
performance result is eligible.

D-110 preserves C5 retry 6's predeclared exact step-80 gate after step 40. All
15,136 retained samples reconcile to 782 blocked correct, 9,559 alternative
correct, and 4,795 incorrect optimizer samples, with weighted advantages
-0.701/+0.532/-0.946. All 812 physical blocks were reward-rejected; the
30-proof difference remains exactly one correctly skipped all-blocked prompt.
The prefix costs 5,883.359 seconds. Exact-C3, uniform-prefix, last-20, and
direct-original-prefix projections span 23.52--24.68 hours, with four verifier
tails above 250 seconds. This remains an unresolved tail-sensitive runtime
conflict, so job `875430` continues unchanged to step 80. Peak use remains
180,387,828 KiB with no fatal signature; no partial performance result was
inspected or admitted.

D-111 rejects C5 retry 6 on exact step-80 runtime evidence. Its 77 optimizer
updates reconcile all 27,808 optimized proofs to 1,599 blocked correct, 17,840
alternative correct, and 8,369 incorrect samples, with weighted advantages
-0.757/+0.513/-0.949. All 1,630 physical blocks were reward-rejected; the
31-proof difference is exactly two correctly skipped all-blocked prompts. The
prefix costs 12,184.507 seconds versus 9,995.476 in C3, projecting 24.083
training hours before startup/finalization, and is 48.817 seconds slower than
retry 3, which already missed the allocation ceiling. Job `875430` and
zero-runtime analysis `875431` were canceled; no partial performance was
inspected. A pristine retry-7 adds only `trig0011` to the runtime-exclusion
list and preserves every scientific setting. Training job `876746` is queued
with frozen analysis `876747` bound by `afterok:876746`.

D-103 admits matched-control retry 3 on eligible `trig0038` through step 5.
The prefix has 2,560 physical proposals, 1,328 correct proofs, 2,192 raw
unique proofs, and all 1,792 retained samples trained, with zero blocks or
skipped prompts. Timed cost is 670.766 seconds and no fatal signature exists.
The unchanged run continues to the exact step-20 runtime gate, where timeout
tails and paired non-tail slowdown will be audited before feasibility is
decided.

The first eligible destination pass@128 source is now complete. C1 retry-9
finalized all 117 batches at 13:14 EDT with metrics SHA-256
`fcdd5a6dcb76c8ab7735bc8b4c445acf349e7a9805c67a0eb9fc369ee35c26b9`:
59,776 registered proposals, 59,904 physical rows, 128 excluded padding rows,
and 29,172 correct registered proofs. MiniF2F records 2,979 correct modes and
121/244 solved at 128; registered validation records 5,489 modes and 154/223
solved. D-087 corrects the release watcher to reconcile failure classes with
registered proposals while preserving physical proof-log accounting. Corrected
watcher SHA-256 is
`98398715b991f8c29b7b3aad082c0f3500e80ca1570e0d758b894d6b5de07f1d`;
it validated the source and released job `868001`. No C0/C1/C3 comparative
result exists until C0 and C3 also finalize and the frozen joint analysis runs.
The eligible C3 retry-3 source finalized all 117 batches in D-092 with metrics
SHA-256 `39bbdd944a20f8e01abe0a532cd880e245e28da373588e98ed726ded26724dd1`:
59,776 registered proposals, 59,904 physical rows, 128 excluded padding rows,
and 27,997 correct registered proofs. MiniF2F records 3,915 correct modes and
123/244 solved at 128; registered validation records 6,529 modes and 154/223
solved. The source guard validated every hash and accounting invariant and
released retained job `868228`. Descriptively, C3 has 10,444 modes versus
C1's 8,468 (+23.3%) while producing 4.0% fewer correct proofs and solving two
more theorems, but equal-correct rarefaction and the registered comparative
claim remain withheld until C0 finalizes and the frozen joint analysis runs.
That D-093 gate is now complete. Eligible C0 retry-4 finalized with metrics
SHA-256 `300a466dc8307f4d45ddf51cc3b21265213d7cad6aa3340802de1d5515969471`
and passed the source guard, releasing job `870055`. The frozen pass@128
comparison and accumulation artifacts have SHA-256 values
`8fc154e23b5380230733f8422923b344f67bbe43d058ea43cf30f8ab12885855`
and `a0943606a80b0c8e6ec01b29191d36b26c70def3b88d1d495c5efaa2be9772f5`.
C3 produces 10,444 tactic modes versus C1's 8,468 (+23.3%) while solving
277 versus 275 theorem/split pairs. At exactly 16 correct draws C3 yields
10.1773 expected modes versus 8.9486 (+13.7%, paired p=1.79e-29); its relative
advantage grows to 17.1% at 32 draws and 20.4% at 64. C3 recovers 70.9% of C0
modes seen at least four times and absent from C1, and 82.1% at count floor
eight. The direction is positive across all six frozen syntactic proof
representations, but C3 remains below C0's 11,477 total modes. Independent
re-execution reproduced both artifacts exactly except timestamps, and all 54
focused tests pass. This establishes a deep syntactic-diversity result without
claiming semantic mathematical diversity.
The immediately prior request `868603` was cancelled before allocation and
without artifacts solely to bind the batch script to its own immutable runner
filename instead of a shared mutable path.
The subsequent request `868606` and dependent analysis `868631` were also
cancelled before allocation and without artifacts after a pre-start audit
found that the telemetry gate compared update-batch category counts with the
larger physical proposal total. The corrected gate compares those counters to
the update volume while the independent proof-level gate continues to validate
all physical blocked proposals.

The causal matched-control request `869225` retained its exact job ID,
immutable runner, pristine inputs, complete four-H100 shape, and 24-hour limit
while its scheduler billing association changed in place from `def-zhijing` to
the authorized, higher-fair-share `rrg-zhijing` account. Priority rose from
about 279,691 to 1,026,466 and Slurm allocated the unchanged job on `trig0044`
at 13:32:43 EDT. This begins the discriminating control needed to separate the
hard-exclusion intervention from optimizer-history effects. No control result
exists until all 604 steps finalize and the frozen training and held-out
analyses validate.
The D-091 step-20 gate admits the live control unchanged. Its first batch
matches excluded primary `868049` on all 40 non-timing fields, and through 20
steps it records 7,488 accepted/trained proofs, zero blocked proofs, and zero
skipped all-blocked prompts. Timed-step cost is 2,804.772 seconds, including a
402.726-second Lean tail. Adding the 266.340-second prefix excess over the
excluded primary to its frozen 23.36-hour projection gives 23.43 hours; a
uniform live-prefix estimate is 23.61 hours. An early exact-C3 ratio estimate
is pessimistic at 24.96 hours because it propagates the single timeout across
all remaining positions. With two positive estimators, healthy resources, and
the causal control intact, job `869225` continues to step 40.
At the D-095 step-40 gate, the control remains scientifically clean but runtime
estimators diverge. It records 14,304 accepted/trained proofs, zero blocked
proofs, and zero skipped prompts. Timed cost is 6,140.924 seconds versus
5,301.079 in the excluded primary and 4,768.814 in C3. Five verifier tails
above 250 seconds occur in the current prefix versus three in the excluded
primary; four newly positioned tails explain most of the 839.845-second excess.
Adding that excess to the frozen control schedule gives 23.59 hours, while
uniform and exact-C3-ratio projections are 25.84 and 25.52 hours. The run
continues unchanged to a predeclared step-80 stop gate: if the cumulative
exact-C3 projection remains outside 24 hours, replace the node using a pristine
restart without admitting partial science.

Before any eligible full C5 output exists, D-054 freezes the direct C5-versus-
C3 training analysis in `scripts/project/analyze_c5_training.py`. It requires
complete finalized runs and checks intervention-specific accounting before
reporting raw coverage, paired theorem deltas, equal-correct-draw rarefaction,
archived-dominant concentration, archive-eligibility strata, chronological
windows, and recovery of C0 modes absent from C3. Its material-support rule is
at least +5% mode coverage at 16 correct draws, at least a 0.05 reduction in
paired archived-dominant share, and no more than a five-point correctness-rate
loss. All 49 project tests pass, and the generalized finalized-run loader
reproduces the existing registered C1/C3 analysis exactly.
Dependent job `868700` will execute analysis snapshot `39ba50d` only after
Slurm observes job `868636` exiting successfully; otherwise it cannot produce
an analysis artifact. Its runner SHA-256 is
`5416e9f6dc8225fd06acd1e2f9f298b77611b73146fcc8fd03ac486241cba062`.
D-059 supersedes pending zero-runtime job `868637`: the corrected wrapper
publishes the registered repository `results/` path only after analysis and
terminal validation both succeed, so a failed validation cannot leave a
result-shaped partial artifact.

At the user's request, D-112 pauses the campaign before either current retry
received hardware. C5 retry 7 (`876746`), its dependent analysis (`876747`),
matched-control retry 4 (`875440`), its training analysis (`875441`), and its
held-out evaluation (`875442`) were canceled at 16:27:12 EDT with zero runtime
and no artifacts. The scheduler watcher was also stopped. The frozen runners,
pristine inputs, exclusions, and analysis rules remain available for an
explicit future restart; no experiment is currently queued or running.

D-113 resumes only the registered C2 Rewarding-the-Unlikely comparator and its
dependent frozen analysis/evaluation chain. Before any C2 rollout exists, the
hypothesis, matched mechanism contrast, material-support and practical-null
rules, pass@128 panel, representation checks, and claim boundary are frozen.
C2 uses the pristine base model, seed 42, two PPO epochs, KL 0.10, 308,960
training proposals, and the released rank penalty 0.25; it loads no archive and
does no hard blocking.

D-114 queues full C2 training as job `902537` from execution snapshot
`bc282d6` and immutable runner `f2939edc...`. It requests a complete four-H100
node for 24 hours with known runtime-gated nodes excluded and initially waits
on a maintenance reservation. Dependent job `902538` cannot start unless all
604 training steps finalize; it then evaluates the C2 checkpoint at pass@128
with 16 verifier workers and executes both frozen C2/C3 comparison panels. No
C2 scientific result exists while `902537` has zero runtime.

D-115 records the scheduler's shutdown placeholder and the resulting external
execution block. The user subsequently clarified in D-116 that GPU service is
expected to return September 10, so the placeholder's 2027 endpoint is not
treated as the expected outage duration. Jobs `902537` and `902538` remain
preserved at zero runtime for a fresh live-state audit after maintenance. Nibi
is network-reachable but requires an interactive MFA login. The matched design,
exact published-paper context, non-comparability warnings, and interpretation
map are preserved in `research/C2_COMPARISON.md`; no scientific setting is
relaxed to bypass unavailable hardware.

D-117 records the post-hoc proof-concision analysis motivated by the user's
pre-analysis hypothesis. Its frozen artifact validates all source hashes and
contains the symmetric CNP@128 result, marginal tactic/token comparisons,
sampled recovery counts, two C3-only solves, and full proof text for every
qualifying pair. The strongest examples include the new two-step interval proof
for `mathd_algebra_170` and recovery of the symmetric-squares proof of
`imo_1964_p2`. Human elegance remains unmeasured; a stronger claim requires a
condition-blinded expert comparison.

## Reproducibility record

- Model: `deepseek-ai/DeepSeek-Prover-V1.5-SFT`
- Model revision: `e9a6e6fbb67620d4e9c4944bc51ff7c435af12da`
- C0 archive SHA-256:
  `fcffb4a3dc9baf837d4780ec30855308ebc7f0c5086d607162889938b5e426d3`
- Source dataset SHA-256:
  `56799bc5a19c4ccc0c671dd8631a16c0956786ae63ba5d4e30e9f30b7bbcc9eb`
- Combined evaluation parquet SHA-256:
  `f9fb4d92b529499fa684f81a01a51249a2b9e1736cf50412ca374f11dbf4d840`
- Complete configurations, checkpoints, proofs, verifier traces, and hardware
  records are retained under shared cluster storage in `runs/`.
- Portable runtime: CPython 3.11.4, PyTorch 2.3.0 with CUDA 12.1, cuDNN
  8.9.2.26, NCCL 2.19.3, transformers 4.40.1, and vLLM 0.4.2.

Implementation and execution decisions are recorded chronologically in
`research/DECISIONS.md`.

The universal constructor screen on job 1399519 is complete. Lean accepted
0/64 quadratic-composition proposals and 0/64 Bézout-transport proposals.
All verdicts resolved and all four fixtures matched expectations. The registered
criterion for starting a learning comparison was unmet. The samples, Lean sources,
verdicts and execution snapshot are in
[the run directory](research/experiments/universal_constructor_20261123/run-1399519).

## November 26: coding state-exposure research branch

Active direction on `work/coding-state-exposure`: study whether broad, genuinely
random computational-state experience followed by ordinary-start RL unlocks
delayed transferable capability. The mathematical speculation history remains
at `work/mathematical-speculation` (branch point `a003784`). See
[the coding research charter](research/CODING_STATE_EXPOSURE_2026-11-26.md)
for evidence, candidate environments, prior-art links, full idea inventory and
pending decisions. Combinational circuit synthesis is a working preference,
not a selected benchmark. No coding experiment has been launched; historical
Lean results and execution contracts are unchanged.

## Coding initial screen

Local AIG verifier and exact small-function enumeration implemented.
Six of 12 initial targets have certified minimum AND counts. Frozen Luna
screen completed: opaque tables 0/12, named arithmetic descriptions 2/8
(one verified optimum, one feasible-bound match). See
[initial screen](research/experiments/aig_initial/README.md) for methods,
raw responses, bounds and limitations. No training conducted.

## Established circuit synthesis environment

ABC 1.01 built natively on macOS arm64, with pinned external sources in
../circuit-tools. EPFL arithmetic benchmark import produces 80 four-input
and 80 eight-input fully supported, distinct cut functions; all 160 verified
against original source cuts. ABC independently agrees with the two small
certified minima. The screen supports external benchmark panels. See the
[AIG environment notes](research/experiments/aig_initial/README.md).
No new model run was launched during setup.

Terra frozen screen completed (28 attempts): 8/12 opaque, 8/8 named,
4/4 sampled four-input EPFL, 0/4 eight-input EPFL. All 28 structurally valid.
Three feasible gate-count bounds improved. Exact matched prompt bytes and
independent verifier replay checked. See initial screen README and results.

Frozen random-start pilot complete: 32 attempts, Luna 0/8 both arms;
Terra 4/8 both arms. One of four successful scrambled Terra circuits used
a supplied gate. Original and scrambled conditions use equal total gate
budgets with two-gate slack. All eight-input attempts added no gates.
No observed completion gain, no training transfer measured.

Useful-prefix positive control complete: Luna 0/8 clean and perturbed;
Terra 4/8 both. Successful Terra clean outputs use all prefix gates,
perturbed outputs use all undamaged prefix gates. Eight-input attempts
still returned empty continuations. User selected a one-task very-hard
RL experiment; candidate and representation remain open.

## Reversible circuit environment

New environment at research/experiments/reversible_initial. Native
permutation state and generalized Toffoli actions; five published
15-gate four-bit benchmarks downloaded locally and witnesses verified.
Independent three-bit BFS matches the published distance histogram across
all 40,320 permutations. User intends one very hard fixed target.

First reversible frozen screen: Luna 0/4 in each of root, uniform and
near-goal starts. Terra 0/4 root, 0/4 uniform, 3/4 near-goal. Exact
replay of all 24 responses verified. Single hard target 4b15g_1.

### Aurora circuit screen preparation (2026-11-26)

Checked out `55a0e77` on Aurora at `/h/405/memo/rrl-phc`. Prepared a matched
three-wire exact-distance frozen screen using cached Qwen instruction models
and the existing RCC Python environment, with two independent one-GPU Slurm
array tasks. The hypothesis, panel and manifest contract are in
`research/experiments/reversible_initial/README.md`. CPU tests passed;
submission is blocked by missing Slurm configuration and the host has no
visible NVIDIA device. No GPU job ID or model results yet.

### Full matched circuit GRPO (2026-11-26)

User chose to skip further diagnostic prerequisites and directly compare
practice from identity against practice from independent uniform random
current permutations. Implemented both arms using the existing medical-AI
TRL 0.29/PEFT runtime and a pristine cached Qwen3-4B instruction checkpoint.
The fixed three-wire eight-gate target, eight-gate budget, binary exact
replay reward, 512 groups × 8 completions per arm, and 128 pre/post
identity-start evaluation attempts are registered in
`research/experiments/reversible_initial/README.md`. Training, checkpointing,
rollout audit and matched post-run comparison are implemented. CPU unit and
TRL integration tests passed. No CUDA device is exposed to the session and
Slurm configuration is absent, so no GPU job ID or model results yet.

### Direct Aurora GPU launch (2026-11-26)

GPU inventory recovered: six of eight RTX PRO 6000 Blackwell GPUs were fully
idle. Slurm configuration remains missing. Started the matched GRPO arms
from training source `0f8423a` using the existing RCC direct GPU launcher,
with shared advisory locks and live idle/device checks; no unrelated processes
were changed. Wrapper source `/mfs1/u/memo/rcc-research/current/scripts/aurora_gpu.py`
(SHA-256 `845fe5b5486fddae6e5f598cfc232dd1c0e7e00de70f5e2c06486d1cf937378f`)
is preserved as `cluster/operational_snapshots/aurora_gpu_20261126.py`.

- Identity: `rrl-grpo-identity-20261126t143601z`, GPU 0,
  `GPU-51e9e550-a798-120d-2926-5c76e25b9e56`, launcher 949062, child 949069.
- Exploratory: `rrl-grpo-exploratory-20261126t143601z`, GPU 1,
  `GPU-e5de478a-c420-a9e6-0e18-093f28ed5069`, launcher 949079, child 949085.

Run outputs `/mfs1/u/memo/rrl-phc/runs/<run-id>`, logs
`/mfs1/u/memo/rrl-phc/logs/<run-id>.log`, ownership records
`/mfs1/u/memo/rcc-research/locks/<run-id>.json`. Both launcher records were
running at check; children were still initializing with shared-filesystem
waits, with no verified rollout yet. This is direct process ownership, not
Slurm reservation. Initial detached shell attempt did not survive; retried
with active launcher sessions, keeping the same registered experiment.

## November 27 task-family audit and terminal-only learning pilot

Three independent reviewers implemented sliding puzzle, sorting network,
and elementary matrix row-operation environments. Frozen diagnostics and
random-policy calibration complete. Main thread trained a small stochastic
policy on a fixed exact-eight-gate reversible problem. Two of 16 near-reset
then root runs crossed 10% root success, including one with already-solved
resets excluded; root-only and near-only controls never crossed 10%.
Independent replay verified fresh 175/512 and 132/512 root successes.
The effect is rare at this budget, and no LLM training claim follows.
See research/TASK_FAMILY_AUDIT_2026-11-27.md and linked experiment notes.
The concurrent Aurora GRPO work above remains independently recorded.

Reset-geometry investigation: exact three-bit random-policy hitting
probabilities for start-centered, goal-centered, uniform, equal-distance
and shell-balanced distributions plus horizon slack. See
research/RESET_GEOMETRY_AND_FREEDOMS_2026-11-27.md for user idea-dump,
prior-art audit and alternative degrees of freedom. No new training run.

## Broad environment freedom experiments

824 small-policy runs across 103 formulations, four fixed task families.
Sorting radius-six root walks then ordinary training 63.7% root success;
long/easy random resets zero. Reversible near-goal exposure 60% then
ordinary 67.08% exact root probability, balanced shells 63.71%; broad
shell competence declines during root specialization. Static graph
coloring random constraint masking strong but expected reward is
conflict-count shaping, deterministic control matches. Static subset sum
tolerance annealing yielded one rare delayed breakthrough. See
research/ENVIRONMENT_FREEDOM_EXPERIMENTS_2026-11-27.md for detailed
audits, figures and artifacts. All non-LLM fixed-task experiments.

## Trillium CPU long subset-sum experiment

Job 2938839 (def-zhijing/debug, one 192-core node, 11s elapsed) completed
all 72 learning trajectories of 60,000 updates each. Final aggregation
exited nonzero on cross-platform float64 bit-equality; D-169 records
the 2.86e-15 maximum discrepancy, exact integer counters, offline
recovery, and numerical tolerance. All output preserved and audited.
Ordinary exact-only reaches 8/8 near-certain solutions by update 7200.
Early switched/annealed arms also converge, but sustained tolerance
and bit masks collapse exact solution support and late tolerance only
3/8 converge. No durable advantage over long ordinary RL on this task.
See research/experiments/subset_long_trillium/README.md.

## Hard reward-bootstrap bottlenecks

Four verified positive fixed-task controls: eight-wire nearest-neighbor
sorter ordinary 0/8, native reset then root ~99.4%; five-wire CNOT
ordinary 0/4, goal reset then root ~99.9%; depth-29 sliding puzzle
ordinary 0/2048, uniform/goal reset then root 2048/2048 (tabular Bellman);
five-disk Hanoi ordinary ~2.44e-15, uniform then root 99.25% (tabular
REINFORCE). Exact random-policy first-hit estimates establish explicit
discovery barriers. Harder nonlinear reversible and linear-architecture
Hanoi arms are null despite abundant assisted reward. All non-LLM.
Trillium jobs 2938970,2938979 completed 18s each; results audited.
See research/REWARD_BOOTSTRAP_BOTTLENECKS_2026-11-27.md.

## Hanoi exposure failure mechanism

Offline capacity certificates show the existing shared linear policy can
represent near-perfect five- and six-disk root solutions. Nevertheless,
uniform or goal-walk practice sharply reduces root-route probability in
the saved linear policies, while tabular policies improve it from the
same initial action distribution. Exact expected reset-gradient alignment
sometimes becomes negative at the learned parameters. This separates
reward accessibility from transfer; endpoint diagnostics are not causal
proof. No new training performed.
See research/experiments/hanoi_mechanism/README.md and the reusable CPU
launch guide cluster/TRILLIUM_CPU_QUICKSTART.md.

## Hanoi horizon and optimizer mechanism

Independent agent critiques identified the strict optimal action cap as
a major evaluation confound and all-state shortest-policy infeasibility
for shared linear logits. Trillium job 2939159 (25 seconds, 48 runs)
reproduced all 24 original-horizon policies bit-for-bit and found that
at doubled horizon six-disk tabular uniform and switched reach 99.34%
and 99.99%, respectively, vs zero root-only training wins; shared linear
still fails. Exact-gradient offline diagnostic reproduces severe linear
root collapse without sampling noise. Root-only capacity certificate
also beats linear achieved reset reward, so root/assisted performance
need not trade off. See research/experiments/hanoi_horizon/README.md.

## Exposure beyond reward bootstrapping

Three independent critiques support a stricter, budget-bounded
hypothesis: exposure discovers reusable computational strategies
ordinary already-competent RL does not acquire. Fork common competent
checkpoint; use unchanged verifier/reward and matched primitive compute;
test disjoint root tasks and independent strategy mechanism. Preferred
candidates are semantics-preserving reversible circuit compression,
multi-output XOR synthesis and physical maneuver optimization.
See research/ALCHEMY_DISCOVERY_2026-11-27.md for the verbatim idea-dump,
agent proposals, controls and falsifiers. No training launched.

## Joint exposure CPU panel

Independent magic-of-RL review refined the panel with matched ordinary
checkpoint forks, medium-root Sokoban, rank-nine visitation/path audits,
and separate gradient versus momentum-update counts. All 13 tests pass.
Job 2939388 completed successfully on Trillium def-zhijing, 192 CPUs,
in 75 seconds. All 220 learning records retrieved and common-prefix
checks passed. Hard Sokoban solvable resets achieved 994/1024 unassisted
root successes versus 0/1024 ordinary and 91/1024 switched; unrestricted
legal resets failed. No compelling superiority after ordinary progress
in Flip, medium Sokoban, TSP or matrix; reversible remained unsolved.
See research/experiments/exposure_cpu_launch/README.md and archived results.

## Exposure beyond reward bootstrapping: four CPU pilots complete

Every common ordinary checkpoint qualified (four independent seeds in
each task). Reversible compression and XOR synthesis showed worse
held-out mean gate counts with exposure than ordinary continuation;
tensor compression showed a small gain near optimality, reproduced
almost entirely by unrestricted random exploration. No novel
computational strategy established. Original racetrack random-prefix
exposure improved 75% common held-out success to 100% before
specialization and 93.75% afterward; ordinary final 75%, on-policy
prefix final 75%. New steering skill on an unseen barrier geometry,
not advanced mathematical/computational alchemy. One ordinary seed
also discovered the maneuver transiently. All four Trillium jobs
completed (2939396, 2939367, 2939371, 2939370); source, logs/checksums,
verified outcome and compute limitations in individual reports.
See research/ALCHEMY_DISCOVERY_2026-11-27.md.

## Creative mathematics: tree-polynomial discovery panel

Exact tree verifier, five analytic witness checks, first CPU panel
(186 runs, 24.38M verifier calls) completed job 2956895; zero assigned
target successes, one off-target witness. Raw PG converged to paths;
normalized CEM converged to stars; binary PG no updates. Exact landscape
audits establish both opposed local optima. Published PatternBoost
artifact has zero accepted objects in 99,980 valid fresh generations,
but a bounded local-search probe yields 12/100 learned starts versus
4/100 uniform, nearly identical verifier budgets. Independent replay
matched every final policy evaluation. Normalized PG constant-score
roundoff issue documented D-170 and corrected, rerun 2957103; stronger
cycle vs single search and learned vs uniform starts job 2957070.
Both observed running before SSH multiplex expired; pending retrieval,
no duplicate submissions. See
[experiment report](research/experiments/tree_polynomial_discovery/README.md)
and [historical audit](research/experiments/tree_polynomial_discovery/AUDIT_RESULTS.md).

Tree-polynomial followups retrieved November 28: 2957070 and 2957103
both completed exit 0, all 129 final batches independently replayed
exact, no warnings. Corrected normalized PG remains zero-hit and
collapses to stars on independence tasks. Raw CEM plus local search
at equal 4.194M calls per start arm yields 768 vs 2 successful endpoints
(n56/i28) and 833 vs 3 (n60/i30), learned vs uniform; zero initial
and final unassisted hits. Hard n56/i27, n70/n101 double remain
unsolved. Complete cycle is not superior to single deletion in the
strong positive comparisons. See updated tree-polynomial README and
retrieved_cycle/retrieved_corrected evidence. No outstanding jobs.

## Racetrack directional follow-up (Nov 28)

Council identified prior straight-route interpretation error: training
gap1 requires downward steering and the entire held-out split exactly
reflects the training split. Reconstructed common policies solve gap1
244/256, gap8 0/256; exact transition reflection verified; frozen
ordinary finals reflected solve 1024/1024 (unreflected 768/1024).
Exposure teaches unassisted orientation transfer rather than an
entirely new steering skill. Exact prefix occupancy supports a lateral
coverage explanation. Ranked next tests: axis-specific resets, velocity
cross-section, retention, and symmetry-distinct multibarrier geometry.
See research/experiments/alchemy_racetrack/README.md. No new training.

## Parametric mathematical construction council pilots

47 stochastic local runs plus a generic enumerator; executable trees,
graph families, and diagonal Latin squares with held-out sizes.
Known post-run witness programs fit every tested DSL, but tree
and graph family learners fail; direct graph PG solves n5 only.
Single Latin squares produce generalizing programs even with random
sampling (no clear CEM advantage); orthogonal pair and shared-selector
pair remain zero. See
[consolidated report](research/PARAMETRIC_MATHEMATICAL_CONSTRUCTION_2026-11-28.md).
No remote jobs.

## Andrews–Curtis discovery panel (Nov 28) complete

All four registered tracks and explanatory follow-ups finished, six
Trillium jobs (2963438, 2963442, 2963454, 2963476, 2963481, 2963486).
Native frozen ACSolverX audit: fresh automorphic images 1273/1392,
parents 512/512; matched image-length/witness controls 1364/1392.
Swap and first-relator inversion depress performance despite exact
canonical successor-set equality and equally short transported
witnesses. Failed snapshot continuation loses to residual-budget
root restart 130/1024 vs 227/1024. Small primitive barrier graph:
ordinary 131/4096 heldout barrier vs 1233/4096 matched controls;
branch 330/4096 driven by one seed/root. Exact Markov recurrence on
that root: ordinary gate-entry 1.42%, conditional finish 99.27%;
branch entry 91.75%, conditional finish 99.95%. Autonomous 2–4
primitive programs do not improve heldout performance, even after
externally allocated exploration. No claim of generic superiority,
novel conjecture solution, or full upstream training reproduction.
See [panel report](research/experiments/ac_panel/README.md).

## Internal computation exploration (2026-11-28)

Completed two Trillium CPU panels, jobs 2963472 and 2963488 (76+64
runs), all 38 unit tests pass, 1,372 local evaluation panels replay
without count discrepancy. Small terminal-only NumPy REINFORCE models,
not upstream Sokoban or Alchemy reproductions. On branching corridors,
six-tick training with isotropic hidden noise improved unperturbed
18-tick longer-path exact success 61.7%→92.5% across four seeds, no
native six-tick improvement; ordinary specialization erases most gain.
Live same-observation latent snapshots give one exceptional seed:
512/512 fresh long boards at18 ticks, 510/512 much longer boards at32,
510/512 deeper long boards at18. Other seeds less dramatic; reuse
not generally better at native budget. Replanning intervention harms
fresh and stale performance; a superficially strong revision case is
actually phase-dependent oscillation. Independent diagnostic confirms
an already-learned computation can become fragile under continuation.
Generic workspace routing not superior at native compute. Alchemy toy:
original hidden permutation split confounded by marginal prior;
balanced parity followup validates partial evidence-use benefit from
visible identity (37.61% vs slot25.05%), history branching worse
(33.25%). Learned favorite-action fixation survives balanced prior.
See [first panel](research/experiments/internal_computation_panel/README.md)
and [followup](research/experiments/internal_computation_followup/README.md).
No additional scale solely for significance; identify next discriminating
hypothesis, preferably richer creative environment.

## Andrews–Curtis gateway council (Nov 30) complete

Six council jobs plus exact 76-policy/400-state audit completed exit0.
Best implemented mechanism: independent lineages share verified successful
native snapshots (not solutions), matched to own-bank root/depth/count,
with source generation charged to ordinary comparator. Peer matched
553/4096 vs extra ordinary128, improves all four seeds and aggregate
control/moderate. Exact 124 nonrepresentative test roots per seed:
peer21.75% vs extra ordinary14.61%, all four seeds improve; excluding
historical gateway's entire group21.64% vs15.44%. Still one cyclic
conjugacy family; no universal high-success claim. Full-prefix verified
credit consistently broadens access but harms downstream execution;
ordinary specialization restores execution and preserves entry, exact
representatives13.45% vs ordinary3.20%, 3/4 seeds improved. Temperature
gains mostly historical root; gradient projection negative. Do not
assume combinations additive. See
[combined council adjudication](research/experiments/ac_gateway_council/README.md).
No further panel jobs running.

## Weight-space alternative strand (Nov 30): initial panel complete

Three independent tracks, no reward modifications. Matched same-seed
causal representation audit: seed45 branch trunk→ordinary head raises
historical root success 1.41%→83.57%; head-only5.20%. Seed44 ordinary
3.11% and branch4.13% combine to midpoint73.41%, logit mean76.59%;
one donor knows opening, other continuation. This is complementary
local behavior, not uniquely weight synergy. Broad 124 held-out-group
nonrep mean ordinary14.985%, midpoint14.567%, branch19.137%.
Protected Fisher-null weight noise preserves training-success logits
but performs worse after ordinary specialization (1.15% vs6.26%).
Historical quarter rollback representative gain disappears in broad
audit; periodic rollback worsens. Donor-free merge 40 paired runs:
full ordinary13.80%, periodic12.07%, half serial13.99%, isolated
endpoint11.11%. No generic improvement established. Direct prior art
PSN-RLVR, 3PO, ASE, ISO and merging/rollback methods documented.
Two cluster jobs 2978433 and 2978453 completed exit0; separate local
exact recurrence and independent native replay verified. See
[weight panel](research/experiments/ac_weight_panel/README.md).

## Recurrent oscillation investigation (2026-11-30)

The selected replan-interruption seed45 phenomenon is replicated, not
a single-seed anomaly. Frozen all 24 archived policies: late confident
alternations 401/512 replan, 367/512 interrupt, 163/512 replan-noise,
0/1536 ordinary controls. Exact seed45 training replay all weights and
training wins identical. Fresh offset1000 29-run panel: replan47.9%,
interrupt40.4% late alternations, unchanged-goal interruption and
alternate-goal reset zero. Goal removal and symmetric no-goal controls
expose autonomous latent dynamics; finite-time tangent growth frequently
positive but no proof of chaos. Vary total readout deadline (16 new
runs, matched active compute) lowers late flips to32.0/13.6%, one seed
still 100%. Familiar native12 competence generally remains high; long18
worse than ordinary. More nonzero-gradient updates under stale retention
remain a plausible alternative mechanism. All retrieved records verified
and independent local replay matched 696+384 episode panels, no count
mismatches. Trillium jobs 2978495,2978505 completed exit0. See
[oscillation study](research/experiments/oscillation_study/README.md).

## Complementary experience cross-domain panel (Nov 30) complete

Four Trillium jobs completed; direct AC peer→ordinary exact
nonrepresentative20.61% vs persistent21.75% vs extra ordinary14.61%.
Sliding persistent peer28.93% vs own25.74 and ordinary25.45 (all4);
Sokoban peer→ordinary67.18 vs ordinary66.14 (all4, small); Hanoi no
gain; GL4/perm3 ceiling ~99%, tight perm3 diagnostic modest gain.
Single-donor discriminator on sliding joint support: own28.85,
single23.98, pooled27.50%; pool beats single all4 but not own.
Peer identity not automatically beneficial; candidate support and
experience coverage matter. Prior art substantially overlaps with
restart curricula, multi-policy roll-in and cross-model prefix
training; exact matched native state-only comparison not found,
no firstness claim. See [cross-domain synthesis](research/experiments/peer_exposure_synthesis/README.md)
and [literature review](research/PEER_EXPOSURE_PRIOR_ART.md).

## Aggressive internal-noise follow-up (2026-11-30)

132 completed CPU training records + eight local full-addition qualification
records, broad frozen audits; jobs 2978483, 2978499 (Sokoban startup error,
other panels complete), 2978506 (corrected Sokoban), 2978523 done.
Original corridor result reproduced exactly; all-tick independent noise
outperforms shared and behavior-matched clean-Jacobian control on depth
extrapolation, clipped and preactivation also help. Exact historical
optimizer replay: five momentum-only zero-gradient steps erase selected
corridor long32 capability 98.2%→25.0%; no restart needed. Five-bit
carry-only model at 256 bits/512 ticks: noise .3 512/512 vs ordinary
364/512; full carry chain 432/512 vs258. Frozen causal diagnostics
identify fast internal generate/kill transmission and overwrite.
Actual push-Sokoban/sliding tile/Lights Out negative or mixed, not
universal method. Full-word addition: one of four curriculum learners
qualified; from exact selected seed43 checkpoint, three paired noise .3
continuations yield 1536/1536 uniform 32-bit full sums vs ordinary1/1536
and logit1345/1536, with native performance retained. Frozen 256-bit
uniform whole-word exact99.04%, sampled/greedy192/192 (three policies
on shared 64-word bank), ordinary0/192, logit57/192; train max width5,
six ticks, eval512/1024. Full propagation stress has remaining
schedule-dependent failures. No population estimate for selected base,
no proof of unlimited arithmetic, no LLM result. See
[research synthesis](research/NOISE_EXTRAPOLATION_RESULTS_2026-11-30.md)
and [full addition](research/experiments/noise_addition_selected/RESULTS.md).

## Snapshot reuse causal investigation (Nov 30) complete

Three Trillium jobs 2978501/2978522/2978534 completed exit0. 127 paired
training/continuation runs, exact historical replay intervals and
5,880 frozen coast endpoints. All 12 historical runs reproduce
bitwise. Same reuse is not reliably superior to independent noise
or permuted unique donors on new seeds; root-only modest native
advantage, Boolean negative, native push-Sokoban two-box gain small
and independently verified. Among 1,491 captures, 40 >=90% fresh long18,
only historical same42@600 exhibits strong natural-range portable
local goal mark. Independent42@550 fresh long18 99.18% without
same signature; loses to24.29%. Causal goal-delta transplant and
boundary clamps identify localized nonlinear propagation and loss
of spatial exclusivity. Strict replay from captured full Adam/RNG
state: eleven zero-current-gradient updates587–597, mark appears592,
success99.79%593; native score unchanged. Momentum-only drift alone
can destroy full competence through spillover into wrong branch.
Coast screen finds 32 robust >=90% acquired endpoints (27 captures)
and 70 losses (22 captures), mean declines and no newly acquired
same portable mark. No reliable acquisition/retention intervention
or broad generalization claim. See
[mechanism program](research/SNAPSHOT_REUSE_MECHANISM_2026-11-30.md),
[panel](research/experiments/snapshot_research_panel/README.md),
[strict replay](research/experiments/snapshot_transition_replay/RESULTS.md).
Bulk 71-run capture archive retained locally/cluster; compact metrics,
final policies, checksum manifest and selected fixtures published.

## Failed-trajectory revival council (Nov 30) complete

Five jobs 2978528,2978530,2978548,2978531,2978559 all exit0.
Across AC/CNOT/sliding/Sokoban uniform suffix revival→ordinary improves
mean native heldout; adaptive full best AC25.91% vs14.99%, controls
degrade; uniform full CNOT H12 94.61% vs77.43% (all4 vs suffix90.86%),
uniform suffix sliding45.21% vs25.49%, Sokoban68.61% vs65.12%.
Adaptive ranking and retirement not universally useful. AC fixed
bank 550 initially zero-hit points: repeat common repairs3, final
ordinary73, uniform full117, adaptive full162; maturation beyond
immediate retry luck. Puzzle actual chronology246 run-specific keys
later repaired after all-fail fresh group. All full paths independently
verified, native root-only evaluation; no supplied repairs or progress
labels. See [combined report](research/experiments/failure_revival_council/README.md).
No outstanding council jobs.

## Failure maturation structural and timing audit (Nov 30) complete

All frozen-bank AC replay counts reproduced, actual repaired paths saved.
Among162 adaptive-full repairs,150 old prefixes have cycles,60 retain>=3
old edges after whole-path loop erasure,40 retain>=3 less-likely old
edges plus more-likely new suffix (ordinary18/73). Exact recurrence
finds six intersection examples with reliable matured continuation and
<.001 upper bound on all earlier endpoint arrivals; some are redundant
routes on already-solved roots. CNOT actual first-positive-after-zero
uniform-full36 keys,33 retain>=3 old edges. Direct matched fixed-bank
timing job2980953 exit0, 20 final independent recurrence checks:
early/late suffix2.38/6.47% representative barrier, early/late full
7.83/3.73%, ordinary2.36%. Delayed yields more successful continuations
but not universally stronger root learning. LiDER, Failure-Prefix
Conditioning, Go-Explore, stitching are close precedents; focus temporal
complementarity and lost access, not novel replay claim. See
[combined maturation report](research/experiments/maturation_council/README.md).
No outstanding council jobs.

## Computational generalization beyond arithmetic (2026-11-30)

User asked whether ordinary RL on 256-bit inputs could learn the same
skill; three-agent cross-domain panel completed 66 records, jobs
2981028 (50 valid runs, Dyck test startup roundoff only), 2981052
(16 recovered, exit0). Exact selected full-adder checkpoint direct256
finite uniform bank expected full-word reward 5.61e-149; even 10x
coasting screen virtually no mixed groups, not trained. Direct32
matched ordinary 0.39% width32, 10x4.97%; ordinary width curriculum
61.14% width32 /7.47% width256, 10x56.88/7.27%; short-noise reference
99.88/99.04%, same checkpoint and counted recurrent compute. Full-adder
frozen diagnostics show noise helps compose generate/kill/overwrite,
not just long initial-carry propagation. New NAND domain, train depth<=3:
four paired initializations, noise .3 full depth8 512/512 vs ordinary
337/512; frozen depth12 (8191 nodes) 128/128 vs80/128; irregular256
leaves256/256 vs171/256, matched extra inference, shared test banks.
Binary sort negative (conserves counts better but loses order); Dyck
finite-prefix improvement, long matched-suffix all chance; S3 and simple
Boolean automaton did not qualify. 108 direct, 1152 sort, 1296 Dyck
frozen replay panels match; NAND remote audit passed, frozen stretch
exact recursive verifier. See [panel](research/experiments/noise_generalization_panel/README.md).

## Learned computation fragility, transport and preservation (2026-11-30)

Follow-up to snapshot-reuse mechanism findings, keeping all three original
threads (direct full-task learning, alternative exploration, conversion and
preservation). Job 2981079 completed 62 trained endpoints, six frozen controls,
and corridor continuation panel. Historical Adam drift of 0.453% relative L2
can destroy long corridor performance while matched random perturbations do not;
noise-trained arithmetic backbones transfer to ordinary readouts. Four/32-tick
mixed-depth training on unchanged short goals improves native four-tick execution
85.58→91.01%, retaining 96.48% long256 vs 99.03% frozen and 32.29% ordinary;
active work 4.5x ordinary despite matched padded compute/proposals. Readout-only
hybrid specialization similarly retains long32 (98.36%), unlike full or random
coordinate updates. Direct-long corridor learning can also be fragile; rarity
weighting, entropy and temperature controls generally do not replicate noise.
See [consolidated fragility report](research/FRAGILITY_RESEARCH_2026-11-30.md).

Dense acquisition job 2981114 completed 24 continuations (four seeds):
ordinary seed42 briefly reaches ~87.5% on fresh long32; noise+Adam42
29 diagnostic high-state entries/28 losses; current-only noise42 21/21;
skip-zero noise42 15/15. Momentum-free zero-gradient steps cannot move
weights yet discovery/destruction still occurs on nonzero gradients.
Native-only and latent checkpoint selection fails separate-seed confirmation;
fixed portfolios fail matched final-repeat inference. See consolidated report
and acquisition/selector RESULTS.md. No outstanding jobs in this panel.

## Expanded computation discovery: 15 new domains (2026-11-30)

Trillium jobs 2981485 and 2981520 completed 90 matched training records
(45 paired seeds). Five clear compositional wins on irregular 256-leaf
expressions: three-valued min/max 49.47→97.90%, five-valued min/max
52.65→88.75%, set algebra 67.41→97.39%, cyclic tournament evaluation
71.93→98.05%, bounded min-plus 42.00→78.19%. Frozen min/max on
alternating 1024-leaf game trees 57.72→99.98% at matched ticks, and
irregular 1024-leaf 48.96→97.90%. On fully enumerated actual Connect Three
game trees 66.19→95.41%; tic-tac-toe 59.89→72.62%. These evaluate supplied
payoff trees, not board-to-move agents. Six successful domains also
generalize to shared DAGs; frozen NAND policies execute supplied
multi-output arithmetic circuits (32-bit addition, 8-bit multiplication,
64-bit population count) with 256/256 whole-word greedy correctness each
versus 0/256, 0/256, 24/256 ordinary. No arithmetic-circuit retraining.
Graph distance mod three partial gain, nearest and reachability negative;
mixed and modular expression tasks mostly not competent. All paired
forks, budgets, labels and result checksums audited. See
[results](research/experiments/noise_composition_discovery/RESULTS.md)
and [chart](research/experiments/noise_composition_discovery/discovery_results.png).

## Systematic noise extrapolation study (2026-11-30)

Completed seven jobs (2981625, 2981636, 2981645, 2981658, 2981667,
2981674, 2981685), 1585 new training records and 508 frozen evaluation
records. Frozen original NAND executes every gate on two 100k-gate
DAG banks (16/16 each) and 163841-gate graph closure (16/16), 64-bit
multiply (32/32), 1024-bit ripple add (8/8); failure boundary on
1024-bit prefix add (24/32), 2048-bit popcount (28/32). Two-channel
22-parameter noise RL and CE models execute all tested 64-bit
multiplication, 1024-bit prefix addition, sorting and large shared
DAG output banks. 109 distinct arbitrary operations (120 draws),
all 16 binary tables, four methods, two seeds; OOD mean 43.8→47.7%
RL, 42.0→47.7% CE, below mean majority ceiling 48.5%; native
competent nontrivial nine-table RL slice 78.7→92.3%. Large alphabets
mostly fail even increased width; CE width64 rescues native C8 but
not OOD. Minimax matched 16-variable QBF 24/48→48/48, Connect
Three optimal move 48/96→88/96, fixed-horizon 64-variable dataflow
closure 0/48→43/48. Direct higher arity negative. Direct 5×
whole-output circuit learning remains poor (multiply 9.07% vs 99.96%
frozen noise). Supervision controls fail to rescue prior sort/graph
negative domains. No jobs outstanding. All manifests, paired budgets
and source snapshots audited. See [systematic report](research/NOISE_SYSTEMATIC_STUDY_2026-11-30.md).

## Integrity audit of noise and learned computation (2026-11-30)

Jobs 2981773/2981818/2981828 complete. Bit-for-bit reproduced
original width16 and tiny width2 NAND ordinary/noisy seed42 weights,
forks, reward counts, evaluations. 208.65M reconstructed actual
Gaussian draws, scale .3, all ten sampled tensor hashes match,
independent replica/node/tick/channel and label correlations near
zero; no noise during evaluation. Captured actual sampled RL rollout
states/actions/rewards. Independent exhaustive 12-DAG ×256 input
test: three tiny noise policies and original noise42 each
307200/307200 correct internal gates, both ordinary root parity
128/256 vs noise 256/256. Readout trajectory causal NOT64 input
flip appears at tick65. Seed45 1024-bit prefix failure exactly
reproduced (16 wrong bits at tick90), repaired at tick180,
leaf decoder still nonuniversal; tiny correct every node at tick45.
Independent minimax/set/RPS internal-gate audits strongly positive
but imperfect. No evidence of leakage or scoring bug in tested
paths; see [integrity audit](research/experiments/noise_integrity_audit/RESULTS.md)
and [trajectory chart](research/experiments/noise_integrity_audit/trajectory_audit.png).

## Next-cycle compositional discovery (2026-11-30; complete)

Competent checkpoint forks completed job 2981938: 19/72 ordinary prefixes
qualified (all primitive entries correct + native expected ≥95%, 12/36
operations). Identical checkpoint, optimizer, task/action RNG; frozen
61.10%, ordinary continuation 54.72%, noise 78.00% on irregular256;
17/19 positive, both retain all table entries in 18/19. Local clamp
62.54→55.21 ordinary /75.26 noise. Prior-fit prospective predicted-high
qualified tables +29.50pp vs low +3.00; Spearman .497 (12 tables).
Mixed min/RPS jobs 2981925/2981954: homogeneous-only transfer imperfect;
shallow mixed exposure increases depth8 balanced accuracy, ordinary RL
55.54 vs noisy 74.68%, CE 71.68 vs noisy CE 92.04%; structured all-reachable
DAG and root-changing operator flips confirm gains. Direct noisy whole-
output learning 2981946 at 5× compute remains 9.07% multiplication,
3.81% popcount, identical to ordinary; no rescue from noise alone.
Fresh 160 endpoints and exhaustive battery 2981933 complete. Final
full-battery pass 22p ordinary/noise RL 2/20 vs14/20, 58p 0/20 vs15/20;
CE 2/20 vs12/20, 0/20 vs15/20. All 56 native-competent noisy models
pass, and every seed tested all65536 multiplication pairs, paired
64-bit adders and every gate on two 100k-gate DAGs. Frozen timing
2981920/2981983: 22p ordinary RL 0/3→1/3 on 8(D+1), noisy3/3
already registered; original noise3/4→4/4, ordinary0/4. Exact rational
certificate for actual 22p noisy seed42 proves persistent correct
Boolean DAG execution by 15+5D under bounded 1e-5 update error;
binary32 corollary conditional on stated numerical approximation bounds.
All jobs exit0, no pending work. See [next-cycle report](research/NOISE_NEXT_CYCLE_2026-11-30.md).

## Stronger baseline cycle (2026-11-30; complete)

240 architecture training endpoints plus 240 frozen stress records:
NAND full long-battery pass (six seeds) tanh RL 0→5, GRU RL 0→6,
GRU CE1→6, hard-sign RL2→2, stateless MLP RL5→5 and CE6→6.
Thus simpler architecture displaces noise on NAND. Mixed MIN/RPS
fully reachable depth67 DAG all-gate exact: stateless CE78.78→94.14,
RL21.88→38.15; GRU RL14.19→68.62. Noise benefit survives richer
processors and even stateless composition, but is not universally
necessary. 304 stability suffixes: explicit Jacobian71.58, local
perturbation consistency71.34 vs ordinary54.72/noise78.00 on deep
irregular; local robustness exceeds noise. Zero-clean-gradient
calibration correction retained. 48 combinatorial endpoints:
MaxCut n256 86.58→85.93%, sequential legal MIS n256 43.73→43.82%
vs min-degree42.90%; no meaningful noise quality improvement.
Standard PyTorch recurrent relative attention addition 32 endpoints
+16 competent CE→RL forks: native CE perfect; RL from scratch
fails; noise protects native competence against ordinary RL
collapse but does not beat frozen deep arithmetic. Published
DNAR pinned official implementation (supervised state transitions,
not terminal RL) full 12-run comparison 2982137 complete: BFS and randomized
maximal independent set each 100% exact on original test64, all 3
paired seeds per arm, with and without Gaussian pre-bottleneck
noise. Original hints, discrete states and Gumbel attention retained;
not equal-supervision terminal RL and not maximum independent set
optimization. 652 full new training records, 240 frozen architecture
stress records, four external qualification pilots. All jobs exit0;
no pending work. See [stronger-baseline report](research/NOISE_STRONGER_BASELINES_2026-11-30.md).

## Hard mathematical search noise transfer (complete, 2026-11-30)

User requested challenging existing search/discovery tasks and scaling,
not more supplied circuit execution. Tree-polynomial 2982303: 40 runs,
5,242,880 verifier checks, zero verified witnesses despite dense terminal
signal. Parametric graph family 2982358: native five-vertex noise exact
probability 74.99% at6 ticks→99.86% at12, but zero n>=10 success across
all frozen samples and greedy ticks1–128. Rare reversible 2982304/2982338:
all 20 runs zero exact ten-gate root reward despite ~79–81% local native;
long action horizon64 permits 366/4096 ordinary vs440/4096 noisy
(nonoptimal), extra inner ticks degrade; exact root support below random.
AC 2982301/2982336/2982360/2982372: competent exact MLP warm-start
14.99% frozen, recurrent ordinary14.15%, noise .1 16.13%, .3 15.39%;
cap12 all near zero, more ticks no rescue. 15-puzzle 2982305/2982355/
2982368/2982375: baseline and curriculum fail native qualification;
frozen competent 2x3 policies transfer to easier 4x4 shallow/medium
with noise gain, no hard/PDB-hard success at any tested horizon/ticks.
All jobs exit0, no pending work. Main conclusion: hard search/discovery
does not replicate dramatically stable supplied-DAG execution; native
settling and modest easier transfer effects only. See
[complete hard-search report](research/NOISE_HARD_SEARCH_TRANSFER_2026-11-30.md).

## Simpler stability mechanisms (2026-11-30)

Job 2982558 complete, 203 runs. All 19 competent table forks:
ordinary54.72%, Gaussian78.00%, equal-variance Rademacher77.46%,
quant25/50 59.63/62.26%, hard channel bottleneck58.61%, exact
compute-matched randomized 4/8 horizons66.83%. Prior floor Jacobian
71.58%, consistency71.34%. Named NAND/RPS/minimax/mixed MIN-RPS,
3 paired seeds, 9 arms. NAND Gaussian/Rademacher both 192/192
all-gate DAG, Jacobian190/192, consistency191/192. Mixed irregular
Gaussian75.46%, Rademacher83.07%, Jacobian85.80%, consistency82.31%;
minimax horizon89.64%, Gaussian95.82%, consistency98.42%.
Rademacher weaker on RPS DAG despite comparable irregular accuracy.
Deterministic rounding and bottleneck partial/negative. Clean inference,
retained-interface separately named; exact baseline weight replays
18/18, common forks/task/draw/budgets audited. Explicit penalties add
compute and signal, not exact Hessian trace. Gaussianity unnecessary
but no single alternative universally matches. See
[results](research/experiments/noise_simple_stability/RESULTS.md).

## Looped Transformer council (2026-12-02)

Three independent CPU pilots and targeted follow-ups on terminal-reward
learned computation without supplied dependency masks. Serialized RPS /
subtraction expressions: 16 endpoints, all four prefixes fail native
qualification despite CE perfect primitive tables; 16-leaf chance, at
most2/64 changed-answer same-multiset pairs. Six syntax-marker CE prefixes:
closing marker improves length-matched inert native4 71→84/128, raw85/128;
no qualified forks. Global 2421p noncommuting commands: 0/4 RL, 3/4 CE
qualify; matched noisy RL preserves native97.85% vs ordinary90.44%,
modest six/eight-command gains, 16/32 chance. Random depth eliminates late
loss without improving correctness. Frozen 32-command external chunk
schedule (predicted intermediate symbols, not oracle) 97→252/288,
noise96→229 versus ordinary104→148; local skill already exists but
self-orchestration fails. In-context pointer routing 10224p: static memory
CE3/3 qualified vs global0/3; RL0/6. Static CE fork 15-hop frozen30.86%,
ordinary RL22.92%, noisy RL42.71%, ordinary CE17.58%, noisy CE55.21%;
11-hop noisy RL mainly preserves; noisy CE88.67%; no reliable 31-hop.
Matched noise-throughout/delayed pure RL acquisition all6 fail. See
[council summary](research/experiments/ut_council/RESULTS.md), exact
registered pilot reports, archived weights and independent audits.

User redirected toward genuinely competent published baselines rather
than new synthetic architecture trials. [Published extension plan](research/experiments/ut_council/PUBLISHED_PLAN.md):
Kohli looped compositional reasoning, Bansal released progressive prefix
sum checkpoint, Fan official adaptive loop length generalization. STARS
already at reported arithmetic loop-depth ceiling; smaller-model/novel
axis possible but not dispatched. Published comparisons in progress;
no claim of surpassing published results until baseline verified.

### Published baseline extension and closure (2026-12-02)

All ten council Slurm jobs completed exit0; no active work. Scratch/read
controller 2358p: soft/hard RL0/4 native qualification, soft CE0/2, no
conditional suffix; free read paths collapse. Released Bansal progressive
prefix-sum checkpoint (3.12M params, original data/Adam/alpha1 CE) reproduced
32/32 exact at published237 loops on sampled512bit bank. 48 matched
32bit updates: every held-out case persistently correct by ticks
frozen/clean/noise512=218/191/169,1024=425/377/301 (N4). At512 tick169
4/32,17/32,32/32. Fixed500 loops on8 fresh2048bit all0; no unlimited
generalization. Released Kohli 28.52M dynamic 12-hop checkpoint:
native49/50, 100 matched CE updates, OOD13–19 at16 loops frozen97/140,
clean88, noise.1 73,.3 23; .3 protects easy2–11 late32 187/200 vs
frozen152/200 but harms harder composition. Fan published-code reduced
parity H64 (50950 active),4000 updates all four native fail, no reproduction
of paper's large-budget accuracy. [Combined published results and curves](research/experiments/ut_council/PUBLISHED_RESULTS.md).
User identified Saunshi et al. ICLR2025 as especially insightful; [note](research/experiments/ut_council/SAUNSHI_LATENT_THOUGHTS_NOTE.md): parameter vs
computational depth, logarithmic p-hop construction, soft weight tying vs
state stability; potential next experiments documented, not launched.

## Saunshi follow-up council (2026-12-02)

Trillium auth expired (keyboard-interactive/hostbased denied); user asked
to reconnect, no remote job submitted. 28 local CPU endpoints completed
using isolated Torch2.15.0, no active training. Soft cosine sharing fork
of three qualified static-memory pointer checkpoints (10,224 hard vs
35,856 periodic untied): 24 identical-work CE/RL continuations,
15-hop CE frozen30.86%, hard16.67, free30.73, soft.1 31.51, soft10 34.11;
11-hop soft10 82.81 vs frozen74.74, counterfactual74.53 vs64.64. RL hard
40.49% at15 hops, free16.15, soft.1 11.33, soft10 20.96; no soft RL
superiority. Frozen phase diagnostic seed44 soft.1 RL periodic 27/256
vs block3 alone repeated172/256; posthoc selected standout only, all
blocks and seeds reported. P-hop paired CE 8964p first-hop94→100/128,
p2–4 chance, no native qualified; no logarithmic-depth claim. Symbolic
F5 equations single seed tied/untied CE800 updates D0 only54/43 of128,
D1–3 chance. Oracle distractor removal eval-only D0 tied121/128,
untied76, still arithmetic composition chance. Full larger acquisition
panels ready unsubmitted; not scaling blindly after failure. See
[Saunshi council summary](research/experiments/saunshi_council/RESULTS.md).

## Latent block reuse and temporal averaging (2026-12-02; complete)

Trillium auth restored. Three completed CPU jobs3003240/3003510/3003576
(36s/35s/46s), no active jobs. Fresh replicated old weak-soft RL seed44
normal50/512, block3 repeated330/512, deterministic all-block mean400/512
(389 all15); mean across18 old periodic endpoints26.33→38.81%. New
24 matched phase forks: random offsets/IID do not improve RL; free cyclic
RL default15.62→47.20% after mean compression (10,224p, same block calls),
vs hard-tie22.79%. Independent averaging controls (split2): hard final24.09,
phase mean47.14, independent4×150 mean44.86, temporal mean4 53.45,
phase matrix-only57.88%. 48 frozen learned scheduler endpoints: RL-source
global30.97/dynamic28.06 vs native-select31.14, mean39.71; scheduler not
superior. Exact tied trajectory replay every50 steps: fresh split3 15-hop
RL frozen30.14, final22.85, oracle-best measured individual46.94,
fixed mean12 55.47 (every hop54.04%, rewired both86.12%). Mean12 exceeds
every captured individual on all three seeds (224 vs207,184 vs179,
444 vs335 /512). Frozen nonbijective functions novel distribution mean12
93.16% 11-hop vs final66.15, frozen82.16; long-tail path exact77.73 vs34.18
and56.38. Named historical NAND/RPS/minimax/mix ordinary mean4 fails to match
noise (fresh irregular256 mean4 80.67/74.47/42.71/50.84 vs noise99.97/96.48/
98.95/79.29), so averaging not universal explanation of prior robustness.
Independent 360+240+228 pointer/phase panels exact, 36 named variants replay
all integer scores matched. No OOD-derived training signal or selection.
Averaging is established SWA/model soups, not novel as a method; conditional
new computational reuse evidence. Full [phase](research/experiments/latent_block_schedule_20261202/RESULTS.md),
[controls](research/experiments/latent_block_schedule_20261202/followup/RESULTS.md),
[trajectory synthesis](research/experiments/latent_block_schedule_20261202/trajectory/RESULTS.md)
and saved compact weights, logs, plots. Larger acquisition-failed p-hop/iGSM
panels not launched blindly.

## Original-method research reset (2026-12-02)

User explicitly redirects away from generic noise, averaging, and replications
of literature mechanisms. Council began with individual trajectories and
counterexamples in historical Lean, reversible search, and latent computation,
then generated and screened new mechanisms against known work. The strict
novelty threshold eliminated all flagship proposals this round; no new jobs
launched. Keep the concrete observations and two conditional narrow protocols
(live artifact-clock refund, in-flight computation across optimizer updates)
only as research notes, not approved training directions. Exact verifier-only
continuation compatibility is a useful discovery diagnostic, not a claimed
method. Discovery before prior-art veto; preserve native terminal goals, no
human-specified intermediate objects; avoid aggregate-only reasoning. See
[original-method council](research/experiments/original_method_council/README.md)
with verbatim user direction, all candidate/rejected mechanisms, individual
raw evidence, literature checks, and controls in three domain reports.

### Historical execution follow-up (2026-12-02)

Council executed frozen actual-trajectory diagnostics spanning NAND certificate,
5→256 arithmetic, historical C0/C1/RTU/RRL, latent pointer, reversible AC,
and the original physical pinball switch runs. New exact one-sided NAND
certificate for learned22p seed42: certified zero child + arbitrary other
within global box suffices for invariant correct parent readout after two
updates (original numerical bound). It does not establish a global 2D
bound. Actual arithmetic paired carry distinctions vanish under ordinary
but are retained then legitimately erased at overwrite under noise. Lean
62 reference-guided cross-failure witnesses,12 matrices independently
reverified; blind0/6 from three native-unsolved roots with exact original
header, job3006956 complete71s. Frozen native latent case44 t550/t600 same
wrong `[10,9,12,10]`, query crossing at hop2 entirely correct `[10,9,5,0]`;
cut3 correct final despite both seam decoders wrong. Physical pinball case
617003 both fail, same noise handoff at160 wins539; equal-attempt native
resampling better than handoff union. AC cross13 vs shuffle36 vs fresh2037;
selected exact root41245 seam distance2 but mature policy assigns pivotal
entrance probability~3.6e-8 despite successor q~.99998. These are concrete
complementarity and missing-access observations, not automatic new methods.
Live in-flight pilot registered from observed native case, CPU job3006965
completed25s: one-update handoffs create zero both-diagonal-fail new
positive samples and zero homogeneous-diagonal→mixed groups, stop. No GPU.
Mixed min/RPS exact paired child-vector clamp shows persistent parent
incompatibility with equal correct child decodes; mixed training fixes
the measured small panel. See [council execution index](research/experiments/original_method_council/README.md).

## Frontier fundamental-experiment council (2026-12-02)

User clarification: experiments before mechanisms; broad hypothesis-driven
raw trajectory discovery rather than a novelty-gated method invention loop.
Three independent council reports plus registered frozen tests. Same-weight
native pointer #123 two legal histories meet key13 and identical suffix→11,
cross produces wrong0 with margin3.994; generally same-version future
portability is good, so rare cases not universal. Exact two-action access
oracle AC root41245 ordinary native1.58e-7→.999413 with two substitutions,
one .00483; weak-soft pointer raw OOD ten cases require two isolated
block substitutions (all single and homogeneous fail), random matched
schedules stronger, no algorithm claim. Repeated correct key in identical
static map can lose subsequent operation through loop age; independent
agent high-confidence cases. Root dynamic transient edits generally preserve
consequence, not evidence systematic snap-back; equal oracle rare cases.
Strong matched computational-age test: native8/4, all1558 distinct
checkpoint/example base+delay paths entirely correct, eight equal extra
loop calls, 1/2/4/8 distinct visited values: resumed suffix5/694/1106/1142.
Same-weight, same future, actual legal one-swap maps; fixed point legitimately
absorbing in static task. No-self-loop matched forward/inverse16 tapes:
170 all-delay-correct dedup events, resume52 vs83 (5 vs7 distinct keys),
long bank null; not proof of state-count causal law. Short wait/release
training pilot job3007465 completed24s: strict common scope wait8 N529
full suffix2/9/9/43, static long15 wait145/768 vs ordinary289/irrelevant309; guarded
unordered program small native pilot job3007475 complete27s; both arms
stopped250 updates at acquisition gate (native RL.455, CE.555), no conditional
computation claim. No GPUs. See [frontier
council index](research/experiments/original_method_council/README.md).

Decisive residual-magnitude frozen control: all1868 matched correct
pre-return events, fixed8 suffix8, full cycle1275, fixed magnitude to
early1716, full cycle enlarged to fixed18; no-self-loop tape52/83 becomes
125/136 at early common norm, reciprocal norms61/61. Most dramatic
liveness loss attributable to scalar residual inertia, not evidence of
new computational principle. No generic normalization method claim.

Same-model interface scalar control: native cases111/123 still fail
with donor norm matched to receiver, reciprocal receiver works; OOD19
persistent past and19 future cases. Rare failure survives scalar confound,
not universal portability failure. See [frontier interface scale](research/experiments/original_method_council/frontier_interface_scale/RESULTS.md).

Wait-training scalar-control cull: common correct-release wait8 N529,
old/new whole suffix2/9/9/43 becomes509/469/456/445 when reduced to own
pre-delay magnitude; matching older growth ratios to wait also replicates
advantage. Targeted effect largely residual inertia, no scale. Both CPU jobs
3007465/3007475 finished; no active council jobs or GPU. Original questions
remain composition beyond scalar confounds, conditional computation without
supplied adjacency/order, coordinated access on unsaturated native tasks.

## Standard benchmark discovery fleet (2026-12-03)

User explicitly redirects to established games, NP-hard optimization and
circuit benchmarks with creative hypothesis tests, deep follow-ups only
if strange, and a living survivor/cull tally. Local CPU fleet (no GPU).
[Ledger](research/experiments/standard_discovery_20261203/TALLY.md).
Root actual 7×6 Connect Four official Pons End-Easy: scratch terminal-only
MLP native q .298→.413 vs tactical .686, isolated wins collapse under
mirror or 4-ply; cut. Public self-play AlphaZero-style checkpoints tiny/
medium/large actual greedy .359/.728/.927 (classical4 .952), large value
.9997 on one root despite winning-action mass .0036 and native q.00178.
PUCT64 resolves this; all4 large low-q roots resolved by PUCT256 or
classical4. Cut flagship, preserve raw access mismatch. Gset G55 from
8–20-vertex trained network escaped exact2-flip plateau, but same-cut
scalar control dominates (10080 vs10022 in84 calls). TSPLIB learned
linear move score survives gain/entropy/symmetry, classical double-bridge
wins mean/best; no optimizer claim. 8-puzzle transfer cut vs strong depth
heuristics. Boxoban two standard4-box levels from1–2-box frozen policy
survive exact nonincrease support and depth8 controls, entropy-rank
controls; A* still solves easily. AlphaCNOT actual Gold4 benchmark saturated;
Gold5 exact optimality access gap extreme, public network Gold21 native
p~7.6e-18→.999999897 under two oracle choices, source-style MCTS16/50/256 all10 gates on Gold21 both modes, exact9;
full100 Gold5 at50 mixed83/100 optimal, informed65/100. Informed21 of35
suboptimal have q0<.001 and q2>.9; mixed4 of17. Strongest survivor.
Boxoban prospective disjoint trap panel depth8 4/16 vs fixed43 0/16 and
noise44 1/16, general advantage cut; narrow verified examples retained.
Final tally ranks AlphaCNOT optimal-access question first, no GPU yet.

### AlphaCNOT deep council (2026-12-03)
[Full experiment ledger](research/experiments/alphacnot_deep_20261203/README.md).
Three investigators and root tested frozen Gold5–8, actual external CNOTRL
and equivariant Clifford checkpoints, current-source MCTS continuation,
offline selected-action promotion, and true terminal-only policy gradients.
Gold8 mixed valid mean gate count 22.71→18.78 with 50 algebraic frames;
equal-call ordinary-temperature controls weaker, wire permutations explain
most gain, existing inverse method vetoes novelty. Informed Gold21 reward
mismatch documented (D-AlphaCNOT-20261203). Strongest surviving observation:
538 rare optimal selected actions receive <1% MCTS target; terminal-only
T4 finds 3071 rare optimal moves (1561 positive actual advantage), but
median immediate untempered probability ratio .989, final .705. No robust
held-out improvement from either continuation. External PPO exact access
gap survives, simple frames solve all embedded GL3 roots; local Clifford
frames complementary but not superior to matched T1 sampling. Keep raw
trajectories and exposure-vs-consolidation question, cull new-method claims.
CPU only, no cluster allocation.

### AlphaCNOT → latent reasoning design council (2026-12-03)
[Integrated designs](research/experiments/alphacnot_latent_council_20261203/README.md), [worker brief](research/experiments/alphacnot_latent_council_20261203/WORKER_BRIEF.md). New retrospective Kohli census: 18 of 102 previously-ever-correct harder rows lose all correct readouts within32 loops under ordinary terminal-CE continuation, 8 new rows gain. Separate causal experiment pending. Prioritize exact terminal success-mass and tied-occurrence gradient audit, exact anonymous latent trees, actual Ouro learned-exit joint policy, and dynamic depth access oracle in GL4. Existing stochastic-depth, latent RL, per-use gradient attribution and swaps already published; do not claim them as novelty. GPU login/account checked and worker brief staged with verified checksum; no new allocations.

### AlphaCNOT → latent reasoning launch (2026-12-03)
[Launch ledger](research/experiments/alphacnot_latent_council_20261203/LAUNCH_RESULTS.md).
Tied GL4 409600 terminal proposals, exact per-decision depth access oracle .7219 vs best fixed .5776 at 4d; strong representation-search rival .9677. Native selector under fixed24-block budget collapses to4 loops95.8%, corrected optimal mass .4730 vs .4623 fixed4, ordinary T2 covers more distinct optima. Anonymous exact latent tree: 230400 terminal rollouts, exact replay1800 steps, 71 useful credited branch events, four path losses but zero whole-root q losses; arbitrary codes fail qualification. Ouro H1001474691 and replay1478135 completed; actual positive credit and finite Q decline but all12 occurrence matrices have positive diagonal/offdiag sums; no recurrence sign reversal, all7 total-Q Adam displacement dots positive. Kohli CPU3008049/3010763 completed, exact full replay, 22 common hard heldout losses under sampled and exact reward, selected p16 .998→.0019/.0017; negative same-use plus cross-use contributions, no sign reversal. No novel training intervention established. Retain exact functional diagnostics and depth-specific access, cull simple selector/code augmentation.

### Moonshot discovery council (2026-12-03)
[Strict charter](research/experiments/moonshot_council_20261203/CHARTER.md), [candidate tally](research/experiments/moonshot_council_20261203/TALLY.md). Three independent agents, 19 candidate targets, primary-source culls after idea generation. Target record-grade sorting networks (28 depth12), rational 4x4 tensor rank47, extreme learned parallel interpreter, conditional circuit execution, cross-size Sudoku, first automated Sokoban solutions. Benchmark improvements not P=NP claims; no process rewards or oracle guidance. No launch in brainstorming round; register meaningful feasibility gates before compute.

### Moonshot first execution (2026-12-03)
[Integrated result tally](research/experiments/moonshot_council_20261203/EXECUTION_TALLY.md).
Actual 44,096-param terminal-label CE tied pointer model trained n<=16,p<=8; both static checkpoints 96/96 exact all-node n1024,p256 at all9 stages by own assignment/reencoded outputs and explicit doubling, native0/144; all3 131/144. Classical p1 decode+composition144/144 and substantially cheaper. Native reuse and rowwise decoding distinct failures; no autonomous method. Six archived MIN/RPS endpoints all512/512 deep mixed using own canonical local readout/external schedule. Actual 28-channel sorting prefix8 cannot finish in four more layers (DRAT); 552 exact rational48 tensor seeds no basic flips, full paired-product ranks. Sudoku reward-only native4 easy transfer but hard6/9 zero, one 21/22 beyond-singles near miss; actual TRM109/128. Sokoban actual 25/27 goal near miss requires >=4 distinct placed boxes moved and temporary occupancy<=23 IF solvable; independent exact exhaustion; 15 legal snapshot restarts vs15 native all fail. Main 320-run Sokoban portfolio reached completion14m18s, final archive pending SSH; first240 zero verified. Ouro dtype diagnostic complete, FP32 monotone all7, BF16 rounding likely explains selected finite Q-loss. No record or novel training method claimed.

### Deeper computational reuse council (2026-12-03)
[Wave tally](research/experiments/moonshot_council_20261203/REUSE_WAVE_TALLY.md), [frozen retrieval diagnostics](research/experiments/moonshot_council_20261203/reuse_collision_pilot/RESULTS.md).
Two static-key 44,096-parameter terminal-CE models trained n≤16,p≤8: first failures mainly two-row exchanges; fixed collision-greedy+score-improving swap decoder and own re-encoding exact all stages on 192 n1024 maps through p256 (11 accepted swaps across1728 stages), 32 fresh maps through p2^32. Independent exhaustive finite-domain head certificate covers every 1024² row/successor pair, rational positive lower margins .440216/.273153. External exact address-selection interpreter, not full neural recurrence or classical speedup. Native hard-attention and anonymous payload controls fail broad extrapolation. Actual released looped transformer token carry 192/192 vs raw hidden87/192; AlphaCNOT local macros transfer but global scheduler inferior. Sampled whole-map RL p2-only learns a useful local operation after mixed p1/p2 fails; separate reward-only pilot. CPU/MPS local, cluster SSH failed, no new allocations.

### Consequence council (2026-12-03; active)
[Charter and launch ledger](research/experiments/consequence_council_20261203/CHARTER.md).
Three parallel investigators plus root, authenticated both Trillium clusters. CPU3012433 completed eight address-transplant branches; every native gate failed, exact observation confirms first-step skill not acquired. CPU matched reward-objective council and targeted output reset found an asymmetric gain; GPU same-state native exchange significant at intermediate lengths, stronger carry baseline remains; exact benchmark closure underperformed matched portfolio. Pending final audits and bounded followups, see individual preregistrations. Prior Sokoban3011341 recovered complete verified artifact: 0/160 each arm, no solved board, all 320 attempts accounted.

### Consequence council complete (2026-12-03)
[Final decision tally](research/experiments/consequence_council_20261203/TALLY.md), [method novelty culls](research/experiments/consequence_council_20261203/PRIOR_ART_CULL.md), [independent critique](research/experiments/consequence_council_20261203/COUNCIL_CRITIQUE.md). Targeted readout restart of one sampled-terminal-reward pointer policy restores missing p2 (n4 128/128,n64 116/128 vs matched ordinary/pristine/frozen-core zero), retained partial address head5904/8192→8191/8192; pristine actually sees more early nonidentity successes. Reciprocal rescue and Connect4 transfer fail, generic last-layer reset prior art. Actual AlphaCNOT rare native GL4 roots output-only frozen-trunk reset pass@128 .8318 vs best T4 continuation .4011; observed5.61 vs74.59s training, but original symmetry-frame portfolio pass@8 .99996 and general competence loss cull overall search claim. All52.43M sampled paths exact audited. Native latent same-/cross-age exchange beats short baseline but loses direct long training; self-relabeled states 14.18M successful proposals vs true-suffix7.51M yet destroys native performance, direct32 at matched wall n16 L64 54/64 and n64 L64 30/64. Imported retrieval program acquisition, inverse learned NAND, CNOT closure search and compiler-terminal-cost RL all fail consequence gates. Strong parallel engineering result: actual compiled-before-select reduces neural calls6.2× on locked Gold8-size panel, known exact compiler; training against compiled cost fails to improve further. No novel general learning method or P=NP claim. All allocated CPU/GPU jobs complete, raw traces and compact artifacts saved with manifests; bulk GL4 action arrays remain scratch with hashes.

### Computational access council (2026-12-03; active)
[Charter](research/experiments/access_council_20261203/CHARTER.md). New exact failure-only complete-outcome exclusion (never accepted outcomes) exposes previously inaccessible p2 terminal reward on actual old failed pointer seed; conditional group-relative training reaches n6 exact, whereas objective-preserving importance-corrected gradient obtains successes but remains starved in native objective. Independent exhaustive conditional mass/gradient audit and real Lean duplicate-failure boundary complete. Actual legal random bracketing improves moderate native composition but fails large gate; constrained circuit dynamic symmetry/delayed search fails. Cross-domain native access frozen gates and practical score-loss ablation pending.

### Computational access council complete (2026-12-03)
[Final tally and generalized boundaries](research/experiments/access_council_20261203/TALLY.md); [harsh prior-art critique](research/experiments/access_council_20261203/CRITIQUE.md). Actual failed pointer source no-reset failure-only conditional GRPO native n6 all128/128 and n64 50/44/26; exact native-objective IS 958 actual successes but no acquisition, matched first target logit-gradient norm ratio1.33e14. Independent all65,536 logmass check; objective-preserving variance reduction cannot amplify true expected gradient. Native-score/success-only variants nearly match n6; stop-first228,489 proposals vs T4 879,149, deterministic stronger134,666. Legal permutation n8 first reward update1 vs full k-best195/T4 445, native exact127/127/128 with81,018 verifier calls vs686,579 full-topk, but factorial scoring cost and weak n64. Actual released AlphaCNOT frozen native91 blindspots all reached; same mixed-training matched proposal failure-native-score heldout q .193 vs T8 .139, all-state .963, raw second-gate p~1.89e−25→.999957; strict retention gate narrow miss and original symmetry search dominates. Connect4 uniform stronger; real Lean repeats C1 9.54% vs base .83/RTU1.11/RRL2.31, no aggregate pass@32 improvement in historical bank. Random brackets moderate gain, no large native gate; dynamic topology frames/delayed controls negative. All jobs completed, prior MAPO/unique sampling/MML veto broad novelty. No new general method or P=NP claim. Preserve compact artifacts, raw evidence, exact source manifests; generated binaries and duplicate tar archives excluded.

### Frontier consolidation (2026-12-03)
[Research frontier](research/frontier/README.md), [strategic decision](research/frontier/STRATEGY.md), [queue](research/frontier/QUEUE.md), [34-finding registry](research/frontier/findings.json). Three active Tier-1 tracks (optimizer retention, latent interfaces, tail acquisition with matched-hit controls); two engineering package tracks; Tier-3 frozen/culls. Existing experiment directories, verified sources, released trainer and historical artifacts unchanged. No experiments launched in consolidation.

### Frontier experimental design council (2026-12-03)
[Panel](research/frontier/panel_20261203/README.md): three independent reviews + chair, fourteen designs, three initial gates. TAC-1a same-hit matched positive/signed×anchor factorial on actual CNOT (behavior likelihood reconstruction required for clipped arm); F01-G1a prospective authenticated Kohli CPU coast, FP32 with structured per-tensor controls; L-0a cached Ouro frozen external interface with exact task/native/direct-work/norm controls, then L-0b native intervention before architecture. No jobs submitted; all gates OPEN.

### Frontier gate revision (2026-12-03)
[Registered corrections](research/frontier/panel_20261203/REVISION.md): offline TAC signed-credit scope and locked LR Pareto sweep, prospective FP32 optimizer coast with disproportionate-depth gate and directional branches, native Ouro competence before independent swaps/dual-suffix tests. Three delegated implementations in progress; no verified new results yet.

### Revised frontier gates — interim verified results
TAC-1a CPU3014047 offline signed+anchor passes finite-grid 5pp/2pp threshold (rare16.19 vs RFT8.55, all96.80); highest-LR controls narrowly breach retention, no continuous frontier or online claim. [Raw reports](research/experiments/frontier_tac1a_20261203/RESULTS.md). L-0 H1001481095 unqualified (384/384 standalone-space next-token predictions; literal question-mark intermediate); no causal interventions. [Results](research/experiments/frontier_l0_ouro_20261203/RESULTS.md). F01-G1a CPU3014045 exact original optimizer replay, snapshot loader technical retry pending; no causal result.

### Revised frontier gates — complete (2026-12-03)
F01-G1a CPU3014045 (authenticated replay, loader failure) /3014054 (13m04s retry) completed; 4 eligible authentic FP32 checkpoints, 172 conditions, 96 matched directions, short139/140 invariant, max actual long drop6.43pp, largest gain5.71pp; 0/4 gate FAIL. [Results](research/experiments/frontier_f01_g1a_20261203/RESULTS.md). TAC-1a finite-grid PASS, offline-only, matched retention stronger rival unresolved; cross-frontier raw zero-gradient witness eligible for causal replay but no extra run. [Witness](research/experiments/frontier_tac1a_20261203/CROSS_FRONTIER.md). Ouro qualification BLOCKED by exact-answer formatting, corrected protocol prepared not launched. [Revision](research/experiments/frontier_l0_ouro_20261203/REVISED_ASSAY.md). No GPU architecture training, no optimizer scale race; no active jobs from these gates. Registry F35–F36 verified. Compact evidence tracked; bulk TAC final weights and Kohli snapshots inventoried, not pushed.

### Second frontier gate revision (2026-12-03)
[Registration](research/frontier/panel_20261203/SECOND_REVISION.md). User identifies finite-grid boundary confound, prioritizes matched positive-only, pre-update-13 signed-credit causal replay, and independent repaired Ouro qualification with fixed fallback. Three delegated implementations underway; no new verified results.

### Second frontier gates complete (2026-12-03)
CPU3014408 TAC-1b 30×161 checkpoints,6 exact bitwise shared runs: at96.8% broad signed16.09 vs matched positive10.65, at97.5 signed6.10 vs positive5.50; both-floors FAIL, offline superiority culled. [Results](research/experiments/frontier_tac1b_20261203/RESULTS.md). CPU3014415 authenticated pre13 replay: full/zero both broad92.28→79.93, after10 coasts broad61.34/63.56 rare9.89/10.10, same7 high-q acquisitions, first moment clearing retains91.95 broad but rare1.10; selected witness only. [Results](research/experiments/frontier_tac_optimizer_replay_20261203/RESULTS.md). H1001481281 repaired L0 unqualified all3 native tasks, no probes; retire Ouro task combination. [Results](research/experiments/frontier_l0_ouro_repaired_20261203/RESULTS.md). Registry F37–F39, no additional jobs, no optimizer/split-stream GPU training. Compact data tracked; bulk TAC all-step reports/weights remain local+scratch per manifests.

### Manuscript research cycle (2026-12-03)
Two ambitious manuscript workstreams organized in [research/manuscripts](research/manuscripts), separate from active frontier queue but equally frontier research. Paper1 verified full GL5 complementarity 2,376,038→3,300,218 tight /9,999,360 zero violations; same-host stronger PyZX50-top8 beats neural8 on locked GL8 and aggregate public108 (no absolute neural superiority), joint-score law counterexample defeats three-scalar phase rule, compiled-reward structural diversity and direct best-of8 objective fail. Paper2 automated exact NAND11/63 (11/26 strict competent; 9 arbitrary-start +2 source-zero, H32 CE certified32+8D at1e−4); adder wrong attractors certified and native first 3 positions proven from zero robustly, arbitrary-width full addition remains unproven. Actual Deep Thinking width64 progressive dominates noise on all80 paired long roots, combined nonfinite; published width400 clean frozen perturbation recovery stronger than noise. Full compact reports, figures, preregistrations and source manifests tracked. Higher-n exact solver and native algorithm certification are next frontiers, not unmotivated replication. [Paper1 roadmap](research/manuscripts/paper1_compile_before_select/NEXT_FRONTIER.md) · [Paper2 roadmap](research/manuscripts/paper2_certified_recurrent_execution/NEXT_FRONTIER.md).

### Third frontier exploration (2026-12-03)
[Registration](research/frontier/panel_20261203/THIRD_REVISION.md): user requests ambitious mechanism controls and consequences of inherited momentum, geometric separation, disposable verified-hit consolidation and selective stability on natively competent looped substrate. Three delegated parallel tracks; no new verified results yet. Related package/AlphaBound investigations already active elsewhere in repository; avoid duplication.

### Third frontier exploration complete (2026-12-03)
CPU3014538/3014557 actual TAC transport direction norm controlled, trunk-dominated, historical positive moment rare10.01/broad82.90 vs negative1.10/63.08; combined train-gradient projection rare11.7423/broad90.998664 (literal 91 floor FAIL by .001336pp), all8 old greedy gains+2, no selected tuning. [Audit](research/experiments/frontier_tac_gradient_projection_20261203/RESULTS.md) / [combined](research/experiments/frontier_tac_positive_projection_20261203/RESULTS.md). CPU3014543 disposable coast access/distill FAIL, zero incremental roots, matched last-update extrap all18,432 sampled paths identical. [Results](research/experiments/frontier_overcook_20261203/RESULTS.md). Local released Kohli native early prefix causal transport90/94, same semantics93/94; late answer PAD sticky, own early PAD rewind late0/144, no selective stability deficiency or usable reset. [Results](research/experiments/frontier_kohli_native_stability_20261203/RESULTS.md). Archived Kohli union diagnostic only; prior art overlaps direct extrapolation and semantic invariance. 44 registry entries, no additional GPU/Lean, all jobs complete; compact evidence tracked, bulk weights local/scratch.

### Manuscript second research cycle (2026-12-03)
Paper1 prospective scheduling shared host FAIL feasibility; isolated fresh CPU3014617 three budgets PASS, gains .802/.672/.302 gates versus restricted, first two pure classical. [Results](research/experiments/paper1_prospective_scheduling_isolated_20261203/RESULTS.md). Certified finished top8 two-stage constrained finisher exact24/24 live 64-wire sequences, calls3162→855, outer chunks31572→7728, warm14.169→7.119s, +.41% quality vs unrestricted. All15 exact constrained IDs, +.90%; old raw shortlist remains strong. [Results](research/experiments/paper1_postcompile_prune_20261203/RESULTS.md). [Paper1 scope lock](research/manuscripts/paper1_compile_before_select/SCOPE_LOCK.md), no submission yet. Paper2 native slanted-wave 5/8 homogeneous families arbitrary W exact after max(49,W+24) with1e−5, actual delayed carry stream2 same local tag and correct predecessor admit exact wrong regions. Full mixed words unresolved. [Theorem](research/experiments/paper2_native_transient_induction_20261203/RESULTS.md). Width64 actual progressive Deep Thinking exact fixed four width8 native-entry at128 and indefinite multistep persistence, three at1e−10 post-entry disturbance; no general width proof. [Results](research/experiments/paper2_progressive_native_invariants_20261203/RESULTS.md). All experiments completed, no GPU work from manuscript fork, concurrent frontier team owns optimizer scale work.

### Fourth frontier execution (2026-12-03)
[Registration](research/frontier/panel_20261203/FOURTH_REVISION.md): user requests immediate prospective disjoint projection, online asymmetric RL moments and native phase-lock diagnostic with competent-only Ouro followup. Three parallel delegated tracks, prior-art warning and explicit distinction between stable commitment/phase hypothesis and proven universal failure. No new verified results yet.

### Manuscript third research cycle (2026-12-03)

Paper1 experiments scope-locked; [complete LaTeX/PDF manuscript and vector figures](research/manuscripts/paper1_compile_before_select/README.md), artifact index and independent mathematical/claim audit committed and pushed. No external submission, no new Paper1 runs. Paper2 [mixed operand whole-trace induction](research/experiments/paper2_relational_trace_20261203/RESULTS.md): both archived 16D adders × both source carries certify every finite operand word with at most two consecutive 01/10 propagates, exact native output forever from tick48, independent bounded coordinate disturbance1e−5; 133 modes/492 edges per panel. Full mixed words with unbounded propagate runs not proven. [Deep Thinking tiled proof](research/experiments/paper2_dt_window_20261203/RESULTS.md): actual 80,448-param progressive model all-zero L≥161 conditional strict correctness forever from radius1e−8 tiled solved-state neighborhood, 12-step return under1e−10 per-coordinate disturbance, one-step norm≈9.94 and 12-step power bound≤.428363. Separately native infinite homogeneous bulk enters exact unresolved tied-logit region by tick256, 32-step return, causal finite-site transfer until padding influence; tie not wrong greedy. Arbitrary-length native entry remains open. Both proofs exact-real recurrence, finite arithmetic qualifications in reports. Only local CPU used by manuscript fork. [Updated manuscript evidence](research/manuscripts/paper2_certified_recurrent_execution/SELECTED_EVIDENCE.md); optimizer mechanism remains separate frontier work.

### Fourth frontier execution complete (2026-12-03)
CPU3014740 fixed projection FAIL 0 competent/5; useful LR3 pre5 rare+5.71pp broad−1.91, final6.56, degraded effects mixed. CPU3014752/3014763 online six-arm FAIL all final retention thresholds; signed strongest retention; dual repeated exclusive route root13609. Local Kohli reverse-age/attention and frozen alignment: raw7→142/144 single long handoff with own argnorm, fresh decoder-free complete chains74/80 and66/80 unnormalized,66/68 constant norm vs raw0 both and hard/soft80 both; strict multistage FAIL. H1001481585 official Ouro qualification22/24 original/edited, early and late edit8/8 correct, no late prefill deficit. CPU3014775 native Deep Thinking 191/192 settled revisions recover, isolated root2876 age hysteresis; no universal latch. [General charter](research/frontier/RESEARCH_CHARTER.md), [queue](research/frontier/QUEUE.md), F45–F49 registered. No further GPU training, no user credential used/persisted. All allocated jobs complete; compact evidence tracked, bulk final weights inventoried.

### Manuscript fourth cycle — both scopes locked (2026-12-03)

Paper1 remains untouched, full PDF already complete. Paper2 final hybrid sprint [negative exact witness](research/experiments/paper2_hybrid_wave_20261203/RESULTS.md): 54/54 homogeneous switch inclusions fail; exact native width26 switch trajectory leaves target pre-wave box in all16 coords (gap1.7177755), not arithmetic error, 12/12 joined suffix screens wrap. Stop route, unrestricted mixed addition unproved. [Learned looped Transformer](research/experiments/paper2_looped_transformer_cert_20261203/RESULTS.md): both ordinary supervised models fail predeclared width5 competence, H8 28/32 at12 and20/32 at48; registered width2 fallback exact all4 native-entry/persistence at24/48/64/48 with periods2/4/8/8 and1e−10 post-entry disturbance. Classical derivative lower bounds1.496/2.171/4.661/2.705, interval-product return upper .9955/.7190/.9075/.5032; exact Arb entry, strict masks, serialized replay4/4 and K1 corruption rejected. Fixed-length real-valued attention certificate, not generalization. Both sprints local CPU only, no remaining jobs. [Paper2 manuscript PDF/LaTeX, source audit, scope lock and reproducibility manifest](research/manuscripts/paper2_certified_recurrent_execution/README.md). Optional CEGAR unlaunched. Both manuscripts are completed drafts, external submission/authorship/venue choices not made; no more manuscript experiments. Separate frontier fork owns optimizer experiments.

### Paper 1 checkpoint v1 → moonshot council (2026-12-03)

User reopens Paper1 toward higher scientific consequence, independent of venue. Prior full manuscript immutable remote tag `paper1-checkpoint-v1` points to actual PDF-bearing commit801aec77 (evidence milestone7daebf01 precedes PDF). [Council report and gates](research/manuscripts/paper1_compile_before_select/MOONSHOT_COUNCIL_2026-12-03.md): reviewers' weak systems scope, candidate-specific unrestricted-bound obstruction (same semantic target), actual compiler partial-evaluation and shared-subcomputation certificate acquisition, residual-first work asymmetry, proof-carrying missing-control obligation strengthening, optional physical placement contracts. All proposals untested; no new runs. Paper2 remains frozen. No generic runtime or scale-only sweep until consequence gate.

### Flagship focus lock (2026-12-03)
[Design](research/frontier/DYNAMIC_REASONING_FLAGSHIP.md): non-monotone invalidation, actual sparse work and explicit interruptible looped reasoning transfer. User requests design sign-off before implementation/training; only one bounded frozen calibration launched on Kohli/Deep Thinking. Track A parked, AlphaBound deferred until Paper 1 submission; Paper 1/2 scope locks unchanged.

### Focus lock calibration complete (2026-12-03)
Fresh Kohli native fixed role/age mean shift restores67/96 changed and66/96 same from1/96,3/96 raw; strict gate FAIL. Deep Thinking CPU3014988 all arms match settled191/192 and preserve unchanged outputs, root2876 remains completely stale at both ages; native donor transport unqualified. No universal drift law, calibration closed, no training. [Flagship specification](research/frontier/DYNAMIC_REASONING_FLAGSHIP.md) awaits design sign-off, Track A parked and AlphaBound deferred. Paper scope locks unchanged.

### Moonshot strategic reset (2026-12-03)
User reverses exclusive dynamic-graph focus and requests a fresh independent ambitious council. [Charter](research/frontier/moonshot_reorientation_20261203/CHARTER.md): active latent backtracking, sparse-reward discovery (including certified bounds), reversible interactive world models. Prior failed recipes remain failed; no unrelated gate or manuscript dependency blocks a new discriminating experiment. Manuscript evidence and Lean baseline invariants untouched. Council design in progress; local preflight lacks cluster-only CUDA/Ray/Lean paths, no training launched.

Moonshot council complete: [chair decision](research/frontier/moonshot_reorientation_20261203/DECISION.md), [latent](research/frontier/moonshot_reorientation_20261203/latent.md), [discovery](research/frontier/moonshot_reorientation_20261203/discovery.md), [interactive](research/frontier/moonshot_reorientation_20261203/interactive.md). Twelve independent proposals; GAR, SDPO and Tycho primary-source baselines raise the competitive targets. No training launched; first-wave candidate registrations independent.

### Paper 1 maximum-ambition discovery reset (2026-12-03)

User rejects premature narrowing, requests fresh council and preservation of broad experimental possibilities. [New controlling discovery charter and 42 open experiment families](research/manuscripts/paper1_compile_before_select/MOONSHOT_DISCOVERY_CHARTER.md) supersede previous strategic exclusions: mathematical bound discovery/exact solving, unrestricted compiler analysis and new optimizers, large realistic workload scaling, hardware/global placement, computation allocation theory, RL/learned algorithms and cross-domain transfer all remain active discovery hypotheses. Prior concrete negatives and soundness requirements preserved. Checkpoint v1 unchanged; Paper2 frozen. No new runs in council generation session.

### Track II charter and execution reorientation (2026-12-04)
[Track II charter](research/frontier/TRACK_II_CHARTER.md) and [status](research/frontier/TRACK_II_STATUS.md) incorporate user critique: two flagships, one concrete first-contact wedge each, strongest prior-art and classical controls, independently certified bounds/obstructions first, distributional barrier learning and held-out larger instances, certified structural relaxations as supporting tool only. No new runs; historical evidence and manuscript artifacts preserved.

### Originality audit (2026-12-04)
Three independent reviewers audited all 49 IDs, plus Paper 1/2 followups. [Decision and source-linked reports](research/frontier/originality_audit_20261204/README.md). Retained candidates F02,F06,F29,F32 (timing theorem only),F33 (specific protected-word obstruction only),F38. Other 43 archived as standalone originality claims, not deleted; historical results and statuses preserved. Paper 2 native bounded-propagate addition/wrong invariant regions retained as unnumbered technical cluster. No priority or SOTA proof. Track I/II hypotheses remain untested; no new compute. Registry and generated view now separate originality dispositions.

### User ambition reset (2026-12-04)
[Frontier prizes and concrete corrections](research/frontier/AMBITION_RESET_20261204.md). Originality archival does not narrow future ambition; preserve neural composability/revision, active inquiry, automated search-reducing mathematics, barrier crossing, access/retention, and structural compiled-basin learning. Existing prospective optimizer records audit: five competent sources include native and positive coasting but no negative-only intervention, so pure sign-split replication not established; positive-only is not uniformly retention-improving. Existing max-after-compile objective failed, no rerun. Charter wedges and manuscript scopes unchanged. No new training.

### Independent Quantum Circuit Mathematics and AlphaBound programs (2026-12-04)
User separates mathematical circuit research from learned mathematical discovery. [Quantum charter](research/frontier/QUANTUM_CIRCUIT_MATHEMATICS_CHARTER.md) owns F29/F32 and original synthesis/routing/bounds/construction/complexity mathematics, no AI requirement. [AlphaBound charter](research/frontier/ALPHABOUND_CHARTER.md) owns improved methods of mathematical discovery across domains, no mandatory circuit-first gate or quantum record. Shared evidence, independent priorities/success criteria; coordinated barrier crossing and Track I unchanged. No new compute or manuscript changes.

### Paper 1 moonshot discovery round (2026-12-05)
[Round evidence and open consequences](research/manuscripts/paper1_compile_before_select/DISCOVERY_ROUND_20261205.md). New Trillium CPU/H100 probes for bounds, shared evidence, learned constructions, hardware frontiers, coordinated departures, native revision and learned attention certification. Checkpoint v1 preserved. Live shared scheduling exposed a 95% preparation bottleneck; prior proxy gains are not wall gains. No blanket track culls or manuscript claims from these pilots.

### Paper 2 targeted theoretical sprint (2026-12-05)

B+C [permanent native error and semantic-equivalent input edit](research/experiments/paper2_adder_geometry_20261205/RESULTS.md): exact stream2 width256 native entry576 into wrong invariant, ten wrong sums and final carry, eps1e-5 after entry; prefix247 extends permanent wrong bit to arbitrary suffix, single 10→01 at index232 restores exact correctness despite same mathematical semantics/final14 tags. Stream1 2112/2112 numerical at tested late horizons, unrestricted unproved; transformed bases all wrap. D [strict exact class separation](research/experiments/paper2_abstraction_separation_20261205/RESULTS.md): coarse13-mode44-edge mandatory inner hull impossibility all4, refined K3 positive; K2 shorter37/132 also positive all4, exact independent replay Trillium CPU3027693 def-zhijing/debug uv36s. E [native weighted directional lower bound and length161 completion](research/experiments/paper2_dt_front_20261205/RESULTS.md): exact right-halfline native224 enters wrong localized region, both last bits wrong until left signal; finite L≥5t+9, lower bound floor((L−9)/5) for L≥1129. All-zero L161 native entry128 to prior settled box, eps1e-10 after; general upper bound unresolved. F [attention upgrade](research/experiments/paper2_attention_upgrade_20261205/RESULTS.md): 2289-param ordinary terminal CE lengths2–8, 136/136 qualification L16, exact15/16 fixed proofs, arbitrary finite prefixes of (0011)^∞ native48/persistent1e-10, ten nonconvergent correct trajectories separated>.391. L [certified schedule](research/experiments/paper2_certified_scheduling_20261205/RESULTS.md): exact all52 inputs, 127108 node values, 6.79–39.32x fewer local updates vs certified dense deadline, 3.96–9.84x vs static, wall .84–2.41, classical faster. Initial small pilots local (user subsequently clarified Trillium-only; no new local research after clarification, one near-complete local integer job finished). All jobs complete. Revised [Paper2 sprint](research/manuscripts/paper2_certified_recurrent_execution/SPRINT_20261205.md), no external submission; Paper1 unchanged. Future research on Trillium/uv, other portfolio directions deferred for follow-on manuscripts.

### Paper-container consolidation (2026-12-05)
[Ownership map](research/manuscripts/paper1_compile_before_select/PAPER_CONTAINER_ROUTING.md) separates Paper 1A circuit synthesis, Paper 1B JIT routing, Paper 2 certified learned computation and provisional Paper 3 classical lower bounds. [Paper 2 handoff](research/manuscripts/paper2_certified_recurrent_execution/HANDOFF_FROM_PAPER1_20261205.md) transfers the trained attention theorem, permanent wrong-prefix theorem and native revision evidence; historical artifact paths and checkpoint v1 remain intact. Awaiting quantum and math source documentation before ingestion into Paper 1 worktree.

### Paper 2 cross-thread evidence absorption (2026-12-05)

[Paper1 handoff](research/manuscripts/paper2_certified_recurrent_execution/HANDOFF_FROM_PAPER1_20261205.md) accepted, sources f19d8221 and 2f8ee018 retained. [Progressive Transformer](research/experiments/paper2_progressive_transformer_20261205/RESULTS.md) actual633-param reset-progressive H8 native arbitrary L all-zero first-reset input correct forever after max(104,L+40), exact-real clean theorem; separate failed pure-progressive H8 prefix011 permanent wrong from12 every causal extension, eps1e-10 post-entry; preserve negative CEGAR and broader native wrapping outcomes. [Selective local reset](research/experiments/paper2_stuck_local_reset_20261205/RESULTS.md) prospective213/216→216/216 four triggers three rescues, one unnecessary trigger three transient prefix errors (strict preservation FAIL), empirical; width512 late23 vs156 carry/cold loops no triggers, not wall speed. Both artifact manifests verified. Integrated evidence and artifact index without new compute or duplicate counting; prior PDF preserved pending deliberate revision.

### Quantum evidence ingestion into paper containers (2026-12-05)
Pinned quantum handoff at `21e03b13` imported into this worktree by exact selected paths, 268 Git blobs verified byte-for-byte, 186 relative links validated. [Paper 1A unified CNOT evidence](research/manuscripts/paper1_compile_before_select/QUANTUM_INTEGRATION_1A.md) deduplicates GL5 and causal counts, integrates global-vs-local witness, topology/cut-rank controls and reports cold/warm costs. [Paper 1B standalone](research/manuscripts/paper1b_jit_qubit_routing/README.md) owns complete routing theory with exact source scope lock and proof/artifact links. No new computation, no revision of checkpoint v1, math supplement pending. Trillium SSH denied at import, so queued construction jobs have no newly verified outcomes.

### Cross-thread portfolio handoffs (2026-12-05)
[Four recipient-specific evidence notes](research/handoffs/portfolio_20261205/README.md) deliver F30 and newer synthesis evidence to Paper 1A, independent routing and star recurrence to Paper 1B, F12–13 to Paper 2, and F17–18 plus inherited-moment trajectory evidence to the optimizer thread. Cross-branch sources pinned to exact commits. No experimental or manuscript changes.

### Paper 2 portfolio handoff F12/F13 (2026-12-05)

[Handoff](research/handoffs/portfolio_20261205/PAPER_2.md) absorbed into Paper2 [evidence](research/manuscripts/paper2_certified_recurrent_execution/SELECTED_EVIDENCE.md): F13 wrong intermediate readout but correct native query and next destination recovery, with query/value interventions; F12 correct atomic/decoded competency but raw externally segmented transfer87/192 vs hard/soft192/192, distinct same-decoded histories downstream. Treat as complementary empirical separation of readout from computational reuse, not formal invariant certificates or native impossibility. No new runs, current PDF preserved, source provenance and latent track links retained.

### Math and portfolio handoff ingestion (2026-12-05)
[Paper 1A](research/manuscripts/paper1_compile_before_select/QUANTUM_INTEGRATION_1A.md) absorbs the F30 fresh-seed SAT contrast and AlphaBound temporary-holder, saturated pairing, general two-surplus, crossing-cost bounds with exact counts, prior-proof scope, warm/cold limitations and no unmeasured union with the hyperplane census. [Paper 1B](research/manuscripts/paper1b_jit_qubit_routing/ALPHABOUND_EVIDENCE.md) absorbs the star evaluator, independent small-graph closure and full ten-vertex pentagon join audit. The two portfolio handoffs and original source drafts are retained; 104 additional pinned blobs from 7f0b2447 verified and 76 relative links validated. No new experiments; provisional Paper 3 remains separate, checkpoint v1 unchanged.

### Paper 2 consolidated research map (2026-12-05)

[Paper 2 landing page](research/manuscripts/paper2_certified_recurrent_execution/README.md) now indexes a [master evidence ledger](research/manuscripts/paper2_certified_recurrent_execution/FINDINGS.md) with 19 stable finding IDs, a [research agenda](research/manuscripts/paper2_certified_recurrent_execution/RESEARCH_AGENDA.md) preserving all A–P ambitions and explicit review gaps, and a [prior-art map](research/manuscripts/paper2_certified_recurrent_execution/PRIOR_ART_MAP.md). Both handoffs and all original evidence paths are preserved; exact guarantees, refuted models, unknown proofs and empirical findings distinguished. No new experiments or manuscript changes.

### Paper 1 research headquarters and evidence organization (2026-12-05)
[Master navigation](research/manuscripts/PAPER_1_START_HERE.md), [1A claim ledger](research/manuscripts/paper1_compile_before_select/EVIDENCE_LEDGER.md) (26 paper-local entries), [1B claim ledger](research/manuscripts/paper1b_jit_qubit_routing/EVIDENCE_LEDGER.md) (15 entries), [prior-work map](research/manuscripts/PAPER_1_PRIOR_WORK.md), [ambition/status register](research/manuscripts/PAPER_1_AMBITIONS.md) (all 42 original charter families preserved), [artifact inventory](research/manuscripts/PAPER_1_ARTIFACTS.md). 1099 tracked artifacts byte-verified, 219 active relative links validated before final reviewer challenge table. Preserves original checkpoint, source papers and negative results. No new experiments or manuscript edits; no current outcomes verified for two previously queued construction jobs.

### Math-first Paper 1A and complete Paper 1B manuscript drafts (2026-12-05)
[Manuscript build audit](research/manuscripts/PAPER_1_MANUSCRIPT_BUILD_AUDIT.md). Full 29-page routing draft and nine-page exact CNOT obstruction/projection draft with full witness appendix are compiled in their paper containers. New vector figures use existing evidence; all rendered pages inspected, no final missing-glyph/overfull warnings. Orig checkpoint v1, comparative source drafts, neural construction ambitions and all artifacts preserved. No new experiments or external submission; ready for human proof, bibliography/venue and authorship review.

### Paper 2 synthesis council (2026-12-05)

[Council synthesis](research/manuscripts/paper2_certified_recurrent_execution/COUNCIL_SYNTHESIS.md) integrates three independent lanes: [theory](research/manuscripts/paper2_certified_recurrent_execution/COUNCIL_THEORY.md) (proposed compact robust finite-dimensional relative completeness and conditional semi-decision argument, not novelty-cleared or uniform spatial), [discovery](research/manuscripts/paper2_certified_recurrent_execution/COUNCIL_DISCOVERY.md) (blind abstraction discovery, future-use contracts, growing workspace and verifier feedback), [manuscript](research/manuscripts/paper2_certified_recurrent_execution/COUNCIL_MANUSCRIPT.md) (actual PDF audit, exact new attention proofs, narrative and figure plan). Current frozen PDF already includes P2-07/08/10/11/14; P2-12/13 and empirical P2-15/16 remain integration opportunities. Repaired adder proof is width247, not original width256; ledger scope corrected. No new experiments or manuscript changes. All 150 Markdown links in touched Paper 2 documents checked.
