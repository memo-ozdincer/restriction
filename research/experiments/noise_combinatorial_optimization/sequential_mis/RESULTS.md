# Feasibility-preserving constructive MIS: results

All 16 endpoints completed. Exact common-prefix and task stream hashes, proposal and padded node-tick budgets, and original held-out bank hash verified. Each trajectory remains feasible by legal action masking, and its whole terminal set independently checked. No reward or target before termination. More selected vertices require more actions; training padded to n/2, evaluation terminates when no legal vertices remain.

| Graph bank | Ordinary greedy t3 | Noisy greedy t3 | Paired gain (pp) | Seeds improve | Ordinary best/8 | Noisy best/8 | Random-priority best/8 | Min-degree mean | Min-degree best/8 | Exact opt / upper |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| cubic-16 | 40.69 | 40.69 | +0.00 | 5/8 | 41.80 | 41.80 | 40.62 | 40.28 | 41.80 | 41.80 |
| cubic-20 | 41.46 | 41.46 | +0.01 | 6/8 | 42.19 | 42.19 | 40.63 | 40.98 | 42.19 | 42.19 |
| cubic-32 | 42.38 | 42.43 | +0.05 | 4/8 | 43.48 | 43.48 | 40.23 | 41.70 | 43.55 | 56.64 |
| cubic-64 | 43.22 | 43.27 | +0.05 | 6/8 | 43.92 | 43.93 | 40.53 | 42.53 | 43.85 | 56.45 |
| cubic-128 | 43.71 | 43.76 | +0.05 | 5/8 | 44.35 | 44.34 | 39.65 | 42.87 | 43.90 | 56.15 |
| cubic-256 | 43.73 | 43.82 | +0.09 | 6/8 | 44.25 | 44.32 | 38.84 | 42.90 | 43.68 | 56.49 |
| bipartite-32 | 50.00 | 50.00 | +0.00 | 0/8 | 50.00 | 50.00 | 43.55 | 50.00 | 50.00 | 50.00 |
| bipartite-128 | 50.00 | 50.00 | +0.00 | 0/8 | 50.00 | 50.00 | 39.89 | 50.00 | 50.00 | 50.00 |
| er-32 | 51.14 | 51.16 | +0.02 | 3/8 | 51.17 | 51.17 | 48.83 | 50.73 | 51.17 | 60.74 |
| er-128 | 52.88 | 52.94 | +0.05 | 6/8 | 52.97 | 52.99 | 48.73 | 52.67 | 53.03 | 60.69 |

## Stochastic and extended inference

| Graph bank | Ordinary sampled t3 | Noise sampled t3 | Ordinary greedy t6 | Noise greedy t6 |
|---|---:|---:|---:|---:|
| cubic-16 | 40.66 | 40.68 | 40.61 | 40.66 |
| cubic-20 | 41.40 | 41.47 | 41.46 | 41.45 |
| cubic-32 | 42.40 | 42.47 | 42.25 | 42.36 |
| cubic-64 | 43.11 | 43.18 | 43.09 | 43.22 |
| cubic-128 | 43.53 | 43.59 | 43.50 | 43.69 |
| cubic-256 | 43.48 | 43.63 | 43.50 | 43.72 |
| bipartite-32 | 49.99 | 50.00 | 50.00 | 50.00 |
| bipartite-128 | 49.98 | 49.96 | 50.00 | 50.00 |
| er-32 | 51.03 | 51.09 | 50.99 | 51.12 |
| er-128 | 52.81 | 52.87 | 52.77 | 52.92 |

All results verified feasible, so the table measures quality independent of feasibility; these are still approximate solutions, not evidence of exact NP-hard optimization. The classical heuristic has access to the same problem state, not privileged labels. Neural inference runs a recurrent decoder at each selection, so its computational cost is not matched to min-degree greedy (a stronger, cheap reference). Noise is the only difference in the paired neural comparison. Eval sparse neighbor summation is algebraically equivalent to training dense mean adjacency aggregation, but floating-point summation ordering may differ.
