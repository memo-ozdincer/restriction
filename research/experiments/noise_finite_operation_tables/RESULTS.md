# Finite-operation table study

120 draws, 109 distinct tables, 288 matched table/seed/width quartets, 1152 total trained records. Every table retained. Exact initial and fork hashes, training budgets and held-out bank hashes audited.

Natural uniform leaves rather than balanced output classes: some operations are trivial due to strongly concentrated outputs. The majority column is the mean per-bank constant-class ceiling; these are expected accuracies, not macro recall. Duplicated exact tables are excluded from the unique-weighted summary.

| Bank | Tables | Native RL | Native noise RL | Native CE | Native noise CE | OOD RL | OOD noise RL | OOD CE | OOD noise CE | OOD majority |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All draws | 120 | 56.1 | 57.2 | 63.3 | 62.0 | 48.9 | 52.5 | 47.4 | 52.4 | 53.2 |
| All distinct | 109 | 51.6 | 52.8 | 59.6 | 58.1 | 43.8 | 47.7 | 42.0 | 47.7 | 48.5 |
| 2 | 16 | 96.4 | 98.1 | 100.0 | 100.0 | 87.0 | 92.8 | 89.0 | 95.9 | 75.6 |
| 3 | 19 | 82.5 | 84.1 | 99.8 | 98.6 | 67.7 | 73.9 | 66.1 | 78.4 | 69.1 |
| 4 | 20 | 70.7 | 72.4 | 97.6 | 92.6 | 52.4 | 58.0 | 48.8 | 59.2 | 63.1 |
| 8 | 18 | 31.1 | 31.2 | 28.8 | 26.7 | 26.6 | 30.2 | 21.4 | 24.5 | 37.2 |
| 16 | 18 | 16.0 | 18.4 | 17.3 | 17.1 | 17.8 | 19.2 | 17.2 | 17.8 | 25.9 |
| 32 | 18 | 14.1 | 13.8 | 12.5 | 12.3 | 13.9 | 14.9 | 12.9 | 12.6 | 20.3 |
| Associative | 25 | 80.2 | 82.3 | 87.4 | 84.4 | 75.8 | 79.0 | 77.4 | 79.2 | 77.4 |
| Non-associative | 84 | 43.1 | 44.1 | 51.4 | 50.3 | 34.3 | 38.4 | 31.5 | 38.3 | 39.9 |
| Commutative | 72 | 51.1 | 52.4 | 58.1 | 56.1 | 44.4 | 48.5 | 42.6 | 47.3 | 52.1 |
| Noncommutative | 37 | 52.6 | 53.6 | 62.7 | 62.2 | 42.5 | 46.4 | 41.0 | 48.3 | 41.4 |
| Idempotent | 34 | 58.8 | 59.2 | 60.3 | 59.7 | 56.0 | 59.4 | 52.4 | 56.7 | 60.8 |
| Non-idempotent | 75 | 48.4 | 49.9 | 59.3 | 57.4 | 38.2 | 42.4 | 37.3 | 43.6 | 42.9 |
| RL native competent, nontrivial OOD | 9 | 100.0 | 100.0 | 100.0 | 100.0 | 78.7 | 92.3 | 80.5 | 96.0 | 57.3 |
| CE native competent, nontrivial OOD | 26 | 80.8 | 83.5 | 99.7 | 99.7 | 58.9 | 66.6 | 58.0 | 73.2 | 53.1 |

## Paired table-level deltas (all distinct)

| Method | Mean pp | Median pp | Improve >5 pp | Worse >5 pp |
|---|---:|---:|---:|---:|
| rl_noise - rl | 3.94 | 1.34 | 29 | 5 |
| ce_noise - ce | 5.60 | 0.05 | 33 | 4 |

## Descriptive correlations (not causal)

Pearson correlation between table-scale noise gain and realized property; cardinality confounds all pooled properties. Report within-cardinality correlations only where variance exists.

| Cardinality | Property | RL gain r | CE gain r |
|---|---|---:|---:|
| all | associativity | 0.073 | 0.123 |
| all | idempotence | -0.063 | -0.012 |
| all | commutative | 0.010 | -0.102 |
| all | output_entropy | -0.230 | -0.323 |
| 2 | associativity | -0.204 | -0.183 |
| 2 | idempotence | -0.510 | -0.484 |
| 2 | commutative | 0.336 | 0.268 |
| 2 | output_entropy | 0.113 | 0.123 |
| 3 | associativity | -0.443 | -0.595 |
| 3 | idempotence | -0.344 | -0.462 |
| 3 | commutative | -0.140 | -0.517 |
| 3 | output_entropy | 0.255 | 0.429 |
| 4 | associativity | 0.176 | -0.047 |
| 4 | idempotence | -0.043 | 0.281 |
| 4 | commutative | -0.097 | -0.079 |
| 4 | output_entropy | 0.245 | -0.049 |
| 8 | associativity | -0.145 | 0.499 |
| 8 | idempotence | 0.300 | 0.111 |
| 8 | commutative | 0.269 | 0.428 |
| 8 | output_entropy | -0.212 | -0.421 |
| 16 | associativity | 0.321 | 0.560 |
| 16 | idempotence | 0.098 | 0.504 |
| 16 | commutative | 0.271 | 0.247 |
| 16 | output_entropy | -0.504 | -0.446 |
| 32 | associativity | 0.118 | -0.152 |
| 32 | idempotence | 0.160 | -0.363 |
| 32 | commutative | -0.231 | -0.041 |
| 32 | output_entropy | -0.029 | 0.173 |

## High-cardinality width follow-up

| Bank | Tables | Native RL | Native noise RL | Native CE | Native noise CE | OOD RL | OOD noise RL | OOD CE | OOD noise CE | OOD majority |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C=8, H=16 | 4 | 19.0 | 20.1 | 17.6 | 16.3 | 15.4 | 17.5 | 13.0 | 13.8 | 25.8 |
| C=8, H=32 | 4 | 19.1 | 19.2 | 35.1 | 23.8 | 13.5 | 13.8 | 11.8 | 15.5 | 25.8 |
| C=8, H=64 | 4 | 22.6 | 24.9 | 84.2 | 78.9 | 15.3 | 16.3 | 14.1 | 12.7 | 25.8 |
| C=16, H=16 | 4 | 9.0 | 9.3 | 8.2 | 7.4 | 7.4 | 7.9 | 6.5 | 7.0 | 14.8 |
| C=16, H=32 | 4 | 7.9 | 8.6 | 8.5 | 7.8 | 9.4 | 8.8 | 6.7 | 7.0 | 14.8 |
| C=16, H=64 | 4 | 8.6 | 9.2 | 9.4 | 8.2 | 8.3 | 9.5 | 6.7 | 6.4 | 14.8 |
| C=32, H=16 | 4 | 4.9 | 5.0 | 3.3 | 3.3 | 3.8 | 5.4 | 3.3 | 3.4 | 10.9 |
| C=32, H=32 | 4 | 4.6 | 4.3 | 3.3 | 3.3 | 5.7 | 6.4 | 3.3 | 3.3 | 10.9 |
| C=32, H=64 | 4 | 3.7 | 4.2 | 3.3 | 3.3 | 4.5 | 5.1 | 3.3 | 3.3 | 10.9 |

The JSON aggregate contains complete table values, properties, width, seed-averaged metrics at every evaluated size, parameter counts and estimated main recurrent matrix FLOPs. FLOPs omit pointwise nonlinearities, sampling, readout and data generation; measured node-ticks are retained in raw records.
