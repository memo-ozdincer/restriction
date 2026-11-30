# Hidden-noise follow-up wave 2: established puzzle mechanics and scale

Registered before full training. First wave shows distinct benefit beyond
six trained computation ticks on exact final-carry arithmetic, while
corridor gains are sensitive to noise independence and gradient path.
Test whether this transfers to more established verifiable problem
families, especially real multi-action tasks, rather than repeating
more seeds. 40 training runs plus 20 frozen arithmetic extended sweeps:

- 12 native push-Sokoban runs (small generated 1/2 box layouts, exact
  walking-to-push macro and primitive replay; not public Boxoban/full
  DRC reproduction). Ordinary qualification strong, long-scale headroom.
- 16 native sliding-tile runs (2x3, all 360 feasible states exact;
  ordinary competence 98.5–99.9% on training-distance roots vs 20.9–32.8%
  at greater distance).
- 12 Lights Out runs, exact GF(2) terminal rules. Ordinary only partially
  competent, so larger-board negative would be a floor diagnostic.
- 20 frozen arithmetic policies extended to 64,128,256-bit carry, using
  arbitrary precision independent verifier and new fixed banks; no
  tuning, compare identical inference depth. Source weights are the
  20 results in ../noise_aggressive_panel/results/noise_cross_domain/results;
  staged remotely as policies with exact file checksums.

No action/goal/reward changes within any family. Cross-domain differences
are not a controlled architecture comparison. Native inference and
extended inference results distinct. Exact plans in individual READMEs.

Submission: initial sbatch rejected because another user-session debug
job (2978495) was active; verified it subsequently completed and queue
empty before retry. Job 2978499 accepted on def-zhijing/debug, 192 CPUs,
40-minute limit. Snapshot 5d73108; all 42 staged hashes checked; 15
local unit tests passed. Remote
/scratch/memoozd/rrl/noise-cross-domain-20261130-5d73108.

## Partial completion and recovery

Job 2978499 finished in 50s but returned exit1 because the Sokoban CLI
shadowed its board-generation function with a local variable (before any
training). The other three families completed and passed their audits:
16 sliding-tile, 12 Lights Out, 20 frozen arithmetic policies. Retrieved
and hash verified all 48 records; no reason to repeat them. Corrected
Sokoban variable name and added actual subprocess CLI smoke covering
all three modes; no experimental settings changed. Retry only missing
12 runs, new isolated source snapshot.

### Extended carry

All four high-noise policies trained on five-bit operands with six
thinking steps, same weights as first wave. Arbitrary-precision
verification and independent scalar ripple verifier agree, no noise.

| Width | Inference ticks | Ordinary balanced | Noise .30 balanced | Ordinary full-propagate | Noise .30 full-propagate |
|---|---:|---:|---:|---:|---:|
| 64 | 128 | 73.0 | 99.6 | 60.9 | 84.9 |
| 128 | 256 | 72.4 | 100.0 | 50.8 | 84.2 |
| 256 | 512 | 71.1 | 99.95 | 50.4 | 84.35 |
| 256 | 1028 | 81.6 | 99.95 | 75.0 | 84.35 |

At 256/512, balanced sampled 512/512 high-noise vs 364/512 fixed;
full-propagation 432/512 vs 258/512. Full-propagation per-seed
high noise [64,128,128,112]/128; fixed [64,66,64,64]. The effect
is robust across paired seeds on balanced tasks, not every model
handles worst-case full-width carry. Low noise .03 also attains
95.3% balanced at 1028 ticks and .1 attains 87.5% full-propagate.
The native six-tick task at width256 is structurally impossible for
full propagation; increased inference compute is necessary in both arms.

### Sliding tile

Exact all 360 solvable 2x3 states, 12-action native horizon:
fixed .9989/ .2533 on distance1–6/7–12, noise .1 .9990/.2720,
noise .3 .9992/.2494, calibrated logit .9991/.2872. At 18 ticks,
harder 7–12 accuracy fixed .1532, noise .1 .1412, noise .3 .1394,
logit .1564. No compelling extrapolation; all degrade with excess
thinking. At 24 moves and distances13–21, success remains ~1–2%.
Action sequence length and hidden thinking length are different axes.

### Lights Out

Native exact 2x2/2x3: fixed 36.6/30.3%, hidden noise 41.9/39.9%,
behavior-matched clean-Jacobian 46.7/47.1%. At 18 ticks 2x3:
fixed 16.3%, hidden 19.0%, matched 44.7%. All larger board families
still near floor; output/gradient control exceeds full hidden treatment
on native learning. No evidence of general parity solver.
