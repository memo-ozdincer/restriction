# Recurrent relative-position Transformer addition

32 matched PyTorch training endpoints, width32, 8901 parameters, two attention interfaces. No supplied arithmetic DAG. All source bank/fork/compute checks passed. Each cell mean expected exact whole-word correctness (%), with every seed retained. Native evaluation at six ticks, wider at 2(w+1).

| Processor | Objective | Native5 | Random8 | Random16 | Random32 | Random64 | Random128 | Forced propagate32 | Internal generate32 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| global | ce | 100.00 | 74.61 | 8.30 | 0.00 | 0.00 | 0.00 | 27.72 | 0.39 |
| global | ce_noise | 100.00 | 89.13 | 13.15 | 0.00 | 0.00 | 0.00 | 39.59 | 5.46 |
| global | rl | 2.34 | 1.56 | 0.00 | 0.00 | 0.00 | 0.00 | 36.30 | 9.76 |
| global | rl_noise | 3.12 | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | 36.30 | 9.76 |
| local | ce | 100.00 | 84.32 | 61.26 | 27.26 | 15.62 | 0.00 | 50.00 | 20.53 |
| local | ce_noise | 100.00 | 91.60 | 50.07 | 29.50 | 24.00 | 18.74 | 49.99 | 10.93 |
| local | rl | 10.55 | 5.08 | 0.00 | 0.00 | 0.00 | 0.00 | 28.51 | 5.47 |
| local | rl_noise | 6.42 | 2.77 | 0.00 | 0.00 | 0.00 | 0.00 | 30.00 | 5.51 |

Terminal-only RL does not achieve native competence in this screen, so its negative extrapolation result is not a fair test of post-acquisition stability. CE native competent at both architectures; noise improves some wider banks, worsens others. Neither reliably solves long random addition. Local attention has stronger length-compatible bias than full attention in this experiment; this is not a reproduction of published position-coupling architecture.

## Competent CE to terminal-RL fork

Same frozen ordinary CE checkpoint, identical newly initialized Adam, same 1200-update terminal-only RL budgets, no test selection. This is not RL from scratch.

| Processor | Branch | Native5 | Random8 | Random16 | Random32 | Random64 | Random128 | Forced propagate32 | Internal generate32 | Mixed groups |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| global | frozen | 100.00 | 74.61 | 8.30 | 0.00 | 0.00 | 0.00 | 27.72 | 0.39 | — |
| global | ordinary | 1.95 | 1.17 | 0.00 | 0.00 | 0.00 | 0.00 | 12.89 | 0.00 | 152 |
| global | noise | 99.47 | 61.93 | 7.70 | 0.00 | 0.00 | 0.00 | 43.01 | 7.79 | 2967 |
| local | frozen | 100.00 | 84.32 | 61.26 | 27.26 | 15.62 | 0.00 | 50.00 | 20.53 | — |
| local | ordinary | 6.64 | 1.04 | 0.00 | 0.00 | 0.00 | 0.00 | 12.90 | 0.00 | 762 |
| local | noise | 96.47 | 89.98 | 52.21 | 19.57 | 4.69 | 0.00 | 45.59 | 16.11 | 4744 |
