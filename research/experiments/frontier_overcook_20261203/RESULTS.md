# Overcook-and-harvest: CPU gate FAIL

**No new useful discovery access from optimizer-only overcook in this implementation.** The disposable coast exposes some native rare solutions, but a matched-norm extrapolation along the preceding real update reproduces every sampled action, and several straightforward search controls expose far broader verified discoveries. The registered access and distillation effect gates both fail. This does not challenge the earlier optimizer fragility finding; it challenges the proposed harvesting consequence.

## Equal-budget primary discovery; 64 training roots, five prospective checkpoints
Each family has 15,360 physically completed proposals and 87,120 actual executed gate actions. Selected pre13 witness is separate and excluded below. Invalid proposals are counted, and only verified paths may enter the bank.

| Family | Hit roots /64 | Unique valid hit paths | Valid hit proposals | Valid proposals | Native rare q after identical distill (%) | Native broad q (%) |
|---|---:|---:|---:|---:|---:|---:|
| Zero-gradient coast | 12 | 14 | 626 | 14,315 | 13.6831 | 96.9087 |
| Matched random norm | 9 | 9 | 353 | 14,301 | 10.1418 | 97.2230 |
| Matched finite-difference extrapolation | 12 | 14 | 626 | 14,315 | 13.6831 | 96.9087 |
| Frozen T1 | 0 | 0 | 0 | 13,750 | 1.0875 | 98.0384 |
| Frozen T4 | 3 | 3 | 4 | 13,947 | 3.1536 | 98.0668 |
| Frozen T8 | 22 | 29 | 89 | 13,946 | 10.2975 | 97.1345 |
| Ordinary positive trajectory T1 | 21 | 24 | 1,990 | 13,955 | 19.8584 | 96.1565 |
| Signed trajectory T1 | 9 | 9 | 338 | 14,293 | 10.1418 | 97.2230 |
| Signed trajectory T4 | 20 | 26 | 389 | 14,237 | **17.3370** | **96.4938** |
| Signed trajectory T8 | 26 | 43 | 466 | 14,262 | 20.1968 | 96.1723 |
| K-best complete paths | **40** | **103** | 242 | 13,957 | 29.6393 | 95.0606 |
| Wire symmetry | 34 | 57 | 2,798 | 13,333 | 18.2042 | 96.2207 |

Frozen starting broad q98.4361%, rare q0.00004195%; fixed retention floor 96.4361%. Coast accesses **zero incremental roots** outside the rival union, versus registered minimum three. Best eligible rival is signed T4, which beats coast by 3.654 pp, rather than coast improving by 5 pp. K-best and several other arms exceed coast's raw rare accuracy but violate the retention floor. K-best incurs extra search work: 43,034 heap pops total, including 15,360 completed paths (27,674 partial pops), so its physical proposal advantage is not a compute-parity claim. Every family other than k-best uses identical physical action budget; model forwards are cached over the finite state set. Source program field `partial_heap_expansions` actually counts all heap pops, including complete paths; `policy_rows` is per-call nominal row charge with frozen cache excluded, not total physical forwards. Actual discovery forwards: 1 frozen table + 12 tables for signed/ordinary snapshots + 54 for coast/random/extrapolation = 67 full tables ×20,160 rows. Distillation budgets fix 160 optimizer updates with identical weighting/anchor, but actual unique training rows per arm differ and are reported in distill.json. No wall-time superiority claimed.

## The important raw witness: coast is behaviorally identical to extrapolation here

Across all prospective and selected-witness branches, **all 18,432 complete action arrays are identical** (100% action equality) between coast and matched finite-difference extrapolation. Validity, success flags, roots, paths and harvested banks are exact matches. They produce identical heldout distillation values. This is considerably stronger than merely noting the same aggregate accuracy. It is not a claim that the weights themselves are exactly equal: the actual measured net displacement norms agree, per protocol.

At checkpoint4 the zero-grad coast net norms after 1,5,20 steps are .039415, .153006, .324371 respectively; last real update norm .046531. The matched finite-difference displacements are .039415, .153006, .324371. Complete per-branch norms in discovery.json; actual norm checks are not inferred from optimizer moments.

| After real update | Valid hits: coast | Matched extrapolation | Matched random |
|---:|---:|---:|---:|
| 4 | 73 | 73 | 0 |
| 8 | 132 | 132 | 1 |
| 16 | 348 | 348 | 275 |
| 32 | 57 | 57 | 29 |
| 64 | 16 | 16 | 48 |
| 12 (selected pre13 witness only) | 263 | 263 | 61 |

At selected pre13, native signed policy solves 3 roots, coast10, extrap10, kbest34, symmetry30, signed T8 17. So optimizer-directed access is present against a weak native/random comparator, but not specific to optimizer state or competitively stronger. The opposite happened at checkpoint64: matched random had more valid hits than either trajectory-directed branch. No posthoc checkpoint or noise scale chosen.

Same-hit bank control: intersection of coast and strongest discovery rival k-best includes all coast admitted paths; deterministic duplicate distillation arms equal exactly, as does coast/extrap. Native signed and random produce equal harvested banks and equal distilled performance. Frozen T1 had no hits, yet its anchor-only training slightly improves rare posterior; this is the shared retention-anchor background and should not be mistaken for harvested knowledge.

## Provenance

Job 3014543, Trillium CPU tri0027, def-zhijing, one allocated 192-CPU node with one single-thread process, wall 3m48s. Original source input SHA validated. Replay from immutable TAC bank reproduces **bitwise exact** original signed and positive unanchored final weights before making disposable branches. Wire conjugation verified for every possible state transition. Exact packed gate replay verifies every physical proposal, disallows forbidden states, and checks all action lengths against original root budgets. Root discovery uses 64 sampled training-only roots; eval panel independent of bank admission. Reused previous source and eval panel, no generalization to other problem families claimed.

Raw actions, outcome and root IDs in results/proposals.npz (compact); exact per-arm discovery records, harvested banks/norms in results/discovery.json; heldout exact DP, actual per-step update norms and per-root metrics in results/distill.json. All final distilled checkpoints retained locally and remotely (not bulk Git publication), inventoried in RESULT_SHA256SUMS. No further run required.

**Decision:** cull Overcook-and-Harvest as an independent optimizer-only mechanism on this bank. It is enough to leave it parked, especially given prior work on trajectory extrapolation. Preserve the raw positive weak-control observation as an optimizer fragility witness; do not invest GPU/Lean in this mechanism.

### Why the exact action match does not prove identical model parameters

Both branches receive common random uniforms by design (paired seed `51121+100*checkpoint+subbranch`). They independently compute logits: the coast uses a deep copy of source weights, first and second moments and repeated `adam` calls with explicit zero gradient; extrapolation separately allocates a new array for each parameter, using the actual preceding update vector and its norm. No aliasing or reuse of the coast logits occurs. Nevertheless equal actions at sampled uniform quantiles can arise from nearly overlapping categorical distributions, particularly sharp ones; this does **not** certify identical probabilities. Under Adam with zero gradients, existing first moments decay as .9^j and second moments as .99^j, so absent epsilon, decay and bias-correction differences the post-update momentum drift scales the same coordinatewise preconditioned direction. The observed identity is consistent with near-collinearity of the stale momentum and recent update directions. The raw archive saved net norms and discrete actions, not branch weights or full probabilities, so exact cosine/probability equality cannot be quantified from this run without another replay; no such replay was launched. Actual matched norms are verified to numerical precision, not inferred. This limitation is why the conclusion is behavioral equivalence under tested sampled proposals, not a general equality theorem.
