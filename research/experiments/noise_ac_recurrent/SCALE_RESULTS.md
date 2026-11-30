# AC frozen scaling, time and initial-state robustness

## Cap11: vary decision ticks and horizon

All four independent models, no inference noise. Horizon is number of elementary moves; recurrent internal tick count per move is varied separately.

| Arm | Ticks | Nonrep H32 | H64 | H128 | Train moderate H64 | Heldout moderate H64 | Random init first decision nonrep H64 |
|---|---:|---:|---:|---:|---:|---:|---:|
| fork | 1 | 0.000% | 0.003% | 0.019% | 31.895% | 8.150% | 0.003% |
| fork | 3 | 0.000% | 0.006% | 0.038% | 40.908% | 8.576% | 0.006% |
| fork | 6 | 0.001% | 0.008% | 0.046% | 40.084% | 8.208% | 0.008% |
| fork | 12 | 0.001% | 0.005% | 0.021% | 38.299% | 8.018% | 0.005% |
| ordinary | 1 | 0.006% | 0.050% | 0.207% | 38.440% | 7.557% | 0.050% |
| ordinary | 3 | 0.208% | 0.297% | 0.349% | 44.171% | 7.702% | 0.316% |
| ordinary | 6 | 0.139% | 0.235% | 0.281% | 43.153% | 7.915% | 0.225% |
| ordinary | 12 | 0.011% | 0.028% | 0.043% | 40.895% | 9.251% | 0.025% |
| noise10 | 1 | 0.177% | 0.744% | 0.939% | 36.341% | 8.876% | 0.725% |
| noise10 | 3 | 1.867% | 2.242% | 2.261% | 45.131% | 10.748% | 2.221% |
| noise10 | 6 | 1.336% | 2.147% | 2.182% | 44.788% | 9.997% | 2.102% |
| noise10 | 12 | 0.726% | 0.727% | 0.731% | 40.875% | 10.008% | 0.704% |
| noise30 | 1 | 0.388% | 1.414% | 1.832% | 41.705% | 9.715% | 1.400% |
| noise30 | 3 | 1.724% | 2.373% | 2.569% | 49.627% | 10.379% | 2.327% |
| noise30 | 6 | 1.370% | 2.249% | 2.336% | 47.236% | 9.081% | 2.211% |
| noise30 | 12 | 0.666% | 0.698% | 0.758% | 42.661% | 8.736% | 0.618% |

## Cap12 extrapolation

Same trained weights, no training on new legal states. Additional total-length allowance but original encoder max word length10 enforced.

Graph 577,188 states, 1,440 new length11 barrier roots, 45 canonical groups, 16 matched pairs. New roots outside cap11 component, native path replay establishes reachability at cap12.

| Arm | Ticks | New barrier H64 | H128 | Matched controls H64 | Old heldout barrier H64 |
|---|---:|---:|---:|---:|---:|
| fork | 3 | 0.078% | 0.481% | 0.000% | 0.000% |
| fork | 6 | 0.003% | 0.035% | 0.000% | 0.000% |
| ordinary | 3 | 0.000% | 0.000% | 0.002% | 0.000% |
| ordinary | 6 | 0.000% | 0.000% | 0.001% | 0.007% |
| noise10 | 3 | 0.000% | 0.000% | 0.002% | 0.000% |
| noise10 | 6 | 0.000% | 0.000% | 0.000% | 0.000% |
| noise30 | 3 | 0.005% | 0.036% | 0.000% | 0.000% |
| noise30 | 6 | 0.001% | 0.014% | 0.000% | 0.000% |
