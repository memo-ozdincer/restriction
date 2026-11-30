# Calibration degeneracy control (prospective follow-up)

Live calibration logs revealed that some saturated competent prefixes have
zero clean RL gradient over the first 16 calibration batches. A relative
gradient-norm calibration then sets the explicit penalty to zero, weakening
the original comparison. This is an observable methodological issue, not
selection on held-out performance. Preserve all original arms including
zero-strength cases. For all 19 prefixes and all four penalties, run two
additional fixed strengths with lambda = min(100, strength *
max(mean RL norm, .01) / max(mean reg norm, 1e-12)). Thus target raw initial
auxiliary gradient norm is at least .0025 or .01 before cap for weak/dead
clean RL checkpoint. The floor is a prespecified small absolute scale
compared with optimizer's gradient norm clipping at 1. No choice based on
which control worked. Otherwise all training RNG, architecture and reward
same. Four penalties × two strengths, 152 suffixes. Compare every arm
without replacing original relative-calibration results.
