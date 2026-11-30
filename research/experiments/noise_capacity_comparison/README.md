# Capacity, supervision, architecture and set/logic extensions

Hypothesis: noise reduces the hidden width needed for reliable extrapolation
of computations already shown to benefit. Train NAND, 3-value min/max,
set union/intersection, cyclic tournament, and bounded min-plus with widths
2,4,8,16,32, three seeds, four objectives (ordinary/noisy terminal RL;
ordinary/noisy terminal-label CE). Same input distribution, output architecture,
updates, and node-tick budgets within each width; report parameter counts,
actual node-ticks and matrix-multiply FLOP estimates (not timing equivalence).
Native six-tick and noisy-free OOD evaluations. All compare after common
1800-update prefix within objective. No intermediate targets; CE has labels.
Untied six-layer comparison for NAND/minimax/RPS at width16, two seeds,
four objectives, identical per-tick compute but larger parameter count.
For held-out longer execution, repeat the sixth layer; this is explicitly
an extrapolation heuristic and not the same architecture as tied recurrence.
Additional noise .1 arm at width16 in five domains.
Extended domains: 8- and 16-valued min/max, extended set operations
(union/intersection/difference/symmetric difference/complement over 2 or 4
elements), and 2x2 binary relation union/intersection/composition. Three
seeds, width32, four objectives. Report failures as well as successes.
Class-balanced exact conditional sampling as in the previous screen.
