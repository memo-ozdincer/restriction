# Goal-distance relocation — timing reversal exists, predictive mechanism gate FAIL

The intervention can genuinely improve a frozen policy by moving the goal farther away while holding board size, steps, action order and solution route fixed. **It cannot be reliably predicted by the registered isolated-signal time-shift model.** No arithmetic transfer or further tuning after failure.

All 108 saved policies (28 snapshot histories + 80 direct endpoints/forks) evaluated with 8 fixed tick budgets. Primary heldout original initialization groups43–45: 81 policies, 648 policy×tick contrasts. No new training, no modified weights. [PLAN](PLAN.md) registered before inference. Each exact score is the product of native conditional decision probabilities along the unique target route, averaged over 128 paired heldout graphs, with all leaf traces exhaustively verified. Greedy exact solve is separately reported.

## Locked gate

| Condition | Outcome |
|---|---:|
| ≥5 positive and ≥5 negative ≥5pp mechanism calls, each ≥2 heldout initializations | **Qualified**, 17 positive and78 negative; each spans all3 |
| Predicted positive group average actual target Δ ≥+5pp and target-minus-irrelevant ≥+5pp | **FAIL**, −0.822pp / −0.816pp |
| Predicted negative group actual Δ≤−5pp and target-minus-irrelevant≤−5pp | **PASS**, −18.480pp / −18.498pp |
| Material sign accuracy ≥75% | **FAIL**, 64.03% |
| ≥10pp better than strongest equal-cost rival | **FAIL**, −35.97pp vs direct empirical calibration |
| Relabel invariant each per-board trajectory | **PASS**, max difference0 |
| Overall | **FAIL** |

Exactly 506/648 heldout policy×tick contrasts change by ≥5pp absolute. Only **3 improve**; 503 worsen. All three actual positive contrasts are meaningful, with irrelevant donor-branch control negligible. Among the 17 positive model forecasts (not outcome-selected), twelve predict the correct sign but many changes small; their mean actual effect is negative. Goal-free decomposition improves on simple margin shift but not useful for prospective prediction.

| Predictor | Correct direction on 506 material contrasts |
|---|---:|
| Mechanistic isolated goal/no-goal shift |64.03%|
| Native whole-margin time shift |57.11%|
| Equal-cost empirical Δ from independent edited calibration bank |**100.00%**|
| Topology-only "distance always hurts" |99.41%|
| Static initial margin direction |0.59%|

The calibration rival is very strong because the exact same edit mechanism applies to both independent graph banks. It spends its second trajectory rollout measuring an actual edit instead of inferring an effect from goal-free observations. Equal work verified; this is not a failure caused by a weak rival or test leakage. Neither rival nor mechanism forecasts were fit on heldout outcomes.

## Raw surprising trajectories (post-hoc examples, not gate rescue)

Three heldout positive material contrasts out of the complete 648:
| Frozen policy | Tick | Base exact q | Target-distance +4 | Decoy +4 | Irrelevant +4 | Greedy base → target |
|---|---:|---:|---:|---:|---:|---:|
| Direct long-budget44 endpoint |48|.4989|**.7240**|.4994|.4989|**62→117 /128**|
| Direct full-budget45 coast |32|.4240|**.5937**|.4182|.4240|128→81 /128|
| Direct long-attempts44 reset |48|.3350|**.4111**|.2500|.3350|51→72 /128|

First row is the most convincing improved actual greedy behavior rather than just stochastic reward sharpness. Goal longer by four edges, exact same number of graph nodes and action indices. 64/128 boards improve exact q by >.05; zero worsen by >.05. First-junction conditional q .5014→.7274, second .9951→.9954. Greedy 66 newly solve,11 lose, net55. Strikingly, **same policy at 20 ticks** worsens .8738→.5285 when distance increases. The full trajectory changes direction depending on computation budget.

| Direct long-budget44 exact q | Tick8 |12|16|20|24|32|48|64|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original |.4544|.5429|.7121|.8738|.9567|.8355|.4989|.4975|
| Target moved farther |.2510|.3223|.4640|.5285|.5461|.6496|**.7240**|.5442|

Representative **selected** paired board index12 from this row illustrates the delayed window. First native correct-action probability at ticks [8,12,16,20,24,32,48,64]:
- Base: [.501,.513,.668,.993,.996,.973,.500,.500].
- Goal+4: [.501,.502,.512,.530,.523,.516,.997,.597].
This is much more than a uniform four-tick translation of the original margin trajectory. A simple transported-signal delay at +4 predicts a tiny +1.10pp mean improvement at tick48, far below actual+22.51pp; full behavior has changed under different topology. The mechanism cannot infer a shifted confidence window from local propagation latency alone. No formal proof of spillover in these new policies (heldout no-goal clamp not run); prior selected snapshot spillover mechanism remains distinct causal evidence.

The second positive case improves probability but **degrades greedy**. At 32 ticks, first conditional .780→.641, second .538→.929. 66 boards gain >.05,36 lose; zero newly greedy,47 previously greedy solutions lost. This shows precisely why exact terminal probability and greedy capability must be separated.

A contrasting failure, direct full-budget45 endpoint, tick32: base q.9962→.5046 target-distance; first conditional .9985→.5058, second unchanged .9977→.9976. Irrelevant move .9930, decoy .9962. All128 greedily solve under both conditions because a tiny remaining margin still points right. Even 64 ticks fails to restore q (.9955→.5084), contradicting the simple four-tick shift. Need distinguish changed propagation map from merely delaying arrivals.

Development-only historical momentum witness seed42 remains visually consistent with its original spillover story: at 20 ticks base q.4487→.8375 with goal farther; decoy .4514 and irrelevant .4491. The same intervention hurts fork42 original at same20 (.9988→.7453). These are selected development histories, not heldout confirmation. Historical native short-task model is unchanged because all weights frozen; long-budget44 archive short6 exact q.9463. No claim of new training retention.

## Reproducibility and decision

All48 historical source SHA checks matched before execution, all22 archived native formula-vs-stock parity evaluations within2e−6; all graph families independently verified with exact leaf replay, goal/ordered decisions, board size and graph distance assertions. Cal parent seed706501 64 boards; heldout seed706502 128. All 108 per-policy calibration prediction hashes recorded before computing heldout; recovery analysis validates them. Raw all-tick 0–64 per-junction target/decoy logits, q and greedy masks retained for three calibration arms and five heldout arms. Work (padded node ticks): calibration100,859,904 (each mechanistic or direct predictor uses 2 of3 arms, shared base); heldout345,047,040. Additional parity and structural checks not part of method budget.

Job3025115 failed broadcasting before any new heldout inference (11s ×192 allocated CPU). Retry3025125 completed **all inference** in 12s ×192, but summary JSON serialization failed (NumPy integer); unchanged raw trajectories recovered, fixed integer cast only, aggregation repeated on Trillium login with pinned module/uv. Total allocated 23s ×192 ≈1.23 CPU-hours, no GPU. See [SUBMISSION](SUBMISSION.md), [accounting](job_accounting.txt), [complete JSON](results/summary.json), [source](source.sha256), [raw checksums](outputs.sha256), archived failed sources/logs. All experiments ran remotely, no local evaluation. Compact result metadata and selected witness arrays tracked; all raw NPZ archived in scratch and this worktree (untracked bulk except witnesses; locations and hashes recorded). No published result claims.

**Decision:** original isolated goal-signal shift predictor fails its gate. Most models lose capability when goal is farther; three holdout counterexamples show an unusual, sometimes sharply nonmonotone response to topology at native fixed compute. That establishes real timing-window fragility beyond the selected momentum witness but not a useful prediction rule (actual intervention on cal is dramatically better). Do not run additional timer or geometry sweeps, and do not trigger arithmetic transfer on this failed gate. A genuinely different research hypothesis would need an operational consequence (e.g. choosing when to halt a hard reasoning computation better than observing its native outcomes) rather than another fitted local predictor. 
