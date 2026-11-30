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

## Frozen recurrence and difficulty scaling

| Arm | Inner ticks | Exact root probability range | Goal4 | Goal5 | Goal8 | Goal10 |
|---|---:|---|---:|---:|---:|---:|
| both | 1 | 1.36e-31–3.19e-18 | 77.83% | 72.85% | 54.30% | 42.77% |
| both | 3 | 4.49e-40–1.61e-20 | 81.93% | 75.98% | 56.84% | 46.09% |
| both | 6 | 8.30e-42–1.89e-21 | 78.22% | 72.95% | 52.73% | 44.14% |
| both | 12 | 8.38e-42–4.29e-23 | 74.02% | 69.04% | 48.73% | 40.33% |
| both | 24 | 3.23e-42–3.65e-23 | 70.41% | 65.92% | 47.07% | 37.89% |
| exposure | 1 | 1.36e-31–3.19e-18 | 77.83% | 72.85% | 54.30% | 42.77% |
| exposure | 3 | 4.49e-40–1.61e-20 | 81.93% | 75.98% | 56.84% | 46.09% |
| exposure | 6 | 8.30e-42–1.89e-21 | 78.22% | 72.95% | 52.73% | 44.14% |
| exposure | 12 | 8.38e-42–4.29e-23 | 74.02% | 69.04% | 48.73% | 40.33% |
| exposure | 24 | 3.23e-42–3.65e-23 | 70.41% | 65.92% | 47.07% | 37.89% |
| ordinary | 1 | 1.17e-31–4.50e-21 | 77.34% | 72.66% | 51.86% | 42.38% |
| ordinary | 3 | 4.30e-38–8.27e-24 | 80.37% | 76.07% | 56.54% | 46.39% |
| ordinary | 6 | 1.50e-38–4.02e-22 | 78.52% | 74.32% | 51.46% | 44.53% |
| ordinary | 12 | 3.38e-38–2.13e-23 | 75.00% | 71.00% | 46.68% | 40.14% |
| ordinary | 24 | 1.12e-38–4.95e-24 | 71.29% | 66.99% | 43.26% | 37.99% |
| root | 1 | 2.95e-14–4.47e-14 | 2.15% | 0.39% | 0.10% | 0.00% |
| root | 3 | 3.20e-14–4.85e-14 | 2.25% | 0.39% | 0.10% | 0.00% |
| root | 6 | 3.19e-14–4.88e-14 | 2.25% | 0.39% | 0.10% | 0.00% |
| root | 12 | 3.19e-14–4.88e-14 | 2.25% | 0.39% | 0.10% | 0.00% |
| root | 24 | 3.19e-14–4.88e-14 | 2.25% | 0.39% | 0.10% | 0.00% |
| rootnoise | 1 | 1.17e-31–4.50e-21 | 77.34% | 72.66% | 51.86% | 42.38% |
| rootnoise | 3 | 4.30e-38–8.27e-24 | 80.37% | 76.07% | 56.54% | 46.39% |
| rootnoise | 6 | 1.50e-38–4.02e-22 | 78.52% | 74.32% | 51.46% | 44.53% |
| rootnoise | 12 | 3.38e-38–2.13e-23 | 75.00% | 71.00% | 46.68% | 40.14% |
| rootnoise | 24 | 1.12e-38–4.95e-24 | 71.29% | 66.99% | 43.26% | 37.99% |

## Longer action horizons (relaxed task, distinct from exact10 objective)

| Arm | Inner ticks | Action horizon | Root hits /4096 | Goal10 success |
|---|---:|---:|---:|---:|
| both | 3 | 16 | 3/4096 | 53.91% |
| both | 3 | 24 | 42/4096 | 57.91% |
| both | 3 | 32 | 127/4096 | 59.57% |
| both | 3 | 64 | 440/4096 | 63.38% |
| both | 12 | 16 | 1/4096 | 47.66% |
| both | 12 | 24 | 19/4096 | 51.95% |
| both | 12 | 32 | 53/4096 | 54.00% |
| both | 12 | 64 | 215/4096 | 58.01% |
| exposure | 3 | 16 | 3/4096 | 53.91% |
| exposure | 3 | 24 | 42/4096 | 57.91% |
| exposure | 3 | 32 | 127/4096 | 59.57% |
| exposure | 3 | 64 | 440/4096 | 63.38% |
| exposure | 12 | 16 | 1/4096 | 47.66% |
| exposure | 12 | 24 | 19/4096 | 51.95% |
| exposure | 12 | 32 | 53/4096 | 54.00% |
| exposure | 12 | 64 | 215/4096 | 58.01% |
| ordinary | 3 | 16 | 0/4096 | 53.42% |
| ordinary | 3 | 24 | 23/4096 | 57.23% |
| ordinary | 3 | 32 | 95/4096 | 58.79% |
| ordinary | 3 | 64 | 366/4096 | 62.60% |
| ordinary | 12 | 16 | 0/4096 | 47.46% |
| ordinary | 12 | 24 | 6/4096 | 51.17% |
| ordinary | 12 | 32 | 24/4096 | 53.12% |
| ordinary | 12 | 64 | 204/4096 | 56.45% |
| root | 3 | 16 | 0/4096 | 0.00% |
| root | 3 | 24 | 0/4096 | 0.00% |
| root | 3 | 32 | 0/4096 | 0.00% |
| root | 3 | 64 | 0/4096 | 0.00% |
| root | 12 | 16 | 0/4096 | 0.00% |
| root | 12 | 24 | 0/4096 | 0.00% |
| root | 12 | 32 | 0/4096 | 0.00% |
| root | 12 | 64 | 0/4096 | 0.00% |
| rootnoise | 3 | 16 | 0/4096 | 53.42% |
| rootnoise | 3 | 24 | 23/4096 | 57.23% |
| rootnoise | 3 | 32 | 95/4096 | 58.79% |
| rootnoise | 3 | 64 | 366/4096 | 62.60% |
| rootnoise | 12 | 16 | 0/4096 | 47.46% |
| rootnoise | 12 | 24 | 6/4096 | 51.17% |
| rootnoise | 12 | 32 | 24/4096 | 53.12% |
| rootnoise | 12 | 64 | 204/4096 | 56.45% |

## Randomized hidden-state initial perturbations

| Arm | Inner ticks | Clean goal8 | Perturbed goal8 | Clean goal10 | Perturbed goal10 |
|---|---:|---:|---:|---:|---:|
| both | 3 | 56.84% | 47.36% | 46.09% | 38.87% |
| both | 12 | 48.73% | 48.83% | 40.33% | 38.48% |
| exposure | 3 | 56.84% | 47.36% | 46.09% | 38.87% |
| exposure | 12 | 48.73% | 48.83% | 40.33% | 38.48% |
| ordinary | 3 | 56.54% | 45.90% | 46.39% | 38.28% |
| ordinary | 12 | 46.68% | 46.29% | 40.14% | 38.09% |
| root | 3 | 0.10% | 0.10% | 0.00% | 0.00% |
| root | 12 | 0.10% | 0.10% | 0.00% | 0.00% |
| rootnoise | 3 | 56.54% | 45.90% | 46.39% | 38.28% |
| rootnoise | 12 | 46.68% | 46.29% | 40.14% | 38.09% |

Recurrence ticks change the policy, action-budget extension relaxes the task, and perturbation is a frozen robustness diagnostic. The fixed-width, fixed-target architecture cannot extrapolate to more wires; no claim of general problem size scaling.

## Interpretation of frozen control

Neither ordinary nor noisy local pretraining solves the original ten-gate
objective. The best exact probability across every recurrence tick in
the noise-exposure arm is 3.19e-18, still far below the untrained root-only
policy (~4.88e-14). Additional internal recurrence ticks generally reduce
heldout radius8 success, rather than preserving a learned rule as in NAND:
ordinary 56.5% at 3 ticks →43.3% at 24; noise exposure 56.8%→47.1%.
Randomized initial hidden state lowers radius8 success at 3 ticks in both
arms (ordinary 579→470/1024, noisy 582→485/1024). No stark stability advantage.

Relaxing the actual action budget does reveal partial learned search
capability. At 3 internal ticks and 64 actions, ordinary exposure
366/4096 root successes vs noise exposure 440/4096; all four ordinary seeds have at least one hit, versus two of four noisy seeds; the gains are concentrated, not uniformly positive.
Shortest observed successful path 17 ordinary vs 15 noise at this tick
setting; at 12 internal ticks noise found a 14-gate path. At the exact
10-gate budget all zero. These success counts across different horizons
reuse matched random trajectories and are not independent pooled
observations. No classical solver superiority claim; exact optimal paths
already known from the offline certificate.
