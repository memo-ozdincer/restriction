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
