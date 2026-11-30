# Frozen snapshot-reuse policy: spatial causality and stale-state fragility

Registered before running. The snapshot-reuse seed42 policy's exceptional
extrapolation and poor stale-goal revision is outcome-selected. Does
a goal-conditioned local hidden state propagate useful information across
a corridor, or does the policy merely benefit from its original global
goal input and a particular iteration count? And is failed goal revision
due to persistent stale information in the old branch or a generic
initialization/phase mismatch? Existing noise_frozen_dynamics probes
temporal stability and transient pulses at the goal node. Here we probe
**an interior separator vertex**, and the old goal's spatial component
at target switches rather than changing weights or training.

Compare fixed/independent/same/same-switch across all four historical
paired seeds; primary snapshot seed42 diagnostic; other seeds are
controls, not a fresh treatment population. Freeze checkpoint weights.
Independent deterministic banks: 128 depth2 and 128 depth3 examples with
edge lengths 4–6. Each has two root branch corridors. Choose cut vertices
exactly three edges from root on each branch, never candidate nodes,
with opposite-root target selected uniformly among leaves. Verify that
removing cut vertex disconnects original target from root.

Diagnostics:
1. Normal true-goal and no-goal rollouts. Clamp either target-branch
   or opposite-branch cut vertex to its state in the exact paired
   no-goal trajectory throughout computation. This preserves no-goal
   dynamics at the cut, rather than replacing the state with arbitrary
   zeros. A sustained correct-branch clamp is an architectural locality
   sanity check; it cannot prove emergent planning.
2. After 12 or 18 true-goal ticks take the target-conditioned state
   difference at the correct-side cut vertex. Transplant just that
   one hidden delta into that vertex or the opposite-side cut of the
   exact no-goal state, or replace direction by equal-norm isotropic
   noise at the correct-side cut. Continue without a goal marker for
   1/3/6/12/18 ticks, same root. Does the delta carry usable directional
   information away from the original input? Compare magnitude and
   first-decision behavior, never claim entire solution from removed goal.
3. At old-goal prethought 6/12/18 ticks, switch to true goal. Compare
   raw stale state, no-goal prethought, zero reset, and clamping
   selected cells to no-goal values at switch: old side, true side,
   and root-local. Old/true masks have equal cardinality per board;
   choose nearest root cells deterministically using actual shortest
   distance, balanced tie-break by node ID, with fixed k=4/8. Full
   old-side reset (unmatched size) is secondary. Continue true-goal
   recurrence at 6/12/18 ticks. Check whether intervention restores
   decision quality beyond generic matched disturbance; measure combined
   goal-conditioned hidden-state energies before/after. No intervention
   at training; no claim of learned robustness from a hand-selected reset.

All output metrics first branch probability/argmax against exact graph,
with actual target identity never exposed to scoring or hidden-state
propagation except native marker. Goal-removed/cut/transplant experiments
are diagnostic only and not autonomous solves. No new training or model
architecture. Record source snapshot hashes, board seeds and counts.

## Outcome-motivated extension: reusable internal mark or board-specific state?

The registered separator-pulse audit found a dramatic result in exceptional
same-42: with all goal markers removed, moving one interior hidden delta to
the other branch reverses the preferred action. Is this a reusable local
state code ("this branch carries goal information"), or does it depend
critically on the geometry of the source graph? Before running this second
diagnostic, register independent donor and recipient board banks. Use only
nonzero 18-tick cut-state deltas from chosen donors to estimate a mean
direction and principal axis; no labels or response optimization. Compare
cross-board delta transfer, signed mean direction, principal-axis projection,
residual direction (matched norm), random direction (matched norm), and
sign-reversed mean. Native recipient delta and no-goal controls. Recipient
norms used for dose matching are oracle diagnostics only, not a policy.
Also fixed donor median norm gives an independent reusable universal pulse.
Evaluate correct- vs opposite-cut placement and six/12/18 added ticks.
The question is not whether we can manually solve puzzles by inserting
answers, but whether the already acquired computation implements portable
signal semantics across independently generated layouts. No new training,
no weight updates, no response-based tuning.

After the first portable-pulse run, same-42 donor median norm was 5.808
and control median norms much smaller (e.g. fixed-42 .000412).
An equal-to-own-delta noise contrast does not distinguish weak stimulus
encoding from a recurrence that cannot carry a strong mark. Register
additional shared-dose intervention: inject norm 5.8 in each policy's own
mean direction and in an independently randomized direction, including
all four paired seeds in every arm. This is a new diagnostic arm (norm
chosen from observed seed42) and not a reproduction of native dynamics.

### Outcome-motivated dose/physical-range probe

The shared-dose test found two fixed-trained models (43,44) that lacked
native target propagation yet responded to an imposed large goal-like
interior pulse. This may be a threshold between weak natural encoding
and dormant propagation, or an artifact of putting states outside
tanh's natural range. Before running, compare amplitudes .01/.1/.3/
.5/1/2/3/4/5.8/7 in each policy's independently estimated signed mean
direction. For each dose, inject at the correct interior cut cell into
the matched no-goal 18-tick history and continue 12/18 ticks. Record
raw vs clip-to-[-1,1], realized delta norm, and fraction of values outside
this range before clipping. Compare no-goal and equal-norm native
controls from the previous panel. This is an outcome-motivated finite
frozen dose test, not an estimate of intervention efficacy.

## Results

All 16 checkpoint source hashes stored. Independent native forward
replays agree within 1e-6; every sustained target-side cut matches the
exact no-goal candidate states (<1e-6), as guaranteed by tree separation.
No model weights changed.

| Model (depth2 4–6 edges, 18 ticks) | Normal first-branch P | Correct-side cut | Opposite cut |
|---|---:|---:|---:|
| Same-42 | .999 | .500 | .999 |
| Other 15 paired checkpoint controls | ~.5 | ~.5 | ~.5 |

On seed42 depth3 (edges 4–6), root correctness at 32 ticks reaches .992;
cut .501 and opposite cut .991. This is spatial dependence of the learned
solution, not independent evidence of a learned search algorithm:
locality and graph separation are architectural facts.

The stronger result is that a signal can work **without external goal
input** and carries a portable position-dependent semantic mark.
After 12 ordinary true-goal ticks, inject the one correct-cut state
delta into the identical no-goal trajectory. At +6 ticks, target-side
pulse .861, opposite-side pulse .139, equal-norm random direction .527.
After 18 original ticks, at +12 ticks: target .855, opposite .108,
random .498, no-pulse .500. Every other historical seed/arm has near
chance native pulse result. Pulse perturbations are not native
autonomous solves; these tests use the known target position only to
diagnose learned representation.

Independent donor-board deltas at 18 ticks have 99.892% rank-one
uncentered energy and .99946 mean cosine similarity. Median nonzero
norm 5.808. Fixed norm 5.808 in the donor-mean direction on a **new**
no-goal board gives .999 true-side / .001 opposite-side correctness.
Cross-board sampled direction with recipient norm .914/.101,
mean direction with recipient norm .999/.014, residual direction at
matched norm .571/.425, isotropic .531/.468. Deeper recipient bank
fixed-dose direction .753/.222. The portable signal is a near rank-one,
large-amplitude direction with location-dependent action semantics.
This is not a learned readout: no model parameter was optimized or
response used to fit the direction.

The original weak control signals have median norms <=.021, even
when their normalized directions are nearly one-dimensional. Rank
alone is not explanatory. Increasing injected pulse amplitude to 5.8
without bounding the resulting state initially suggested dormant
propagation in fixed43 and fixed44: .787 and .997. But this put cells
outside the legal tanh range. The dose probe clips to [-1,1], after
which those arms remain .501 and .500. Same-42 retained .999 clipped
response at dose5.8. Same-42 clipped 12-tick dose response:

| Injected norm before clip | .01 | .1 | .3 | .5 | 1 | 2 | 3 | 4 | 5.8 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P(correct branch) | .500 | .501 | .502 | .502 | .504 | .506 | .509 | .512 | .999 | .997 |

Same-switch44 responds more weakly (.649 at 5.8 or 7), all remaining
controls <=.502 in this clipped test. This sharp threshold suggests
nonlinear state regeneration or a basin crossing; it is not proof
of a simple one-dimensional attractor, since the recurrent state is
12D and pulse range interacts with baseline geometry.

### Stale goal

Same-42, long depth2, new-goal continuation 18 ticks:

| Prior | Stale unmodified | Full old-side state replacement | No-goal prethought | Fresh zero |
|---|---:|---:|---:|---:|
| 6 ticks | .322 | .904 | .904 | .999 |
| 12 ticks | .640 | .881 | .881 | .999 |
| 18 ticks | .355 | .875 | .874 | .999 |

The full old-side replacement restores nearly the exact no-goal
trajectory quality (not the same as fresh zero due recurrence phase).
Before six-tick switch, old state difference norm 10.823; full
replacement leaves 0.0. Before 12, norm17.455→.042; before18,
22.203→2.487. Equal 4/8-nearest-root cells on old side are insufficient;
matched true-side reset leaves behavior nearly unchanged. The old
goal's distributed latent state is a causal impediment. The intervention
uses graph/target information unavailable to a generic autonomous
model, so this is mechanistic evidence, not a proposed inference policy.
For deeper boards full old-side reset only restores no-goal prethought
near .5 when 18 new ticks insufficient to move the true mark that far.

Overall: one snapshot seed learned a portable, high-amplitude
goal-conditioned mark, sustained by nonlinear local computations,
that can redirect action when transplanted. The geometry induces
a sharp threshold, and its persistence can make old signals
difficult to revise. Snapshot reuse has not yet been established as
a causal reproducible way to learn this mechanism. Native control
marks fail to reach useful magnitude; clipped equal-dose pulses
suggest control dynamics also lack the robust regeneration property.

Reproduce locally (no training) with `OPENBLAS_NUM_THREADS=1 python3
research/experiments/snapshot_path_mechanism/{audit,portable_pulse,dose}.py
<checkpoint-directory>` separately for each script. Source directory:
research/experiments/internal_computation_followup/results/internal_snapshot_exposure/results.
JSON artifacts contain board seeds, source identity (audit.json-style
results.json), full per-tick outcomes and pulse controls. The first
panel compares all 16 historical frozen weights; the later 15 valid
donor models omit fixed45 because no goal-conditioned cut delta exceeded
1e-4 at 18 ticks, recorded explicitly. No extra training or scheduler
allocation used.
