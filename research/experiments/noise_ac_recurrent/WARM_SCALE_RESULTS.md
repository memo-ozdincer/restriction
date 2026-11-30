# AC frozen scaling, time and initial-state robustness

## Cap11: vary decision ticks and horizon

All four independent models, no inference noise. Horizon is number of elementary moves; recurrent internal tick count per move is varied separately.

| Arm | Ticks | Nonrep H32 | H64 | H128 | Train moderate H64 | Heldout moderate H64 | Random init first decision nonrep H64 |
|---|---:|---:|---:|---:|---:|---:|---:|
| fork | 1 | 11.597% | 14.985% | 15.753% | 87.405% | 19.203% | 14.985% |
| fork | 3 | 11.597% | 14.985% | 15.753% | 87.405% | 19.203% | 14.985% |
| fork | 6 | 11.597% | 14.985% | 15.753% | 87.405% | 19.203% | 14.985% |
| fork | 12 | 11.597% | 14.985% | 15.753% | 87.405% | 19.203% | 14.985% |
| ordinary | 1 | 10.702% | 14.143% | 14.985% | 86.875% | 17.678% | 14.133% |
| ordinary | 3 | 10.944% | 14.148% | 14.942% | 87.220% | 16.235% | 14.145% |
| ordinary | 6 | 10.548% | 13.882% | 14.745% | 86.876% | 15.929% | 13.884% |
| ordinary | 12 | 10.515% | 13.884% | 14.719% | 86.663% | 15.905% | 13.887% |
| noise10 | 1 | 10.642% | 14.712% | 15.562% | 87.940% | 19.801% | 14.640% |
| noise10 | 3 | 10.527% | 16.131% | 17.231% | 89.589% | 14.565% | 16.139% |
| noise10 | 6 | 9.782% | 15.549% | 16.846% | 89.191% | 14.112% | 15.551% |
| noise10 | 12 | 9.688% | 15.451% | 16.738% | 89.020% | 14.375% | 15.451% |
| noise30 | 1 | 12.874% | 16.291% | 17.209% | 89.608% | 18.736% | 16.313% |
| noise30 | 3 | 10.728% | 15.387% | 16.739% | 89.941% | 19.151% | 15.392% |
| noise30 | 6 | 9.017% | 13.287% | 15.512% | 89.884% | 19.803% | 13.288% |
| noise30 | 12 | 8.807% | 13.190% | 15.342% | 89.851% | 19.681% | 13.191% |
| mlp | 1 | 11.879% | 15.455% | 15.923% | 89.905% | 19.113% | 15.455% |
| mlp | 3 | 11.879% | 15.455% | 15.923% | 89.905% | 19.113% | 15.455% |
| mlp | 6 | 11.879% | 15.455% | 15.923% | 89.905% | 19.113% | 15.455% |
| mlp | 12 | 11.879% | 15.455% | 15.923% | 89.905% | 19.113% | 15.455% |

## Cap12 extrapolation

Same trained weights, no training on new legal states. Additional total-length allowance but original encoder max word length10 enforced.

Graph 577,188 states, 1,440 new length11 barrier roots, 45 canonical groups, 16 matched pairs. New roots outside cap11 component, native path replay establishes reachability at cap12.

| Arm | Ticks | New barrier H64 | H128 | Matched controls H64 | Old heldout barrier H64 |
|---|---:|---:|---:|---:|---:|
| fork | 3 | 0.062% | 0.180% | 0.001% | 0.483% |
| fork | 6 | 0.062% | 0.180% | 0.001% | 0.483% |
| ordinary | 3 | 0.010% | 0.070% | 0.060% | 0.026% |
| ordinary | 6 | 0.016% | 0.101% | 0.060% | 0.022% |
| noise10 | 3 | 0.002% | 0.013% | 0.297% | 0.018% |
| noise10 | 6 | 0.002% | 0.013% | 0.446% | 0.019% |
| noise30 | 3 | 0.010% | 0.029% | 0.000% | 0.609% |
| noise30 | 6 | 0.009% | 0.029% | 0.000% | 0.625% |
| mlp | 3 | 0.015% | 0.068% | 0.002% | 0.011% |
| mlp | 6 | 0.015% | 0.068% | 0.002% | 0.011% |
