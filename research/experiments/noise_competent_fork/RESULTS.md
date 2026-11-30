# Competent-checkpoint forks: results

All 72 prefixes (36 fresh operations × two seeds) accounted for. 27 /72 passed every primitive entry; 26 /72 passed depth-3 expected ≥95%. **19/72 qualified both (12/36 distinct operations).** 38 exact paired continuation runs; no replacement prefixes. Frozen references are identical checkpoint weights.

| Cardinality | Family | Primitive pass | Native pass | Both qualify |
|---|---|---:|---:|---:|
| 3 | iid | 9/12 | 5/12 | 5/12 |
| 3 | comm | 6/12 | 5/12 | 5/12 |
| 3 | idem | 8/12 | 8/12 | 6/12 |
| 4 | iid | 1/12 | 0/12 | 0/12 |
| 4 | comm | 2/12 | 4/12 | 2/12 |
| 4 | idem | 1/12 | 4/12 | 1/12 |

## Primary endpoint and primitive retention

Every qualifying checkpoint scored all primitive entries at six ticks and ≥95% native expected accuracy before branching. Below reports results for every qualified seed, without conditioning on after-fork retention.

| Branch | Primitive all retained | Native expected | Irregular-256 expected | Irregular-256 greedy | Local clamp terminal (32 ticks) |
|---|---:|---:|---:|---:|---:|
| frozen | 19/19 | 99.72 | 61.10 | 61.31 | 62.54 |
| ordinary | 19/19 | 99.19 | 54.72 | 54.77 | 55.21 |
| noise | 18/19 | 99.88 | 78.00 | 78.08 | 75.26 |

Noise minus ordinary across qualified seed pairs: mean **23.28 pp**, median 8.19 pp; positive pairs 17/19, negative 2/19. Equal-weight across distinct qualified operations: **20.66 pp**. Both branches retain complete primitive table on 18/19 seed pairs. Their paired mean gain is 24.58 pp (post-treatment diagnostic, not primary).

### Depth sweep

| Bank | Frozen registered | Ordinary registered | Noise registered | Frozen extended | Ordinary extended | Noise extended |
|---|---:|---:|---:|---:|---:|---:|
| full-3 | 99.72 | 99.19 | 99.88 | 88.43 | 85.67 | 98.22 |
| full-5 | 79.24 | 78.11 | 88.98 | 72.72 | 71.92 | 89.22 |
| full-8 | 68.28 | 65.40 | 80.49 | 62.18 | 57.67 | 80.50 |
| full-12 | 59.63 | 54.68 | 74.98 | 57.45 | 51.01 | 76.33 |
| irregular-256 | 61.10 | 54.72 | 78.00 | 61.20 | 53.88 | 77.52 |
| dag-32 | 63.69 | 58.12 | 73.20 | 61.61 | 57.29 | 74.04 |

### Internal gates and class accuracy

Root greedy, represented-class macro greedy, and every internal gate accuracy are policy-weighted means at the registered horizon; labels and per-class correct counts are retained in each raw record. An absent class is not scored as correct or incorrect.

| Bank | Branch | Root greedy | Macro class greedy | Internal gate accuracy | Whole graph exact |
|---|---|---:|---:|---:|---:|
| full-3 | frozen | 99.81 | 99.84 | 98.33 | 91.41 |
| full-3 | ordinary | 99.22 | 99.20 | 98.09 | 90.38 |
| full-3 | noise | 99.90 | 99.81 | 98.03 | 89.82 |
| full-5 | frozen | 79.11 | 79.05 | 92.33 | 55.02 |
| full-5 | ordinary | 78.29 | 78.58 | 91.00 | 48.93 |
| full-5 | noise | 88.98 | 88.78 | 96.86 | 73.85 |
| full-8 | frozen | 68.75 | 68.03 | 87.56 | 29.61 |
| full-8 | ordinary | 65.30 | 64.87 | 87.55 | 28.21 |
| full-8 | noise | 80.67 | 81.37 | 96.33 | 61.35 |
| full-12 | frozen | 59.87 | 58.42 | 87.31 | 25.66 |
| full-12 | ordinary | 54.61 | 58.18 | 85.41 | 14.80 |
| full-12 | noise | 75.00 | 72.62 | 96.05 | 51.64 |
| irregular-256 | frozen | 61.31 | 61.89 | 80.64 | 5.43 |
| irregular-256 | ordinary | 54.77 | 56.17 | 74.93 | 5.26 |
| irregular-256 | noise | 78.08 | 77.33 | 90.29 | 34.50 |
| dag-32 | frozen | 63.90 | 64.92 | 69.57 | 33.63 |
| dag-32 | ordinary | 58.39 | 60.49 | 63.25 | 18.67 |
| dag-32 | noise | 73.19 | 72.46 | 80.86 | 52.55 |

### Settling and local compositional robustness

Persistent correct is first tick with every subsequent root prediction correct through extended horizon; zero denotes failure. Relapse requires at least one correct→incorrect transition. Median tick/depth is conditional on persistence; report persistent fraction alongside it.

| Bank | Branch | Persistent correct (%) | Median persistent tick/(D+1) | Relapse (%) |
|---|---|---:|---:|---:|
| full-8 | frozen | 62.42 | 1.000 | 58.55 |
| full-8 | ordinary | 57.48 | 1.000 | 64.23 |
| full-8 | noise | 80.59 | 1.000 | 54.61 |
| full-12 | frozen | 58.22 | 1.000 | 58.55 |
| full-12 | ordinary | 51.32 | 1.115 | 66.12 |
| full-12 | noise | 76.32 | 1.000 | 61.18 |
| irregular-256 | frozen | 61.27 | 0.438 | 64.76 |
| irregular-256 | ordinary | 53.95 | 0.450 | 71.09 |
| irregular-256 | noise | 77.63 | 0.444 | 61.64 |
| dag-32 | frozen | 61.76 | 1.000 | 65.95 |
| dag-32 | ordinary | 57.48 | 1.030 | 76.89 |
| dag-32 | noise | 74.01 | 1.000 | 61.02 |

| Branch | Local terminal correct (%) | Every trial for entry correct (%) | Median persistent tick (successful) | Relapse (%) |
|---|---:|---:|---:|---:|
| frozen | 62.42 | 20.83 | 1.00 | 4.19 |
| ordinary | 55.94 | 11.98 | 1.00 | 3.63 |
| noise | 74.75 | 39.58 | 1.00 | 2.66 |

## Prospective prediction test

Prior model fit only on the 39 historical unique C3/C4 width16 operations; fixed alpha 4, predicted gain threshold 5.48 pp. No outcomes from this panel used in fitting. Evaluate only qualified operations, report denominator selection explicitly.

| Predicted group | Panel operations | Qualified distinct operations | Actual equal-table gain (pp) |
|---|---:|---:|---:|
| high | 21 | 8 | 29.50 |
| low | 15 | 4 | 3.00 |

Out-of-sample Spearman rho across qualified operations: 0.49650349650349657. The panel was not chosen based on scores; conditioning on qualification makes this a selected predictive test. Reports are descriptive, not significance claims.

### Predeclared checkpoint-headroom prediction

| Frozen irregular expected | Pairs | Ordinary gain vs frozen (pp) | Noise gain vs frozen (pp) | Noise vs ordinary (pp) |
|---|---:|---:|---:|---:|
| ≤85% | 15 | -7.77 | 21.52 | 29.28 |
| >85% | 4 | -1.21 | -0.42 | 0.79 |

## Table-level outcomes

| Table | C | Family | Predicted gain (pp) | Qualified seeds | Frozen | Ordinary | Noise | Gain (pp) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | 3 | iid | -1.14 | 2/2 | 86.72 | 83.58 | 89.45 | 5.87 |
| 1 | 3 | iid | 11.73 | 0/2 | — | — | — | — |
| 2 | 3 | iid | 9.07 | 0/2 | — | — | — | — |
| 3 | 3 | iid | 11.73 | 1/2 | 57.80 | 41.00 | 88.89 | 47.89 |
| 4 | 3 | iid | 11.68 | 0/2 | — | — | — | — |
| 5 | 3 | iid | 11.93 | 2/2 | 57.56 | 52.60 | 84.00 | 31.39 |
| 6 | 3 | comm | -3.99 | 0/2 | — | — | — | — |
| 7 | 3 | comm | 10.92 | 2/2 | 35.81 | 31.04 | 65.62 | 34.58 |
| 8 | 3 | comm | 10.67 | 0/2 | — | — | — | — |
| 9 | 3 | comm | 8.41 | 1/2 | 50.72 | 45.63 | 45.16 | -0.47 |
| 10 | 3 | comm | -4.21 | 0/2 | — | — | — | — |
| 11 | 3 | comm | 8.12 | 2/2 | 57.86 | 33.44 | 70.03 | 36.58 |
| 12 | 3 | idem | 2.60 | 1/2 | 98.59 | 99.99 | 100.00 | 0.01 |
| 13 | 3 | idem | 8.39 | 2/2 | 59.94 | 33.58 | 91.38 | 57.80 |
| 14 | 3 | idem | -6.41 | 1/2 | 99.99 | 100.00 | 100.00 | 0.00 |
| 15 | 3 | idem | 2.83 | 0/2 | — | — | — | — |
| 16 | 3 | idem | 8.83 | 0/2 | — | — | — | — |
| 17 | 3 | idem | 8.14 | 2/2 | 66.39 | 72.33 | 76.42 | 4.09 |
| 18 | 4 | iid | 9.32 | 0/2 | — | — | — | — |
| 19 | 4 | iid | 9.97 | 0/2 | — | — | — | — |
| 20 | 4 | iid | 3.13 | 0/2 | — | — | — | — |
| 21 | 4 | iid | 7.55 | 0/2 | — | — | — | — |
| 22 | 4 | iid | 7.39 | 0/2 | — | — | — | — |
| 23 | 4 | iid | 9.61 | 0/2 | — | — | — | — |
| 24 | 4 | comm | 2.42 | 0/2 | — | — | — | — |
| 25 | 4 | comm | 8.78 | 0/2 | — | — | — | — |
| 26 | 4 | comm | -6.34 | 0/2 | — | — | — | — |
| 27 | 4 | comm | 6.15 | 0/2 | — | — | — | — |
| 28 | 4 | comm | 3.84 | 0/2 | — | — | — | — |
| 29 | 4 | comm | 9.08 | 2/2 | 50.46 | 57.49 | 81.58 | 24.10 |
| 30 | 4 | idem | 1.80 | 0/2 | — | — | — | — |
| 31 | 4 | idem | 3.34 | 0/2 | — | — | — | — |
| 32 | 4 | idem | 2.04 | 1/2 | 24.42 | 24.92 | 31.03 | 6.11 |
| 33 | 4 | idem | 5.66 | 0/2 | — | — | — | — |
| 34 | 4 | idem | 3.39 | 0/2 | — | — | — | — |
| 35 | 4 | idem | -2.02 | 0/2 | — | — | — | — |

All matched continuation draws, task hashes and compute counts, and evaluation bank hashes checked. **Noisy and ordinary arms fork from the same complete optimizer checkpoint.** Weight and optimizer initialization/training code follows the historical finite table baseline. Output-class macro scores supplement, not replace, the natural-leaf primary metric. Table draws are distinct by exact arrays, not necessarily distinct modulo relabeling. The local child pools are sampled from true classes without decoder filtering; branch-specific hidden values differ by design. This test is empirical, not a proof of local stability.
