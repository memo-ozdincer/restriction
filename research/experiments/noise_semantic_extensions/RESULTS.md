# Minimax and set fixed-point semantic transfer

Each cell aggregates three frozen policies on the same bank; therefore counts are policy/instance pairs, not independent instances. Inputs contain the complete computation graph and terminal leaf values. No retraining.

| Domain | Size | Ordinary exact outputs | Noise exact outputs | Ordinary exact all | Noise exact all | Ordinary optimal moves | Noise optimal moves |
|---|---:|---:|---:|---:|---:|---:|---:|
| qbf | 8 | 23/24 | 24/24 | 23/24 | 24/24 | — | — |
| qbf | 12 | 17/24 | 18/24 | 17/24 | 18/24 | — | — |
| qbf | 16 | 5/12 | 12/12 | 5/12 | 12/12 | — | — |
| arity-direct | 3 | 17/96 | 23/96 | 17/96 | 23/96 | — | — |
| arity-fold | 3 | 80/96 | 94/96 | 80/96 | 94/96 | — | — |
| arity-direct | 4 | 20/96 | 11/96 | 20/96 | 11/96 | — | — |
| arity-fold | 4 | 88/96 | 93/96 | 88/96 | 93/96 | — | — |
| arity-direct | 8 | 28/96 | 0/96 | 28/96 | 0/96 | — | — |
| arity-fold | 8 | 96/96 | 96/96 | 96/96 | 96/96 | — | — |
| ttt | 0 | 334/537 | 397/537 | 23/96 | 41/96 | 57/96 | 71/96 |
| connect3 | 0 | 182/345 | 321/345 | 10/96 | 76/96 | 48/96 | 88/96 |
| flow | 8 | 322/384 | 383/384 | 23/48 | 47/48 | — | — |
| flow | 32 | 1233/1536 | 1520/1536 | 7/48 | 40/48 | — | — |
| flow | 128 | 5139/6144 | 6126/6144 | 9/48 | 43/48 | — | — |

## Matched logical formulas and fixed horizon closures

| Domain | Size | Ordinary exact all | Noise exact all | Ordinary stable predictions | Noise stable predictions |
|---|---:|---:|---:|---:|---:|
| flow | 8 | 6/48 | 38/48 | 40/48 | 45/48 |
| flow | 32 | 1/48 | 44/48 | 48/48 | 48/48 |
| flow | 64 | 0/48 | 43/48 | 47/48 | 47/48 |
| qbf | 8 | 48/48 | 48/48 | — | — |
| qbf | 12 | 40/48 | 48/48 | — | — |
| qbf | 16 | 24/48 | 48/48 | — | — |

The matched QBF bank uses identical quantifier prefix, number of satisfying assignments and equality-constraint types within each true/false pair; the changed dependency is semantic. At 16 variables the three noise policies solve all 16 formulas each. This is evaluating an exponentially expanded truth-value computation tree, not solving compact QBF syntax efficiently.
Game tests merge identical positions and read out each legal child value. Optimal moves selected from greedy predicted values; all positions have at least two distinct true move values. Direct variable arity is a clear negative result: the 8-way noise policies got zero correct, whereas both arms succeed when the same operation is encoded as binary folds.
Fixed-horizon dataflow uses n rounds without oracle stopping time; final and penultimate vectors must both be correct. Prediction stability alone is insufficient: ordinary policies can converge to an incorrect fixed point. The separate frozen NAND relational closure circuit evaluates a fully supplied Floyd-Warshall computation (see frozen scale study).
