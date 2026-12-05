# Anticipation budget beyond finite graph census

Hypothesis 1: On line graphs P_n the exact uniform anticipation budget is max(0, ceil(n(n−1)/4)−n+1), hence quadratic; derive from geodesic adjacent-inversion sorting to identity/reverse and exact interior high/low inversions of consecutive target labels. Audit independent orbit DP against proposed formula for every permutation and target edge through n=9 where feasible. This is not merely scale: closed form and asymptotic family are new consequences.

Hypothesis 2: Trees with small diameter but a narrow articulation can also force unbounded anticipation; identify explicit families with many unavoidable irrelevant swaps on any shortest route to target orbit. Search graph families (brooms, double stars, binary trees, grids) where budget grows, using exhaustive actual orbit distances and per-pair geodesic DP on small instances, then lift construction via lower bounds or unique optimal transpositions. Keep conjecture separate from proof.

No manuscript edits or commits. Local CPU first; all results reproducible.

After exact path formula: investigate analytic families where asymptotic budgets survive shortest-path shortcuts (diameter-two hub-broom, broom trees with asymmetry, rectangular grids). Discriminator: exact optimal cost and unique target orientation certified by unrestricted transposition or Manhattan-distance lower bound; show all optimal geodesics confined to the prescribed row/stem. Verify actual full orbit DP on widths8/9 selected representatives to compare achievable lower witness to worst budget.

Selected width8/9 census revealed broom2 worst budgets15,21 with pattern [descending low positives, leaf labels, root label]. Hypothesis refinement: this family forces binom(m,2) anticipatory moves (m stem vertices) and extremal leading coefficient1/2. Derive via weighted adjacent sorting quotient with two zero-cost-reorderable leaf slots, deletion of largest positives and exact equality conditions, then test explicit witness against all-layout orbit DP at m=3–7. Document distinction between exact witness and whole broom maximum.
