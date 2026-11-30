# Frozen internal-noise dynamics audit

Preregistered before running: does the observed extrapolation gain reflect persistent goal-information transmission, suppression of irrelevant disturbances, or merely a lucky choice of iteration depth? Compare all four paired fixed and hidden-noise seeds, same untouched weights from the completed corridor panel. Also inspect noise-to-fixed and exceptional snapshot seed42 as secondary reference. No training, weight tuning or selection. Fresh matched banks generated from fixed seeds; 64 depth-2 long corridors (edge 4..6), 64 deeper long corridors (depth3, edge3..4). For each, sweep root and full exact success over ticks 1..128. Full solution probability is product of correct junction probabilities, with zero hidden restart at every decision, independently replaying correct paths through explicit native edges. Goal-swap targets selected uniformly from opposite root side. Measure goal signal vs equal-norm perturbation sensitivity, distances along actual graph. A transient disturbance at original goal cell after six ticks is matched to the norm of the goal-swap latent difference at that cell, direction random. Compare root-channel norm and correctly oriented logit difference under swap and noise. Observe temporal dynamics (last-step and two-step differences, action stability). Evaluate local Jacobian spectral radius on an ideal homogeneous interior chain using periodic Fourier eigenmodes; nonlinear behavior is primary. Local linearization is descriptive and may not represent actual graph. All measurements evaluation-only, no intervention claims.

Outcome-driven follow-up registered before running: exceptionally robust noise/snapshot seed42 shows strong persistent goal-swap signals and rejection of random transient goal-node perturbations. The preceding comparison used sustained external goal input versus a transient disturbance, so cannot establish selectivity by itself. Compare an equal-norm transient true-goal-derived latent pulse against eight isotropic matched pulses on the identical no-goal observation. No-goal is diagnostic-only, scoring the branch that would reach the absent original target. At tick six copy the exact goal-node state from the true-goal computation into the no-goal run; thereafter both intervention arms see identical no-goal input. Test whether a learned directional latent signal itself initiates a persistent propagating wave, rather than requiring continuous external goal forcing.

## Results

All 17 weight artifacts replayed; 102 probability panels cross-checked by original evaluate, maximum absolute probability error 1.18e-8; correct paths explicitly primitive-replayed. No additional RL.

Fresh 64 long and 64 deep-long boards:

| Weight artifact | Long 6/18/32/64/128 | Deep 6/18/32/64/128 |
|---|---|---|
| fixed42 | .429/.250/.250/.250/.250 | .275/.184/.124/.125/.125 |
| hidden-noise42 | .398/.958/.982/.990/.991 | .254/.747/.839/.850/.840 |
| hidden-noise43 | .447/.545/.514/.514/.514 | .271/.387/.351/.258/.258 |
| hidden-noise44 | .403/.496/.499/.500/.500 | .254/.317/.349/.352/.352 |
| hidden-noise45 | .393/.386/.386/.386/.386 | .251/.250/.250/.250/.250 |
| variable42 | .450/.731/.773/.773/.773 | .275/.511/.496/.496/.496 |
| same-snapshot42 | .383/.999/.933/.999/.995 | .252/.998/.918/.999/.995 |

Thus hidden-noise42 and snapshot42 show robust long-run extrapolation, not merely favorable isolated depth. Other three noise policies fail on a substantial fraction of these difficult diagrams. At 128 ticks, long-board hidden-noise42 goal-swap L2 distance10=4.447, oriented root logit swap effect 11.783; fixed and most other noise seeds effectively zero. Interior homogeneous fixed-point linearized radius .357 noise42 vs .553 fixed42, contrary to a simple hypothesis of increased linear gain. Variable42 has .281, snapshot42 .889. These values describe an ideal uniform interior orbit, not the full nonlinear graph. Hidden-noise42 and snapshot42 still have RMS tick-to-tick changes at 128, .036 and .013 respectively; high success is not identical to a globally stationary hidden state.

### Matched transient pulse

At six ticks, with external target absent, copy the goal-cell hidden vector from true-goal run; all other cells and subsequent inputs match no-goal control. Eight independent random unit directions scaled to the same goal-cell difference norm. At 128 ticks on long bank:

| Model | Sustained goal margin effect | Transient goal-derived margin effect | Random pulse mean absolute effect |
|---|---:|---:|---:|
| fixed42 | 0 | 0 | 0 |
| hidden-noise42 | 5.997 | .00163 | .00734 |
| variable42 | 4.847 | .00002 | .00000 |
| snapshot42 | 5.498 | 7.224 | 1.207 |

The goal-derived direction in snapshot42 is sufficient to induce a sustained correctly oriented root signal long after external cue removal. This is qualitatively distinct from hidden-noise42 (which can transmit a sustained input robustly but does not transmit this matched single-pulse intervention). Random pulses are not completely rejected by snapshot42 and the signal appears attractor/wave-like; no claim of general semantic reasoning or mechanism in all seeds.

Reproduce:
```
OPENBLAS_NUM_THREADS=1 python3 audit.py
OPENBLAS_NUM_THREADS=1 python3 verify.py
OPENBLAS_NUM_THREADS=1 python3 pulse.py
```
