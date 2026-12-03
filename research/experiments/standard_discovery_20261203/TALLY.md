# Standard-benchmark discovery fleet — 2026-12-03

Next council: [updated survivor tally and experimental controls](../standard_followup/TALLY.md).

User direction (verbatim):

> okay but i SERIOUSLY consider working on the same games/np-hard/circuit design whatever that are standard to work on, so that we can see if our model does anything unexpectedly good.
>
> Alternatively, we can choose larger problems too cuz we have GPUs.
>
> Anyway, I really like this "propose cleverly and a lot, cut down, develop the existing ones" method. Send another fleet to interpret our results and send off new creative experiments, ideally ones that go quite deep as we find promising leads, and chop em off if its not weird. Also, keeping a tally of what's NOT chopped off

**Decision vocabulary.** `SURVIVES` = concrete weird native or held-out behavior remains after a discriminating control, merits a specified follow-up (not a novelty claim); `HOLD` = evidence unresolved/weak, no scale until a specific alternative explanation is resolved; `CUT` = effect explained by ordinary control, ceiling, failure to acquire competence, or unsupported premise; `RUNNING` = registered experiment in progress. Raw evidence may be scientifically useful even when its proposed mechanism is cut. Standard benchmark files held out, exact verifiers, no intermediate supervision. No GPU without a concrete decision-relevant gap.

## Starting candidates from prior research

| Lead | Starting status | Why |
|---|---|---|
| Latent representation incompatibility at same semantic state | HOLD | Native rare failures survived scalar controls, but standard tasks not tested and broad related work. |
| Coordinated access gap (requires ≥2 alternate choices) | SURVIVES as question | AC exact two-choice rescue and pointer two-call case, native common signal still unknown. |
| Learned conditional sufficiency (NAND short-circuit) | SURVIVES as observation | Exact learned-weight one-sided certificate; no broad raw-board/standard task evidence yet. |
| Computational liveness after a static wait | CUT as flagship | Causal direction-preserving norm controls reproduce most of effect; prior waiting training advantage explained. |
| Guarded abstract program acquisition | CUT current acquisition configuration | Failed predeclared native gate; no reason to scale blindly. |

## New fleet (live ledger)

| ID | Domain | Hypothesis | Status | Evidence / next test |
|---|---|---|---|---|
| G1 | Standard 8-puzzle | Tiny-board learned policy transfers nonlocal moves beyond 1/2/3-step Manhattan + linear conflict | RUNNING | First exact all-state result poor preference on heuristic traps; agent investigating rare raw paths and stronger baselines. |
| C1 | CNOT compression | Learned neutral moves improve real compression beyond immediate greedy | RUNNING | Neutral tie-break modest gain, compare length-only/no-op and stronger lookahead. |
| N1 | Canonical Gset MaxCut | Tiny cubic trained executor can escape local optimum on real instances | CUT premise | Every raw cut fails even 1-flip optimality. |
| N2 | Gset G55 MaxCut | Tiny learned executor generates unusually good native cut on 5000 vertices | RUNNING | Raw10072, repaired10082, better than preliminary spectral/repair controls but below known best. Stronger diffusion/iterated controls pending. |
| P1 | Standard 7×6 Connect Four End-Easy benchmark | Terminal-only policy acquires nontrivial endgame competence and exhibits coordinated access gaps vs perfect opponent | RUNNING | Independent legal training roots; Pons author benchmark exact heldout; no training on standard test labels. |

### In-progress updates (after stronger controls)

- P1 **CUT**: scratch native Connect Four improved but below tactical .413 vs .686 on 327 actual official winning non-immediate roots; all rare high-positive exceptions solved by classical four-ply, mirror often destroys. Two-choice access witness includes immediate-win miss. [Raw audit](connect4/RESULTS.md). P2 published AlphaZero-style tiny/medium/large raw network follow-up running; compare actual PUCT before claims.
- G2 **HOLD promising**: public Boxoban four-box levels, two smaller-trained policies solve level959 at30/32 and29/32 while complete greedy/non-increase support has no path. Stronger lookahead/symmetry control pending.
- C1 **HOLD promising**: learned CNOT tied-neutral-choice beats no-op exclusion, length-only, naive longest and one-step exhaustive-lookahead, but width transfer mostly weak. Actual public AlphaCNOT frozen-policy diagnostic under investigation.
- N2 **CUT algorithm claim**: exact native 2-flip escape on G55 retained as observed raw trajectory; scalar dynamics starting at same exact cut escape better, conventional 3-flip also works. Ordinary methods explain broad advantage. No GPU.

- G1 **CUT**: exhaustive 8-puzzle transfer from 2×3 trained policies, 181440 states; 5577 deep heuristic traps, learned correct action mass below uniform. Classical Manhattan3 itself has hundreds of two-choice access gaps; not uniquely learned. Rare success paths retained; stronger baselines in games report.
- G2 **SURVIVES (bounded)**: Boxoban level959 wall-assignment greedy/nonincrease support exhaustively impossible, native small-trained fixed43/32=30 and noise44/32=29; depth2–4 weak lookahead best4/32, level607 learned21 vs best10. Explicitly A* easily solves, so not best solver or novel algorithm. Raw action36→37 at .9942 worsens bound5→6; improving move36→35 deadlocks. Exact full graph and symmetry controls pending.
- C1 **SURVIVES (bounded)**: learned neutral tie selection beats several matched local controls, raw 192 runs beat five controls; widest transfer marginal/mostly cut. Need exact comparison with stronger synthesis. C2 AlphaCNOT Gold4 direct public network already solves100/100, mixed prior99 optimal; **CUT ceiling**; registered Gold5 follow-up pending.
- N3 **CUT**: MaxCut 2-flip local optimum escape raw exact witness, but same-state scalar baseline reaches10080 in84 calls versus neural10022, full scalar max10157 > neural10099. Retain only demonstration of spontaneous nonmonotonic learned trajectory, not method advancement.
- N4 **HOLD promising**: TSPLIB berlin52 native local optimum8223→7601 by trained policy, matched temperature and gain-feature controls end8194/8209/8203, trained non-gain features restored initial gain still7601. Equal-budget classical controls and symmetry pending. This may support learned move-score features, not state-of-the-art claims.

- P2 **CUT flagship; retain raw discrepancy**: actual public AlphaZero-style large model greedy .927 on official End-Easy winning non-immediate, sampled .788. Root value .9997 yet winning-action total mass .0036, native win .00178; ordinary PUCT64 finds correct entrance. All four rare large failures overcome by PUCT256 or classical4. Source policy-only not full MCTS. No GPU.
- G2 **SURVIVES more strongly**: exact canonical graph, entire 80-push native policy probability on Boxoban959 fixed43 .94097, vs best depth8 bound-greedy .2414; level607 fixed42 .6245 vs depth8 .4128. Still classical A* solves; learned local-policy behavior, not SOTA.
- C2 **SURVIVES as benchmark access question**: actual public AlphaCNOT Gold5 (9,999,360-state exact graph), Gold21 informed prior shortest native7.647e-18, one .00003393, two .999999897. Two pivotal gates p2.53e-19/8.63e-15 and remaining gates .9828+. Actual full MCTS distinction/control pending. Small Gold4 saturated; Gold5 exact optimality not raw solve failure.
- N4 **CUT flagship; retain learned scoring**: TSPLIB frozen trained 15-feature *linear* scores survive gain, entropy and symmetry controls; standard equal-budget double-bridge+2-opt wins mean and best. No hidden mechanism or optimizer breakthrough.

### Stronger late controls

- G2 **DOWNGRADED to rare witness; CUT generalization hypothesis**: independent prospectively selected32 official Boxoban levels, 4 certified nonincrease traps before looking at model; depth8 greedy4/16, fixed43 0/16, noise44 1/16, A*4/4. Original exact level959/607 results survive as individual examples (entropy-ranked control and exact graph), not as a general policy advantage.
- C2 **SURVIVES strongest**: source-style AlphaCNOT MCTS C=published settings, actual public policies, four draws at16/50/256 sims per action. Gold21 mixed and informed both produce10 gates in every one of 24 trials; exact optimum9, two rare gates expose reliable native suffix. Gold23 informed remains12–13 even256 vs opt9; mixed256 sometimes reaches9. First two rare informed gates Gold21 are both prefix (important ordinary search alternative); source-style MCTS still fails at >5× published budget. Population control on full Gold5 pending. No GPU.

## Final retained list (after all available controls)

| Rank | Lead | What survives | What does NOT survive / next discriminant |
|---:|---|---|---|
|1|**Actual AlphaCNOT Gold5 optimality access**|Exact 9,999,360-state graph; full100 each policy at source-style50 simulations, mixed83/100 optimal, informed65/100. Of informed35 suboptimal,21 have native shortest q<.001 and q2>.9; of mixed17 suboptimal,4. Gold21 both modes fail exact optimum even at256 sims across four draws; trained informed prior's two first forced gate probabilities2.53e-19 and8.63e-15, followed by reliable native optimal suffix. |Not a new training method, not inability to solve circuits, not proof published full solver always fails. Prefix-only intervention often comparable, so benchmark the ordinary exploration/search alternatives first. Next: fresh independent train-distribution matrices and heldout optimality, inspect actual AlphaCNOT training trajectories for how rare-optimal gates disappear/never enter support; run compute-matched native training only if a distinct exposure intervention can improve exact optimality rather than just route through test oracle. This is strong enough to plan real upstream training/GPU if needed.|
|2|**Learned CNOT neutral move selection**|Existing small compression policy beats matched immediate greedy, no-op-excluded/length-only and one-step-lookahead controls; actual individual paths preserved. |Weak wider transfer, no SOTA claim or evidence of true expansion barrier. Deepen only if directly links to actual AlphaCNOT optimality access.|
|3|**Specific Boxoban four-box transfer**|Two actual benchmark rare examples learned high-probability necessary nonmonotonic useful moves, exact state and rank controls. |Fresh prospectively selected nonincrease traps strongly negative; no general superiority. Retain examples only; no scaling.|
|4|**TSPLIB learned move-feature weighting**|Gain/entropy and symmetry controls survive, raw Berlin52 path preserved. |Stronger standard double-bridge+2-opt wins at matched sweep budget, only linear feature weights. Not flagship; no scaling.|
|5|**MaxCut nonmonotonic trajectory and Connect Four value-policy discrepancy**|Exact raw behavioral witnesses on public benchmarks. |Scalar recurrence and ordinary PUCT/classical search respectively explain opportunity; cut algorithm direction.|

Prior latent-interface and NAND conditional-sufficiency observations remain on research ledger, not revalidated on standard benchmark this round. No new novel mechanism claim. GPU not spent on weak acquisitions, scalar confounds or selected examples. All full results and actual paths are in per-domain folders; `games/probs.npz` (33MB) excluded with reproducible provenance per user large-file instruction. Third-party model graphs/weights not copied into git, pinned hashes in reports.
