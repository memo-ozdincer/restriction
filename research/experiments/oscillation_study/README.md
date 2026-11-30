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
