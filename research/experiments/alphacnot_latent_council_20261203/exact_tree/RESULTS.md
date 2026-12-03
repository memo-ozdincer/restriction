# Exact finite latent-reasoning tree pilot — fail native branch qualification, informative raw replay
Two registered diagnostic interfaces, three archived competent CE prefixes each (all seeds retained). Local CPU arm64 PyTorch, no Slurm or GPU. All paths and terminal probability trees exact by finite enumeration, not Monte Carlo. This is a pointer-program executor, not a general reasoning LLM; loop budget equals requested hops, no process labels or supplied pointer trace.

## A. Randomly initialized learned latent codebook breaks existing competence
Registered original [PLAN.md](PLAN.md), [full failure record](INITIAL_FAILURE.md).
|seed|1-hop greedy /128|4-hop greedy /128|changed pair both /204|native4 roots Q spread ≥.2 /128|
|---:|---:|---:|---:|---:|
|42|42|49|47|123|
|43|26|36|37|121|
|44|73|74|85|118|
No seed qualifies. No training launched in this arm. A new anonymous latent route interface can induce radically different computations simply by breaking the old one; variation alone is not evidence of useful reasoning.

## B. Exact function-preserving affordance, then terminal RL
Distinct registered [preserving/PLAN.md](preserving/PLAN.md). All three code vectors initialized exactly zero; new codebook/router only trainable, actual prior core frozen. At initialization forced constant-code routes exactly reproduce all native base logits for 512 inputs per seed; exhaustive tree output mixture agrees within 1e-5 and leaf success probabilities initially identical. Train 600 predetermined updates/seed (B16 G8 group standardized 0/1 correctness, Adam .003); 230,400 total rollouts; no tree values in training.

|seed|Native1 /128|Native4 /128|Changed pair both /204|Native4 Q spread≥.2 /128|Mixed reward groups /9,600|Success /76,800|
|---:|---:|---:|---:|---:|---:|---:|
|42|128|128|204|0|67|76,719|
|43|128|128|204|1|62|76,695|
|44|128|128|203|4|54|76,727|
Qualifying threshold ≥7 of128 roots with Q spread≥.2. **None qualify.** RL warmup doesn't invent rich alternate routes in a solved problem; code vectors do diverge (learned RMS .062/.063/.069), but mostly remain semantically inert under terminal outcome. The 99.9% native reward saturation explains a weak gradient opportunity, not an inability to learn useful reasoning generally. No post-qualification T1/T2 training or OOD extension run. These small models preserve useful computation exactly *before* new help, and preserve behavior at end, but lack branch variation.

## C. Exact full archived warmup replay (no new training)
Registered [preserving/REPLAY_PLAN.md](preserving/REPLAY_PLAN.md) after fixed qualification failure, before replay. Recompute all 1,800 updates from exact initial model/RNG, saved actions, reward, actual REINFORCE loss and Adam. Every stored model digest, action, sampled logp, loss matches exactly. Independent tree probability recurrence verifies max error 2.70e-7 over all pre/post trees; sampled action logp matches exact parent/child ratio ≤2.39e-7. Separate [direct forced-path evaluator](preserving/independent.json) independently checks all 3^H paths (4 fresh roots/seed/hop/checkpoint), exact native prefix mass and leaf conditional success against tree recursion; all 28,800 unique archived warmup root labels verified with an independent dictionary oracle, all sampled rewards exact. Root identity excludes qualification/heldout; structural isomorphism overlap expected, no novelty claim about those structures.

Every archived train root's full native tree is recorded both before and after update. Across all 28,800 train roots the latent branch spread≥.2 appeared in only 71 roots (4/18/49 per seed); no collapse of widespread diversity. Exact positive-credit path audit:
|seed|Actual positive-advantage branch occurrences with true Q(child)-Q(parent)≥.1|Rare (<.1 conditional or <.01 full prefix)|Successful mass decreased|Whole-root q decreased|Both decreased, rare|
|---:|---:|---:|---:|---:|---:|
|42|7|0|0|0|0|
|43|40|5|1|0|0|
|44|24|0|3|0|0|
All 71 high-Q positive-credit occurrences had whole-root success increase (no decrease). Four individual route masses declined but other routes compensated. No registered AlphaCNOT-style rare whole-root suppression witness; **therefore no gradient-subset or tied-core intervention executed**. Core frozen by design. Do not claim the absence proves general RL always consolidates. Qualification was not passed and almost all train roots were already solved; the design tested a negligible-affordance warmup, not a mature latent reasoning policy.

Raw positive case: seed42 update220 root6, 1st code choice2, selected conditional p=.6764; child true Q=.75935 vs parent q=.51364; actual advantage +.7746. Immediate child Q rises to .99107, p=.69263, pQ=.51364→.68644, whole root q=.51364→.68644. No suppression in this instance. Seed44 update597 root7, code0 p=.10843, child Q=.99981 vs root q=.10842, actual A+2.6458; q rises to .11913. These rare-ish useful choices were discoverable despite near saturation, but almost all roots lack such branch distinctions.

## Decision
Cull arbitrary insertion of latent code vectors as an application strategy here. Two opposite failure modes: nontrivial new route initially destroys competence; function-preserving new route remains almost inert after native terminal RL. The *exact success mass* accounting is valuable and validated, but should be applied to an architecture with native meaningful latent branches, not create them through arbitrary injected choices. Existing D.1/D.3 gradient diagnostics and stochastic latent RL precedents were already culled in [loop_design.md](../loop_design.md). A stronger hypothesis is needed before further compute. No further experiment.

## Reproduction and artifacts
Source checkpoint files in existing ut_frontier_pilot/results/prefix-static-{42,43,44}-ce.pt. Their file hashes are retained; no bulk external data. Local environment /tmp/saunshi-cpu-venv/bin/python (Python/PyTorch versions in qualification JSON), numerical single thread. Exact original and preserving plans, qualification JSON/initial checkpoints, raw warmup NPZ, final compact weights, per-update exact native tree NPZ, replay JSON and independent checks are in this directory. No optimizer-gradient trace artifacts beyond exact archived replay for a selected witness because no witness met criteria; gradients replayed exactly to regenerate every recorded update. Clock gaps during replay appear to reflect host suspension (wall clock jumps ~minutes), not training compute: 600-update warmup ~4.2s/seed, first150 replay ~7.5s. No remote compute submitted. All artifacts inventoried by SHA256SUMS. Re-run preserving/run.py per seed followed by preserving/replay.py and preserving/independent.py.
