# Cross-frontier raw-update witness (posthoc, no new run)

The explicit negative-credit term does not simply improve or degrade competence globally. At the high LR (3×), signed and matched-positive unanchored arms use identical positive coefficients and start from identical weights, but their paths diverge. These are fixed training-only 256-root native exact DP probabilities, not held-out accuracy.

| Arm | Step | Before q | After q | Current gradient L2 | Actual update L2 |
|---|---:|---:|---:|---:|---:|
| positive 3× | 13 | 97.7589% | 97.4264% | 17.4312 | .030060 |
| signed 3× | 13 | 94.7089% | 80.8897% | 15.9107 | .031846 |
| positive 3× | 29 | 89.2779% | 88.5771% | **0** | .020872 |
| signed 3× | 29 | 28.5957% | 23.9559% | **0** | .030958 |

Both no-anchor arms have twelve exact zero-gradient steps at the same registered bank positions. Step 29 is the worst zero-gradient drop for signed 3×; step 33 is the worst for positive 3× (86.3426→85.4576%). Some zero-gradient steps improve, so a zero current gradient is not itself a guarantee of harm. The large signed failure starts with active gradients, and the zero-gradient drift subsequently compounds it; the comparison at step 29 is between already divergent weights and moments, not a causal isolated signed-term experiment. Anchoring at LR1 yields substantially better retention in the signed arm than the matched positive-only arm; at LR3 anchor is insufficient to avoid signed overtraining.

This satisfies the council's *retention-tradeoff trigger* for considering the parked cross-frontier replay. It does not prove that removing negative credit or momentum preserves capability, or identify a universal direction of effect. A legitimate follow-up would replay fixed prospective update checkpoints and split the exact same pre-update weights/moments into positive-only, negative-only, full, and zero-current-gradient branches; all compared with skip and matched displacement. In parallel, use training-only calibration to compare signed and anchored RFT at the same achieved retention before the disjoint evaluation. The current 3-point held-out grid is not sufficient to decide the latter. No additional compute launched for this note.

Source: archived all-arm report.json histories, fixed training competence panel, exact gradient and actual displacement logs. All observations above were selected descriptively after the run and are not independent confirmatory endpoints.
