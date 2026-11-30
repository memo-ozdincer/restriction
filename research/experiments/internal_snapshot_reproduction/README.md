# Snapshot assignment, causal-stage and retention reproduction

## Registration before any smoke/training

The prior snapshot-reuse panel found one exceptional seed (42) that solved
fresh long boards at 18 ticks nearly perfectly despite only six ticks of
training. Independent-noise and fixed controls were near chance. Mean native
performance was not improved; identical-depth same-observation reuse has the
same marginal distribution as independent noisy prefixes. The treatment
changes joint correlations of rollouts and their gradient estimates rather
than necessarily expanding latent support. The aim is to identify whether
repeated histories themselves, their position in decision credit, or chance
optimization trajectory caused the discovery, and whether transient discoveries
are subsequently lost.

Same native training, all-source donor bank and exact terminal verifier as
`../internal_snapshot_exposure`. Preserve original modes `fixed`, `independent`,
`same` bit-for-bit for identical seeds/settings apart from extra read-only
evaluation/reporting. All arms share 100 native fixed updates then train to
600. All intervention arms use the same number of prefix/suffix computations,
including unused donors; full gradients are scattered through selected prefixes.
No path labels, learned judge, selection by outcomes, stale weights or changed
reward. Each rollout still starts at the ordinary root.

- `fixed`: ordinary deterministic (matched donor-bank cost).
- `independent`: independent noisy prefix/suffix and indexed unique donor.
- `permute`: random donor bijection per board and decision; randomized assignment
  marginal but no overlap; isolates reuse from random donor selection.
- `same`: original uniform-with-replacement donor assignment every decision.
- `root-only`: use original reuse at first decision, unique indexed donors at
  second; isolates shared initial computation and downstream credit assignment.
- `late-only`: inverse, isolates sharing after actions diverge.
- `all-shared`: one uniformly selected donor index per board and decision;
  every rollout at a particular junction shares that donor, but suffix noise
  remains independent. Tests correlation/reuse dosage, not same-vs-same alone.

Paired seeds 42--49 (four historical and four new; 56 runs) are used to check
whether effects depend on seed42. In addition select-RNG offsets 1--3 for seed42
in `same`, `permute`, `root-only`, `late-only`, `all-shared` (15 runs), with
identical initialization, boards, action uniforms, perturbation stream and
prefix optimization. This tests sensitivity to donor assignment itself;
ordinary/independent are invariant to this offset and not duplicated. The
historical seed42 result is an observation motivating the panel, not held-out
confirmation, and offset variants are not independent initializations.

Primary endpoint clean six-tick heldout longer/deeper; mechanism endpoint
clean 18-tick long/longer. At 600 updates, fresh 512-board banks with previously
unused seeds include long depth2, depth2 length7--9 at32, depth3 length3--4
at18, depth4 lengths1--2 at12. They are evaluation only, never used for
selection. Save all historical panel values plus periodic 18-tick long score
and exact checkpoints every 25 updates after prefix (weights, Adam moments,
RNG states), allowing identification of transient emergent and later destroyed
computations and a future matched restart. Final checkpoint is fixed; no
post-hoc best-checkpoint performance reported as final. `capture` is an offline
diagnostic and does not influence training RNG. Evaluate exact mean success
and independently replay sampled paths. Record gradient norms, mixed groups,
physical primitive counts, reuse by decision, generated donors and recurrent
compute counters. All arms same training update, verifier and paired input
budgets. Diagnose seed42 reproduction against the archived historical artifact,
allowing floating-point tolerances only for evaluation and not asserting exact
cross-platform weights.

Decision: if `same` reproducibly exceeds `permute` and independent at fixed
compute, same-prefix correlations may improve acquired computation. If
`root-only` or `late-only` performs differently this points to stage of
correlation. If `all-shared` shows nonmonotonic effect, effective independence
vs sharing matters. If offset variants differ radically, small assignment
changes can send optimization to different attractors; this supports rare
trajectory explanation rather than reliable treatment. If policies appear
and disappear between checkpoints, measure their original native reward and
optimizer momentum in a subsequent causal retention test, not by prescribing
planning or score shaping. No claim of general RLVR or full Sokoban replication.

## Estimator mechanism and frozen audit

For each rollout, the noisy prefix/suffix marginal distribution is identical
in all semantically valid noisy arms. Conditioning on the board, precomputed
donor noise bank and actual assignment schedule, each rollout's action
draws are independent (schedules are sampled independently of actions, and
second-step assignment only chooses a donor for that rollout's own reached
junction). Conditional expected policy score is zero. The other-rollout
return terms of group centered REINFORCE therefore vanish in expectation;
the gradient expectation is `(1-1/G)∇J` under the noisy marginal objective.
All-shared and permutation preserve this argument after conditioning on
their shared random assignment schedules. This is an expectation statement,
not equal variance or optimizer dynamics; nonlinear clipping/Adam transform
sample gradients differently. Noisy vs fixed objective need not agree.
Donor-noise conditioning, exact on-policy generation and full derivative
through donors are critical assumptions.

Training diagnostics record ordered same-observation within-group pair
action agreement, score inner product, reward inner product/marginal for
shared vs distinct donors, prefix/suffix gradient squared norms and mutual
alignment, and total gradient norm. These are descriptive and can differ
because the learned weights differ. The independent frozen-weight
`gradient_audit.py` estimates gradient covariance trace and paired
difference-vector uncertainty on a common fixed training-family board
bank at seed42 old ordinary prefix (100), update300 and final weights
from fixed, independent and same. It uses 128 independent random draws
per frozen checkpoint/mode; no training, signficance claim, or assumption
that a finite Monte Carlo mean difference proves bias. This isolates
correlation/variance effects at *identical* parameters. Noisy policy
training objective differs from ordinary only in the existing noise
intervention, not reuse.

Run entire sweep on one 192-core CPU node as 71 parallel jobs plus
frozen-weight diagnostic. Stage the six files `run.py,corridor.py,test_run.py,
audit.py,gradient_audit.py,sweep.sbatch` and README. Historical artifact
comparison after retrieval: `python audit.py results --historical-dir
../internal_computation_followup/results/internal_snapshot_exposure/results`
(adjust relative path as necessary). The old checkpoint cannot be expected
bitwise identical across differing BLAS builds/hosts. Exact matching of
same-source local 15-update runs was verified for fixed, independent and
same: weights, all historical evals, prefix and switch hashes, board stream.
Seven unit tests pass including new assignment-stage and reuse accounting,
and indexed independent donor assignment invariance to selection RNG.
