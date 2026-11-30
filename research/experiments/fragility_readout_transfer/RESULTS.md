# Readout-only short-horizon specialization

Completed records: [fragility panel results](../fragility_panel/results/fragility_readout_transfer/results).
All arms begin with exactly the same transplanted noise-trained recurrent
backbone and ordinary readout for each paired stream. Training uses only
four recurrent ticks and whole-word terminal correctness.

| Treatment | Width3/4 | Width5/4 | Width5/6 | Width32/64 |
|---|---:|---:|---:|---:|
| Frozen hybrid | 94.01% | 82.82% | 98.48% | 99.18% |
| Full ordinary | 98.90% | 90.39% | 92.47% | ~0% |
| Readout-only | 99.31% | 88.65% | 99.12% | 98.36% |
| Fixed random 34-coordinate mask | 95.62% | 86.08% | 98.28% | 22.19% |

Each value is mean exact whole-word correctness over three paired donor
streams. Four-tick width5 includes structural causal limitations and cannot
be interpreted as an attainable 100% target. Shorter fully reachable
width3 is particularly informative: readout-only specialization improved
accuracy from 94.0% to 99.3%, retaining width32 98.25/98.64/98.21%. Full
updates collapse width32 in every stream; random mask results
34.24/2.95/29.38% despite the same number of trainable coordinates.

This is evidence of a compound procedure in which a portable acquired
recurrent computation can be held fixed while terminal RL adapts the generic
readout to the native budget. It does not establish how to discover such
a decomposition in large language models, nor preservation of an ability
when all weights must remain trainable. The original noise30 donor and hybrid
at initialization are included in each record. Fresh Adam is identical in
all arms; masking is enforced exactly each update.

Independent local audit reloaded all 12 endpoints, checked paired task,
RNG, donor and budget provenance, blocked-coordinate bitwise invariance
and zero moment state, endpoint hashes, 48 exact evaluator panels. All
sampled/greedy counts match, max exact discrepancy 1.89e-7 across hardware.
No extra training.
