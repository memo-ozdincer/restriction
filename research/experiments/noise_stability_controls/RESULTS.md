# Stability alternatives, matched competent checkpoints

All 19 previously qualified table/seed pairs replayed exactly. Sixteen new arms, 304 trained suffixes (eight relative-calibration and eight nonzero-floor controls). No intermediate labels, checkpoint selection, or table filtering. Ordinary/noise endpoint records are the already-audited archived paired controls. Every prefix weight, full Adam/RNG digest and task/action/noise stream matched. Held-out banks matched per branch. Within each new arm, the terminal RL update receives the same number of proposals, base forward/backward node-ticks as controls. Additional penalty computation is explicitly counted; no equal-total-FLOP claim.

| Arm | Native expected | Primitive retained | Irregular256 expected | Delta vs ordinary | Extended | Local clamp | Entire graph exact | Positive pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| frozen | 99.72% | 19/19 | 61.10% | +6.38 pp | 61.20% | 62.54% | 5.43% | 10/19 |
| ordinary | 99.19% | 19/19 | 54.72% | +0.00 pp | 53.88% | 55.21% | 5.26% | 0/19 |
| noise | 99.88% | 18/19 | 78.00% | +23.28 pp | 77.52% | 75.26% | 34.50% | 17/19 |
| temporal-0.25 | 99.24% | 19/19 | 55.08% | +0.36 pp | 54.71% | 57.11% | 5.26% | 3/19 |
| temporal-1 | 99.22% | 19/19 | 55.47% | +0.75 pp | 55.05% | 57.80% | 5.26% | 4/19 |
| jacobian-0.25 | 99.19% | 19/19 | 54.78% | +0.06 pp | 53.77% | 55.91% | 5.26% | 4/19 |
| jacobian-1 | 99.15% | 19/19 | 54.87% | +0.15 pp | 54.58% | 59.03% | 5.26% | 5/19 |
| consistency-0.25 | 99.04% | 18/19 | 54.76% | +0.04 pp | 53.83% | 56.77% | 5.26% | 5/19 |
| consistency-1 | 99.11% | 19/19 | 55.81% | +1.09 pp | 54.83% | 59.55% | 5.26% | 5/19 |
| trajectory-0.25 | 99.16% | 19/19 | 55.01% | +0.29 pp | 53.67% | 56.19% | 5.26% | 3/19 |
| trajectory-1 | 99.17% | 19/19 | 54.55% | -0.17 pp | 54.16% | 58.26% | 5.26% | 3/19 |
| floor-temporal-0.25 | 99.95% | 18/19 | 63.09% | +8.37 pp | 63.01% | 65.89% | 1.81% | 11/19 |
| floor-temporal-1 | 99.96% | 19/19 | 66.35% | +11.63 pp | 65.93% | 69.74% | 6.29% | 13/19 |
| floor-jacobian-0.25 | 99.92% | 18/19 | 68.51% | +13.79 pp | 68.25% | 73.53% | 15.71% | 14/19 |
| floor-jacobian-1 | 99.88% | 19/19 | 71.58% | +16.86 pp | 72.31% | 77.06% | 21.63% | 13/19 |
| floor-consistency-0.25 | 99.78% | 18/19 | 67.56% | +12.84 pp | 67.34% | 73.28% | 12.54% | 12/19 |
| floor-consistency-1 | 99.73% | 19/19 | 71.34% | +16.62 pp | 71.59% | 78.46% | 20.89% | 11/19 |
| floor-trajectory-0.25 | 99.88% | 19/19 | 65.24% | +10.52 pp | 65.13% | 67.30% | 14.39% | 11/19 |
| floor-trajectory-1 | 99.90% | 19/19 | 65.79% | +11.07 pp | 66.54% | 73.46% | 8.84% | 11/19 |

## Calibration saturation diagnostic

Exactly zero clean terminal gradient at the fork on all 16 calibration batches: 10/19 checkpoints. The original relative arms set lambda=0 for these cases; the prospectively registered floor arms correct this failure mode. Report both strata rather than excluding dead gradients.

| Arm | Zero-calibration stratum | Nonzero-calibration stratum | Zero-strength policies |
|---|---:|---:|---:|
| ordinary | 58.82% | 50.16% | 0/19 |
| noise | 90.23% | 64.41% | 0/19 |
| temporal-0.25 | 58.82% | 50.92% | 10/19 |
| temporal-1 | 58.82% | 51.75% | 10/19 |
| jacobian-0.25 | 58.82% | 50.28% | 10/19 |
| jacobian-1 | 58.82% | 50.47% | 10/19 |
| consistency-0.25 | 58.82% | 50.26% | 10/19 |
| consistency-1 | 58.82% | 52.46% | 10/19 |
| trajectory-0.25 | 58.82% | 50.77% | 10/19 |
| trajectory-1 | 58.82% | 49.81% | 10/19 |
| floor-temporal-0.25 | 72.39% | 52.76% | 0/19 |
| floor-temporal-1 | 78.44% | 52.92% | 0/19 |
| floor-jacobian-0.25 | 82.75% | 52.69% | 0/19 |
| floor-jacobian-1 | 88.29% | 53.02% | 0/19 |
| floor-consistency-0.25 | 81.43% | 52.15% | 0/19 |
| floor-consistency-1 | 88.32% | 52.47% | 0/19 |
| floor-trajectory-0.25 | 77.61% | 51.49% | 0/19 |
| floor-trajectory-1 | 77.76% | 52.49% | 0/19 |

## Noise versus strongest explicit alternatives

| Arm | Noise minus alternative, policy-weighted | Noise wins /19 | Equal-table noise advantage |
|---|---:|---:|---:|
| floor-temporal-0.25 | +14.91 pp | 16/19 | +12.87 pp |
| floor-temporal-1 | +11.65 pp | 15/19 | +9.43 pp |
| floor-jacobian-0.25 | +9.49 pp | 16/19 | +8.41 pp |
| floor-jacobian-1 | +6.42 pp | 16/19 | +4.83 pp |
| floor-consistency-0.25 | +10.44 pp | 16/19 | +9.05 pp |
| floor-consistency-1 | +6.66 pp | 16/19 | +5.63 pp |
| floor-trajectory-0.25 | +12.76 pp | 16/19 | +11.04 pp |
| floor-trajectory-1 | +12.21 pp | 17/19 | +11.28 pp |

## Cost and strength

Total counted node ticks include RL forward/backward and auxiliary forward/backward; calibration is separately logged and omitted from ratio. Jacobian direct Frobenius terms, consistency direct parameter gradient and temporal differences add arithmetic beyond node-tick measure.

| Arm | Mean lambda | Mean mixed terminal groups | Additional forward ticks | Additional backward ticks | Counted compute ratio | Equal-table gain |
|---|---:|---:|---:|---:|---:|---:|
| temporal-0.25 | 0.01637793 | 50.3 | 0 | 219,930,624 | 1.50× | +0.76 pp |
| temporal-1 | 0.06551173 | 50.3 | 0 | 219,930,624 | 1.50× | +0.97 pp |
| jacobian-0.25 | 0.003068458 | 53.6 | 0 | 219,930,624 | 1.50× | +0.12 pp |
| jacobian-1 | 0.01227383 | 65.1 | 0 | 219,930,624 | 1.50× | +0.15 pp |
| consistency-0.25 | 0.05564378 | 60.2 | 219,930,624 | 219,930,624 | 2.00× | +0.24 pp |
| consistency-1 | 0.2225751 | 80.5 | 219,930,624 | 219,930,624 | 2.00× | +0.72 pp |
| trajectory-0.25 | 0.006928275 | 48.1 | 219,930,624 | 219,930,624 | 2.00× | +0.58 pp |
| trajectory-1 | 0.0277131 | 49.9 | 219,930,624 | 219,930,624 | 2.00× | -0.21 pp |
| floor-temporal-0.25 | 0.0862328 | 47.8 | 0 | 219,930,624 | 1.50× | +7.80 pp |
| floor-temporal-1 | 0.3449312 | 50.5 | 0 | 219,930,624 | 1.50× | +11.23 pp |
| floor-jacobian-0.25 | 0.01269523 | 61.1 | 0 | 219,930,624 | 1.50× | +12.25 pp |
| floor-jacobian-1 | 0.05078093 | 95.2 | 0 | 219,930,624 | 1.50× | +15.83 pp |
| floor-consistency-0.25 | 0.2058996 | 70.9 | 219,930,624 | 219,930,624 | 2.00× | +11.62 pp |
| floor-consistency-1 | 0.8235985 | 118.0 | 219,930,624 | 219,930,624 | 2.00× | +15.03 pp |
| floor-trajectory-0.25 | 0.0252853 | 49.1 | 219,930,624 | 219,930,624 | 2.00× | +9.62 pp |
| floor-trajectory-1 | 0.1011412 | 50.5 | 219,930,624 | 219,930,624 | 2.00× | +9.38 pp |

## Paired differences by table/seed

| Table/seed | Ordinary | Noise | temporal-0.25 | temporal-1 | jacobian-0.25 | jacobian-1 | consistency-0.25 | consistency-1 | trajectory-0.25 | trajectory-1 | floor-temporal-0.25 | floor-temporal-1 | floor-jacobian-0.25 | floor-jacobian-1 | floor-consistency-0.25 | floor-consistency-1 | floor-trajectory-0.25 | floor-trajectory-1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| b837565e/137 | 84.37 | 92.97 | 84.37 | 84.37 | 84.37 | 84.37 | 84.37 | 84.37 | 84.37 | 84.37 | 84.37 | 84.37 | 90.61 | 92.18 | 84.37 | 91.40 | 84.37 | 84.37 |
| b837565e/271 | 82.79 | 85.94 | 82.79 | 82.79 | 82.79 | 82.79 | 82.79 | 82.79 | 82.79 | 82.79 | 92.97 | 92.97 | 92.96 | 92.96 | 92.96 | 92.96 | 89.84 | 89.84 |
| d9f5bc84/137 | 28.93 | 100.00 | 28.93 | 28.93 | 28.93 | 28.93 | 28.93 | 28.93 | 28.93 | 28.93 | 73.44 | 84.38 | 99.22 | 99.99 | 96.87 | 99.99 | 99.16 | 93.75 |
| d9f5bc84/271 | 37.96 | 40.05 | 37.96 | 37.96 | 37.96 | 37.96 | 37.96 | 37.96 | 37.96 | 37.96 | 31.68 | 37.98 | 39.47 | 36.04 | 38.64 | 32.00 | 37.58 | 36.48 |
| 9a0acf84/271 | 99.99 | 100.00 | 99.99 | 99.99 | 99.99 | 99.99 | 99.99 | 99.99 | 99.99 | 99.99 | 99.99 | 99.94 | 100.00 | 100.00 | 100.00 | 98.41 | 100.00 | 98.21 |
| bb128e68/137 | 32.81 | 99.94 | 32.81 | 32.81 | 32.81 | 32.81 | 32.81 | 32.81 | 32.81 | 32.81 | 93.75 | 85.22 | 100.00 | 99.99 | 100.00 | 91.32 | 100.00 | 91.71 |
| bb128e68/271 | 34.35 | 82.81 | 39.06 | 48.43 | 40.63 | 50.87 | 41.41 | 54.08 | 40.53 | 39.84 | 46.09 | 52.38 | 53.20 | 55.47 | 58.61 | 68.58 | 39.84 | 47.63 |
| 31bbc83e/271 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| bf94a6d4/137 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 96.31 | 96.87 | 100.00 | 100.00 | 100.00 | 98.22 | 99.98 | 99.18 |
| bf94a6d4/271 | 44.66 | 52.85 | 36.82 | 39.10 | 43.19 | 41.42 | 38.24 | 38.48 | 43.51 | 43.25 | 36.82 | 39.10 | 43.19 | 41.42 | 38.24 | 38.48 | 43.51 | 43.25 |
| 544832dd/137 | 44.76 | 95.20 | 42.62 | 41.47 | 47.52 | 44.62 | 43.82 | 50.93 | 42.55 | 40.92 | 43.95 | 45.91 | 44.59 | 43.47 | 42.04 | 42.56 | 43.92 | 51.64 |
| 544832dd/271 | 70.22 | 67.97 | 67.64 | 57.16 | 59.26 | 56.00 | 61.24 | 61.30 | 60.83 | 55.59 | 59.57 | 60.07 | 63.04 | 63.31 | 55.21 | 59.68 | 56.44 | 60.68 |
| 41f930c7/137 | 41.00 | 88.89 | 41.00 | 41.00 | 41.00 | 41.00 | 41.00 | 41.00 | 41.00 | 41.00 | 51.84 | 80.44 | 67.75 | 100.00 | 71.10 | 95.35 | 64.21 | 57.91 |
| 69ad1bb8/271 | 24.92 | 31.03 | 39.42 | 31.15 | 30.25 | 26.14 | 29.94 | 17.49 | 36.41 | 24.12 | 39.42 | 31.15 | 30.25 | 26.14 | 29.94 | 17.49 | 36.41 | 24.12 |
| f26dbf5b/137 | 49.38 | 94.53 | 49.38 | 49.38 | 49.38 | 49.38 | 49.38 | 49.38 | 49.38 | 49.38 | 52.40 | 58.16 | 67.97 | 83.59 | 68.73 | 87.50 | 55.80 | 70.79 |
| f26dbf5b/271 | 55.82 | 73.46 | 60.39 | 69.56 | 60.27 | 58.64 | 60.94 | 68.99 | 60.85 | 68.79 | 70.24 | 67.10 | 63.28 | 71.09 | 68.74 | 68.88 | 70.03 | 67.75 |
| cea18f11/137 | 30.96 | 100.00 | 30.96 | 30.96 | 30.96 | 30.96 | 30.96 | 30.96 | 30.96 | 30.96 | 47.16 | 64.05 | 69.53 | 78.17 | 61.59 | 96.08 | 45.18 | 55.40 |
| cea18f11/271 | 31.12 | 31.25 | 29.94 | 30.35 | 29.34 | 31.25 | 31.25 | 31.25 | 29.69 | 31.25 | 30.44 | 32.03 | 31.25 | 31.25 | 31.25 | 31.25 | 31.25 | 31.25 |
| 9932f9e8/271 | 45.63 | 45.16 | 42.43 | 48.52 | 42.10 | 45.31 | 45.47 | 49.59 | 42.58 | 44.52 | 48.33 | 48.59 | 45.45 | 44.99 | 45.33 | 45.31 | 41.98 | 46.10 |

Ordinary mean mixed terminal groups: 46.5, noise: 1213.7. The auxiliary objectives are not rewarded for task correctness of noisy trajectories; their clean terminal objective stays matched.

## Interpretation

Local Jacobian Frobenius regularization is not a certified global contraction. The local consistency target is detached (semigradient), the separate full trajectory consistency intervention instead backpropagates through a noisy twin, with all clean intermediate targets detached. Neither is a reproduction of the cited published algorithmic reasoning method. Calibration estimates relative auxiliary strength once at the fork, and the fixed coefficient is not retuned to held-out data. Conclusions apply to these controls, strengths and this matched finite-operation protocol only.

### Finding

This is not a clean win for a uniquely necessary noise mechanism. When
explicit penalties are calibrated to a nonzero gradient scale, they achieve
most of the noise improvement (best predefined Jacobian arm +16.86 pp,
local consistency +16.62 pp, noise +23.28 pp). On local clamp the latter
two slightly exceed noise, despite lower whole-graph accuracy. The
10/19 initially saturated checkpoints account for most of the explicit
regularizer improvement: Jacobian and one-step consistency reach 88.29%
and 88.32% versus noise 90.23% and ordinary 58.82%. The remaining nine
checkpoints show substantially smaller explicit-penalty benefits than
noise; this is descriptive conditioning on a pretreatment gradient
diagnostic. Thus local stability is plausibly part of a common explanation,
while noise-driven reward-bearing perturbations may also supply a distinct
benefit. These tests do not prove that stability is sufficient or that the
remaining benefit is uniquely attributable to RL exploration.
