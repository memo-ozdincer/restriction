# Terminal-only combinatorial optimization

All 32 paired runs completed (8 seeds each × MaxCut/MIS × ordinary/noise). Exact common-prefix hashes, training task streams, node-tick budgets, and held-out graph bank hashes verified. No learned target or operation DAG supplied. The input is problem adjacency plus random symmetry-breaking node features and degree. Training graphs n8–20 cubic. Every endpoint uses the same fixed test graphs/feature draws; no inference noise, no local repair applied to neural candidates. Values are means across fixed graphs, seeds and eight feature variants. The best-of-eight is averaged over graphs and seeds; it does not combine different trained policies. Larger solvers below are heuristic feasible reference baselines, not exact optima except specified.

## MaxCut: fraction of edges cut at fixed inference step 12

| Graph bank | Ordinary greedy | Noise greedy | Ordinary best/8 | Noise best/8 | Random mean | Random+flip best/8 | Spectral+flip | Exact opt / numeric spectral upper |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cubic-16 | 85.01 | 84.50 | 87.17 | 87.04 | 50.46 | 86.98 | 87.24 | 87.24 |
| cubic-20 | 85.68 | 85.15 | 88.15 | 88.10 | 50.83 | 87.92 | 88.33 | 88.54 |
| cubic-32 | 85.95 | 85.41 | 89.05 | 88.77 | 51.16 | 88.67 | 88.67 | 95.34 |
| cubic-64 | 86.43 | 85.75 | 89.03 | 88.60 | 49.42 | 88.09 | 90.04 | 96.32 |
| cubic-128 | 86.60 | 86.07 | 88.50 | 88.08 | 49.54 | 87.53 | 90.69 | 96.61 |
| cubic-256 | 86.58 | 85.93 | 87.78 | 87.22 | 50.37 | 87.04 | 90.62 | 96.75 |
| bipartite-32 | 93.22 | 91.97 | 100.00 | 99.61 | 51.35 | 99.22 | 100.00 | 100.00 |
| bipartite-128 | 89.21 | 88.19 | 95.08 | 93.45 | 49.89 | 91.18 | 100.00 | 100.00 |
| er-32 | 83.85 | 83.53 | 86.84 | 86.72 | 50.74 | 84.88 | 84.84 | 100.00 |
| er-128 | 85.06 | 84.73 | 87.12 | 86.83 | 49.99 | 83.36 | 85.67 | 100.00 |

## Maximum independent set: feasible selected vertices / n

Infeasible outputs receive exactly zero, including large infeasible sets. Validity is separately recorded.

| Graph bank | Ordinary objective | Noise objective | Ordinary validity | Noise validity | Ordinary best/8 | Noise best/8 | Min-degree best/8 | Exact opt / matching upper |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cubic-16 | 12.93 | 9.31 | 96.68 | 100.00 | 15.23 | 10.16 | 41.80 | 41.80 |
| cubic-20 | 12.93 | 9.27 | 96.78 | 100.00 | 15.16 | 10.04 | 42.19 | 42.19 |
| cubic-32 | 12.56 | 9.30 | 95.51 | 100.00 | 15.45 | 10.23 | 43.55 | 56.64 |
| cubic-64 | 10.97 | 9.31 | 91.41 | 100.00 | 15.10 | 9.97 | 43.85 | 56.45 |
| cubic-128 | 9.70 | 9.37 | 87.89 | 100.00 | 12.81 | 9.85 | 43.90 | 56.15 |
| cubic-256 | 9.26 | 9.36 | 86.82 | 100.00 | 10.46 | 9.68 | 43.68 | 56.49 |
| bipartite-32 | 13.20 | 9.68 | 95.02 | 100.00 | 17.85 | 11.01 | 50.00 | 50.00 |
| bipartite-128 | 10.17 | 9.43 | 88.77 | 99.90 | 13.83 | 10.03 | 50.00 | 50.00 |
| er-32 | 5.40 | 8.54 | 75.39 | 94.53 | 14.79 | 12.33 | 51.17 | 60.74 |
| er-128 | 0.85 | 4.30 | 64.16 | 84.28 | 4.47 | 10.90 | 53.03 | 60.69 |

## Timing and stochastic performance

| Objective | Bank | Ordinary greedy t6/12/24 | Noise greedy t6/12/24 | Ordinary sampled t12 | Noise sampled t12 |
|---|---|---|---|---:|---:|
| cut | cubic-16 | 83.91/85.01/85.43 | 83.35/84.50/84.87 | 85.01 | 84.50 |
| cut | cubic-20 | 84.37/85.68/86.17 | 83.93/85.15/85.54 | 85.66 | 85.14 |
| cut | cubic-32 | 84.64/85.95/86.57 | 84.32/85.41/85.87 | 85.96 | 85.40 |
| cut | cubic-64 | 84.65/86.43/87.17 | 84.22/85.75/86.40 | 86.41 | 85.73 |
| cut | cubic-128 | 85.06/86.60/87.32 | 84.66/86.07/86.64 | 86.59 | 86.06 |
| cut | cubic-256 | 85.04/86.58/87.32 | 84.56/85.93/86.57 | 86.57 | 85.92 |
| cut | bipartite-32 | 89.84/93.22/94.63 | 88.72/91.97/93.63 | 93.22 | 91.94 |
| cut | bipartite-128 | 86.48/89.21/91.32 | 85.73/88.19/89.86 | 89.19 | 88.19 |
| cut | er-32 | 81.35/83.85/84.73 | 80.78/83.53/84.43 | 83.82 | 83.50 |
| cut | er-128 | 82.67/85.06/85.93 | 82.12/84.73/85.60 | 85.06 | 84.72 |
| mis | cubic-16 | 13.78/12.93/10.29 | 8.86/9.31/9.31 | 16.55 | 13.94 |
| mis | cubic-20 | 13.82/12.93/10.04 | 8.87/9.27/9.27 | 17.01 | 14.38 |
| mis | cubic-32 | 14.09/12.56/10.03 | 8.89/9.30/9.30 | 15.25 | 12.74 |
| mis | cubic-64 | 13.83/10.97/9.33 | 8.84/9.31/9.31 | 11.73 | 10.46 |
| mis | cubic-128 | 13.66/9.70/9.27 | 8.85/9.37/9.37 | 9.37 | 9.44 |
| mis | cubic-256 | 12.85/9.26/9.14 | 8.97/9.36/9.36 | 7.46 | 9.03 |
| mis | bipartite-32 | 14.94/13.20/12.06 | 9.27/9.68/9.68 | 15.54 | 12.26 |
| mis | bipartite-128 | 13.87/10.17/9.47 | 8.90/9.43/9.47 | 9.60 | 9.43 |
| mis | er-32 | 10.19/5.40/4.74 | 9.76/8.54/7.68 | 8.38 | 12.52 |
| mis | er-128 | 5.14/0.85/0.65 | 7.69/4.30/3.83 | 0.92 | 5.08 |

## Paired primary deltas (percentage points)

| Objective | Bank | Mean noise − ordinary | Seeds improved | Min delta | Max delta |
|---|---|---:|---:|---:|---:|
| cut | cubic-16 | -0.51 | 1/8 | -1.04 | +0.39 |
| cut | cubic-20 | -0.53 | 1/8 | -1.09 | +0.23 |
| cut | cubic-32 | -0.54 | 1/8 | -1.25 | +0.31 |
| cut | cubic-64 | -0.68 | 1/8 | -1.73 | +0.54 |
| cut | cubic-128 | -0.53 | 1/8 | -1.24 | +0.54 |
| cut | cubic-256 | -0.65 | 1/8 | -1.52 | +0.54 |
| cut | bipartite-32 | -1.25 | 2/8 | -4.22 | +1.16 |
| cut | bipartite-128 | -1.02 | 2/8 | -2.91 | +1.13 |
| cut | er-32 | -0.32 | 1/8 | -0.74 | +0.13 |
| cut | er-128 | -0.34 | 1/8 | -0.87 | +0.19 |
| mis | cubic-16 | -3.61 | 1/8 | -29.35 | +1.12 |
| mis | cubic-20 | -3.66 | 1/8 | -29.18 | +0.82 |
| mis | cubic-32 | -3.27 | 0/8 | -25.07 | +0.00 |
| mis | cubic-64 | -1.66 | 1/8 | -13.37 | +0.78 |
| mis | cubic-128 | -0.33 | 1/8 | -3.44 | +1.42 |
| mis | cubic-256 | +0.11 | 1/8 | -0.62 | +2.07 |
| mis | bipartite-32 | -3.52 | 0/8 | -26.34 | +0.00 |
| mis | bipartite-128 | -0.74 | 0/8 | -4.96 | +0.00 |
| mis | er-32 | +3.14 | 4/8 | -6.15 | +16.94 |
| mis | er-128 | +3.45 | 4/8 | -0.09 | +14.50 |

## Terminal training signal

| Objective | Arm | Mean reward first 1800 | Mean reward last1200 | Valid fraction last1200 | Mixed groups last1200 |
|---|---|---:|---:|---:|---:|
| cut | fixed | 81.75 | 83.72 | 100.00 | 4974 |
| cut | noise30 | 81.75 | 83.26 | 100.00 | 22609 |
| mis | fixed | 7.29 | 11.19 | 70.92 | 25920 |
| mis | noise30 | 7.29 | 9.86 | 69.52 | 27991 |

## Interpretation limits

MaxCut and MIS are NP-hard optimization problems, not directly a P versus NP test. Exact small-graph reference optima come from exhaustive enumeration at n16/20. Cubic bipartite graphs have exact MaxCut optimum all edges and MIS optimum n/2 (regular bipartite perfect matching). The floating spectral upper estimate nλmax(L)/4 capped by m is a numerical reference, not an interval-certified upper bound; matching upper bound for MIS is combinatorially valid but can be loose. Training reward uses neither bound nor heuristic. A fixed small number of local message-passing ticks cannot generally solve long-range arbitrary graph optimization; poor performance therefore does not disprove all noise-based combinatorial methods. Positive performance must be distinguished from matching robust conventional heuristics or exact scalable algorithms.

## Feasibility-preserving follow-up (complete)

The one-shot MIS result had a feasibility/size tradeoff. The registered
follow-up switched both arms to a constructive policy that chooses one
remaining vertex at a time and removes it and its neighbors, guaranteeing
feasibility by the environment's legal action space. No intermediate
reward or optimal choice supplied. See [sequential_mis/RESULTS.md](sequential_mis/RESULTS.md).
This is an architectural/interaction-interface change relative to
one-shot, not a one-factor comparison; within constructive arms, only
training noise differs.

| Bank | Ordinary constructive | Noise constructive | Min-degree mean |
|---|---:|---:|---:|
| cubic-20 | 41.46% | 41.46% | 40.98% |
| cubic-128 | 43.71% | 43.76% | 42.87% |
| cubic-256 | 43.73% | 43.82% | 42.90% |
| bipartite-128 | 50.00% | 50.00% | 50.00% |
| er-128 | 52.88% | 52.94% | 52.67% |

The constructive interface completely removes the earlier feasibility
failure and learns a useful heuristic with ordinary terminal RL.
Noise has negligible added quality gain. This result supports the
user's concern that a better action representation can remove the
apparent bottleneck. It does not imply ordinary RL solves arbitrary
MIS optimally or remove the prior certifiable-execution distinction.
