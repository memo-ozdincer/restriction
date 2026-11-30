# Terminal supervised controls on negative domains

Same task generation, architecture, seeds and counted training budgets as the prior RL runs. CE receives correct terminal outputs but no intermediate algorithm state. This is not a reproduction of a published external model.

| Task | Bank | Ordinary RL | Noise RL | CE | Noise CE |
|---|---|---:|---:|---:|---:|
| sort | 5 bits, 6 ticks | 96.85 | 99.87 | 99.88 | 99.38 |
| sort | 8 bits, 12 ticks | 62.07 | 15.08 | 56.72 | 26.37 |
| sort | 16 bits, 32 ticks | 2.10 | 2.72 | 7.31 | 3.37 |
| sort | 32 bits, 64 ticks | 0.32 | 0.01 | 1.24 | 0.10 |
| reach | random-8 | 100.00 | 99.99 | 100.00 | 99.99 |
| reach | random-32 | 79.33 | 67.01 | 73.70 | 65.10 |
| reach | random-128 | 56.56 | 50.78 | 52.60 | 50.78 |
| reach | path-32 | 62.76 | 64.32 | 61.46 | 64.06 |
| reach | path-128 | 53.12 | 53.24 | 53.12 | 53.12 |
| nearest | random-8 | 94.53 | 94.32 | 96.38 | 94.05 |
| nearest | random-32 | 65.46 | 62.14 | 74.20 | 70.27 |
| nearest | random-128 | 41.36 | 35.85 | 44.24 | 39.36 |
| nearest | path-32 | 46.09 | 48.98 | 49.99 | 49.78 |
| nearest | path-128 | 31.25 | 28.74 | 38.54 | 33.45 |
| distance3 | random-8 | 90.46 | 95.20 | 98.57 | 98.90 |
| distance3 | random-32 | 31.00 | 64.75 | 32.88 | 69.82 |
| distance3 | random-128 | 30.94 | 49.38 | 29.90 | 48.42 |
| distance3 | path-32 | 39.41 | 43.97 | 43.74 | 45.64 |
| distance3 | path-128 | 36.44 | 42.93 | 32.65 | 33.38 |

CE does not rescue extrapolation for binary sort or reachability in this architecture. Noise has a partial benefit on graph distance mod 3 in both objective classes, but does not generalize well to long paths.
