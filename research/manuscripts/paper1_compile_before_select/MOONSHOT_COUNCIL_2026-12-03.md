# Checkpoint v1 → moonshot: consequence-first review and council

## Preservation

The user explicitly reopens Paper 1 as research, not as a venue-specific revision. Existing draft and evidence remain immutable fallback, while new work is additive. Annotated remote tag **paper1-checkpoint-v1** points to `801aec77` (the final corrected manuscript commit); `7daebf01` is the experimental evidence milestone but does not yet contain manuscript.pdf. SHA256 of tagged PDF: `b065f072a484f3e4b58aa580a3bc9402083fcb259c7e6ca04539c3cb91262202`. No scope lock or old manuscript content changed. Paper2 remains frozen.

## Reviewer diagnosis (venue-agnostic)

The simulated review scored the current manuscript 4/10, with good mathematical soundness but weak system-wide significance. This is a reviewer simulation, not an actual decision. Its essential objections:
- Optimization before selection and general lazy branch-and-bound are established. A new mechanism or consequential theorem is needed.
- Three live large-width targets are a preliminary systems witness, not a population result.
- Exact top-eight under restricted compilation needs a downstream purpose; unrestricted raw-top8 matches best length on 14/15 archive roots and all three live roots.
- Calibration gains versus restricted schedule family are modest and sensitive to timing; stronger matched baselines necessary.
- Single unit gate objective omits real downstream cost; immutable chunks introduce quality loss.
- Isolate bound contributions, ordinary laziness, packed implementation, batching and cache reuse. Report worst cases, paired quality, actual work and wall, hardware/setup.
- Distinguish the exact GL5 census from inference claims, independently reproduce LMC mismatch, report bound time/storage and concrete strict witnesses.
- The three current identities (allocation, mathematical bounds, scheduling) need one substantive connection, not rebranding.

The user supplied a collaborator's four ambitious ideas: (A) hardware Pareto + interaction-aware boundary-free certification, (B) stronger/automatically discovered bounds + bound-augmented Pandora and cross-domain logic synthesis. Both are hypotheses, not claims of novelty. Do not orient specifically to ASPLOS or undertake generic infrastructure bloat.

## Council convergence: an earlier, stronger question

**What computational evidence can be shared across candidates, and when can a whole expensive pipeline be skipped without changing the final useful decision?**

All CNOT candidates for one target implement exactly the same matrix. A lower bound on the unrestricted globally optimal semantic cost therefore has identical value for all candidates. If the finisher were a global exact solver, the scalar optimization portfolio would not even have an ordering. Candidate-specific pruning must bound *actual reachable outcomes of a specified algorithm*, or exploit different hardware/context objectives. A bounded rewrite radius does not imply a bounded total cancellation: repeated local cancellation can annihilate A A^{-1} across any initial boundary even on two wires. No proposed interaction-rank bound is accepted without proof.

Two independently suggested mechanisms:

1. **Compiler partial evaluation without changing the finisher.** The historical unrestricted compiler repeats greedy forward/reverse <=8-wire-union chunk sweeps until length stabilizes. With an unknown generated middle segment, symbolically track possible segmentation states and resynchronization on known outer sequences. A chunk is committed only if every compatible execution has the same concrete chunk and subsequent processing cannot change the certified commitment, including every possible stopping pass. Widen unknown state when necessary; no artificial new immutable boundary. Test on exact old deterministic pipeline, not a weakened finisher.
2. **Shared computation as shared certificate evidence.** Multiple frames may invoke an identical deterministic compiler subcall. Reusing its result can tighten bounds on several candidates at once. A memo cache must use the exact ordered normalized input, occupied wire count, finisher version/config and all behavior-relevant state, not just equivalent GF(2) matrix (heuristic finishing can distinguish sequences). Ordinary memoization is mandatory baseline. If sharing is substantial, model candidate obligations as a weighted cover/multicover of reusable evaluations; compare actual adaptive discovery of certificates with an offline minimum-work certificate witness and strong shared-cache best-first. No generic learning-guided scheduling novelty claimed.

These mechanisms could unify the current mathematical and systems tracks: a sharper bound or an actual equivalent subcomputation is evidence, and certified evaluation buys that evidence once if it can constrain multiple candidates. The practical question is whether this outsaves the best cheaper uncertified heuristic at equal quality and the best certified cache-based alternative.

## Independent mathematical branch

For a matrix with r changed rows, q extra writes, let u_i indicate a changed row gets an extra write and z_v indicate a distinct missing control form is produced by an extra write. Any valid synthesis induces binary assignments satisfying sum u <= q, sum z <= q, and u_i + z_v >= 1 for each missing form v required by changed row i. The old d <= 2q argument relaxes all multiplicities. Grouping by v with multiplicity m_v gives an explicit admissible count: min over k=0..d of max(sum of k smallest m_v, d-k). This is only stronger if there are relevant repeated obligations; not empirically tested. Ordering constraints for controls available only initially or finally may induce further cycle-hitting inequalities, provided every valid synthesis is shown to satisfy each assumption. Avoid overlap/double charging with LMC.
 
An orthogonal exact quotient lower bound projects every row onto a chosen subset of input columns. Each legal CNOT induces a quotient transition, so exact quotient distance lower-bounds the original. A max across projections is sound; sum requires per-action cost partition. This is known pattern database methodology, not automatically original. Any new result should show nontrivial complementarity, useful cost/runtime, or explicit infinite family, not just fit a sample. Exact GL4/5 BFS can regenerate populations; existing tracked artifacts are histograms/compact census, not a pre-existing public 10M per-map table.

## Prior-art cautions

Initial primary-paper lookups:
- [The Staged Pandora's Box: Reservation Indices for Multi-Fidelity Bayesian Optimization](https://arxiv.org/abs/2611.02722), Nov 2026: staged reservation index results. "Multi-stage Pandora with bounds" is not sufficient novelty.
- [Pandora's Box with Nonobligatory Inspection](https://arxiv.org/abs/2207.09545) and [Optimal Structure and a PTAS](https://arxiv.org/abs/2212.01524): information acquisition and stopping already mature.
- [POPQC](https://arxiv.org/abs/2506.13720): local-optimality guarantees and parallel overlapping window processing; boundary awareness is established.
- [Learning-Augmented Query Policies](https://arxiv.org/abs/2011.07385), [Optimal Verification of a Minimum-Weight Basis in an Uncertainty Matroid](https://arxiv.org/abs/2512.17116): prediction guidance and offline minimum-cost certificate queries already studied; don't claim these generic abstractions novel.
- [Heuristic and Optimal Synthesis of CNOT and Clifford Circuits](https://quantum-journal.org/papers/q-2026-09-21-2212/) and [Link-middle-cut lower bounds for Clifford circuit synthesis](https://arxiv.org/abs/2609.16208): stronger exact synthesis and admissible A* comparators.
- [On the Complexity of Minimal CNOT Circuit Synthesis](https://arxiv.org/abs/2611.40889) (new, Dec 2026 search): check full precise gate-count vs depth results before making complexity statements.

This is a screening audit, not novelty clearance. Do not extrapolate general optimization results from toy models or claim no precedent without a thorough domain-specific search.

## Proposed first consequence gates (not yet executed)

**Gate A: unrestricted actual-finisher certificate.** Use 15 frozen archive roots, original 50 frames and unrestricted deterministic compiler. For every draft, record boundary influence/resynchronization, certified lower key (before expensive residual generation), true finished cost, exactly preserved finalist/optimal identity, cost of abstract interpretation, and any unsound predicted cut. Compare unrestricted exhaustive, raw-topk, semantic-global-bound only, exact memoization, and conditional candidate-specific certificates. A cheap partial-evaluation pilot must preserve actual finished output and have useful pre-generation discrimination; prospective target ≥20% expensive work saved with certified outputs and positive end-to-end gain. Fail if even one invalid bound, or if almost every candidate remains ambiguous. No large scale before this.

**Gate B: certificate work sharing autopsy.** Compute exact/subset-optimized certificate work on archived roots, using validated complete subcall keys and known costs. Separately report unconstrained clairvoyant oracle (not operational), executable certificate, memoization savings, and possible additional scheduling space. Test against cache-aware exhaustive and cache-aware best-first, not old no-cache timing. Advance only if substantial exploitable gap remains *after* memoization and safe lookahead, with observed dependencies explaining it. Learn action ordering only after this gate and heldout tests. No new generic runtime.

**Gate C: mathematical bound discriminant.** Before training a bound-generator, characterize where existing MC and LMC lose to exact distance and where expanded obligations/quotient bounds add meaningful information. Prove each newly generated bound structurally before claiming unrestricted validity. Test all GL4/5 and historical exact repair with matched strong existing bounds, charge costs. Advance if a new theorem plus decision-relevant proof/search improvement, not a small tightness increase. Treat public resource/complexity prior art as kill criteria.

**Gate D: downstream hardware relevance.** Reuse archived raw and finished candidates where possible and route through deterministic fixed-seed backend, charge real work. Demonstrate raw-topk loses relevant nondominated quality or budgeted backend objective, against exhaustive reference, and build admissible candidate-specific backend bounds only if this effect is substantial. Cannot add ordered routing lower bounds to pre-rewrite candidates without proof. Full vector lower bounds, strict/tie-aware Pareto elimination; no real-device fidelity claims from modeled gate costs.

The 50–100 structured matrix scale/ablation is not discarded. It is a prospective validation once one of these actually differentiated mechanisms survives. Measure k=1 as primary practical endpoint and multiobjective only if the downstream consumer earns it; complete baseline factorial and runtime accounting required. The old fixed-chunk compiler may be a control, not the flagship.

No new experiments have been launched in this council session. Checkpoint tag and note only.

## Final council discriminants and decision

All three council members recommend a prerequisite insight-driven gate rather than a 100-root scale sweep. Two independently converge on shared certificate evidence. The math council favors obligations/quotient search as an independent high-upside bet.

- **Cheapest immediate counterfactual:** Existing live64 exhaustive outer compilation costs 8.168s versus 0.365s neural and 0.869s residual compilation. Outer-first is not inherently required. On exactly the same deterministic objective compare residual-first, chunk-by-chunk, outer-first, exact-cache versions and all-work exhaustive. Invalid residuals (21/750 in archive) can stop the candidate. This is a real mechanism hypothesis from observed work asymmetry, not a repackaged paper benchmark.
- **Counterfactual certificate oracle:** For independent candidates with nested monotonically tightening bounds, an offline minimum verification plan is essentially first threshold crossing per loser once final incumbent is known. The hard case is shared observations, dependencies, and competing sequences of refinements. Use an offline optimum only as a lower-bound/diagnostic (not an achievable online baseline). Check whether a shared query tightens other live candidates before their expensive work would have been executed; otherwise reuse is just ordinary memoization.
- **Proof-carrying bound discovery:** Search potential functions f(I)=0 with f(E_ij M)−f(M)≤1 via symbolic per-operation inequalities. Then telescoping gives f(M)≤s(M). Exact finite census guides candidates, not universal validity. Use held-out orbits if learning, then full census for proof verification. Do not mistake direct-sum replication of an old strict instance for meaningful asymptotic improvement; connected/dense families or genuine exact-solving frontier are stronger.
- **Candidate-specific external placement alternative:** Legitimate distinct physical I/O placement contracts can produce different targets P_out M P_in^{-1}. Cross-cut block ranks yield admissible hardware interaction lower bounds (each row addition crossing a cut can change the relevant block rank by at most one; within-side operations preserve it); on a line the cut-edge charges are disjoint. General weighted cut packing needs per-edge capacity accounting and correct objective; known cut-bound literature must be checked. Initial/final physical locations and neighboring adapter costs charged, not free relabeling. This is an actual potentially meaningful downstream target rather than arbitrary top8.
- **Decision:** prefer a third path, certificate acquisition for unchanged optimization pipelines, with a short independent mathematical bound gate. Do not train a scheduler, build an OS, or launch hundred-target repetition yet. Select the surviving thesis on actual evidence. Include standard compiler baselines and strong CNOT lower bounds, not merely rank inversion or mathematical trivia. Prior art narrows claims; no positive novelty/acceptance predictions.

## Supersession (maximum ambition reset)

The user explicitly rejects the previous strategic narrowing. Follow [the broader discovery charter and experiment registry](MOONSHOT_DISCOVERY_CHARTER.md). Keep prior empirical results and mathematical scope; no single survivor gate or categorical cull governs the research.
