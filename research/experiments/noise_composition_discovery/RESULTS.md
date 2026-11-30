# Broad discovery screen — results

90 training records across 15 domains, three paired seeds per domain. All 45 paired checkpoint hashes, proposal counts, training node-tick counts, evaluation tick counts and label histograms match. Both Slurm jobs completed (2981485, 2981520). All remote result checksums verified. Native six-tick evaluations were separately replayed because the original depth-3 evaluation uses eight ticks.

Expected terminal accuracy (%), averaged across three paired policies; not a population estimate. Tree held-out tasks use 128/64 samples per policy, shared across policies. Graph queries use 128 per policy.

| Domain | Native ordinary | Native noise | Held-out ordinary | Held-out noise | Gain (pp) | Held-out bank |
|---|---:|---:|---:|---:|---:|---|
| minimax | 99.66 | 99.99 | 49.47 | 97.90 | +48.43 | irregular-256 |
| minmax5 | 99.97 | 99.97 | 52.65 | 88.75 | +36.10 | irregular-256 |
| sets | 88.26 | 99.99 | 67.41 | 97.39 | +29.98 | irregular-256 |
| rps | 99.98 | 99.99 | 71.93 | 98.05 | +26.11 | irregular-256 |
| tropical | 96.57 | 98.04 | 42.00 | 78.19 | +36.18 | irregular-256 |
| implication | 100.00 | 100.00 | 93.23 | 95.83 | +2.60 | irregular-256 |
| compare | 90.10 | 99.99 | 87.50 | 90.21 | +2.72 | irregular-256 |
| functions | 90.38 | 89.87 | 54.04 | 60.02 | +5.99 | irregular-256 |
| mixed | 79.68 | 85.15 | 67.19 | 67.19 | +0.00 | irregular-256 |
| mod3 | 59.00 | 60.76 | 40.01 | 51.56 | +11.55 | irregular-256 |
| mul5 | 41.29 | 37.29 | 35.72 | 35.80 | +0.08 | irregular-256 |
| sum3 | 46.70 | 46.34 | 36.55 | 35.08 | -1.48 | irregular-256 |
| distance3 | 90.46 | 95.20 | 31.00 | 64.75 | +33.75 | random-32 |
| nearest | 94.53 | 94.32 | 65.46 | 62.14 | -3.32 | random-32 |
| reach | 100.00 | 99.99 | 79.33 | 67.01 | -12.33 | random-32 |

## Per-seed held-out results

| Domain | Seed | Ordinary | Noise |
|---|---:|---:|---:|
| minimax | 42 | 45.31 | 95.30 |
| minimax | 43 | 40.60 | 98.43 |
| minimax | 44 | 62.51 | 99.99 |
| minmax5 | 42 | 33.91 | 98.42 |
| minmax5 | 43 | 67.17 | 69.41 |
| minmax5 | 44 | 56.87 | 98.43 |
| sets | 42 | 50.70 | 96.87 |
| sets | 43 | 57.80 | 99.99 |
| sets | 44 | 93.74 | 95.31 |
| rps | 42 | 59.03 | 99.99 |
| rps | 43 | 56.85 | 94.15 |
| rps | 44 | 99.93 | 100.00 |
| tropical | 42 | 60.70 | 64.63 |
| tropical | 43 | 21.90 | 79.68 |
| tropical | 44 | 43.41 | 90.25 |
| implication | 42 | 95.31 | 95.31 |
| implication | 43 | 89.06 | 100.00 |
| implication | 44 | 95.31 | 92.19 |
| compare | 42 | 100.00 | 100.00 |
| compare | 43 | 62.50 | 70.64 |
| compare | 44 | 99.99 | 100.00 |
| functions | 42 | 48.12 | 66.27 |
| functions | 43 | 62.46 | 62.24 |
| functions | 44 | 51.53 | 51.56 |
| mixed | 42 | 70.31 | 67.19 |
| mixed | 43 | 64.06 | 67.19 |
| mixed | 44 | 67.18 | 67.19 |
| mod3 | 42 | 28.14 | 59.36 |
| mod3 | 43 | 48.44 | 51.65 |
| mod3 | 44 | 43.46 | 43.68 |
| mul5 | 42 | 42.17 | 45.31 |
| mul5 | 43 | 35.51 | 42.67 |
| mul5 | 44 | 29.47 | 19.43 |
| sum3 | 42 | 37.72 | 29.38 |
| sum3 | 43 | 46.70 | 41.95 |
| sum3 | 44 | 25.24 | 33.90 |
| distance3 | 42 | 38.88 | 76.86 |
| distance3 | 43 | 36.99 | 41.73 |
| distance3 | 44 | 17.12 | 75.65 |
| nearest | 42 | 63.85 | 58.10 |
| nearest | 43 | 60.07 | 63.35 |
| nearest | 44 | 72.45 | 64.96 |
| reach | 42 | 94.15 | 70.31 |
| reach | 43 | 82.13 | 63.58 |
| reach | 44 | 61.72 | 67.13 |

## Minimax frozen deep/alternating tree evaluations

| Bank | Ordinary expected | Noise expected | Ordinary greedy | Noise greedy |
|---|---:|---:|---:|---:|
| full-10-2D | 74.01 | 91.66 | 71/96 | 88/96 |
| full-10-4D | 46.88 | 95.82 | 45/96 | 92/96 |
| full-12-2D | 64.41 | 93.74 | 31/48 | 45/48 |
| full-12-4D | 54.16 | 95.82 | 26/48 | 46/48 |
| irregular-1024-2D | 48.96 | 97.90 | 47/96 | 94/96 |
| irregular-1024-4D | 48.96 | 97.90 | 47/96 | 94/96 |
| alternating-10-2D | 57.72 | 99.98 | 56/96 | 96/96 |
| alternating-10-4D | 29.20 | 99.98 | 28/96 | 96/96 |

## Exact game-derived minimax trees

| Bank | Ordinary expected | Noise expected | Ordinary greedy | Noise greedy |
|---|---:|---:|---:|---:|
| ttt-2D | 59.89 | 72.62 | 86/144 | 105/144 |
| ttt-4D | 48.07 | 77.71 | 69/144 | 112/144 |
| connect3-2D | 66.19 | 95.41 | 96/144 | 137/144 |
| connect3-4D | 42.56 | 95.44 | 61/144 | 137/144 |

## Frozen transfer to shared-dependency programs

| Domain | Layers | Ordinary expected | Noise expected |
|---|---:|---:|---:|
| minimax | 16 | 59.75 | 89.04 |
| minimax | 32 | 48.97 | 88.53 |
| minmax5 | 16 | 57.62 | 78.04 |
| minmax5 | 32 | 47.65 | 71.55 |
| sets | 16 | 58.86 | 79.05 |
| sets | 32 | 49.90 | 79.68 |
| tropical | 16 | 46.16 | 66.29 |
| tropical | 32 | 40.86 | 61.25 |
| rps | 16 | 48.14 | 78.27 |
| rps | 32 | 39.29 | 71.24 |
| nand | 16 | 84.18 | 99.76 |
| nand | 32 | 81.44 | 100.00 |

## Frozen NAND policies executing whole arithmetic circuits

| Circuit | Gate graph nodes | Ordinary greedy whole words | Noise greedy whole words | Ordinary expected | Noise expected |
|---|---:|---:|---:|---:|---:|
| add 8-bit | 137 | 60/256 | 256/256 | 23.424 | 99.950 |
| add 32-bit | 545 | 0/256 | 256/256 | 0.000 | 99.818 |
| mul 4-bit | 521 | 1/256 | 256/256 | 0.390 | 99.958 |
| mul 8-bit | 2065 | 0/256 | 256/256 | 0.000 | 99.913 |
| popcount 16-bit | 407 | 44/256 | 256/256 | 17.183 | 99.973 |
| popcount 64-bit | 1865 | 24/256 | 256/256 | 9.372 | 99.962 |

## Interpretation and limitations

The largest new effects are three- and five-valued min/max, cyclic tournament winner, two-element set algebra, and bounded min-plus arithmetic. Unlike the other four, set algebra also improves native competence substantially. Distance modulo three on random graphs improves, but remains poor on long paths, and the other graph tasks are negative. Mixed Boolean operations and modular arithmetic mostly fail to achieve native competence; no universal effect claim. The gate and game graph structures are supplied, not discovered. Real game inputs are fully enumerated legal payoff trees, not raw boards. The circuit experiment uses hand-built NAND gate programs; it tests the ability to execute supplied programs accurately, not invent them. All noise is removed for evaluation. The architecture embodies locality and operation sharing, and the class-balanced sampling is explicitly a designed input distribution. No asymptotic proof or claim about LLM RLVR.
