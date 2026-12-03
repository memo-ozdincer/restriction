# Council synthesis: where AlphaCNOT meets latent reasoning

**Status:** design round + completed retrospective archive census. Three independent substantive council notes; no new training or GPU job submitted solely for this design request. GPU login and account checked. Worker instructions staged on Trillium; see OPERATIONS.md.

Fundamental question: **does repeated application of a shared learned operator amplify competition between genuinely useful computations that terminal RL has already discovered?** This is more specific than “RL sometimes suppresses a rewarded token”, and not another stability intervention. A deterministic loop has no alternative latent trajectory distribution without an explicit stochastic action. An individual path becoming less likely is not loss of capability if another correct path replaces it. Require objective success mass and transfer, not human-approved reasoning.

## New archived trajectory census

Paired 810 rows of the actual released Kohli checkpoint and three historical terminal-CE continuations, at ticks 1–32. For official subset 13–19 hops (140 rows):

| Endpoint | Any correct readout by 32 | Correct at 32 | Frozen-ever lost | Newly ever correct |
|---|---:|---:|---:|---:|
| Frozen | 102 | 80 | 0 | 0 |
| Ordinary | 92 | 69 | 18 | 8 |
| Noise .1 | 80 | 55 | 29 | 7 |
| Noise .3 | 24 | 13 | 79 | 1 |

Archived row307 (15 hops, answer ID99) was correct at every frozen tick 9–32; after ordinary continuation every tick is wrong, settling at ID47 and later ID31. Thus for at least this case the loss was not just an exit-time mismatch within the tested budget. On the easier 2–11-hop bank, ordinary lost1/gained1 ever-correct, noise.3 lost0/gained1 and improves late retention. Complete all-band output in archived_census.json (reproduce with python3 archived_census.py). This is historical CE, not causal RL evidence; answer IDs alone do not reveal a latent algorithm. Existing results not re-trained and no new claim of infinite horizon loss.

## Priority experiments

### 1. Exact native outcome-only causal audit on a qualified released looped model

Actual Kohli 28.5M checkpoint, released official composition records and source. Retain original recurrent block, full vocabulary, train-bank distributions, registered loop sequence and optimizer state; use terminal-correctness score-function sampling as a clearly labeled new objective. No latent labels. Fixed sample count and actual block calls, frozen baseline; exact expected reward over answer categories for variance-free diagnostic, separately labeled optimization control if trained. Save actual update tapes and pre/post exact answer mass at every depth (not intermediate reward). Re-evaluate preselected fresh short/deep/rewired examples and all previously correct windows. Gradient decomposition by sampled trajectory, same root, other roots, and occurrences of the recurrent block; check sum against tied gradient. Replay actual Adam, zero-current-gradient momentum and component updates with identical state. Cross-use old/new blocks only as diagnostic, not a new architecture or deployment intervention.

The key test is whether a native useful computation is destroyed after receiving credit and whether the effect is tied to computation reuse at different recurrent passes versus ordinary inter-example interference. For a deterministic loop, this is answer likelihood and functional counterfactuals, NOT a latent policy trajectory distribution.

### 2. Exact stochastic latent tree — strongest identification

Small shared block with an anonymous learned discrete native choice per tick (K=3,T=4). Each choice is sampled from the learned state-dependent policy, no semantic labels or hand-designed roles; only final correctness. Enumerate 81 complete latent paths, every answer outcome and all prefixes. For prefix b:

- reachability p(b) = native probability of the prefix;
- continuation Q(b) = exact verified success conditional on b;
- useful probability mass m(b)=p(b)Q(b);
- total success q = sum of disjoint complete-path useful masses.

Compare positive-credited paths with their actual expected continuation value, not one lucky sample. Measure losses in reachability vs execution, replacement by equivalent success, whole-root and held-out effects. Exact ordinary expected reward and sampled reward reveal whether finite-rollout variance is the culprit. Full update and occurrence decomposition separate tied-use interactions from other tasks. No oracle branch outcome is used as intermediate reward. If all latent choices are equivalent, native acquisition fails, or total success survives replacement, cut. [Full loop experiment](loop_design.md).

### 3. Actual pretrained LLM with native computation choices — highest potential impact

Ouro 1.4B's learned exit gate supplies a finite natural action space of up to four computation depths. Test actual model code and checkpoint; use proposed sampled-depth joint policy rather than pretending release default decoder uses it. One-token exact-response tasks permit exact verified success mass over depths and accepted token IDs, controlled answer grammar and held-out tasks, not human reasoning traces. Compute all depths for equal diagnostic cost; explicit fixed-final, gate-sampled, fixed/matched depth and answer-sampling controls. Audit actual positive terminal credit against marginal success and shared-block uses; first frozen qualification, then short adapter update audit on a single H100 if justified. A real alternative latent architecture (e.g. SWITCH) may provide deeper branch actions after the finite test. Nothing here requires forcing intermediate reasoning.

### 4. Bridge directly from AlphaCNOT to learned loop-depth allocation

Train a compact tied policy on actual exact GL4 synthesis, not a supplied circuit evaluator. Each decision can be scored at multiple recurrent depths. Exact shortest DAG dynamic program with remaining block budget isolates adaptive per-decision loop depth vs best fixed depth, ordinary mixture, temperature, equivalent-frame search and ordinary tree search. No oracle used in training. Strong raw witness: two separated near-zero native action barriers along one optimal trajectory; do distinct loop counts open the two gates? If no budget-matched improvement even with diagnostic oracle, cull. If large gap, let native policy choose compute allocation with original reward. [Circuit-to-latent proposal](../alphacnot_deep_20261203/transfer/LATENT_DIRECTION.md).

## Literature and red-team disposition

- [RLTT](https://arxiv.org/abs/2602.10520) already applies terminal reward through multiple loop outputs; “give earlier loops reward” is not the proposal.
- [Learning from Recurrence](https://arxiv.org/abs/2611.33468) already evaluates per-use untied gradients and pass-wise old/new block swaps. Those diagnostics are tools, not novelty.
- [Ouro](https://arxiv.org/abs/2510.25741) already learns adaptive depth/exit. Depth search or a stochastic exit gate is not an original method.
- [SLPO](https://arxiv.org/abs/2607.19691), [LEPO](https://arxiv.org/abs/2604.17892), [SWITCH](https://arxiv.org/abs/2606.13106) overlap stochastic latent policies. Do not claim generic branching or latent RL as original.
- [Learning to Compute Is Not Learning to Retain or Reuse](https://arxiv.org/abs/2610.19768) overlaps the retention/reuse distinction. More depth, answer retention, hidden noise, parameter averaging are culled as primary directions.

**Retain** exact verified latent success-mass decomposition and task/occurrence causal replay, coupled to independent functional transfer. **Retain** separated computational barriers with exact budget-aware diagnostic. **Cull** claims based only on gradient conflict, isolated rare path suppression, answer-window effects, stochastic depth, or architecture superiority. No novelty assurance until actual results and broader search. This is an experimental program, not a preselected optimization mechanism.

[Pretrained Ouro design, pinned revision and GPU environment](llm_design.md). The official revision is 3aaa2224253a92ca45cf2e3d427c360e1ef9c93d. Compatible venv inventory in note (metadata only, GPU smoke pending). Native exit hazards enable exact joint law under explicitly sampled decoding, not the default release path.
