# Frozen architecture long-DAG and arithmetic battery

Every endpoint, no filtering or retraining. All weights and bank/source hashes audited. Exact all-gate accuracy is the fraction of cases with every internal greedy output right. Mean expected accuracy is the average correct-class probability over individual internal gates, not stochastic whole-program success.

## NAND

| Cell | Objective | 8-bit exact product | 8-bit all gates exact | 8-bit mean gate expected | Depth100 DAG all gates exact | DAG mean gate expected | Models perfect on both whole graphs |
|---|---|---:|---:|---:|---:|---:|---:|
| tanh | fixed | 11.98 | 11.98 | 82.45 | 37.50 | 66.23 | 0/6 |
| tanh | noise30 | 83.33 | 83.33 | 93.66 | 83.33 | 91.89 | 5/6 |
| tanh | ce | 6.77 | 5.73 | 88.28 | 54.17 | 86.60 | 0/6 |
| tanh | ce_noise | 83.33 | 83.33 | 95.89 | 83.33 | 92.17 | 5/6 |
| sign | fixed | 34.38 | 33.85 | 93.84 | 58.33 | 84.33 | 2/6 |
| sign | noise30 | 47.92 | 47.92 | 95.37 | 91.67 | 92.95 | 2/6 |
| sign | ce | 32.81 | 32.81 | 88.94 | 45.83 | 77.40 | 1/6 |
| sign | ce_noise | 79.17 | 75.52 | 97.94 | 91.67 | 92.81 | 3/6 |
| gru | fixed | 31.77 | 30.73 | 88.56 | 66.67 | 91.20 | 0/6 |
| gru | noise30 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 6/6 |
| gru | ce | 34.90 | 34.90 | 88.43 | 66.67 | 88.86 | 1/6 |
| gru | ce_noise | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 6/6 |
| lstm | fixed | 0.00 | 0.00 | 82.41 | 25.00 | 81.58 | 0/6 |
| lstm | noise30 | 65.62 | 65.62 | 93.31 | 70.83 | 85.56 | 2/6 |
| lstm | ce | 0.00 | 0.00 | 79.60 | 8.33 | 72.47 | 0/6 |
| lstm | ce_noise | 48.96 | 48.96 | 84.16 | 45.83 | 74.44 | 1/6 |
| stateless | fixed | 83.33 | 83.33 | 93.77 | 83.33 | 91.93 | 5/6 |
| stateless | noise30 | 83.33 | 83.33 | 92.23 | 83.33 | 91.66 | 5/6 |
| stateless | ce | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 6/6 |
| stateless | ce_noise | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 6/6 |

## Mixed MIN/RPS

Fully reachable mixed depth67 DAG has natural uniform leaf/operator input bank; root distribution may be imbalanced (reported below). Structured depth15 bank balances exact root classes. Counterfactual pair success requires both changed and original root correct.

| Cell | Objective | Depth67 all gates exact | Depth67 mean gate expected | Structured balanced root | Structured mean root expected | Structured all gates exact | Structured flip both |
|---|---|---:|---:|---:|---:|---:|---:|
| tanh | fixed | 4.04 | 65.15 | 61.55 | 61.43 | 4.21 | 11.26 |
| tanh | noise30 | 38.93 | 78.25 | 70.57 | 70.56 | 38.02 | 40.95 |
| tanh | ce | 3.39 | 62.92 | 63.87 | 63.86 | 5.75 | 29.43 |
| tanh | ce_noise | 42.06 | 85.67 | 83.27 | 83.20 | 57.20 | 63.87 |
| sign | fixed | 13.93 | 58.84 | 59.35 | 59.42 | 18.92 | 17.71 |
| sign | noise30 | 50.91 | 86.87 | 85.87 | 85.95 | 58.07 | 54.30 |
| sign | ce | 44.14 | 85.81 | 72.59 | 72.52 | 44.94 | 48.50 |
| sign | ce_noise | 78.39 | 93.45 | 83.90 | 83.87 | 75.15 | 75.85 |
| gru | fixed | 14.19 | 74.47 | 62.87 | 62.89 | 15.34 | 43.36 |
| gru | noise30 | 68.62 | 90.03 | 87.11 | 87.04 | 67.32 | 77.93 |
| gru | ce | 17.58 | 75.92 | 62.46 | 62.42 | 20.31 | 35.16 |
| gru | ce_noise | 60.94 | 89.46 | 91.67 | 91.54 | 74.39 | 86.78 |
| lstm | fixed | 9.11 | 68.97 | 40.76 | 40.79 | 5.84 | 5.21 |
| lstm | noise30 | 30.99 | 80.47 | 58.14 | 58.15 | 35.98 | 24.54 |
| lstm | ce | 7.55 | 63.22 | 38.59 | 38.71 | 3.58 | 2.54 |
| lstm | ce_noise | 21.48 | 79.00 | 56.47 | 56.47 | 39.41 | 30.53 |
| stateless | fixed | 21.88 | 68.26 | 61.68 | 61.68 | 23.07 | 34.05 |
| stateless | noise30 | 38.15 | 79.14 | 81.32 | 81.29 | 45.18 | 55.86 |
| stateless | ce | 78.78 | 93.97 | 91.08 | 91.05 | 72.44 | 85.94 |
| stateless | ce_noise | 94.14 | 98.19 | 98.46 | 98.45 | 92.34 | 94.99 |

Long mixed root label histogram: [90, 32, 6]. All-gate scoring includes the entire reachable graph. Balanced structured label histogram: [256, 256, 256].

All cells use same 2(D+1) inference horizon, no noise; all gates receive same trained root readout. Frozen arithmetic circuit/reference labels independently agree. No claim of autonomous algorithm invention.
