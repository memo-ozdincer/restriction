# A deadline changes which gate gives a trained Transformer access to the shortest circuit

On held-out GL4 matrix **53750**, the two first gates below both leave exactly five gates to the identity. The subsequent policy is identical: sample the frozen four-loop Transformer after each gate. The six-gate and ten-gate criteria prefer opposite directions of the same row addition.

| First gate (source → destination) | Probability of finishing by gate 6 | Probability by gate 10 |
| --- | ---: | ---: |
| 0 → 2 | 82.016% | 96.177% |
| 2 → 0 | 1.546% | 99.996% |

The second gate makes the generous deadline 3.819 percentage points more reliable and the original shortest deadline 80.47 points less reliable. Either gate is on a mathematically shortest path. The learned continuation's ability to execute that path changes. [Gate probabilities, child states, two replayed circuits](margin_witness.json).

## Whole panel

Use the 512 reset roots held out during the original model training. All first-gate scores were computed from their probabilities of reaching the identity under the frozen policy. Report averages over roots, weighting gates within 1e-12 of the highest score in proportion to native probability.

| First gate selected by | Shortest success | Finish by d+4 | Roots with zero shortest access |
| --- | ---: | ---: | ---: |
| Native policy | 55.27% | 98.677% | 0 |
| Native argmax | 56.47% | 98.682% | 101 |
| Uniform among shortest-compatible gates | 68.50% | 99.375% | 0 |
| Best for deadline d | 91.20% | 99.835% | 0 |
| Best for deadline d+4 | 76.85% | 99.996% | 63 |
| Best for d+4 among shortest-compatible gates | 84.16% | 99.936% | 0 |
| Best for fixed deadline 12 | 73.55% | 99.994% | 70 |

The looser oracle substantially improves average shortest success relative to native action sampling. Its downside is concentrated. Compared to the tight oracle, 74 roots lose ≥50 percentage points of shortest success for a positive gain at the loose deadline, eleven gain >0.1 point, four gain >1 point and none gain >5 points. The largest optimality loss, on root 35279, buys a mere 0.0000201 percentage points of deadline success. The first displayed matrix instead maximizes deadline gain among roots losing ≥50 points of shortest success. Both witnesses were selected after examining the panel. [All first-action scores and selectors](per_root.npz) · [Registered comparisons](PLAN.md) · [Full result](result.json).

A simulated finite practice test gave each gate 32 independent binary attempts on each root and sampled the selected first gate using the same tie rule. Averaged across 32 independent panels, scoring only success by d achieved **90.88%** optimality; scoring by d+4 achieved **57.82%** and tied an average of **9.01 of 12** gates for first place. At 256 attempts per gate these were 91.15% and 60.37%. The near-ceiling outcome discards much of the accessible ranking signal. These simulation draws use the exact Bernoulli probability for each outcome. There are no generated Transformer tokens or new training runs. [Finite practice panels](margins.json).

## Scope and reproduction

Use Python with NumPy and run audit.py followed by margins.py in this directory. Local Apple CPU. audit.py loads the shared checkpoint audit named in the registered plan, converts logits to float64 probabilities, verifies every one of 241,920 stored actions by applying the logical row XOR, and constructs an absorbing-identity first-passage recurrence through horizon 18. The all-state shortest probabilities agree with the archived independent audit to 1e-7 absolute tolerance. Source file SHA-256 is in result.json. Exact refers to summing every path, subject to floating-point precision. The finite practice seeds and gates are specified in margins.py. The strongest material trajectory is regenerated using audit.witness on the root with largest deadline benefit among optimality losses of at least 0.5.

The original model has learned weights and held-out reset roots, while intermediate training states can revisit held-out roots. The scoring experiment itself is a privileged counterfactual over a complete small graph; it uses per-root action probabilities under the frozen policy and d-based arms use exact distances. With that graph, shortest-path lookup already constructs an optimum. The funded practical question of achieving these probabilities with less end-to-end search remains open. The full-budget oracle for one controlled first gate is below 100% because subsequent gates are sampled natively. Ordinary practice rollouts could be retained to solve a one-off deterministic root directly. This test isolates reward ranking without claiming a compute benefit or cross-architecture generality. See the [original checkpoint and numeric training caveat](../alphacnot_deep_20261203/looped_access/RESULTS.md).
