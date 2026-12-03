# Four-box transfer under two-box controls

The earlier Boxoban result survives as evidence that a policy trained on smaller boards can recognize some useful moves. Its most striking uphill move at level 959 has a simple explanation available to a solver. Project the puzzle onto pairs of boxes, keeping the walls and the player's reachable component. The control rejects both fatal moves and selects the unique optimal push 36→37 with probability one. The network gave it .93979. We have not established what the network computed internally.

## How ordinary search answered the question

For each pair of goals we computed minimum pushes for two boxes with reverse breadth-first search. Any full solution projects to legal paths for two disjoint pairs with a compatible allocation of goals. Summing the two projected costs, minimizing over allocations, then maximizing over the three partitions gives an admissible lower bound. We checked it on every feasible state of each complete reachable graph. It equals the optimum at all six entrances. Its required per-board preprocessing costs more than one frozen forward pass. The original test selected 607 and 959 for good learned outcomes. The other four boards come from the previous independent solvability-based selection.

The table gives probabilities of solving within 80 pushes from the entrance. Dynamic programming sums every native action path. The last three columns first keep actions with the smallest pair lower bound. They respectively rank tied moves by frozen probabilities, by the same probabilities in reversed order, or by classical lookahead. The lookahead maximizes the chance that a uniform minimum-bound policy can keep strictly decreasing the bound over its next eight pushes. This quantity uses only legal moves, targets and the pair heuristic. Solving early counts as success. All rows use the same rule.

|Official level|Reachable states|Optimal pushes|Fixed43 native|Uniform ties|Fixed43 ties|Inverse ties|Classical lookahead ties|
|---:|---:|---:|---:|---:|---:|---:|---:|
|607|20,584|13|.59127|.88298|.94182|.99728|1|
|959|31,912|13|.94097|.88333|1.00000|.27498|1|
|329|23,817|15|.18059|1|1|1|1|
|530|62,295|18|.00017|.73151|.42466|.97566|1|
|764|21,402|18|1.05e-8|.43327|.13878|.99176|1|
|305|21,899|18|.14050|.49043|.99412|.00264|1|

Previously four evaluation draws on each independent board gave zero total wins for fixed43. The exact probability at level329 is .18059. On level764 the same policy has genuinely negligible access. Four misses do not distinguish those situations. Goal-child preference alone reproduces uniform costs on every board.

## The raw behavior worth keeping

On 305 the model's largest local contribution occurs after eleven pushes, boxes at [54,55,66,84], player component represented by 64. The tied policy visits this state with probability .887. The model favors the live tied push 55→45 over fatal 54→44 by 1,149 to one. Applied without any filter, the same model prefers a different fatal move. Every-push values below come from the replayable state graph.

|Push|Pair bound after|Exact pushes remaining|Native probability|Probability among tied minimum|
|---|---:|---:|---:|---:|
|54→44|6|unreachable|.000287|.000870|
|55→45|6|6|.330126|.999130|
|66→56|8|unreachable|.602768|0|
|84→83|8|8|.051207|0|
|84→85|8|8|.015611|0|

This one decision accounts for .44271 of the .50369 improvement from prioritizing the model among ties. We computed the signed contribution by weighting each local change in expected uniform-policy continuation success by the probability the tied policy visits that state and time. Summing contributions over states and times recovers the full observed difference to 1e-8. The calculation describes the policy under the indicated intervention. It does not establish that the original policy often reaches that state.

On 959 the entrance itself accounts for .11659 of roughly .11667 improvement. All eight minimum-bound moves there are on shortest solutions. Uniform continuation after those actions has success ranging from .5 to 1. The model assigns over .973 probability to two root pushes from which uniform continuation succeeds with probability one. It can select a completion that another imperfect policy finds easier even when an exact solver regards all eight entrances as equally good. On level764 reversing the ranking does much better, and lookahead alone solves every tested entrance. We retain these trajectory observations and cut the algorithmic advantage claim for this panel. No wider compute is justified by these six cases.

## 8-puzzle search

One remaining possibility was useful transferred preferences among actions that a strong solver considers equal. We generated additive disjoint pattern databases for tiles 1–4 and 5–8, with the blank's movement costing one only when a tracked tile moves. The summed bound is admissible and consistent on all 181,440 states. We used it in IDA* across 160 fresh roots sampled at exact distance 24–31. Action sorting used the prospective child's bound first, then the tie rule below. Each returned path used legal moves, reached the goal and had the exact shortest length.

|Tie order|Total nodes expanded|Median nodes|
|---|---:|---:|
|Lexicographic|28,733|130.5|
|Fixed random by state|28,751|127|
|Manhattan|29,559|126.5|
|Manhattan plus linear conflict|28,362|124.5|
|Frozen ordinary42|28,893|131.5|
|Reversed ordinary42|29,370|126|
|Frozen noisy42|29,405|133|
|Reversed noisy42|29,069|124|

The path extremes explain why only looking at a winner would mislead us. On board [1,7,6,8,5,4,2,0,3], ordinary42 took 437 expansions versus 673 for conflict, yet fixed index order took 424. On [5,0,1,3,2,4,7,6,8], the same model took 761, conflict took 440 and reversed model order took 304. The network supplies a different ordering and occasional good luck. Cut the search-efficiency direction here.

## Reproduction and scope

Registered questions and successive decisions are in [PLAN.md](PLAN.md). Use python3 pair.py LEVEL, python3 tie.py LEVEL, python3 option.py LEVEL, and python3 tile_search.py. The six LEVEL values appear in the table. Level JSON files contain the native and pair control probabilities. Tie files contain shortest-horizon, full-horizon and attributed action probabilities. Option files preserve 2-, 4- and 8-step controls. Tile search raw includes every path and expansion count in all eight conditions. All were run on a local Apple M1 with NumPy 2.4.2, base commit 24101e29c635210cffa598e4675faab765a5cbcb, exploratory additions in a dirty working tree. Preflight reports missing upstream Lean-training requirements, which these offline CPU evaluations do not import. No training, scheduler use or hyperparameter selection on heldout data occurred. Lookahead is a post-discovery control on the six existing levels; its 6/6 result does not estimate prospective benchmark performance. The exact graph lets us cheaply memoize each bounded lookahead. CPU costs of the heuristic and model are not matched, so these are tests of whether an ordering is available to a conventional algorithm. Pair-run wall times are in the individual level files. Existing source and model data hashes are in the [original study](../../standard_discovery_20261203/games/boxoban_results.json), [8-puzzle archive checksum](../../standard_discovery_20261203/games/probs.sha256) and [8-puzzle model inventory](../../standard_discovery_20261203/games/results.json).
