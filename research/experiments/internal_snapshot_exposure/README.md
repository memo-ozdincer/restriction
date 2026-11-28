# Live internal snapshot exposure in branching corridors

## Registered hypothesis and controls (before any smoke or substantive run)

The positive hidden-noise intervention on the branching corridor model
motivates a more specific question: whether **reusing actual intermediate
states from separate latent computations of the same observation** helps
the learner extract transferable computations, as opposed to introducing
arbitrary latent disturbance. We test terminal-only recurrent policy
learning; no latent routes or useful patterns are labeled.

A deterministic restart at a previously computed state F^k(0) is just
another ordinary recurrent unroll. Even with noise, unfiltered snapshots
generated at the current weights and fixed depth have the same marginal
distribution as newly generated prefixes. Therefore this experiment
does NOT claim to enlarge marginal latent-state support: its distinct
intervention is repeated continuations of the *same actual computation*,
with re-use changing experience/gradient correlations. A persistent stale
archive would alter the learning objective or require off-policy correction,
so use online, current-weight snapshots and full backpropagation.

Use the established branching corridor benchmark and shared recurrent
local operator (copied from internal_compute_puzzle/run.py to corridor.py,
same source). Every rollout is from the native root, with the same terminal
reward and independent primitive edge verifier. At each update, generate
K=group_size candidate prefix computations (3 recurrent ticks each) for
every possible junction on each training board, BEFORE sampling ANY
trajectory actions. This live archive is built from all valid junction
observations, not only successful ones; no future outcomes, path
oracle, or distance labels are used. Prefixes use isotropic hidden noise
sigma=.1 as in the established positive intervention, except fixed arm.
All arms compute the same number of donor prefixes, including unused
donors, and all prefixes receive backward computation (whether selected
or not). The remaining 3 recurrent ticks form a native continuation before
the action readout, with matching hidden noise across all noisy arms.

- fixed: deterministic prefix and suffix, own donor indexed by rollout.
- independent: noisy prefix and suffix, own donor indexed by rollout.
- same: noisy same-observation donor, chosen uniformly with replacement
  among K already computed prefixes; two or more rollouts can continue
  from exactly the same latent state.
- unrelated: noisy donor from another randomly matched board (same
  junction ordinal, randomly permuted node labels), chosen uniformly.
  Mask padding to preserve recipient validity. This tests semantically
  unrelated internal states.
- scrambled: same-observation donor sampled as in same, but independently
  randomly sign-flip its coordinates, preserving norm exactly and discarding
  alignment. Generic norm-matched perturbation control.
- same-switch: same as same during intervention, then fixed.

Every donor bank exists before rollout decisions; assignment to each
recipient depends only on its own current observation and independent random
draws. No other trajectory's sampled actions/reward can change its donor
bank or assignment. Conditional on donor prefixes, rollouts have independent
route sampling. Selected donor gradients are scattered and accumulated
back through all their actual prefix computations (no detachment, no stale
parameters); scrambled gradient uses the same fixed signs, unrelated
gradient flows toward the actual donor. Group-centered terminal REINFORCE
is identical across arms (same standard group-centering finite-group scale).
A gain for same over independent would indicate benefit of shared-prefix
continuation, not evidence of more reachable latent states. A gain for
same over scrambled/unrelated alone could simply indicate preserving
semantic assets. Native clean inference improvement is the principal goal.

All arms share an ordinary fixed prefix of 100 updates, using original
corridor training function exactly. Then train to 600 updates; switch arm
returns to fixed after update 400. For each intervention-phase update,
there are 24 boards ×4 rollouts, each executes exactly 2 branch actions;
three possible nonterminal junctions per board, four donor prefixes per
junction, each three ticks; 3 suffix ticks per action. All arms generate
and backpropagate every donor and suffix, hence 1,440 recurrent graph-ticks
per update (vs 1,152 active original six-tick direct baseline), regardless
of reuse. This extra work is explicitly included and does not buy more
external interactions. Four paired seeds 42–45; not significance-only
replication. Main comparison at same native six clean ticks on held-out
longer/deeper boards; separately long 12/18 reachable ticks, IID retention.
Record independent-prefix dispersion/reuse, mixed groups, actual donor
and suffix ticks, outcome-independent archive metadata, exact prefix/fork
hashes and held-out checkpoint panels. Use ordinary fixed inference for
all arms. Validate donor provenance, independent replay, full gradient
through donor scatter, and matched train stream hashes.

Interpretation ceiling: a noisy repeated-prefix archive is not proof of
algorithm discovery. If all methods near ceiling or same fails to beat
independent, report that. A same-vs-independent difference without
improved original inference does not establish acquired transferable
capability. No comparison to earlier differing compute budget as primary.

## Local implementation qualification

Source corridor.py matches unchanged internal_compute_puzzle/run.py at
SHA-256 18e08ab2c05b449b09c1712c4c6986494e74419a73290ea324996149a257f6a8.
All five tests pass: exact donor provenance; fixed archive forward/
gradient equivalence to the native direct six-tick baseline (numerical
precision); identical compute counters and meaningful reuse; finite
differences including shared-donor gradient scatter and sign flips;
and intervention schedule. All six local 15-update smoke arms completed,
with exact common prefix hashes, same-vs-same-switch pre-switch hashes,
and equal training compute/episode counts. Smoke policies are deliberately
untrained and not evidence of efficacy.

Run from directory with Python + NumPy:
```sh
OPENBLAS_NUM_THREADS=1 python3 -m unittest -v
OPENBLAS_NUM_THREADS=1 python3 run.py --mode same --seed 42 --updates 15 --prefix 5 --switch 10 --batch 4 --eval-n 32 --out /tmp/snapshot-smoke.json
```

Stage corridor.py, run.py, test_run.py, audit.py, sweep.sbatch, README.md.
24 independent runs, six arms x four seeds; scheduler script or integrated
parent panel may run one per worker. Use default registered config:
`python run.py --mode MODE --seed SEED --out results/MODE-SEED.json`.
Audit with `python audit.py results`. No remote submission in this
implementation session.

### Outcome-motivated inference-only follow-up (registered before audit)

The paired panel's same-observation reuse seed 42 produced 99.87% exact
long-scale 18-tick success (256/256 sampled), versus 24.33% independent
noise and 25.00% fixed. Other paired seed differences were small. This
motivates a fixed-weight test to distinguish an artifact of the original
held-out bank from actual algorithm extrapolation. Evaluate only the
four paired seed42 arms (fixed, independent, same, same-switch) at
6/12/18/24/32 ticks on fresh long same-family boards and longer-distance,
deeper long, and depth-four families, fixed independent seeds 99001–99004
and 512 boards each. No training, checkpoint selection, or tuning.
This selected-seed audit does not estimate an intervention's average effect.
The exact panel and evaluation code are in audit_outlier.py.

Results (exact success probabilities; sampled wins in parentheses) for the
seed42 outcome-motivated fresh test:

| Fresh family and diagnostic ticks | Fixed | Independent noise | Same-observation reuse | Same→fixed |
|---|---:|---:|---:|---:|
| Depth2, lengths4–6, 18 ticks | 24.99% (130/512) | 24.20% (130/512) | 99.86% (512/512) | 50.01% (246/512) |
| Depth2, lengths7–9, 32 ticks | 25.00% (134/512) | 25.00% (134/512) | 99.75% (510/512) | 49.97% (259/512) |
| Depth3, lengths3–4, 18 ticks | 18.41% (97/512) | 12.45% (74/512) | 99.79% (510/512) | 37.08% (203/512) |
| Depth4, lengths1–2, 12 ticks | 12.50% (67/512) | 7.96% (41/512) | 97.16% (497/512) | 42.29% (218/512) |

The exceptional shared-prefix policy reproducibly extrapolates far beyond
its original six-tick training range, including novel depth and primitive
path lengths. It is NOT uniformly robust to extra ticks: depth4 success
drops from 97.16% at 12 to 49.57% at 18 and 42.17% at 32. This complements
the original poor stale-goal revision diagnostic. These selected-seed
results are evidence of actual acquired computation, not evidence that
snapshot reuse systematically beats independent training. At native six
ticks the original four-seed snapshot reuse average was worse than
independent hidden noise; the long18 mean advantage was overwhelmingly
driven by seed42. All exact and independently sampled results:
outlier_audit.json. No training took place in this audit.
