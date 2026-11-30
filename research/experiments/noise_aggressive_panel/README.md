# Aggressive hidden-noise follow-up, first wave

User requested immediate experiments and cross-domain tests. The motivating
finding is improved noise-free extrapolation beyond six training ticks.
See ../../INTERNAL_NOISE_RESEARCH_PROGRAM_2026-11-30.md.

First wave has 80 training runs: 44 noise-localization and geometry arms,
16 exact optimizer continuation arms (four shared reconstructed prefixes),
20 binary-carry arithmetic cross-domain arms. All compare unchanged terminal
objective and within-family matched compute. New training addresses specific
mechanisms (internal vs final perturbations, gradient path vs behavior,
noise amplitude/support, retention with or without Adam continuity and
cross-domain carry computation); not redundant seed scaling. Frozen
dynamics audit separate and no training. A Sokoban game pilot is under
development separately; no claim of DRC replication.

Trillium SSH verified tri-login02; def-zhijing valid; no active jobs at
initial check. One 192 CPU debug node, same NumPy/SciPy stack.

Submission job 2978483, def-zhijing/debug, one 192-CPU node,
30-minute limit. Source a30b5bd; all 22 staged files hash verified,
14 local tests passed. Remote /scratch/memoozd/rrl/noise-aggressive-20261130-a30b5bd.

## First-wave results

Job 2978483 completed exit 0 in 50s on tri0013. All 80 training records
and four exact common optimizer checkpoint records retrieved; artifact
hashes checked. 44 localization and 20 arithmetic runner audits passed.

### Localization

Four-seed noise-free mean exact longer corridor success (%).

| Treatment | 6 ticks | 18 ticks | Very long 48 ticks |
|---|---:|---:|---:|
| Fixed | 84.7 | 61.7 | 36.1 |
| All-tick post-tanh .1 | 84.1 | 92.5 | 59.6 |
| Early 1–5 only | 88.6 | 76.2 | 40.4 |
| Final only | 76.0 | 83.8 | 45.5 |
| Final only equal nominal dose | 81.0 | 63.4 | 40.8 |
| Clipped post-tanh | 85.6 | 89.1 | 42.3 |
| Preactivation | 86.4 | 91.7 | 43.7 |
| Low .03 | 81.1 | 87.6 | 49.2 |
| High .3 | 89.0 | 86.7 | 48.2 |
| Noise shared across rollouts | 84.1 | 64.2 | 38.2 |
| Exactly behavior-matched clean-Jacobian surrogate | 71.6 | 62.3 | 34.3 |

All historical fixed/all results reproduce exactly; matched treatment
samples identical conditional noisy action probabilities at identical
weights but differentiates the clean computation instead. It is not
ordinary policy gradient, so isolates the gradient path/estimator rather
than proving exploration irrelevant. Shared noise result suggests role
of independent latent perturbations or within-group gradient statistics.
Clipping and preactivation positive indicate values outside tanh range
not required. Early-only and final-only weaker than all, but final-only
can help; avoid claiming solely propagation noise explains everything.

### Arithmetic cross-domain

Terminal exact final carry only, NOT full addition. Train width5, six
ticks; initial ordinary checkpoint qualified 97–99%. Four paired seeds,
independent verifier and noise-free evaluation.

| Mode | Width5 /6 | Width16 /24 | Width32 /48 | Width32 all-propagate /64 |
|---|---:|---:|---:|---:|
| Fixed | 99.86 | 84.05 | 75.50 | 61.63 |
| Noise .03 | 99.68 | 86.51 | 78.98 | 61.16 |
| Noise .10 | 99.89 | 94.79 | 87.06 | 67.31 |
| Noise .30 | 99.87 | 99.94 | 99.50 | 87.96 |
| Logit control | 98.91 | 80.78 | 72.78 | 51.71 |

Width32/48 seed values fixed [78.3,69.3,88.2,66.3], noise .3
[98.5,99.9,100,99.5]. Full-length carry propagation remains imperfect:
noise .3 [52,100,100,100], fixed [48,50.4,100,48]. This establishes
cross-domain compute extrapolation for this narrow learned arithmetic
operator, not full algorithm generalization. Directed local recurrence
imposes causal depth limit; the new larger inference depth is charged
equally across arms. Logit control approximately matches .1, not .3
behavior; dose-matched .3 output control remains untested here.

### Retention

Historical weights exactly reproduced across all four seeds (max
difference 0, original training wins identical). Evaluation n=128
rather than historical 256; thus baseline bank metrics slightly differ.
Full Adam moments, counters and RNG state saved. At fork mean original
long18 60.0%, fresh_long32 59.4%; seed42 long18 97.4%.

| Continuation | Final original long18 | Final fresh long32 |
|---|---:|---:|
| Noise, retained Adam | 46.2 | 42.9 |
| Fixed, retained Adam | 45.1 | 45.1 |
| Noise, reset Adam | 50.3 | 48.1 |
| Fixed, reset Adam | 38.0 | 37.4 |

At first continuation update all four retained-Adam seeds have zero
current gradient but move due to historical momentum. Fixed-retain
across 800 branch updates: only 26 nonzero-gradient, 772 zero-gradient
parameter-moving. Seed42 loses much of original long-range ability
even with continuous noise and retained optimizer; fragility not solely
restart artifact. See separate retention audit for precise trajectories.

Frozen dynamics audit in ../noise_frozen_dynamics; second wave will
test native Sokoban, sliding-tile and Lights Out plus substantially
larger frozen arithmetic widths. No additional seeds solely to polish
already-known findings.
