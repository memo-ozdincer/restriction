# A 25-of-27 Sokoban position was already lost at 17

A native search from the entrance of OTS 641 (beear 115) produced a 591-move, 107-push trajectory. Its final two missing goals made it look close to completion. **That position has no legal solution.** The same four-box trap was already present on push 27, a goal-to-goal push that preserved the occupied-goal count at 17. The subsequent 80 pushes raised it to 25. Push 27 is the earliest point certified by this test. The predecessor's solvability is unknown. The original board's status is a separate question. The public scoreboard lists no solution from its six named solvers. [Original snapshot and earlier conditional result](../moonshot_council_20261203/sokoban_pilot/snapshot/RESULTS.md) · [Open Test Suite scoreboard, row 641](https://sokoban-solver-statistics.sourceforge.io/statistics/OpenTestSuite/Open%20Test%20Suite.html)

## The four boxes that decide this position

Zero-based coordinates below use the archived rotated board. The fixed corner at (1,3) is boxed in by the west and north walls. Three more boxes at (2,3), (2,4), and (1,5) seal the pocket (1,4) away from the player. Remove all other boxes to give the player maximum freedom. For a full solution at least one of these three must move, because two are off their goals. There are just two possible first pushes.

| First push | Consequence |
|---|---|
| Push (1,5) up | The four boxes form a solid 2×2 square. The box at (2,4) freezes off goal. |
| Push (2,4) left | Two boxes below the fixed corner stack against the west wall. The box at (1,5) freezes off goal. |

External boxes cannot open the pocket. Removing them can only supply additional standing or destination squares. We also enumerated the entire forward relaxed push graph with tuples and flood fill. All 74 reachable states fail. Relaxing the geometry by deleting any single one of the four boxes permits a finish of the remainder. The explicit positive controls and their push sequences are saved in [minimal.json](minimal.json). [First-push enumeration](corral.json) · [Archived path](../moonshot_council_20261203/sokoban_pilot/snapshot/restricted/prefix.txt)

## How the obstruction was found

1. Holding goal boxes below row 7 fixed, exact forward search exhausts 27,992 states. Larger bands hit their 300,000-state caps. These are restricted searches. [Runs](band.json)
2. We identified five truly immobile goal boxes by repeatedly removing boxes that could be pushed on either axis if the player could stand anywhere. Every surviving box is blocked on both axes by a wall or another survivor. These five cells can soundly be treated as walls. With all other boxes removed except the selected subset, all 22 single-box and 231 two-box subproblems pass. Of 1,540 three-box subsets exactly one fails in a fully exhausted reverse reachability table of 32,821 states. [Raw projection results](projections.txt)
3. We then minimized the certificate independently as above. A separate coordinate replay validates every push from the actual entrance, verifies the final full layout *and* player against the donor, and applies the full three-box abstraction at each actual push. It first condemns push 27 (move 182), then every subsequent saved push through 107. At its parent, 14 of 34 legal alternative next pushes including the actual push fail the screen. The other 20 pass this necessary condition. [All prefix and sibling states](trace.json) · [Plan and sequence of decisions](PLAN.md)

The first result corrects the interpretation of a previously interesting failure. Here the apparent near miss is a guaranteed dead end. The test gives an actionable rejection certificate. It does not prove that favoring the other branches will yield an entrance solution. Small deadlock patterns and their use in pruning have a long history in Sokoban. [Junghanns and Schaeffer, AAAI 1998](https://cdn.aaai.org/AAAI/1998/AAAI98-059.pdf)

## Reproduction

From this directory, compile `c++ -std=c++17 -O3 search.cpp -o /tmp/open-sok-search` and `c++ -std=c++17 -O3 project.cpp -o /tmp/open-sok-project`, then run `python3 trace.py`, `python3 minimal.py`, and `python3 corral.py`. Run `python3 reproduce_exact.py` to regenerate the auxiliary band and subset runs. The scripts read the archived rotated board and original native trajectory at relative paths. Projection caps are limits on distinct generated states. The independent 74-state validation has no cap.

For the prospective search, build [soksolv at 8664be2](https://github.com/healeycodes/soksolv/tree/8664be2fd3c16f2334b25fd86a42aaf3fe57b850) twice (Go 1.27.3, Darwin arm64). Place the pristine binary at `/tmp/beear115-go/soksolv`. Apply `python3 instrument.py /path/to/separate/clean/checkout`, build its binary at `/tmp/beear115-go/soksolv-pocket`, then run `python3 native.py`. The observer checks the legal four-box pattern in all eight orientations. Only forward non-isolated macro expansions are counted; pruning also propagates upstream dead-state bookkeeping. All runs use one search thread. Existing exact results were generated locally; noninteractive CPU-cluster authentication was unavailable. No model training was involved.

## Does this occur at ordinary entrances?

A separate coordinate implementation found the same first offending push and all 81 offending saved states after symmetry-transforming the entire donor in each of eight ways. It found the four-box pattern at **zero of 10,043 original entrances** across the 89 XSB files in the pinned Open Test Suite. There were no skipped boards. This scope matters: the weak point here arises during search. The corpus count concerns this particular pattern only. [Every source file's hash and scan counts](corpus.json) · [Screen](corpus.py)

## What happens if native search rejects this deadlock?

We let the pinned policy expand from the ordinary entrance, with and without sound pruning for this pattern. For each seed, both variants completed 100,000 reported expansions. Counts below are expanded search events, including revisits. Seed 2 also ran in a separately built pristine solver; its best path, legal replay and occupancy matched the observation-only binary exactly.

| Eight paired macro-lane searches | Observe | Prune |
|---|---:|---:|
| Total expansions | 800,000 | 800,000 |
| Expansions detected in this dead pocket | 12,815 (1.60%) | 113 (0.014%) |
| Seeds reaching 24 goals in the 100k diagnostic dump | 0/8 | 2/8 |
| Complete ordinary-start solves | 0/8 | 0/8 |

The ordinary lane entered the certified class in every seed (1,347–1,929 events per seed). At pruning time, 11–18 hits per seed remained because the triggering node is counted before its descendants are discarded. Six matched seeds selected the exact same 22-goal trajectory in both arms. In the other two (seeds 7 and 8), the original 32-push best became a 93-push, 24-goal position. Their 476- and 460-move paths reach the **same box layout and reachable player region**. Their best passes the three-box screen; completing it remains unverified. The 100k dump is the upstream diagnostic for the active solver instance; the historical donor that reached 25 used a larger run. All 17 fresh best paths independently replay in the benchmark's original orientation. [Seed-level comparison](native_summary.json) · [All native records, legal prefixes, best paths and solver output](native.json.gz) · [Independent replay counts](original_replay.json)

We separately ran the unmodified solver from each of the 20 siblings at push 26 that passed the three-box abstraction and paired each with a seed-matched restart from their parent. Neither arm found a solution (0/20 each). Eleven sibling runs reached the 25,000-node cap; the solver labelled nine `exhausted` at 24–116 expansions, for 275,697 expansions total. All predecessor runs reached their cap (500,000 expansions total). The solver calls the reached node cap `timeout` in its output; no run ended because of memory or a short wall-time cutoff. Native heuristic exhaustion leaves solvability unresolved. The original 14 rejected alternatives have mathematical deadlock certificates. [Raw outcomes](native.json.gz) · [Input hashes, toolchain and host](provenance.json)
