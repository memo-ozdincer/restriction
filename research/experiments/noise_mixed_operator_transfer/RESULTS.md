# Mixed min/RPS shared-operator transfer

All figures are greedy root percentages, except flip banks which count **both answers correct** in matched pairs. Qualification requires every primitive entry and >=99% exact per class on homogeneous depth3 enumeration. Means across paired independent checkpoints, not independent input cases. Fixed native evaluation horizon six ticks, OOD 2(D+1).

The initial training distribution contains only trees whose gates all have the same operator tag. The same recurrent weights are shared between both operators.

## Phase 1: all independently trained endpoints

| Arm | n | qualified | hom0-d3-enum | hom1-d3-enum | mixed-d2-enum | mixed-d3-uniform | mixed-d3-balanced | mixed-d8-uniform | mixed-d8-balanced | mixed-irregular256 | mixed-dag100 | flip-d3 | flip-d8 | flip-dag100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 8 | 6 | 100.00 | 100.00 | 87.42 | 80.44 | 70.21 | 58.01 | 41.19 | 46.26 | 69.73 | 49.51 | 6.35 | 20.21 |
| noise30 | 8 | 6 | 99.98 | 100.00 | 90.38 | 84.08 | 82.62 | 63.45 | 44.58 | 55.54 | 83.11 | 62.01 | 15.62 | 35.55 |
| ce | 8 | 7 | 97.56 | 99.82 | 91.02 | 79.39 | 64.72 | 46.70 | 41.99 | 50.34 | 69.73 | 44.92 | 4.10 | 16.89 |
| ce_noise | 8 | 8 | 99.98 | 100.00 | 95.94 | 91.55 | 86.01 | 70.97 | 51.83 | 63.75 | 88.55 | 78.52 | 29.30 | 54.59 |

## Phase 1: qualified endpoints only (descriptive)

| Arm | n | qualified | hom0-d3-enum | hom1-d3-enum | mixed-d2-enum | mixed-d3-uniform | mixed-d3-balanced | mixed-d8-uniform | mixed-d8-balanced | mixed-irregular256 | mixed-dag100 | flip-d3 | flip-d8 | flip-dag100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 6 | 6 | 100.00 | 100.00 | 90.36 | 82.42 | 71.65 | 53.84 | 42.51 | 48.60 | 71.91 | 53.26 | 6.12 | 23.70 |
| noise30 | 6 | 6 | 100.00 | 100.00 | 93.69 | 86.30 | 83.27 | 68.75 | 48.54 | 61.46 | 86.91 | 68.75 | 20.83 | 44.40 |
| ce | 7 | 7 | 100.00 | 100.00 | 91.09 | 81.47 | 65.15 | 50.45 | 43.83 | 52.90 | 70.68 | 49.00 | 4.58 | 18.30 |
| ce_noise | 8 | 8 | 99.98 | 100.00 | 95.94 | 91.55 | 86.01 | 70.97 | 51.83 | 63.75 | 88.55 | 78.52 | 29.30 | 54.59 |

## Per-seed qualification and composition

| Mode | Seed | min primitive /9 | RPS primitive /9 | min worst-class % | RPS worst-class % | mixed depth2 % | mixed depth8 balanced % | qualified |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ce | 171 | 9 | 9 | 100.00 | 100.00 | 90.74 | 29.69 | True |
| ce | 172 | 9 | 9 | 100.00 | 100.00 | 92.59 | 46.09 | True |
| ce | 173 | 9 | 9 | 100.00 | 100.00 | 86.01 | 40.04 | True |
| ce | 174 | 9 | 9 | 100.00 | 100.00 | 90.12 | 42.19 | True |
| ce | 175 | 9 | 9 | 100.00 | 100.00 | 91.77 | 57.62 | True |
| ce | 176 | 9 | 9 | 100.00 | 100.00 | 90.12 | 59.57 | True |
| ce | 177 | 9 | 9 | 100.00 | 100.00 | 96.30 | 31.64 | True |
| ce | 178 | 9 | 9 | 79.70 | 95.79 | 90.53 | 29.10 | False |
| ce_noise | 171 | 9 | 9 | 100.00 | 100.00 | 96.71 | 42.19 | True |
| ce_noise | 172 | 9 | 9 | 100.00 | 100.00 | 95.06 | 60.74 | True |
| ce_noise | 173 | 9 | 9 | 99.81 | 100.00 | 85.60 | 35.55 | True |
| ce_noise | 174 | 9 | 9 | 100.00 | 100.00 | 97.53 | 53.32 | True |
| ce_noise | 175 | 9 | 9 | 100.00 | 100.00 | 98.35 | 40.62 | True |
| ce_noise | 176 | 9 | 9 | 100.00 | 100.00 | 100.00 | 64.45 | True |
| ce_noise | 177 | 9 | 9 | 100.00 | 100.00 | 97.53 | 57.81 | True |
| ce_noise | 178 | 9 | 9 | 100.00 | 100.00 | 96.71 | 59.96 | True |
| fixed | 171 | 9 | 9 | 100.00 | 100.00 | 82.92 | 30.47 | True |
| fixed | 172 | 9 | 9 | 100.00 | 100.00 | 93.00 | 39.45 | True |
| fixed | 173 | 9 | 9 | 100.00 | 99.95 | 72.84 | 36.33 | True |
| fixed | 174 | 9 | 9 | 100.00 | 100.00 | 95.47 | 61.91 | True |
| fixed | 175 | 7 | 9 | 100.00 | 100.00 | 68.72 | 37.70 | False |
| fixed | 176 | 9 | 9 | 100.00 | 100.00 | 99.18 | 33.98 | True |
| fixed | 177 | 9 | 9 | 100.00 | 100.00 | 98.77 | 52.93 | True |
| fixed | 178 | 9 | 9 | 0.00 | 100.00 | 88.48 | 36.72 | False |
| noise30 | 171 | 9 | 9 | 95.29 | 100.00 | 93.42 | 30.47 | False |
| noise30 | 172 | 9 | 9 | 100.00 | 100.00 | 90.95 | 66.60 | True |
| noise30 | 173 | 9 | 9 | 100.00 | 100.00 | 81.89 | 36.72 | True |
| noise30 | 174 | 9 | 9 | 100.00 | 100.00 | 92.59 | 47.85 | True |
| noise30 | 175 | 7 | 9 | 100.00 | 100.00 | 67.49 | 34.96 | False |
| noise30 | 176 | 9 | 9 | 100.00 | 100.00 | 99.18 | 37.50 | True |
| noise30 | 177 | 9 | 9 | 100.00 | 100.00 | 97.53 | 49.61 | True |
| noise30 | 178 | 9 | 9 | 100.00 | 100.00 | 100.00 | 52.93 | True |

Phase-2 trigger fired: True.

## Phase 2: matched extra training

| Arm | n | qualified | hom0-d3-enum | hom1-d3-enum | mixed-d2-enum | mixed-d3-uniform | mixed-d3-balanced | mixed-d8-uniform | mixed-d8-balanced | mixed-irregular256 | mixed-dag100 | flip-d3 | flip-d8 | flip-dag100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed/hom | 8 | 4 | 98.32 | 99.93 | 88.81 | 82.08 | 72.49 | 59.13 | 39.77 | 43.43 | 70.97 | 53.61 | 6.05 | 19.34 |
| fixed/mixed | 8 | 6 | 99.98 | 100.00 | 96.76 | 97.83 | 98.80 | 71.68 | 55.54 | 51.66 | 73.27 | 95.51 | 21.00 | 31.45 |
| noise30/hom | 8 | 7 | 100.00 | 100.00 | 90.43 | 85.38 | 83.67 | 60.25 | 43.77 | 56.01 | 83.50 | 64.84 | 12.60 | 35.16 |
| noise30/mixed | 8 | 6 | 99.97 | 100.00 | 98.66 | 99.07 | 99.49 | 82.45 | 74.68 | 74.76 | 91.97 | 97.36 | 54.98 | 66.70 |
| ce/hom | 8 | 8 | 100.00 | 100.00 | 91.67 | 82.81 | 66.33 | 47.71 | 45.21 | 51.56 | 69.95 | 52.64 | 4.20 | 18.65 |
| ce/mixed | 8 | 8 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 83.45 | 71.68 | 56.15 | 65.45 | 100.00 | 44.24 | 35.16 |
| ce_noise/hom | 8 | 8 | 100.00 | 100.00 | 95.73 | 91.41 | 86.33 | 72.39 | 50.93 | 64.16 | 87.94 | 77.73 | 34.67 | 57.13 |
| ce_noise/mixed | 8 | 8 | 100.00 | 100.00 | 100.00 | 99.90 | 99.98 | 88.53 | 92.04 | 92.92 | 97.09 | 99.90 | 85.35 | 88.57 |

## Phase 2: phase-1-qualified checkpoints only

| Arm | n | qualified | hom0-d3-enum | hom1-d3-enum | mixed-d2-enum | mixed-d3-uniform | mixed-d3-balanced | mixed-d8-uniform | mixed-d8-balanced | mixed-irregular256 | mixed-dag100 | flip-d3 | flip-d8 | flip-dag100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed/hom | 6 | 4 | 97.76 | 99.91 | 91.53 | 84.67 | 73.44 | 57.00 | 40.85 | 44.11 | 71.97 | 60.29 | 7.94 | 20.70 |
| fixed/mixed | 6 | 5 | 99.97 | 100.00 | 100.00 | 99.54 | 99.64 | 72.23 | 56.71 | 48.14 | 71.52 | 97.79 | 24.61 | 27.34 |
| noise30/hom | 6 | 6 | 100.00 | 100.00 | 93.62 | 87.76 | 84.77 | 64.06 | 47.36 | 62.73 | 86.78 | 72.27 | 16.80 | 42.71 |
| noise30/mixed | 6 | 5 | 99.98 | 100.00 | 98.22 | 99.74 | 99.80 | 91.89 | 87.96 | 86.43 | 95.15 | 99.09 | 73.31 | 80.73 |
| ce/hom | 7 | 7 | 100.00 | 100.00 | 91.06 | 81.89 | 66.27 | 49.41 | 45.06 | 51.65 | 68.95 | 50.78 | 4.69 | 17.97 |
| ce/mixed | 7 | 7 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 81.95 | 69.78 | 56.03 | 63.06 | 100.00 | 38.73 | 33.71 |
| ce_noise/hom | 8 | 8 | 100.00 | 100.00 | 95.73 | 91.41 | 86.33 | 72.39 | 50.93 | 64.16 | 87.94 | 77.73 | 34.67 | 57.13 |
| ce_noise/mixed | 8 | 8 | 100.00 | 100.00 | 100.00 | 99.90 | 99.98 | 88.53 | 92.04 | 92.92 | 97.09 | 99.90 | 85.35 | 88.57 |

## Paired effect of mixed exposure (percentage points: mixed − homogeneous)

| Mode | hom0-d3-enum | hom1-d3-enum | mixed-d2-enum | mixed-d3-uniform | mixed-d3-balanced | mixed-d8-uniform | mixed-d8-balanced | mixed-irregular256 | mixed-dag100 | flip-d3 | flip-d8 | flip-dag100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | +1.66 | +0.07 | +7.95 | +15.75 | +26.32 | +12.55 | +15.77 | +8.23 | +2.29 | +41.89 | +14.94 | +12.11 |
| noise30 | -0.03 | +0.00 | +8.23 | +13.70 | +15.82 | +22.19 | +30.91 | +18.75 | +8.47 | +32.52 | +42.38 | +31.54 |
| ce | +0.00 | +0.00 | +8.33 | +17.19 | +33.67 | +35.74 | +26.46 | +4.59 | -4.49 | +47.36 | +40.04 | +16.50 |
| ce_noise | +0.00 | +0.00 | +4.27 | +8.50 | +13.65 | +16.14 | +41.11 | +28.76 | +9.16 | +22.17 | +50.68 | +31.45 |

## Audit

32 initial endpoints, 64 continuation endpoints. Common prefix hashes agree for each ordinary/noise objective pair. Continuations start at exact common checkpoint hash (model + optimizer); budgets agree within pairs. Evaluation bank SHA-256 hashes agree across all checkpoints. Full per-class and intermediate-node counts and weights in results. No training or evaluation noise outside the specified training arm.

## Fully reachable structured DAG (111 nodes, depth 15)

Every gate belongs to the root ancestor cone. The eight leaves feed 12 cyclic-neighbor layers and a final balanced reduction. Inputs unconditionally uniform or exactly class-balanced by rejection. Matched flips must change truth at root, preserve all leaves/topology and the root operator; both graphs mixed. All phase endpoints evaluated.

| Arm | n | Uniform root % | Balanced root % | Uniform all-gate % | Matched pair BOTH % |
|---|---:|---:|---:|---:|---:|
| p1/fixed/None | 8 | 53.63 | 51.61 | 5.66 | 6.64 |
| p1/noise30/None | 8 | 56.19 | 55.03 | 14.59 | 13.67 |
| p1/ce/None | 8 | 37.81 | 46.68 | 1.55 | 4.69 |
| p1/ce_noise/None | 8 | 68.30 | 52.99 | 28.86 | 23.39 |
| p2/fixed/False | 8 | 54.68 | 48.80 | 7.46 | 7.13 |
| p2/noise30/False | 8 | 55.21 | 50.78 | 15.28 | 10.60 |
| p2/ce/False | 8 | 37.37 | 43.90 | 1.39 | 5.13 |
| p2/ce_noise/False | 8 | 66.66 | 54.57 | 28.93 | 25.63 |
| p2/fixed/True | 8 | 65.41 | 58.46 | 12.51 | 12.45 |
| p2/noise30/True | 8 | 69.26 | 67.84 | 39.01 | 32.62 |
| p2/ce/True | 8 | 61.72 | 59.15 | 9.53 | 14.45 |
| p2/ce_noise/True | 8 | 86.38 | 87.06 | 75.82 | 78.12 |

## Jointly qualified pairs (not independent-arm selection)

Qualification is evaluated on each phase-1 endpoint. Restrict to seeds whose ordinary and noisy arms both qualify; descriptive conditional check, not primary result.

| Objective | n paired | Bank | Ordinary % | Noise % | Noise wins |
|---|---:|---|---:|---:|---:|
| fixed/noise30 | 5 | mixed-d2-enum | 91.85 | 92.43 | 1 |
| fixed/noise30 | 5 | mixed-d8-balanced | 44.92 | 47.66 | 3 |
| fixed/noise30 | 5 | mixed-dag100 | 74.34 | 85.31 | 5 |
| fixed/noise30 | 5 | flip-d8 | 7.34 | 15.94 | 3 |
| fixed/noise30 | 5 | flip-dag100 | 26.41 | 39.06 | 4 |
| ce/ce_noise | 7 | mixed-d2-enum | 91.09 | 95.83 | 6 |
| ce/ce_noise | 7 | mixed-d8-balanced | 43.83 | 50.67 | 5 |
| ce/ce_noise | 7 | mixed-dag100 | 70.68 | 87.97 | 7 |
| ce/ce_noise | 7 | flip-d8 | 4.58 | 23.88 | 5 |
| ce/ce_noise | 7 | flip-dag100 | 18.30 | 51.23 | 6 |

## Exposure accounting

Depth remains matched across extension arms. Half the examples are mixed only at depth 2 or 3; depth 1 cannot contain both operators. Thus roughly one third, not one half, of all extension trajectories are mixed. Counts reconstructed from exact per-batch depth RNG.

| Seed | Depth 2/3 updates /1200 | Mixed training tasks /28800 |
|---|---:|---:|
| 171 | 779 | 9348 |
| 172 | 784 | 9408 |
| 173 | 782 | 9384 |
| 174 | 775 | 9300 |
| 175 | 788 | 9456 |
| 176 | 809 | 9708 |
| 177 | 811 | 9732 |
| 178 | 800 | 9600 |

## Conclusions and limits

Phase-1 homogeneous primitive competence does not imply perfect mixed expression evaluation. Noise helps some transfer metrics, particularly matched operator-change pairs and shared DAGs, but automatic compositionality remains weak. Phase-2 shallow mixed exposure raises native mixed accuracy sharply; noise gives greater deep transfer after exposure, especially with terminal-label supervision. The fully reachable DAG is substantially harder than the randomly connected DAG, suggesting root ancestor complexity is consequential. Even the strongest CE-noise mixed arm reaches ~87% on balanced structured DAG roots and ~78% on matched flips; this is not a universal composite executor. The strongest RL mixed arm reaches ~68% and ~33% respectively. No new hyperparameter tuning or post-hoc seed exclusion.
