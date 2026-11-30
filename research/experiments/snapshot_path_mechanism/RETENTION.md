# Frozen parameter-path diagnosis of snapshot mark loss

Registered before analysis. Exact snapshot continuation results show
same-42 momentum-only loses long18 .999→.488 with total parameter
movement only .0241, despite discarded newly computed gradients.
Hypothesis: very small recurrent drift moves the goal mark across a
nonlinear propagation threshold, not merely changing the output
readout or shifting an otherwise useful phase. Evaluate frozen original
fork and all six final continuation weights for seed42 (the selected
exceptional case) on an independent 64-board depth2 long bank (88131).
Measure true/no-goal cut amplitudes and root correct across every tick
through 64, exact full solve at 6/18/32/48, and clipped original same-42
mean-direction pulse at doses .5/3/4/5.8/7 in the no-goal state at18
followed by 1..32 ticks. Opposite-side placement and zero-pulse baseline.
Compare to each policy's own inferred direction as timeline audit did.
Does a drifted policy still propagate the original signal when
initialized, or does its regenerative dynamics itself disappear?

For the pure momentum endpoint (smallest drift and no new reward
gradients), audit linear weight interpolation from original to final
at fractions 0,.01,.03,.05,.1,.2,.3,.5,.75,1. This is not the actual
optimizer trajectory and no training/optimization. Separately splice
each original block (self,near,obs,bias,out) into momentum endpoint,
and each final block into original, keeping others unchanged; compare
whole recurrent block vs output-only. Record parameter drift norms,
no-goal baseline and heldout exact metrics. Frozen splicing may
create non-native combinations and cannot attribute a training gradient
to a single block. We need identify whether inference-time capacity is
lost or merely delayed/readout-miscalibrated. No intervention claim.

## Outcome-motivated decision-local spillover audit

The parameter drift experiment revealed that momentum-only endpoint
retains native cut norm5.757 and clipped original pulse separation
~1, but full long18 falls to .487 despite first-choice correctness .995.
This is not a loss of local regenerative capacity. Before inspecting
the next diagnostic, test whether a persistent signal spreads into
both competing candidates by subsequent decision computation, making
it impossible to distinguish the path. At both exact-optimal junctions,
reset hidden to zero as native inference does, set only current
position marker, compare no-goal baseline vs true-goal hidden
trajectory for correct and opposite candidate nodes over ticks 1..64.
Report their mean latent norms, directional projection on independent
origin mark, oriented margin, and conditional correct action
probability. Full exact success validates product of per-example
conditional action probabilities. Compare original seed42, momentum
endpoint, original self/near restored, and all continuation final
weights. Test two junctions independently; a correct root does not
imply correct full route under additional thought.

## Results

The smallest drift (momentum-only) does **not** erase the portable
signal. Original native separator norm5.801, endpoint5.757;
independently estimated mark cosine .99975. Original clipped
pulse max separation .811, endpoint1.000. At native 18-tick root,
original .999, endpoint .995, but full task .999→.487. At32/48
full falls .249/.250 and root eventually reaches chance. Therefore
observing one root/one pulse would have wrongly concluded capability
retained.

Linear interpolated weight path to momentum-only endpoint (not
actual optimizer trajectory) keeps full18 .998+ until .75 fraction,
then .487 at endpoint. Both recurrent weight blocks matter:
restore original self or near matrix alone into momentum endpoint,
full18 .998/.999; restore output .486; restore observation .517;
restore bias .525. Putting any one endpoint block into original
does not reproduce failure, indicating interacting recurrent
block change. L2 drift overall .02410: self .01585, near .01556,
obs .00808, bias .00300, out .00365.

**Confirmed boundary failure / spillover:** at the second junction
after resetting local computation as native solver does, correct
and competing candidate projections on the original mark:

| Policy | Root correct18 | Second correct18 | Correct candidate projected mark | Wrong candidate projected mark |
|---|---:|---:|---:|---:|
| Original | .999 | .999 | 4.873 | -.038 |
| Momentum-only | .995 | .489 | 5.759 | 5.498 |
| Restore self | .999 | .999 | 4.912 | .002 |
| Restore near | .999 | .999 | 4.817 | -.047 |

Momentum-only update removes selectivity: both branches receive the
same goal mark at subsequent junction, and after longer computation
even first-branch preference decays. Recurrent block restoration
preserves propagation and suppresses erroneous competing mark.
Product of exact conditional per-board decision probabilities
matches independently replayed full solve probabilities at 6/18/32/48.
Splicings are diagnostic only; not a training intervention.
The learned procedure must both transmit and **stop** a signal at
appropriate places. Tiny coupled recurrent drift can break the
latter without damaging local signal regeneration.

Other continuation endpoints: fixed-reset native18 .499, native
cut norm .016; original-direction pulse absent (mechanism erasure).
Fixed-retain native18 .792, norm4.811 and pulse absent; same-retain
native18 .964, norm6.543 but original-direction and own-direction
pulse absent; same-reset native18 near1, norm6.479, weak own pulse.
Thus regained native performance need not preserve this particular
portable representation. 

### Frozen causal boundary check

Because wrong candidate receives a goal-like mark after tiny momentum
drift, test the specific spatial route of spillover. At each native
decision, clamp only the current position's hidden cell each tick to
the exact paired no-goal trajectory. This cuts transmission across that
vertex while preserving same-side local dynamics and external goal
marker. Contrast clamping target-side or distractor-side candidate cell
to no-goal as diagnostic controls. Evaluate all 6/12/18/24/32/48/64
ticks on the same paired recipient bank. The position clamp uses
no target identity but uses counterfactual hidden information, adding
inference computation; not a learned policy or comparable native
performance. It can establish necessity of cross-position transmission
for failure but not that every goal mark must stop exactly there.

Causal boundary check results:

| Path policy | Normal18 | Position clamp18 | Normal32 | Position clamp32 | Normal64 | Position clamp64 |
|---|---:|---:|---:|---:|---:|---:|
| Original | .999 | .999 | .930 | .999 | .999 | .999 |
| Momentum-only | .487 | .999 | .249 | .999 | .250 | .999 |

Distractor candidate clamp likewise restores much of endpoint
performance (.999 at18, .960 at32), while correct-candidate clamp
reduces to .25 as expected by tree separation. Other continuation
policies fixed-retain/same-retain/same-reset have negligible improvement
at18 from position clamp. Thus retaining the original learned wave
and preventing cross-position mark contamination is sufficient to
restore this specific degraded momentum-only policy. This is a
counterfactual inference explanation with extra computation; it is
not evidence that ordinary training acquires the correction.

Files: retention_drift.{py,json}, spillover.{py,json},
boundary_clamp.{py,json}. Frozen weights reconstructed exactly by
the separate continuation panel; no new training.
