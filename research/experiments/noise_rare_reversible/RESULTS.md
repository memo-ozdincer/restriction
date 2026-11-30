# Rare reversible synthesis results

20 matched recurrent runs, exact original four-wire target (minimum 10 gates, 39 shortest paths). Prior ordinary and goal-local exposure failed root transfer. Separate root-only control. All exposure arms share exact same seed-specific fork at 3000; paired Adam/action streams. Exact shortest-path probability computed from the previously certified DAG only during offline evaluation, never used for training. All terminal success trajectories independently scalar replayed.

| Mode | Native goal4 at switch | Final goal5 | Final goal8 | Root training hits | Exact root probability range (final) |
|---|---:|---:|---:|---:|---|
| both | 80.76% | 72.75% | 54.39% | 0 | 4.49e-40–1.61e-20 |
| exposure | 80.76% | 72.75% | 54.39% | 0 | 4.49e-40–1.61e-20 |
| ordinary | 78.61% | 71.78% | 52.34% | 0 | 4.30e-38–8.27e-24 |
| root | 0.29% | 0.20% | 0.39% | 0 | 3.20e-14–4.85e-14 |
| rootnoise | 78.61% | 71.78% | 52.34% | 0 | 4.30e-38–8.27e-24 |

No actual root discovery. All exposure arms have root probability many orders below the untrained root-only policy (uniform 3.46e-14). Noise marginally increases assisted native competence but does not recover an end-to-end strategy. Root-phase noise changes sampled exploratory actions but produces zero positive rewards; with identical optimizer state, the ordinary/noisy root branches end with bitwise identical weights. This is the same reward-access barrier observed previously, not a failure of numerical verification.
