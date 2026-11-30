# Binary sorting: held-out length extrapolation fails, but partial skill changes

All 16 archived final policies loaded without updates. Matched fork hashes,
task stream hashes, and attempt/forward/backward budgets pass the registered
audit. Independent local replay of all 1,152 evaluation panels matches
every sampled and greedy count; maximum probability/mean-bit roundoff
1.24e-7. See replay_analysis.py/json. Verify greedy words independently
via Python sorting and both terminal requirements (monotonicity and
count conservation).

Mean exact expected whole-word correctness (%), four paired seeds,
uniform random bit vectors and noise-free inference:

| Width / ticks | Ordinary | Hidden .1 | Hidden .3 | Logit |
|---|---:|---:|---:|---:|
| 5 / 6 | 96.85 | 99.96 | 99.87 | 94.27 |
| 8 / 12 | 62.07 | 25.72 | 15.08 | 57.41 |
| 16 / 32 | 2.10 | 2.98 | 2.72 | 6.25 |
| 32 / 64 | .32 | .53 | .01 | .98 |
| 32 / 128 | .29 | .28 | .05 | .98 |

All length32 methods remain near zero; high hidden noise improves native
already-high accuracy but strongly reduces moderate length8 extrapolation.
At width8/12 balanced-count stress ordinary66.23%, hidden.1 21.69%,
hidden.3 6.55%, logit56.54%; alternating stress ordinary99.23%, hidden.1
27.13%, hidden.3 .12%, logit87.99%. Alternating width16 and32 near zero
for all. This is a substantive negative result for a genuinely competent
multi-output binary sorting task.

## Distinguish sorting order from count conservation

Fresh frozen diagnostic motivated by universally weak longer whole-word
performance: does the policy fail monotone order, exact multiplicity,
or both? Use exactly the archived banks and native thresholded readout,
no fitting, updates or projected outputs.

Mean greedy metrics (% except count MAE = mean absolute difference in
number of ones between predicted and input words) on random width32 at64
ticks:

| Condition | Monotone | Exact count | Both correct | Count MAE |
|---|---:|---:|---:|---:|
| Fixed | 57.03 | 2.93 | 0.39 | 9.128 |
| Hidden .1 | 18.95 | 3.61 | 0.59 | 6.982 |
| Hidden .3 | 1.46 | 9.96 | 0.10 | 3.437 |
| Logit | 60.55 | 3.03 | 0.98 | 7.631 |

High noise substantially reduces count error but loses sorting order.
This split is more marked on width32 alternating stress: fixed75% monotone,
0% exact count, MAE10.5; high noise0% monotone, 25.98% exact count,
MAE1.461. The logit control is entirely monotone but never correct count
on this two-phase stress bank. These are not alternative successful
algorithms; they suggest distinct partial computational behaviors shaped
by training conditions. Alternating examples comprise just two distinct
words, so do not treat repetitions as independent. Neither intervention
reliably learns the joint distributed global count and ordering task.
