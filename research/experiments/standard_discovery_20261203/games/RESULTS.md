# Standard puzzle discovery fleet: 8-puzzle and Boxoban

2026-12-03, frozen CPU diagnostics only, exact source code/weights from previous terminal-reward small-grid runs. [Registered PLAN](PLAN.md). No training, no GPU. This is a search for weird raw behavior, not a SOTA comparison.

## 8-puzzle: cull the tempting learned-heuristic story

All 181,440 standard solvable 3×3 board states exhaustively enumerated from the exact native goal. Six-tick-trained 2×3 models transferred to 3×3 at ticks3/6 (four fixed and four noise30 checkpoints, 16 arms). Computed exact absorbing Markov probabilities up to 320 legal primitive actions. No historical root selection. In 5,577 states, *all* of shortest-action sets differ from every minimizing Manhattan1/2/3-action lookahead or one-step maximum disjoint linear conflict: no member of any of these greedy choices is optimal. Exact shortest-action probability mass on these traps: learned .124–.223 vs random legal .362. Some stochastic native policies outperform local weak heuristic scope, but simple deeper heuristics overturn it. On these 5,577 states at 320 actions, M3=6.97%, best learned (posthoc fixed43 tick3)=8.17%, M4=12.35%, M5=16.64%, M6=16.79%. On all states M6=21.35% vs best learned9.26%. Exact greedy learned paths sometimes are actually shortest despite initial trap (noise43 tick3 13 cases), but no strong claim given all-state weakness and many tested models.

At exact distance21–31 (126,638 states), each model whose native success<.001 was examined via exact 0/1/2 optimally timed action-substitution DP. This diagnostic allows a privileged online oracle to decide when to spend each substitution; it is not implementable without value information. Only 18 learned hard states across all 16 model-depth arms had one-substitution probability<.5 and two-substitution probability>.9, vs **467 in Manhattan3 alone**. A vivid learned case (`noise30-45` tick6): board `[4,6,5;0,8,1;3,7,2]`, d21, exact native .00019756, one .02043, two .96743. This is a real conditional-access gap, but ordinary heuristic control has many more. **Cull** as uniquely learned phenomenon. [Full results](results.json), [access controls](access.json), [reproduction](frozen8.py), [follow-up](access8.py). `probs.npz` 33MB local bulk artifact ignored; regenerate from code/existing trained weights; [SHA256](probs.sha256). No upload needed.

## Standard Boxoban: unexpectedly useful four-box transfer (bounded, no SOTA)

Board source: [DeepMind Boxoban](https://github.com/google-deepmind/boxoban-levels), Guez et al. 2018, Apache-2.0 license, pinned release `78011d8c86ad423bfb2e1005012393b4c3c24409`, unfiltered test `000.txt` with 1,000 official levels; fixed seeded sample64. Source file and license retained as `boxoban_test.txt` and `boxoban_LICENSE.txt`. All models trained only on generated 7×7 levels, one/two boxes, native 6-tick recurrence and 6-push horizon. Test uses actual 10×10 four-box level and 80-push horizon; original network matrices unmodified. Original `setup`/`forward` exactly equal on same 7×7 bank after generalizing grid size and action padding. Model action is legal push, with exact shortest legal walking to standing position, unlike standard DRC primitive-action benchmark; every sampled raw walk/push trajectory independently replayed. No model observes heuristic scores or solver decisions; no new training.

Each level repeated four times with matched random streams, n=256 per arm. Six ticks: frozen learned73–107 wins, random0, Manhattan-assignment greedy79, wall-aware reverse-pull assignment greedy133. All 64 solved using wall-aware A* within 2,380 expanded states (cap20k). Thus broad superiority fails. Yet some individual levels repeatedly solved by several prior policies while both greedy heuristics failed. [Raw actual native trajectories](boxoban_raw.json.gz); [exact A* controls and scores](boxoban_results.json).

### Specific nonmonotone motifs, not just exploration

Outcome-derived candidates 353,607,959. Exact canonical reachable graph on only uniform-minimum wall-bound legal pushes:

|Level|Greedy support solve?|Nonincreasing bound support solve?|Best plain/ε greedy(32)|Frozen ordinary43(32)|Noise44(32)|Best lookahead1–4/ε (32)|
|---|---|---|---:|---:|---:|---:|
|353|yes|no (2 states exhausted)|17|24|31|32|
|607|no (38 exhausted)|no (19 exhausted)|3|21|4|10|
|959|no (161 exhausted)|no (160 exhausted)|3|30|29|4|

All ε variants (.05/.1/.2/.4/.8) still weaker than original wall greedy on full64 (wins124/94/67/29/1 vs133), and never match observed learned success on the two focus puzzles. 353 is **culled** as a surprising policy example: simple depth2 greedy solves32/32. Other two survive local lookahead controls. These are outcome-selected examples; no prevalence or confidence claim. A* solves607/959 in 13 pushes each (327/1,556 expansions), so not even a difficult classical solver benchmark. Detailed traces and outcomes saved in [follow-up](boxoban_followup.json) and [lookahead/exact successor adjudication](boxoban_local.json).

**Level959, ordinary fixed43 raw trajectory** reaches goal after15 legal pushes, versus optimal13. Seventh push: boxes `[36,58,65,86]`, player76, using row-major10 coordinates. Chooses push36→37 with probability **.9942337** although wall assignment lower bound worsens from5→6. Two alternatives reduce it to4: 36→35 provably deadlocks (exact reachable support exhausted60 states), 65→64 is viable, remaining optimal6 (also six after the chosen push). Thus it did not discover the only viable move; it strongly favors a useful non-greedy push rather than randomly exploring. Another useful uphill push later in the same solved path. On 607, the observed fixed43 17-push route has three true lower-bound increases and three off-minimal actions, the shortest route13; first off-min action p=.525, successor viable9 moves, the minimum-bound action also viable7. Be precise: no claim of superior path optimality. In both levels, true solution *requires* at least one matching lower-bound increase because full nonincrease graph is exhausted. The exact full graph follow-up below establishes this independently.

## Survival tally

|Hypothesis|Verdict|
|---|---|
|Frozen 2×3 policy learns exceptional non-monotone strategy on 8-puzzle|Chopped: uniform random has greater optimal mass on traps, depth4–6 classical greed superior|
|Coordinated two-choice access gap specifically emerges from learned execution|Chopped as unique: 18 hard transferred cases versus 467 simple M3 cases under same oracle|
|Frozen small-Sokoban policy gives overall standard Boxoban superiority|Chopped: wall-greedy better, A* trivially solves all64|
|Interesting Boxoban353 non-greedy learned search|Chopped: deeper conventional local heuristic solves every run|
|Specific 607/959 transfer to four boxes preserves useful nonmonotone push behavior distinct from greedy/exploration|**Retain bounded observation**, after exact support, ε/depth8 lookahead, exact probability and rank-reassignment controls, no SOTA or new mechanism claim|

Further directions if surviving: disjoint standard medium/hard levels or same legal native tasks with matched push budget, compare stronger dynamic deadlock heuristics and search controls. If local depth6 or simple standard search resolves the apparent difference, do not present policy as novel algorithm. User's original question can be sharpened to whether a learned policy acquires a *particular useful push ordering* beyond the training object count despite no process guidance. Prohibit all test boards from training. No huge model/GPU expenditure justified yet.

### Exact full graph and entropy controls: retained bounded result

Full reachable canonical push-graph enumeration (no deadlock pruning) completes independently on 607 and 959. Across 607 20,584 states (1,308 solvable incl terminal) and 959 31,912 states (6,703 solvable incl terminal). Reverse graph BFS confirms exact initial optimal push count13 for both. Each exact A* shortest path changes wall assignment bound `11→10→9→10→9→8→…→0`, so an uphill step is necessary even in optimum. Raw solver walking replay exact. Every frozen six-tick policy's action probabilities on every graph state commute with horizontal mirroring to ≤1.20e-6 (architecture imposes isotropic local neighborhood; no claim learned mirror invariance).

Exact ordinary 80-push solved probabilities, no sampling/rescue/solver assistance:

|Policy|Level607|Level959|
|---|---:|---:|
|Wall assignment greedy|0|0|
|Best 1-step ε-greedy|.0565|.0246|
|Wall lookahead depth4|.2720|.0850|
|Wall lookahead depth8|.4128|.2414|
|Fixed42 frozen|.62455|.72878|
|Fixed43 frozen|.59127|.94097|
|Fixed44 frozen|.05060|.90833|
|Noise44 frozen|.18168|.89873|
|Logit44 frozen|.26690|.95127|

Use [corrected graph heuristic control](boxoban_graph_control.json), which treats no-action nonterminal states as infinite local lookahead values (first graph implementation inadvertently used self-padding, preserved in raw graph file but not interpreted). The learned exact probabilities unaffected. See [complete graph summary](boxoban_graph.json) for all12 model arms and scope counts. Frozen level959 native advantage survives a substantial conventional local policy, but A* solves in ~1.5k expanded nodes, emphatically not state-of-art. On all 19 feasible states where every minimizing heuristic action is deadlocked, fixed43's average viable mass is only .395; its useful motif is specific, not broad reliable deadlock awareness.

**Excellent second exact raw example** on level959, reachable state boxes `[36,46,58,64]`, player16. Exact optimal remaining10 pushes, wall assignment lower bound8. Only decreasing legal action36→35 leads to proven unsolvable graph state. The frozen ordinary43 policy:

|Native push|Lower bound after|Exact remaining pushes|Probability|
|---|---:|---:|---:|
|36→35|7|deadlock|.00148|
|**36→37**|9|9|**.93979**|
|46→45|9|deadlock|.00896|
|46→47|9|13|.04951|
|58→48|9|11|.000003|
|58→68|9|11|.000265|

All viable successors are uphill, exactly one is optimal; the learned policy puts 94% on that optimal push (not the only viable one). The other model noise44 has a different reachable state `[36,46,56,57]`, player16: both minimal heuristic successors deadlock; its p=.962 optimal uphill push57→67. These are selected from all graph states, not necessarily on the sampled root trajectory, so no prevalence claim. They are actual exact legal states reachable from a real standard puzzle. This makes the raw result more interesting than merely escaping the greedy policy via random exploration.

**State-dependent probability sharpness/entropy control.** On every reachable level959 state take actual learned probabilities, sorted legal multiset unchanged, and reassign to wall lookahead1/4/8 action ranks (two fixed random tie orders; separate mixture of the two policies). Best exact 80-push root fixed43: .20728 heuristic-rank vs .94097 native; noise44: .18876 versus .89873. Randomly ranked probability multiset produces near0. Thus neither constant epsilon nor matching per-state sharpness is sufficient to replicate the discovered useful ordering. [Control](boxoban_rank_control.json). This is an evaluation-only causal control, not a training recipe. Could still be familiar push-order heuristic learned implicitly; no need to claim unprecedented mechanism.

**Final tally: four chopped, one bounded retained.** 8-puzzle nonmonotone strategy and coordinated-access novelty both fail ordinary controls; broad Boxoban superiority and candidate353 fail. The specific non-greedy push-order competence of simple 1–2 box-trained RL policies on actual four-box levels607/959 survives stronger local, exact-state and probability-ranking controls. This merits exploring carefully chosen *standard* puzzle banks prospectively; a classical A* solver remains stronger overall. Do not start GPU merely for this finding. Different methods may have drastically different behavior on individual standard puzzle roots despite architecture sharing.

### Prospective disjoint check: population-like generalization fails

Before examining any model outcome, independently select 32 other official unfiltered test levels with RNG20261204, no overlap original64. Classify exact reachable nonincreasing wall-assignment support (cap10k), saving [classification](boxoban_disjoint_classification.json) **before** evaluation. Exactly 4/32 levels exhaust the support graph without solving: 329,530,764,305. All4 solved by conventional A* below cap. Four matched draws per level at 80 pushes:

|Policy|329|530|764|305|Total|
|---|---:|---:|---:|---:|---:|
|Wall lookahead8|2|1|1|0|4/16|
|Fixed43|0|0|0|0|0/16|
|Noise44|0|0|0|1|1/16|

[Registered disjoint protocol](PLAN.md), [raw native paths](boxoban_disjoint.json), [script](boxoban_disjoint.py). This directly **culls the stronger hypothesis that learned cross-count nonmonotone competence generally beats local heuristic in such traps**. The original 607/959 exact probabilities, all-state feasibility examples and rank controls are still valid interesting existence witnesses, but they are rare outcome-selected cases, not a reusable algorithm established across the benchmark. Noise44 solves one sampled execution on disjoint level305 where lookahead8 has zero observed wins, but n4 per level does not establish an advantage. No expansion or GPU justified from this pilot. Final tally: five broader hypotheses chopped; one narrow raw observation retained, explicitly down-ranked after the disjoint check.
