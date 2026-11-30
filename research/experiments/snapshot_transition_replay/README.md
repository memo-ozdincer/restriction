# Exact transition replay: acquisition and loss of a long-range computation

Registered before running. The completed assignment-reproduction panel now
shows seed42 ordinary independent-noise captures at 400 and 550 with ~98.5%
and ~99.5% long18 success, before falling to ~24% at600, whereas same donor
reuse first reaches the observed >=90% threshold at600. Every noisy arm
has two such initializations (42 and47) across the eight paired seeds.
We want to understand *when* the procedure appears and disappears, not add
more seed trials. Existing 25-update captures are insufficient to distinguish
nonzero terminal gradients, zero-gradient Adam drift, abrupt attractor changes,
or a transient test-bank artifact.

Restore exact archived float32 parameters, Adam m/v, original clock index,
all five PCG64 RNG states, and unchanged NumPy training function. Two historical
transition intervals: same-42 575→600, independent-42 550→600, using same
training boards, noise, donor assignments and action uniforms. Verify every
available archived state hash at start, 575/600 as applicable, and end.
Strict mode fails on divergence; a separately labeled explicit
--allow-different-arithmetic diagnostic allows Mac replay only to test code,
not to establish numerical historical recreation. Use Trillium same software/
library environment for strict comparison. No new seed trajectories.
One prospectively registered continuation same-42 600→620 probes immediate
fragility with preserved exact optimizer state; analysis ends there, not
an open-ended optimization. This differs from the historical replay but
complements the separate retention panel.

Every update: read-only evaluation of 64 original training-family and
long18 banks (same as captures); a fresh 64-board long18 bank; mechanism
agent's cut-node propagation mark signature (same timeline banks, dose5.8,
causal pulse root-probability separation). Save per-update wins and mixed
groups, gradient norms, actual drift, moments before/after, zero-gradient
counterfactual drift, actual-vs-zero-update step cosine and residual norm.
The zero-gradient counterfactual is one algebraic optimizer step from the
identical before-state, never fed back into the learner. This is a
decomposition diagnostic, not a full alternate training trajectory.
Mark threshold operational, not a learned signal: mean donor-conditioned
cut difference >=3 and true-vs-wrong branch marker pulse separation >=0.5.
No path supervision or changed objective. Selected temporal intervals
reflect observed endpoints; no independent causal population claim.

At each interval start/end, additionally evaluate a fresh 512 board
depth2/length4–6 bank at18 and depth2/length7–9 at32, plus new depth3 and
depth4 geometries, independent from prior evaluation. This tests whether
the independent-noise peak genuinely extrapolates rather than exploits the
small historical evaluation sample. Every evaluation uses the native exact
verifier and sampled primitive replay. Capture parameters at all steps
(compact). Record float32 state/parameter hashes.

Inputs are compact extracted captures and config from immutable archived
71-panel source JSON, with source SHA256 and reference state hashes.
`extract.py` creates exactly these input fixtures without training.
The copied `run.py` and `corridor.py` are byte-identical to the submitted
snapshot reproduction source. Copied mechanism diagnostic
audit.py, portable_pulse.py, timeline.py provide frozen probes only.

## Submission

Job 2978522, def-zhijing/debug, 192 CPUs, 15-minute request. Staged
snapshot 804e440 and all 12 source/fixture hashes verified. Remote
/scratch/memoozd/rrl/snapshot-transition-20261130-804e440. Two local tests
passed; Mac replay is a numerical diagnostic, not strict historical hash
reproduction. Cluster strict mode is the deciding check.
