# Direct noisy circuit learning — missing control

All eight runs from seed-matched initial weights, same task, action stream, optimizer, number of proposals, and node-tick budget as prior direct ordinary RL. Gaussian .3 after each hidden activation during training only. No extra calibration compute. Same exact evaluation banks. Finite-difference noisy BPTT test passed.

| Task | Condition | Expected accuracy | Greedy exact | Mixed groups |
|---|---|---:|---:|---:|
| mul | Direct ordinary, 1× | 1.440% | 18/256 | 45 |
| mul | Direct ordinary, 5× | 9.067% | 24/256 | 348 |
| mul | Direct noise, 1× | 1.818% | 24/256 | 57 |
| mul | Direct noise, 5× | 9.068% | 24/256 | 372 |
| mul | Frozen tiny fixed | 0.000% | 0/256 | — |
| mul | Frozen tiny noise30 | 99.958% | 256/256 | — |
| pop | Direct ordinary, 1× | 3.764% | 0/256 | 232 |
| pop | Direct ordinary, 5× | 3.811% | 0/256 | 1230 |
| pop | Direct noise, 1× | 3.791% | 0/256 | 244 |
| pop | Direct noise, 5× | 3.808% | 0/256 | 1227 |
| pop | Frozen tiny fixed | 17.183% | 44/256 | — |
| pop | Frozen tiny noise30 | 99.586% | 255/256 | — |

Direct noise does not rescue whole-output execution learning on either task, despite nonzero mixed groups. The large transfer advantage in the previous experiment is not explained by simply adding noise to direct training. The combination of smaller primitive learning distribution and noise is necessary for these observed gains at tested budgets. This does not prove necessity under all curricula, noise scales or unlimited compute.
