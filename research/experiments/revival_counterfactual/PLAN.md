# Frozen counterfactual: is an old failed approach needed?

Registered before computation. Hypothesis: late policy can gain completion
capability at a previously failing state while becoming less likely to reach
it naturally. However an archived action string may be redundant because
another path reaches the same state more efficiently. In deterministic fully
observed AC, a state + residual horizon determines future behavior; historical
path identity supplies no extra information. Maturation of a state and novelty
of a full mathematical solution are different claims.

Use existing AC fixed-bank records, all 550 originally 0/32 snapshots (retain
all 582 records for denominator) and released common, ordinary-final,
adaptive-full-final checkpoint weights. No training or selection against
these outcomes. Independently replay every original failure prefix; loop erase
by deleting literal cycles of states; replay shortened prefix. Exact finite
graph recurrence under same normalized policy probabilities (H64):
- q(state, remaining) exact continuation success at snapshot; q at compressed
  prefix depth measures horizon advantage, not a supplied action.
- p(archived prefix) exact product of action probabilities; p(loop-erased
  prefix) separately. Compare to exact occupancy of the endpoint at the
  archived time from ordinary root, and occupancy at shorter times including
  loop-erased length. Root probability of success attributable to passing
  through endpoint at that exact time = occupancy*q. Divide by root success
  for fraction of successes at that time (not a causal necessity claim).
- Max same-state occupancy at any earlier/equal timestep provides a lower
  bound on reaching it by archived depth; corresponding occupancy*q is the
  maximum successful mass via that state at any single time, not union.
- Compare paired old→new q and p, identify cases where q increases while
  access decreases, and whether same-state access scarce even after
  alternative paths/earlier steps. Descriptive thresholds preregistered:
  q >= .1 and q >= 10*old; occupancy < .001 and falls >=10x; probability
  of successful root paths via state at any one earlier time <1%.
  Report complete distributions and counts rather than treating threshold
  as truth. Distinguish state access from exact-prefix path probability.
- Compare adaptive-only sampled repairs vs ordinary-only/both/neither,
  which are selected post hoc, and aggregate full fixed bank. No claim
  of temporal skill novelty from outcome gain alone.

## Proposed causal timing experiment (not launched)

A frozen audit compares behavior, not effect of delayed training. To distinguish
maturation from ordinary immediate repair, freeze the same bank of root failures
at the common competent checkpoint. Use a fixed root/depth/capture-cohort draw
schedule for 300 revival updates, independent of outcomes, shared across arms
and across four paired seeds. Preserve native residual horizon and identical
fresh branch proposals; all winning full paths replay. Fix three 300-update
blocks after the initial common phase:

| Arm | A | B | C |
|---|---|---|---|
| Ordinary | ordinary | ordinary | ordinary |
| Immediate | fixed bank revival | ordinary | ordinary |
| Delayed | ordinary | same fixed bank revival | ordinary |

Cross immediate/delayed with suffix-only vs norm-matched verified historical
prefix credit. All have equal total training updates, proposal slots, capture
cost, source cohort, root/depth distribution, and final root-only phase. Age
differs by design (same snapshot is older at delayed revival); it cannot be
simultaneously matched because age is the manipulated variable. No live bank
growth in this causal panel; later compare persistent queue against this
fixed cohort only if warranted. Record exact checkpoint weights and run frozen
same-bank independent probes at t0 and after A ordinary, neither used for
updates, to establish repair probability change before delayed revival.
Evaluate after every block and at equal 300-update post-revival age (immediate
end B, delayed end C) as well as common final budget; recency and pre-revival
ordinary learning are separable but not perfectly orthogonal. To test
whether delayed revival advantage requires the old approach, compare same
state and horizon with alternative prefix drawn naturally from later policy
when available, separately label this selection bias, and report exact
root success and same-state occupancy. Claim maturation mechanism only if
delayed revival gives more real new repair opportunities and improves
native independent outcome beyond immediate revival; if immediate and delayed
equal, archive maturity may be incidental rather than a useful training
principle.

Follow-up to exact occupancy calculation: distinguish max single-time
occupancy from probability of hitting a state at ANY earlier time. Compute
sum of all prior/equal occupancy (union upper bound; may exceed one, cap
at one) and sum of successful mass at all prior/equal times divided by root
success (union upper bound on fraction of successes passing through state).
This sharper check can certify truly rare alternate approaches even when
cycles cause repeated visits; no additional sampling. Intersect with
independent pattern audit finding a loop-erased prefix retaining >=3 old
edges with those retained edges less likely and newly sampled suffix more
likely under the late policy. These thresholds are descriptive, not a
mathematical classification of ideas.

Timing panel implementation clarification before launch: all ordinary
and revival blocks share the same deterministic block-local train-root
schedule and action RNG initialization; each revival block therefore has
identical captured root/depth/prefix draw schedule across early/late arms
and no extra probes. This differs from historical changing global
update-index root schedule, so ordinary comparator is newly generated
under the exact matched schedule; common 600 updates reproduce saved
common weights exactly (including optimizer reconstructed). Fixed bank is
the existing 582 unfiltered actual root-failure snapshots, not the 550
selected by a diagnostic; no suffix, score or prior probe outcome enters
training. Some roots have no captured failures; matched fallback to root.
Exact frozen q for all snapshots and heldout roots at each checkpoint
is audit only. Capture source calls charged identically, all arms share
3 ×300 updates and same padded primitive budget; actual active calls,
extra prefix-gradient tokens, replay counted separately.

Local integration smoke stopped at strict common checkpoint equality:
the Mac float32 training recurrence does not reproduce cluster-trained
weights byte-for-byte. Keep strict equality in all actual Trillium
training; an explicit --local-smoke flag restricted to block=1 bypasses
this equality ONLY for local integration test, never result. Actual
job uses unchanged source and cluster NumPy, no flag.
