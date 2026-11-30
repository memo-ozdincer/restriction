# Variable readout horizon after counterfactual deliberation

## Registered hypothesis (before training)

The completed 29-run replication established sustained confident reversals
in many stale-goal/retained-state policies, with no comparable late flips in
unchanged-goal controls. Jittering the old/new boundary while preserving a
single total horizon did not consistently prevent oscillation. The next
mechanism hypothesis is **fixed total readout timing**: the terminal objective
can be solved by a phase-conditioned computation when gradient is received at
exactly 12 recurrent ticks. Varying total readout horizon while matching
mean active computation may make this shortcut unhelpful and favor stable
computation. Contrasting stale vs unchanged goal and erased vs retained
boundary generalizes this test beyond one historical oscillatory seed.

Use exactly the four historical source policies and fresh matched offset1000
streams from the replication. Four variable-horizon arms: same/replan goal
conditioning (the latter draws a 50% stale-goal mixture exactly as before)
crossed with none/20% boundary erasure. Old observation duration fixed at six.
True observation duration per rollout in 3..9 ticks. Within each group of four,
draw two magnitudes d from 0..3 with P(d=0)=1/7, P(d=1,2,3)=2/7 each. Randomly
permute [6-d1,6+d1,6-d2,6+d2] using dedicated schedule RNG. Every group and
decision has exact mean six new ticks, uniform marginal (each integer 3..9)
and same 12 mean total recurrent steps. The action/board/alternate-goal
random streams, optimizer, terminal verifier, training distribution, seed
offset, groups, batch, updates and initial weights are identical to previous
replication. 16 new training runs (4 arms x4 seeds); no significance-only
replicates. Same fresh Adam as earlier.

The recurrent operator is vectorized and padded to nine new ticks; masked
inactive steps preserve state/gradient. This incurs 15 padded forward and
backward tensor operations per decision but exactly 12 active steps averaged
within each group. All four variable arms and a fixed padded equivalence
control have identical padded budget. Unit tests must show fixed new6
using cap9 is bitwise equal in forward/gradient/reward to the prior
fixed new6/cap6 implementation. If this passes, no redundant 16 fixed
training runs are necessary; the existing final fixed weights are valid
numerical comparators (prior physical padded work was only 12 ticks,
explicit accounting difference, not a claim of matched executed FLOPs).
Fixed controls are ordinary12, replan, replan_interrupt, same_interrupt.
Their exact source records are staged in fixed_results/ and evaluated with
the same frozen diagnostics as the variable arms (no training or optimizer).

Main outcomes: per-board >=3 alternating confident <=.2/>=.8 crossings
at fresh constant-input root ticks61–120 and stale6 root traces; native
12-tick exact full-board success and mean 9–15-tick success on same-scale,
longer and long board banks. Report each inference tick separately and use
identical compute schedule comparisons. Lower oscillation alone is not an
improvement: poor terminal competence or flat chance readouts may indicate
undertraining. Also report root confidence by tick, strict-alternation
counts, best period-lag proxy, and 18-tick long extrapolation. For longitudinal
interpretation, record root metrics before training and at 100/200/300
updates. Use exact previous main/stress banks for comparability, no evaluation
feedback into learning or acceptance filter. All terminal success replays
remain independent of the policy evaluator. Distinguish deterministic
frozen diagnostic and actual training environment.

Decision: if variable total horizon suppresses flips while retaining native
competence, this supports readout-phase specialization as causal factor;
if flips persist, fixed readout duration is insufficient explanation; if
competence collapses, result is inconclusive on robust computation. Report
paired seeds rather than a new population claim.
