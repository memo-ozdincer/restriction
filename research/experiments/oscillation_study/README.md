# Recurrent computational oscillation investigation (2026-11-30)

Motivated by [original selected seed45 result](../internal_replan_followup/README.md):
replan+interruption appears to solve changed-goal puzzles at one computation
schedule while failing unchanged-goal controls. Frozen root readout alternates
between correct and incorrect with extended recurrent ticks. User requested
reproduction and further investigation, explicitly authorizing subagents and
Trillium CPU.

## Questions

- Does the phenomenon persist on individual boards without any change in
  observation, action, weights or hidden noise, or is the aggregate curve
  merely a transient or averaging artifact?
- Do other pre-existing policies exhibit it, and is it specific to the
  training condition? Do not select additional seeds for significance alone.
- Are the hidden states close to a stable periodic orbit, fixed point,
  or persistent nonperiodic/sensitive dynamics? Behavior oscillations
  do not prove mathematical periodicity or chaos.
- Does changing the goal during internal training computation, retaining
  its latent state, erasing at the boundary, or fixed-duration scheduling
  matter? Reproduce exact seed45 configuration to establish implementation
  reproducibility, then use paired new RNG streams and crossed controls.

## Independent frozen investigations

- [Prevalence audit](../oscillation_critique/README.md): all 24 archived
  policies, two fresh banks, every tick through 120. At least three
  confident alternating transitions in ticks 61–120 (cross .8/.2).
- [Dynamics audit](../oscillation_dynamics/README.md): every tick through
  192 on independent banks, per-board full-state lags, perturbation and
  analytic tangent-growth diagnostics. No optimizer or training.
- New reproduction panel to be registered separately after review.

## Frozen results before new training

Two banks, 512 policy-board cases per training condition (4 seeds x
128 boards; boards nested within policy, not independent training seeds):

| Original continuation | Confident late alternations, ticks61–120 | Strong late flips in separate 192-tick audit | Positive finite-time tangent growth |
|---|---:|---:|---:|
| Reset / ordinary6 | 0/512 | 0/512 | 0/512 |
| Noise6 | 0/512 | 0/512 | 0/512 |
| Ordinary12 | 0/512 | 0/512 | 1/512 |
| Replan | 401/512 | 381/512 | 268/512 |
| Replan + noise | 163/512 | 225/512 | 242/512 |
| Replan + interruption | 367/512 | 488/512 | 420/512 |

Different frozen banks/thresholds explain differences between audits;
do not pool them. Original seed45 interruption alternates on all 128
fresh boards in first diagnostic. See [individual-board trace](individual_oscillation.png)
and [prevalence](oscillation_prevalence.png). Most affected hidden
trajectories lack an approximate recurrence lag <=48 at RMS<1e-3.
One replan seed43 shows approximate period2 on 119/128 cases, mostly
tiny action-readout amplitude. Positive finite-time tangent exponents
suggest sensitive dynamics; not proof of asymptotic chaos.

Goal-removed/both-goal diagnostics (not valid solve tasks) show autonomous
dynamics: selected seed45 alternates on 79.7% no-goal boards. On exactly
symmetric trees without any goal, all 24 policies have exactly equal
candidate vectors/readout, but the 10 confidently switching policies
have substantial late hidden state changes (RMS .174–1.000) versus
ordinary controls <=1.9e-5. Goal information modulates the instability;
not evidence of repeatedly forming and revising genuine plans.

## New training submission

Job 2978495, def-zhijing/debug, 192 CPUs, 15-minute requested limit.
Source commit dc480c1. Trillium remote
/scratch/memoozd/rrl/oscillation-reproduction-20261130-dc480c1.
All 12 staged sources/checkpoints/historical reference hashes verified.
Four unit tests passed, local smoke all new arms passed. 29 runs:
exact seed45 reproduction plus 7 paired conditions x4 source checkpoints
with a new RNG stream. See [registered design](../oscillation_replication/README.md).

## Training reproduction result (job 2978495)

Completed exit 0 in 16s, tri0076, 192 CPUs. Retrieved all 29
run JSONs and checksum verified. Historical seed45 replan+interruption
rerun matches every saved weight exactly (max abs delta 0) and
matches training wins. Fresh offset1000 training shows:

| Condition | Late alternations main | Late alternations stress | Familiar12 solve | Longer12 solve | Very long18 solve |
|---|---:|---:|---:|---:|---:|
| Ordinary12 | 0.0% | 0.0% | 100.0% | 84.7% | 46.9% |
| Same-goal interruption | 0.0% | 0.0% | 100.0% | 89.1% | 45.8% |
| Reset after alternate goal | 0.0% | 0.0% | 95.8% | 84.4% | 42.0% |
| Replan | 47.9% | 46.2% | 99.9% | 87.1% | 16.6% |
| Replan + interruption | 40.4% | 38.4% | 98.4% | 87.7% | 25.5% |
| Jitter switch boundary (replan) | 51.7% | 49.5% | 97.3% | 67.1% | 29.4% |
| Jitter switch boundary + interruption | 20.1% | 16.1% | 99.7% | 81.9% | 26.4% |

Each bank: 4 seeds x256 boards, nested policy-board observations.
Late criterion unchanged, ticks61–120. 12 ticks is the *training*
compute for these two-segment arms (reset pays for 12 but reads fresh
six). All true-goal fixed controls zero late switching, all four
replan seeds positive. Changing the internal observation and retaining
state is supported as the causal difference in this controlled setup;
interruption alone insufficient, varying boundary without varying
final readout fails to eliminate. Does not establish a universal
necessary or sufficient condition for recurrent oscillation.
At update0 all arms zero. By updates100/200/300, pure replan
25.0/49.7/47.9%, interruption16.8/52.4/40.4%; controls remain zero.
The policies can solve familiar boards well at the trained readout
despite pathological longer computation. Hypothesis for next targeted
test: variable final readout time at exactly matched mean active budget
might suppress phase-specific dynamics unlike switch-boundary jitter.

Independent local reload of all 29 final weights reproduced 696 exact
episode probability panels and sampled wins (max probability
difference 1.11e-7; zero count differences). All early/late oscillation
fractions matched, max mean-curve discrepancy 1.73e-7. See
[replay records](../oscillation_replication/replay.json).

Separate two-bank 192-tick frozen replication confirms strong flips
in 444/512 pure replan, 261/512 replan+interrupt, 354/512 boundary-jitter
replan, 298/512 jitter+interrupt; 0/1536 across three controls.
All 2048 stale-retention policy-board cases lack approximate recurrence
lag<=48 at RMS<1e-3; 1523/1536 ordinary controls approximate fixed
points. Tangent growth is not synonymous with switching: 678 of
1,357 strong-flip cases have positive finite-time exponent, 679 do not.
Within-treatment correlation can be weak or negative. See
[replication dynamics](../oscillation_dynamics/replication_summary.json).

Averaging the last six readout probabilities improves off-budget
long18 replan 16.6→28.5%, interrupt 25.5→32.2%, but ordinary46.9→46.7%.
At the training readout (12 ticks) familiar performance falls from
99.9→87.1% and 98.4→92.2% respectively. This is consistent with
phase-specific competence, not a superior robust computation rescued
by trivial ensembling. See [adjacent readout audit](../oscillation_critique/adjacent_readout.json).

## Readout deadline follow-up submission

Job 2978505, def-zhijing/debug, 192 CPU node, requested 15min.
Source 4278764; remote /scratch/memoozd/rrl/oscillation-readout-20261130-4278764.
All 28 staged SHA256s verified, 3 local tests and four smoke arms pass.
16 variable-total-duration training runs vs 16 fixed controls remeasured,
avoiding redundant training. Exactly matched mean active ticks; padded
15 vs prior 12 explicit. See [registered design](../oscillation_readout_jitter/README.md).

## Variable total readout result (job 2978505)

Completed exit 0 in 22s, tri0013, 192 CPUs. All 32
result records (16 new + 16 fixed re-evaluations) retrieved and checksum
verified. Main bank means across four paired seeds; late threshold
unchanged. "Mean 9–15" averages full-episode success over fixed tick
budgets 9,...,15; not an independently randomized per-decision test.

| Training | Late flips main/stress | Familiar12 | Familiar mean9–15 | Longer12 | Very long18 |
|---|---|---:|---:|---:|---:|
| Ordinary12 | 0/0% | 100.0 | 100.0 | 84.7 | 46.9 |
| Variable same-goal | 0/0% | 100.0 | 100.0 | 84.1 | 49.7 |
| Same-goal interruption | 0/0% | 100.0 | 100.0 | 89.1 | 45.8 |
| Variable same-goal interruption | 0/0% | 100.0 | 100.0 | 86.1 | 46.0 |
| Replan fixed | 47.9/46.2% | 99.9 | 91.8 | 87.1 | 16.6 |
| Replan variable | 32.0/31.2% | 97.7 | 95.4 | 76.3 | 37.5 |
| Replan + interruption fixed | 40.4/38.4% | 98.4 | 96.2 | 87.7 | 25.5 |
| Replan + interruption variable | 13.6/13.2% | 99.8 | 99.1 | 83.8 | 39.7 |

Variable readout partially reduces phase sensitivity and improves
longer-than-trained inference; no superiority to ordinary on very long
cases. Variable pure replan seed43 still switches on 100% main and
stress boards: a single fixed final decision deadline is not necessary
for oscillation. Variable replan per-seed late [0,100,0,28.1] vs fixed
[29.3,51.6,68.4,42.2]; variable interruption [0,54.3,0,0] vs
[80.9,72.3,8.6,0]. Padded physical work 15 vs 12; active ticks
exactly 12 mean in each rollout group, equivalence of fixed padded
gradient tested before run. Group-relative comparisons with differing
per-rollout compute are part of intervention.

### Interpretation and remaining mechanism question

The distinction is robust within these paired comparisons but not a
universal statement about why every recurrent system oscillates.
Counterfactual stale retention creates harder training, hence many
more nonzero-gradient updates (fresh fixed replan ~146–263 of 300
vs ordinary12 8–17; same-goal interruption 8–32). It remains unresolved
whether conflicting observations specifically induce autonomous
instability, or whether other ways of inducing comparable learning
pressure in an already-competent policy can produce the same effect.
No claim of learned useful backtracking, true proof of chaos, or novel
general-purpose computational algorithm. No claims about LLM token
reasoning or published Sokoban DRC without separate tests.

The result is still interesting: terminal reward can train a highly
competent fixed-budget policy whose internal dynamics do not settle
and whose decision repeatedly reverses with further thinking, even
on constant observations. Goal-free symmetric hidden-state controls
and two independent training streams rule out simple evaluation
artifacts. The next useful question (not launched) would be a matched
learning-pressure control or richer-domain validation, not more seeds.

Local final-weight re-evaluation of 16 new policies matched all 384
6/12/18-tick episode panels and 64 late root trace panels, no sampled
count or late-fraction discrepancies; max exact success difference 9.39e-8,
max mean trace difference 1.73e-7. See [replay](../oscillation_readout_jitter/REPLAY.md).
