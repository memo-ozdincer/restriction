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
