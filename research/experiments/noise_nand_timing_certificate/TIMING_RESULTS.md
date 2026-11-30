# Frozen NAND timing sweep results

All 160 panels (32 policies x 5 banks) completed. No retraining. All source manifests, archived checkpoint hashes, snapshots and paired operand hashes validated. Each case scored at every tick up to 8(depth+1). "Persistent" means no later error in this **finite observed window**, not forever. Median times conditioned on outputs that are correct at window end; never-correct failures are separately counted. Model-level denominators are independent training seeds, not operand pairs. 593 parameters is the historical single-logit width16 panel; 22/58 are categorical-output width2/4.

## Whole-battery model-level success

Both every designated output and every internal NAND node on each of five banks must be correct at the stated horizon.

| Parameters | Method | Registered 2(D+1) | Extended 8(D+1) | Seeds |
|---:|---|---:|---:|---:|
| 22 | ce | 0 | 1 | 3 |
| 22 | ce_noise | 3 | 3 | 3 |
| 22 | fixed | 0 | 1 | 3 |
| 22 | noise30 | 3 | 3 | 3 |
| 58 | ce | 0 | 0 | 3 |
| 58 | ce_noise | 2 | 2 | 3 |
| 58 | fixed | 0 | 0 | 3 |
| 58 | noise30 | 2 | 2 | 3 |
| 593 | fixed | 0 | 0 | 4 |
| 593 | noise30 | 3 | 4 | 4 |

## Per-bank timing and gate-error audit

Gate-exact counts score every internal NAND gate, even unused intermediate gates. Final errors sum over all gates and operand/model pairs. Ticks/D are normalized by D+1. "Later wrong" includes a transient lucky correct output before information arrives; it does not establish that a settled execution became wrong.

| Bank | Params | Method | D | Registered correct | Final correct | Persistently correct median tick | Median ticks/(D+1) | Ever correct then wrong | Registered all gates | Final all gates | Final wrong gates |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adder-1024-prefix | 22 | ce | 44 | 0/24 | 8/24 | 99.5 | 2.21 | 1/24 | 0/24 | 8/24 | 169542 |
| adder-1024-prefix | 22 | ce_noise | 44 | 24/24 | 24/24 | 36.5 | 0.81 | 0/24 | 24/24 | 24/24 | 0 |
| adder-1024-prefix | 22 | fixed | 44 | 2/24 | 8/24 | 97.0 | 2.16 | 0/24 | 2/24 | 8/24 | 150892 |
| adder-1024-prefix | 22 | noise30 | 44 | 24/24 | 24/24 | 43.0 | 0.96 | 0/24 | 24/24 | 24/24 | 0 |
| adder-1024-prefix | 58 | ce | 44 | 0/24 | 0/24 | — | — | 0/24 | 0/24 | 0/24 | 540917 |
| adder-1024-prefix | 58 | ce_noise | 44 | 16/24 | 16/24 | 39.0 | 0.87 | 1/24 | 16/24 | 16/24 | 340708 |
| adder-1024-prefix | 58 | fixed | 44 | 0/24 | 0/24 | — | — | 0/24 | 0/24 | 0/24 | 433279 |
| adder-1024-prefix | 58 | noise30 | 44 | 16/24 | 16/24 | 33.0 | 0.73 | 1/24 | 16/24 | 16/24 | 250681 |
| adder-1024-prefix | 593 | fixed | 44 | 0/32 | 0/32 | — | — | 0/32 | 0/32 | 0/32 | 241485 |
| adder-1024-prefix | 593 | noise30 | 44 | 27/32 | 32/32 | 42.0 | 0.93 | 2/32 | 27/32 | 32/32 | 0 |
| adder-64-prefix | 22 | ce | 28 | 1/48 | 16/48 | 62.0 | 2.14 | 2/48 | 1/48 | 16/48 | 14123 |
| adder-64-prefix | 22 | ce_noise | 28 | 48/48 | 48/48 | 23.0 | 0.79 | 0/48 | 48/48 | 48/48 | 0 |
| adder-64-prefix | 22 | fixed | 28 | 4/48 | 16/48 | 60.5 | 2.09 | 0/48 | 4/48 | 16/48 | 14537 |
| adder-64-prefix | 22 | noise30 | 28 | 48/48 | 48/48 | 27.0 | 0.93 | 0/48 | 48/48 | 48/48 | 0 |
| adder-64-prefix | 58 | ce | 28 | 0/48 | 0/48 | — | — | 0/48 | 0/48 | 0/48 | 36641 |
| adder-64-prefix | 58 | ce_noise | 28 | 32/48 | 32/48 | 24.0 | 0.83 | 2/48 | 32/48 | 32/48 | 26239 |
| adder-64-prefix | 58 | fixed | 28 | 0/48 | 0/48 | — | — | 0/48 | 0/48 | 0/48 | 35588 |
| adder-64-prefix | 58 | noise30 | 28 | 32/48 | 32/48 | 23.0 | 0.79 | 2/48 | 32/48 | 32/48 | 19125 |
| adder-64-prefix | 593 | fixed | 28 | 0/64 | 0/64 | — | — | 0/64 | 0/64 | 0/64 | 24806 |
| adder-64-prefix | 593 | noise30 | 28 | 64/64 | 64/64 | 26.0 | 0.90 | 3/64 | 64/64 | 64/64 | 0 |
| adder-64-ripple | 22 | ce | 259 | 12/48 | 16/48 | 273.5 | 1.05 | 0/48 | 12/48 | 16/48 | 9110 |
| adder-64-ripple | 22 | ce_noise | 259 | 48/48 | 48/48 | 111.5 | 0.43 | 17/48 | 48/48 | 48/48 | 0 |
| adder-64-ripple | 22 | fixed | 259 | 12/48 | 16/48 | 271.5 | 1.04 | 0/48 | 12/48 | 16/48 | 8585 |
| adder-64-ripple | 22 | noise30 | 259 | 48/48 | 48/48 | 28.0 | 0.11 | 5/48 | 48/48 | 48/48 | 0 |
| adder-64-ripple | 58 | ce | 259 | 0/48 | 0/48 | — | — | 0/48 | 0/48 | 0/48 | 14503 |
| adder-64-ripple | 58 | ce_noise | 259 | 32/48 | 32/48 | 30.5 | 0.12 | 13/48 | 32/48 | 32/48 | 8767 |
| adder-64-ripple | 58 | fixed | 259 | 0/48 | 0/48 | — | — | 0/48 | 0/48 | 0/48 | 14437 |
| adder-64-ripple | 58 | noise30 | 259 | 32/48 | 32/48 | 24.5 | 0.09 | 3/48 | 32/48 | 32/48 | 5703 |
| adder-64-ripple | 593 | fixed | 259 | 0/64 | 0/64 | — | — | 0/64 | 0/64 | 0/64 | 16108 |
| adder-64-ripple | 593 | noise30 | 259 | 64/64 | 64/64 | 29.0 | 0.11 | 22/64 | 64/64 | 64/64 | 0 |
| dag-10000 | 22 | ce | 20 | 2/12 | 4/12 | 44.0 | 2.10 | 1/12 | 2/12 | 4/12 | 13583 |
| dag-10000 | 22 | ce_noise | 20 | 12/12 | 12/12 | 20.0 | 0.95 | 0/12 | 12/12 | 12/12 | 0 |
| dag-10000 | 22 | fixed | 20 | 3/12 | 5/12 | 24.0 | 1.14 | 0/12 | 3/12 | 5/12 | 15342 |
| dag-10000 | 22 | noise30 | 20 | 12/12 | 12/12 | 20.0 | 0.95 | 0/12 | 12/12 | 12/12 | 0 |
| dag-10000 | 58 | ce | 20 | 0/12 | 0/12 | — | — | 0/12 | 0/12 | 0/12 | 32677 |
| dag-10000 | 58 | ce_noise | 20 | 8/12 | 8/12 | 22.5 | 1.07 | 0/12 | 8/12 | 8/12 | 20176 |
| dag-10000 | 58 | fixed | 20 | 0/12 | 2/12 | 132.0 | 6.29 | 0/12 | 0/12 | 2/12 | 26472 |
| dag-10000 | 58 | noise30 | 20 | 8/12 | 8/12 | 20.0 | 0.95 | 0/12 | 8/12 | 8/12 | 17451 |
| dag-10000 | 593 | fixed | 20 | 5/16 | 5/16 | 21.0 | 1.00 | 0/16 | 5/16 | 5/16 | 16544 |
| dag-10000 | 593 | noise30 | 20 | 14/16 | 16/16 | 21.0 | 1.00 | 0/16 | 14/16 | 16/16 | 0 |
| multiplier-8 | 22 | ce | 70 | 16/48 | 16/48 | 102.5 | 1.44 | 7/48 | 16/48 | 16/48 | 7525 |
| multiplier-8 | 22 | ce_noise | 70 | 48/48 | 48/48 | 41.5 | 0.58 | 21/48 | 48/48 | 48/48 | 0 |
| multiplier-8 | 22 | fixed | 70 | 16/48 | 16/48 | 99.5 | 1.40 | 6/48 | 16/48 | 16/48 | 7308 |
| multiplier-8 | 22 | noise30 | 70 | 48/48 | 48/48 | 44.0 | 0.62 | 23/48 | 48/48 | 48/48 | 0 |
| multiplier-8 | 58 | ce | 70 | 0/48 | 0/48 | — | — | 0/48 | 0/48 | 0/48 | 14699 |
| multiplier-8 | 58 | ce_noise | 70 | 32/48 | 32/48 | 42.5 | 0.60 | 9/48 | 32/48 | 32/48 | 12127 |
| multiplier-8 | 58 | fixed | 70 | 0/48 | 0/48 | — | — | 0/48 | 0/48 | 0/48 | 13984 |
| multiplier-8 | 58 | noise30 | 70 | 32/48 | 32/48 | 41.0 | 0.58 | 10/48 | 32/48 | 32/48 | 7974 |
| multiplier-8 | 593 | fixed | 70 | 0/64 | 0/64 | — | — | 0/64 | 0/64 | 0/64 | 15442 |
| multiplier-8 | 593 | noise30 | 70 | 64/64 | 64/64 | 43.0 | 0.61 | 19/64 | 64/64 | 64/64 | 0 |

## Paired 64-bit inputs by carry complexity

Same 16 operands in both adder structures: 8 IID random, 8 with actual least-significant carry-chain lengths 40,48,56,64. All-ones + one is first forced chain. Results split by input family.

| Topology | Params | Method | Operand bank | Correct at registered | Correct at extended | Median persistent tick (success only) |
|---|---:|---|---|---:|---:|---:|
| adder-64-prefix | 22 | ce | random | 1/24 | 8/24 | 61.5 |
| adder-64-prefix | 22 | ce | carry | 0/24 | 8/24 | 62.0 |
| adder-64-prefix | 22 | ce_noise | random | 24/24 | 24/24 | 23.0 |
| adder-64-prefix | 22 | ce_noise | carry | 24/24 | 24/24 | 27.0 |
| adder-64-prefix | 22 | fixed | random | 4/24 | 8/24 | 58.5 |
| adder-64-prefix | 22 | fixed | carry | 0/24 | 8/24 | 61.0 |
| adder-64-prefix | 22 | noise30 | random | 24/24 | 24/24 | 24.0 |
| adder-64-prefix | 22 | noise30 | carry | 24/24 | 24/24 | 28.0 |
| adder-64-prefix | 58 | ce | random | 0/24 | 0/24 | — |
| adder-64-prefix | 58 | ce | carry | 0/24 | 0/24 | — |
| adder-64-prefix | 58 | ce_noise | random | 16/24 | 16/24 | 23.5 |
| adder-64-prefix | 58 | ce_noise | carry | 16/24 | 16/24 | 26.5 |
| adder-64-prefix | 58 | fixed | random | 0/24 | 0/24 | — |
| adder-64-prefix | 58 | fixed | carry | 0/24 | 0/24 | — |
| adder-64-prefix | 58 | noise30 | random | 16/24 | 16/24 | 23.0 |
| adder-64-prefix | 58 | noise30 | carry | 16/24 | 16/24 | 23.0 |
| adder-64-prefix | 593 | fixed | random | 0/32 | 0/32 | — |
| adder-64-prefix | 593 | fixed | carry | 0/32 | 0/32 | — |
| adder-64-prefix | 593 | noise30 | random | 32/32 | 32/32 | 24.0 |
| adder-64-prefix | 593 | noise30 | carry | 32/32 | 32/32 | 26.0 |
| adder-64-ripple | 22 | ce | random | 8/24 | 8/24 | 62.0 |
| adder-64-ripple | 22 | ce | carry | 4/24 | 8/24 | 525.0 |
| adder-64-ripple | 22 | ce_noise | random | 24/24 | 24/24 | 28.0 |
| adder-64-ripple | 22 | ce_noise | carry | 24/24 | 24/24 | 211.5 |
| adder-64-ripple | 22 | fixed | random | 8/24 | 8/24 | 61.0 |
| adder-64-ripple | 22 | fixed | carry | 4/24 | 8/24 | 522.0 |
| adder-64-ripple | 22 | noise30 | random | 24/24 | 24/24 | 28.5 |
| adder-64-ripple | 22 | noise30 | carry | 24/24 | 24/24 | 25.5 |
| adder-64-ripple | 58 | ce | random | 0/24 | 0/24 | — |
| adder-64-ripple | 58 | ce | carry | 0/24 | 0/24 | — |
| adder-64-ripple | 58 | ce_noise | random | 16/24 | 16/24 | 30.5 |
| adder-64-ripple | 58 | ce_noise | carry | 16/24 | 16/24 | 97.0 |
| adder-64-ripple | 58 | fixed | random | 0/24 | 0/24 | — |
| adder-64-ripple | 58 | fixed | carry | 0/24 | 0/24 | — |
| adder-64-ripple | 58 | noise30 | random | 16/24 | 16/24 | 29.0 |
| adder-64-ripple | 58 | noise30 | carry | 16/24 | 16/24 | 20.0 |
| adder-64-ripple | 593 | fixed | random | 0/32 | 0/32 | — |
| adder-64-ripple | 593 | fixed | carry | 0/32 | 0/32 | — |
| adder-64-ripple | 593 | noise30 | random | 32/32 | 32/32 | 33.0 |
| adder-64-ripple | 593 | noise30 | carry | 32/32 | 32/32 | 23.0 |

The earlier 4,111 wrong bits on 1,024-bit prefix addition was pooled over 8 input pairs × 1,025 outputs including the carry, so denominator 8,200. This experiment is a new common bank, not a retrospective replacement for those results.

## Exact residual gate identities and independent count verification

The targeted residual reconstruction reran only failed operand chunks to the original final tick, without scoring intermediate ticks. For every one of 160 records, exact residual node IDs and output positions are in `residuals.tar.gz`; every list length agrees with original stored counts, and every re-executed failing chunk matched the full per-depth residual histogram. The archive contains the original remote SHA-256 manifest, independently verified locally. Extract it with `tar -xzf residuals.tar.gz` if individual JSON files are needed. Node IDs are graph-builder indices in the bank's deterministic topology. No original scores were changed.

Jobs 2981920 (timing, 33 s) and 2981983 (residual reconstruction, 20 s), both completed on def-zhijing compute nodes with exit 0. Initial residual submission rejected ten-minute wall-time as below partition's minimum; resubmitted with 15 minutes (no job launched for the rejected request).
