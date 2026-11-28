# Internal computation follow-up panel

Registered before full training based on [first panel results](../internal_computation_panel/README.md).
Three discriminating questions motivate this followup, not additional-seed
replication:

1. Can a learner preserve the long-range propagation discovered under
   hidden-noise training while acquiring the ability to abandon stale
   computations? The strongest original seed had 98.9% fresh first-branch
   success versus 0.4% after a goal change. All arms fork its historical
   learned weights and three paired other seeds, with fresh Adam (original
   moments unavailable), equal 12-tick budgets, and unchanged true final
   task. Six arms include ordinary compute and noise controls.
2. Does actual same-observation internal state reuse add anything beyond
   independent noise (same marginal support)? Live same-weight donor
   bank, no outcome filtering, full gradients through donor scatter.
   Unrelated and scrambled controls; count all generated donors.
3. Removing a demonstrably biased 16/8 hidden-permutation split: parity
   12/12 train/test with balanced unary/pair marginals. Does stable
   identity enable learned evidence binding instead of memorized prior,
   and does history branching improve it? Identical prior training budget
   plus separate diagnostic-only probe costs.

See individual registered plans. These remain small mechanism models,
not full Sokoban, Alchemy, or LLM RLVR. 64 runs total (24+24+16).

## Submission

Job 2963488, def-zhijing/debug, 192 CPUs, 25-minute limit. Snapshot
33a4212, all 22 staged hashes verified, including four compact checkpoint
records identical to original artifacts. 19 new local tests passed.
Remote /scratch/memoozd/rrl/internal-computation-followup-20261128-33a4212.

## Completed follow-up panel

Job 2963488 completed exit 0, 40s on tri0196, 192 CPUs. All 64 individual
records and source policies retrieved/checksummed. Local reload/replay
of 240 replan, 120 snapshot, and 32 history evaluation panels matched
all sampled counts; max exact-probability roundoff <7.4e-8. Remote
tests and pipeline audits passed. No more training planned from this
panel absent a new specific hypothesis.

### 1. Counterfactual replanning — negative, revealing failure modes

Four-paired-seed mean exact full-solve probabilities (%) on original
evaluation banks, fresh versus stale initial computation. Note fresh
18 ticks, stale 6→18 (24 total thought ticks) and stale 12→18 (30) are
different inference schedules; controls have same schedule per comparison.

| Training | Fresh18 long | Stale6→18 long | Stale12→18 long | Native same6 |
|---|---:|---:|---:|---:|
| Before continuation | 59.62 | 35.00 | 35.44 | ~99.9 |
| Reset / ordinary6 | 38.26 | 38.23 | 38.23 | 100.0 |
| Noise6 | 41.14 | 41.14 | 41.14 | 100.0 |
| Ordinary12 | 47.61 | 45.83 | 43.03 | 98.5 |
| Replan | 22.87 | 19.44 | 16.53 | 72.4 |
| Replan + noise | 33.55 | 33.93 | 31.52 | 82.3 |
| Replan + interruption | 24.14 | 33.48 | 14.80 | 84.1 |

New independently sampled stress banks reproduce the pattern. All six
arms have 115,200 external episodes and 2,764,800 active ticks each
across four seeds. Fresh Adam for all (historical moments unavailable).
Seed42's original 97.02% fresh long18 falls in every continuation:
25.03 reset, 25.06 noise6, 50.03 ordinary12, 17.06 replan, 16.94
replan+noise, 1.10 replan+interruption. Even reset gets only 15 nonzero
gradient updates (noise6 24) yet substantially loses the capability.
This is a strong fragility observation, not proof that ordinary RL
always forgets useful algorithms.

**Unexpected oscillation:** Seed45 replan+interruption gets 90.93%
stale6→18 (224/256 sampled; fresh stress 89.60%, 227/256), but its
same-target 6→18 is only 9.63%; stale12→18 falls to 13.68% while
same-target 12→18 reaches 85.29%. Frozen root-only probe confirms
different schedules alternate between useful and harmful readouts:
fresh first correct at 12/18/24/30/36/39 ticks = .862/.513/.097/.855/
.364/.797, independently replicated on stress geometry. Not robust
revision; the network develops phase-dependent dynamics. Counterfactual
training harmed both native performance and fresh extrapolation.

### 2. Real internal snapshots — one striking learned computation

Mean exact unassisted success across four seeds (%), no noise/reset
at evaluation. All active and padded training compute matched within
this panel, donor-bank overhead charged. Marginal noisy prefix
distribution same between independent and same reuse; shared latent
prefixes create correlations, not inherently new latent support.

| Arm | Familiar6 | Longer6 | More junctions6 | Longer18 | Very long18 |
|---|---:|---:|---:|---:|---:|
| Fixed | 99.9 | 84.7 | 93.3 | 61.7 | 36.1 |
| Independent noise | 99.9 | 87.0 | 91.6 | 74.7 | 39.5 |
| Same-observation snapshot | 99.9 | 83.6 | 88.4 | 94.7 | 58.9 |
| Unrelated snapshot | 92.4 | 50.6 | 56.1 | 66.0 | 32.2 |
| Scrambled snapshot | 93.2 | 61.0 | 63.6 | 71.2 | 36.9 |
| Same → fixed | 99.9 | 79.4 | 85.4 | 71.0 | 42.7 |

Native primary outcome negative for same reuse. Same-observation reuse
~31.35%. Longer18 same per-seed [99.5,90.2,99.9,89.3] versus independent
[26.5,95.9,100,76.4]. Very long18 [99.9,43.5,49.5,42.7] versus independent
[24.3,44.1,48.9,40.8]; mean gain driven by one exceptional seed. Ordinary
fixed [25.0,34.3,46.5,38.7]. Semantics matter: unrelated and scrambled
states hurt native competence even with gradient through donor computation.

The exceptional seed42 policy was evaluated frozen on independent
previously unused banks (512 each) after registering this diagnostic:
- long original-family geometry, 18 ticks: 512/512, exact 99.86%,
  fixed and independent ~25%;
- novel longer edges length7–9, depth2, 32 ticks: 510/512, exact
  99.75%, controls ~25%;
- novel depth3 length3–4, 18 ticks: 510/512, exact 99.79%,
  controls ~18% and ~12%;
- depth4 length1–2 at 12 ticks: 497/512, exact 97.16%,
  controls 12.50% and 7.96%; degrades to ~49.57% at18 and ~42% at32.

See [outlier audit](../internal_snapshot_exposure/outlier_audit.json),
[script](../internal_snapshot_exposure/audit_outlier.py). All conditions
use same compute at test, but this is not a native-depth improvement.
No evidence all seeds acquire the exceptional algorithm, and no claim
of arbitrary extrapolation or actual Sokoban backtracking. More
ordinary training removes much of the extrapolation effect.

### 3. Balanced Alchemy — identity helps, branching does not

Exactly balanced 12/12 parity split with equal unary and pair marginals.
All four arms exact no-history expectation 25%; 2,048,000 replay/NN
slots per run; independent fresh proposals 2,048,000 vs branch
1,472,000. All 16 saved models replay exactly.

| Policy | Fresh train | Held-out | Uniform all 24 |
|---|---:|---:|---:|
| Slot independent | 25.04% | 25.05% | 25.43% |
| Slot branch | 24.73% | 24.89% | 24.88% |
| Identity independent | 39.15% | 37.61% | 38.19% |
| Identity branch | 34.17% | 33.25% | 34.22% |
| Explicit lookup reference | 76.57% | 76.06% | 76.04% |

All four paired seeds branch worse within identity. Identity learns
partial use of past evidence, but each seed fixes on an arbitrary
favorite identity despite balanced prior. Direct one-event probe,
identity independent choice probability when revealed label is favorite:
no history .998, matching observation .999, mismatching .503. For
nonfavorite: .0006/~0/.114. Identity branch favorite .997/.994/.650,
nonfavorite .001/~0/.073. Thus models learn to abandon a favorite after
contradictory evidence, but cannot use positive evidence for an arbitrary
nonfavorite identity. Independent identity encounters mean 2.01 distinct
labels, branch 1.85, compared with slots ~3.6 (but slots don't read
history). This is a concrete observed learning failure distinct from
bad hidden prior or zero reward. Not a generic proof about RLVR.

## Interpretation

Strongest evidence is **computation-depth extrapolation and its
fragility**, not superiority in native action budgets. Generic hidden
noise and shared same-observation computational histories each produced
an exceptional learned procedure, without new external states, rewards,
or desired algorithm labels. Most intervention improvements at native
compute absent; workspace routing and counterfactual reset/replan
strategies not convincing. Alchemy interface engineering helps
partial evidence use; history branching is negative under balanced
controls. Do not scale these panels merely for significance; any next
work should identify a new discriminating hypothesis or richer domain.
