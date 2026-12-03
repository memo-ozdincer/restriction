# Legal native snapshot continuation and exact goal-loss barrier

**December 3 follow-up.** An independent replay and four-box deadlock certificate establish that OTS641 was already unsolvable by push 27, at 17 occupied goals. The next 80 pushes raised occupancy to 25. The restricted barrier below remains valid, but this particular snapshot cannot supply a winning continuation under the full rules. [Certificate and prospective search](../../../open_game_departure/README.md)

CPU job3011368 completed2m53s exit0. Three boards (official unsolved OTS117/641 plus known-other-solver OTS685), actual released solver macro/novelty donor lanes (400k expansions each, 100k/200k/400k raw best dumps). 15 distinct legal snapshots recovered by independently replaying LURD prefixes from the actual board. Full native environment retained (all boxes/goals/walls and player state); upstream reduced frozen-goal residual ignored. Neither 15 snapshot continuations nor paired 15 original native restarts solved at60s. No benefit claim, no RL training. Full source solver JSON traces in results.json; parent donor path/location /scratch/memoozd/rrl/sokoban-native-snapshot-20261203, compact donor and suffix results and selected exact snapshot saved.

## Exact physical obstruction at the closest actual 641 near miss
OTS641 beear115, 27 boxes, 76 floor cells, verified original prefix591 moves/107 pushes reached25/27 boxes on goals. Exact independent prefix replay matches saved full snapshot (translation only). No solution within 1-min strong native continuation. This does not establish that snapshot is solvable.

| Restricted exact graph | Complete subset searches | Total states summed | Solves |
|---|---:|---:|---:|
| No initially-goaled box released |1|2|0|
| Release any one |25|181|0|
| Release any two |300|7755|0|
| Release any three |2300|217044|0|

All2626 subset BFS fully exhaust. Therefore if the snapshot admits a completion, at least **four distinct initially-goaled positions must be vacated** at some point. Different independently coded joint-state search with cost=distinct initially-goaled positions ever vacated exhausts costs0–3 (2/136/4390/96737 unique joint states), then cap2,000,006 generated at cost4 (not complete). No proof beyond cost3, no claim simultaneously off-goal.

A second exact test asks for actual valley of goal occupancy:

| Maximum simultaneous boxes off-goal | Reachable exact push states | Result |
|---|---:|---|
|2 (never fewer than25 on goals)|530|exhausted, no solution|
|3 (never fewer than24 on goals)|35,858|exhausted, no solution|
|4 (may fall to23)|2,000,000|cap, unresolved|

Independent tuple-coordinate BFS reproduced both complete counts exactly and verified the legal original prefix equals saved full snapshot. Thus any finish, IF one exists, must at some point move from 25 on goals to **at most23**. Genuine conditional necessary temporary loss of a natural progress indicator, not proof of solution existence. Actual native goal remains complete Sokoban, no change in rule/reward. This is a stronger concrete geometric barrier than heuristic best_h, but not a discovery of a new solution or learning method. Stop as registered after cap. Scripts, exact per-subset counts, state cap logs and independent verification under restricted/. First triples import failed due module name collision; reran identical algorithm under stand-alone script, no search in failed attempt.
