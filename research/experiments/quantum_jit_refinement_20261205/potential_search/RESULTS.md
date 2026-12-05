# Simple additive potential negative control

Exhaustively scored every layout/gate/meeting cut at each width. Candidate potential is a nonnegative integer linear combination of Kendall inversions, Spearman footrule, total gaps between consecutive target labels, broken target adjacency count, and physical rank total variation, coefficients 0..3 with sum≤6. 356 nonzero candidates.

| Width | Candidates satisfying all gate decreases |
|---:|---:|
|4|211|
|5|88|
|6|0|
|7|0|

No candidate yields a uniform proof beyond width5. Every rejected combination has a saved counterexample in results.jsonl. This does not rule out nonlinear or other potentials. The new nonmonotone-triple proof in line_ratio succeeds with a different statistic. CPU local, exact integer features. No neural training or optimizer tuning.
