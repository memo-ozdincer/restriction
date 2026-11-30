# Simpler stability mechanisms — results

All 203 runs complete, no model selection, common fork/task/draw hashes and base node-ticks audited. Extra regularizer evaluations counted separately. All primary evaluation is clean; quantization/mask retained results are a separate interface.

## Competent table forks (19 paired checkpoints)

| Method | Native expected | Primitive retained | Irregular256 expected | Extended | Local clamp | Entire graph exact |
|---|---:|---:|---:|---:|---:|---:|
| ordinary | 99.19 | 19/19 | 54.72 | 53.88 | 55.21 | 5.26 |
| noise | 99.88 | 18/19 | 78.00 | 77.52 | 75.26 | 34.50 |
| rademacher | 99.82 | 19/19 | 77.46 | 77.53 | 78.06 | 29.61 |
| quant25 | 99.46 | 19/19 | 59.63 | 60.24 | 61.62 | 6.37 |
| quant50 | 99.53 | 19/19 | 62.26 | 61.92 | 60.50 | 6.58 |
| bottleneck | 92.82 | 18/19 | 58.61 | 59.34 | 60.07 | 8.92 |
| horizon | 99.80 | 19/19 | 66.83 | 66.23 | 72.28 | 3.99 |
| floor-jacobian-1 (previous) | 99.88 | 19/19 | 71.58 | 72.31 | 77.06 | 21.63 |
| floor-consistency-1 (previous) | 99.73 | 19/19 | 71.34 | 71.59 | 78.46 | 20.89 |
| floor-temporal-1 (previous) | 99.96 | 19/19 | 66.35 | 65.93 | 69.74 | 6.29 |
| floor-trajectory-1 (previous) | 99.90 | 19/19 | 65.79 | 66.54 | 73.46 | 8.84 |

## Named domains (three paired seeds each)

| Domain | Mode | Native | Deep8 | Irregular256 | Extended irregular | DAG root | DAG gate correctness | DAG all-gate exact | Clean→retained irregular |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| nand | fixed | 99.94 | 67.75 | 76.53 | 77.57 | 95.26 | 93.30 | 122/192 | — |
| nand | noise30 | 99.97 | 99.97 | 99.97 | 99.97 | 99.98 | 100.00 | 192/192 | — |
| nand | rademacher | 99.97 | 99.97 | 99.97 | 99.97 | 99.98 | 100.00 | 192/192 | — |
| nand | quant25 | 99.93 | 86.18 | 85.35 | 91.09 | 96.30 | 98.52 | 182/192 | 79.66 |
| nand | quant50 | 99.78 | 74.19 | 80.49 | 87.45 | 91.61 | 94.35 | 165/192 | 66.39 |
| nand | bottleneck | 91.21 | 87.29 | 64.52 | 54.68 | 70.83 | 52.95 | 59/192 | 80.07 |
| nand | horizon | 99.96 | 99.96 | 80.18 | 85.39 | 98.92 | 96.53 | 130/192 | — |
| nand | jacobian | 99.92 | 99.93 | 98.89 | 99.93 | 98.90 | 99.98 | 190/192 | — |
| nand | consistency | 99.90 | 99.93 | 99.93 | 99.93 | 99.41 | 99.97 | 191/192 | — |
| rps | fixed | 99.99 | 77.59 | 69.49 | 69.46 | 35.42 | 58.15 | 29/192 | — |
| rps | noise30 | 99.99 | 93.96 | 93.98 | 94.13 | 70.63 | 81.66 | 108/192 | — |
| rps | rademacher | 99.99 | 85.99 | 94.69 | 94.76 | 49.02 | 69.63 | 74/192 | — |
| rps | quant25 | 99.95 | 82.33 | 79.19 | 80.30 | 57.15 | 75.46 | 72/192 | 79.95 |
| rps | quant50 | 99.99 | 58.22 | 63.53 | 64.65 | 43.20 | 55.82 | 25/192 | 62.90 |
| rps | bottleneck | 90.01 | 74.49 | 67.71 | 66.15 | 71.96 | 76.17 | 78/192 | 50.71 |
| rps | horizon | 99.99 | 76.08 | 83.13 | 82.21 | 30.74 | 55.67 | 41/192 | — |
| rps | jacobian | 99.92 | 82.54 | 84.18 | 84.86 | 40.44 | 66.11 | 46/192 | — |
| rps | consistency | 99.98 | 90.60 | 90.65 | 91.14 | 78.64 | 86.34 | 133/192 | — |
| minimax | fixed | 99.61 | 81.82 | 50.63 | 51.05 | 52.72 | 52.37 | 0/192 | — |
| minimax | noise30 | 99.99 | 99.04 | 95.82 | 96.34 | 88.01 | 95.76 | 110/192 | — |
| minimax | rademacher | 99.99 | 96.87 | 96.87 | 96.87 | 86.75 | 94.34 | 103/192 | — |
| minimax | quant25 | 99.98 | 80.37 | 49.28 | 43.75 | 54.56 | 50.31 | 3/192 | 71.85 |
| minimax | quant50 | 99.98 | 78.40 | 70.85 | 69.27 | 74.67 | 74.51 | 14/192 | 71.35 |
| minimax | bottleneck | 96.28 | 70.35 | 55.21 | 55.73 | 60.91 | 66.70 | 4/192 | 74.46 |
| minimax | horizon | 99.98 | 90.77 | 89.64 | 89.56 | 81.24 | 87.03 | 51/192 | — |
| minimax | jacobian | 99.97 | 96.71 | 94.99 | 94.68 | 83.10 | 89.14 | 69/192 | — |
| minimax | consistency | 99.94 | 98.69 | 98.42 | 98.42 | 90.78 | 95.55 | 121/192 | — |
| minrps | fixed | 99.97 | 65.99 | 52.46 | 49.62 | 46.26 | 57.45 | 0/192 | — |
| minrps | noise30 | 99.99 | 76.73 | 75.46 | 75.27 | 50.52 | 63.79 | 24/192 | — |
| minrps | rademacher | 99.99 | 86.57 | 83.07 | 81.83 | 75.80 | 79.10 | 55/192 | — |
| minrps | quant25 | 99.42 | 65.25 | 55.91 | 57.53 | 22.10 | 38.01 | 1/192 | 53.61 |
| minrps | quant50 | 98.85 | 72.66 | 70.13 | 67.48 | 57.23 | 62.26 | 6/192 | 70.65 |
| minrps | bottleneck | 89.02 | 41.11 | 50.88 | 48.41 | 41.53 | 43.01 | 6/192 | 61.37 |
| minrps | horizon | 99.97 | 69.11 | 67.39 | 67.74 | 68.16 | 73.58 | 29/192 | — |
| minrps | jacobian | 99.89 | 96.76 | 85.80 | 86.15 | 64.04 | 75.29 | 61/192 | — |
| minrps | consistency | 99.77 | 90.81 | 82.31 | 82.90 | 47.41 | 70.68 | 49/192 | — |

## Compute accounting

Base forward and backward node-ticks exactly paired, including randomized horizons (4 and 8 within each 8-replica group). Auxiliary Jacobian/consistency computation adds separate passes and arithmetic; no equal-total-FLOP claim. Quantization adds rounding/STE, hard channel mask changes effective dimension, both retained evaluations alter model interface. Rademacher is same variance but does not prove that higher moments never matter.

## Paired comparison against ordinary (competent tables)

| Mode | Mean gain (pp) | Positive pairs | Mean difference vs Gaussian (pp) |
|---|---:|---:|---:|
| rademacher | +22.75 | 16/19 | -0.54 |
| quant25 | +4.91 | 10/19 | -18.37 |
| quant50 | +7.54 | 9/19 | -15.74 |
| bottleneck | +3.89 | 9/19 | -19.39 |
| horizon | +12.11 | 15/19 | -11.18 |

## Interpretation

- Rademacher matches Gaussian mean accuracy on the competent panel (77.46 vs78.00%) and NAND exact DAG results, but whole-graph exactness differs (29.61 vs34.50%) and RPS DAG transfer is weaker. Gaussianity is not necessary for the observed effect; matched second moment alone does not guarantee identical outcomes.
- Explicit Jacobian/consistency penalties reproduce strong extrapolation on named tasks, sometimes exceed Gaussian (mixed MIN/RPS Jacobian 85.80 vs75.46%; minimax consistency 98.42 vs95.82%). Additional compute and calibration are required; local clamp/gate measures are not identical.
- Randomized horizon has no perturbation of hidden values and preserves exact base node-ticks. It helps minimax and the competent panel, but does not usually match Gaussian.
- Deterministic rounding is partial and hard channel masking often destroys native competence. Retained rounding/mask can be better or worse than clean removal; the bottleneck is fixed capacity suppression, not a formal information-theoretic objective.
- These results support a broader stability/composition interpretation; they do not prove the Hessian-trace approximation explains the effect. Explicit penalties also add a nonterminal training signal, unlike Gaussian noise and horizon variation.
- 18 named ordinary/noisy baseline checkpoints (NAND, RPS, minimax) reproduce archived weights and fork hashes bit-for-bit. Mixed MIN/RPS direct balanced training is a new controlled baseline, not the prior homogeneous curriculum.
- Named calibration costs (16 copied batches) are reconstructed exactly in calibration_cost.json; excluded from suffix node-tick ratio. Prior table retained-interface scores were not run (named retained scores only).
