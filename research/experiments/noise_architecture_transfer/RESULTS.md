# Stronger architectures, discrete state alternatives, and hidden noise
240 endpoints complete; six paired fresh seeds for each of five cells, two tasks and four objectives. All paired task/bank hashes, within-cell checkpoint forks, proposal counts and node-tick budgets verified. No intermediate supervision. Observed effects are limited to these supplied graph processors, not replication of published algorithmic reasoning networks.
## NAND: end-to-end 3000-update training

Greedy percentages. Native qualification = expected ≥99% at full depth3. Entire graph exact scores all internal gates (not just designated root) on random DAG bank. Extended horizon = 4(D+1).

| Cell | Objective | Params | Native-qualified | Native | Irregular256 | Extended irregular256 | Whole DAG exact | Perfect irregular and DAG models |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| tanh | fixed | 610 | 5/6 | 92.84 | 73.96 | 74.74 | 20.90 | 0/6 |
| tanh | noise30 | 610 | 5/6 | 92.84 | 91.15 | 91.15 | 83.33 | 5/6 |
| tanh | ce | 610 | 6/6 | 100.00 | 79.43 | 84.11 | 27.83 | 0/6 |
| tanh | ce_noise | 610 | 6/6 | 100.00 | 100.00 | 100.00 | 98.01 | 5/6 |
| sign | fixed | 610 | 6/6 | 100.00 | 91.67 | 91.67 | 60.74 | 2/6 |
| sign | noise30 | 610 | 6/6 | 100.00 | 91.41 | 91.41 | 62.76 | 2/6 |
| sign | ce | 610 | 6/6 | 100.00 | 80.73 | 79.95 | 24.93 | 1/6 |
| sign | ce_noise | 610 | 6/6 | 100.00 | 96.35 | 96.35 | 82.29 | 4/6 |
| gru | fixed | 614 | 6/6 | 100.00 | 85.16 | 88.54 | 41.11 | 0/6 |
| gru | noise30 | 614 | 6/6 | 100.00 | 100.00 | 100.00 | 100.00 | 6/6 |
| gru | ce | 614 | 6/6 | 100.00 | 86.20 | 89.58 | 39.49 | 0/6 |
| gru | ce_noise | 614 | 6/6 | 100.00 | 100.00 | 100.00 | 100.00 | 6/6 |
| lstm | fixed | 520 | 6/6 | 100.00 | 68.49 | 68.23 | 0.10 | 0/6 |
| lstm | noise30 | 520 | 6/6 | 100.00 | 90.36 | 90.36 | 67.12 | 2/6 |
| lstm | ce | 520 | 6/6 | 100.00 | 65.36 | 69.27 | 1.76 | 0/6 |
| lstm | ce_noise | 520 | 6/6 | 100.00 | 77.86 | 76.56 | 50.29 | 3/6 |
| stateless | fixed | 626 | 5/6 | 94.53 | 91.15 | 91.15 | 83.33 | 5/6 |
| stateless | noise30 | 626 | 6/6 | 100.00 | 90.10 | 90.10 | 83.33 | 5/6 |
| stateless | ce | 626 | 6/6 | 100.00 | 100.00 | 100.00 | 99.06 | 5/6 |
| stateless | ce_noise | 626 | 6/6 | 100.00 | 100.00 | 100.00 | 100.00 | 6/6 |

## Mixed MIN/RPS

Initial homogeneous-only endpoint recorded at update3000. All arms then trained on 50% shallow mixed prompts to 4200. Qualification requires both primitive tables perfect and both homogeneous depth3 worst-class ≥99%, not a filter on primary scores. Deep balanced targets and matched counterfactual operator flips use exact prior mixed banks.

| Cell | Objective | Params | Native-qualified | Initial mixed d2 | Final mixed d2 | Deep mixed d8 | Irregular256 | Whole DAG exact | Deep flip both |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| tanh | fixed | 659 | 6/6 | 86.01 | 100.00 | 61.88 | 47.88 | 3.06 | 23.57 |
| tanh | noise30 | 659 | 6/6 | 95.27 | 100.00 | 87.34 | 91.15 | 56.64 | 72.01 |
| tanh | ce | 659 | 6/6 | 90.74 | 100.00 | 60.90 | 48.76 | 2.60 | 50.26 |
| tanh | ce_noise | 659 | 6/6 | 99.31 | 100.00 | 90.59 | 92.51 | 79.49 | 90.10 |
| sign | fixed | 659 | 3/6 | 87.86 | 98.90 | 57.03 | 59.31 | 5.60 | 25.26 |
| sign | noise30 | 659 | 5/6 | 91.50 | 100.00 | 77.86 | 66.99 | 35.32 | 58.85 |
| sign | ce | 659 | 4/6 | 95.13 | 100.00 | 69.63 | 68.85 | 41.93 | 51.95 |
| sign | ce_noise | 659 | 6/6 | 96.30 | 100.00 | 86.78 | 86.88 | 79.56 | 81.25 |
| gru | fixed | 678 | 6/6 | 95.27 | 100.00 | 74.61 | 65.92 | 7.71 | 76.30 |
| gru | noise30 | 678 | 6/6 | 98.63 | 100.00 | 94.40 | 97.04 | 85.61 | 96.22 |
| gru | ce | 678 | 6/6 | 94.10 | 100.00 | 61.65 | 66.05 | 9.99 | 56.51 |
| gru | ce_noise | 678 | 6/6 | 99.86 | 100.00 | 99.93 | 99.64 | 97.30 | 100.00 |
| lstm | fixed | 584 | 6/6 | 92.28 | 100.00 | 43.88 | 60.38 | 11.39 | 14.06 |
| lstm | noise30 | 584 | 6/6 | 98.94 | 100.00 | 73.27 | 85.97 | 68.46 | 52.08 |
| lstm | ce | 584 | 6/6 | 97.60 | 100.00 | 42.19 | 51.40 | 1.79 | 10.55 |
| lstm | ce_noise | 584 | 6/6 | 98.83 | 100.00 | 80.18 | 82.52 | 63.77 | 64.97 |
| stateless | fixed | 675 | 3/6 | 75.17 | 77.37 | 56.51 | 50.94 | 22.98 | 29.69 |
| stateless | noise30 | 675 | 3/6 | 76.68 | 79.29 | 69.47 | 64.62 | 36.23 | 37.24 |
| stateless | ce | 675 | 6/6 | 98.29 | 100.00 | 99.12 | 91.73 | 83.20 | 98.57 |
| stateless | ce_noise | 675 | 6/6 | 97.81 | 100.00 | 100.00 | 99.97 | 99.09 | 99.87 |

## Paired noise gains and joint-native-qualified diagnostics

Primary = greedy irregular256 (NAND) or balanced mixed depth8 (MIN/RPS). Joint qualification after training is descriptive, not causal. Gains are in percentage points.

| Domain | Cell | Objective | Mean paired gain | Seed-wise positive | Joint-qualified pairs | Joint-qualified gain |
|---|---|---|---:|---:|---:|---:|
| nand | tanh | fixed | +17.19 | 5/6 | 5/6 | +20.62 |
| nand | tanh | ce | +20.57 | 6/6 | 6/6 | +20.57 |
| nand | sign | fixed | -0.26 | 1/6 | 6/6 | -0.26 |
| nand | sign | ce | +15.62 | 5/6 | 6/6 | +15.62 |
| nand | gru | fixed | +14.84 | 5/6 | 6/6 | +14.84 |
| nand | gru | ce | +13.80 | 5/6 | 6/6 | +13.80 |
| nand | lstm | fixed | +21.88 | 6/6 | 6/6 | +21.88 |
| nand | lstm | ce | +12.50 | 4/6 | 6/6 | +12.50 |
| nand | stateless | fixed | -1.04 | 0/6 | 5/6 | +0.00 |
| nand | stateless | ce | +0.00 | 0/6 | 6/6 | +0.00 |
| mixed_min_rps | tanh | fixed | +25.46 | 6/6 | 6/6 | +25.46 |
| mixed_min_rps | tanh | ce | +29.69 | 6/6 | 6/6 | +29.69 |
| mixed_min_rps | sign | fixed | +20.83 | 6/6 | 2/6 | +14.26 |
| mixed_min_rps | sign | ce | +17.15 | 5/6 | 4/6 | +1.07 |
| mixed_min_rps | gru | fixed | +19.79 | 6/6 | 6/6 | +19.79 |
| mixed_min_rps | gru | ce | +38.28 | 6/6 | 6/6 | +38.28 |
| mixed_min_rps | lstm | fixed | +29.39 | 6/6 | 6/6 | +29.39 |
| mixed_min_rps | lstm | ce | +37.99 | 6/6 | 6/6 | +37.99 |
| mixed_min_rps | stateless | fixed | +12.96 | 6/6 | 3/6 | +9.18 |
| mixed_min_rps | stateless | ce | +0.88 | 5/6 | 6/6 | +0.88 |

## Compute

All cells use identical node ticks and proposals per seed. Estimated recurrent matmul FLOPs count the main self/neighbor matrices (forward + 2×backward), not nonlinearities, input/output projections or discrete STE operations. Gated cells have private state/elementwise ops and different initialization widths; estimates cannot equate all actual compute.

| Domain | Cell | Parameters | Estimated matmul GFLOPs | Proposal count |
|---|---|---:|---:|---:|
| nand | tanh | 610 | 79.59 | 576000 |
| nand | sign | 610 | 79.59 | 576000 |
| nand | gru | 614 | 75.55 | 576000 |
| nand | lstm | 520 | 60.93 | 576000 |
| nand | stateless | 626 | 79.59 | 576000 |
| mixed_min_rps | tanh | 659 | 115.58 | 806400 |
| mixed_min_rps | sign | 659 | 115.58 | 806400 |
| mixed_min_rps | gru | 678 | 109.71 | 806400 |
| mixed_min_rps | lstm | 584 | 88.49 | 806400 |
| mixed_min_rps | stateless | 675 | 115.58 | 806400 |

Stateless cell removes all self-state history and uses a second feedforward tanh layer instead. At clean inference each node stabilizes exactly by its depth+1; a bitwise check on randomly initialized weights and both DAG generators matched D+1 to 2(D+1). Thus it isolates compositional representations from recurrent settling.
All individual seed outcomes and parameter weights in results/ (archived if needed). The discrete model is a hard ±1 vector with biased STE and a continuous readout; no symbolic states or oracle labels. LSTM receives noise on communicated h only; c untouched. Cross-cell comparisons are approximately parameter-matched, not exact arithmetic-equivalent; within-cell noise pairs are exact task/compute controls.
