# AC gateway: matched representations, weight edits and complementary policies

Frozen diagnostic on the exact graph and saved common/ordinary/branch
checkpoints from [ac_barriers](../ac_barriers/README.md); no reward or training
changes. Hypotheses and sequential explanatory follow-ups in [PLAN](PLAN.md).
Run locally on Mac with NumPy 2.4.2, SciPy 1.17.1, single-thread BLAS.
Independent graph SHA verification and sparse H64 recurrence, checked against
previous exact gateway value to 2e-5 absolute tolerance. All 67 parameter
variants, eight function-space variants, all existing roots; no selection of
weights using test score. Root340520 is a previously observed discovery case.
A new native rollout audit independently replayed all midpoint successes.
The parent experiment's barriers are one cyclic-conjugacy family; these
are not cross-family or LLM results.

## Same-seed weight changes

Policy is 100→32 tanh→12 action logits. Both variants forked from the same
checkpoint, so no different initialization alignment is needed for within-
seed transplantation (though hidden units may still drift). Clone ordinary
policy and replace either incoming layer+bias (trunk) or outgoing layer+bias
(head) with branch's; conversely these are branching donor head/trunk with
the opposite ordinary component. Compare direct checkpoint interpolation
and random independent per-block perturbation at matched L2 displacement.
Uniformly sampled 32768 states have ordinary/branch linear centered kernel
alignment 0.810, 0.883, 0.809, 0.844 across seeds. Not semantic interpretation.

Exact success averaged over each four-seed root stratum (percent):

| Variant | Train barrier | Train control | Train moderate | Test barrier | Test control | Test moderate |
|---|---:|---:|---:|---:|---:|---:|
| Common | 27.03 | 32.56 | 79.77 | 0.95 | 14.99 | 12.37 |
| Ordinary | 47.06 | 55.45 | 87.40 | 3.20 | 30.03 | 19.20 |
| Branch | 44.16 | 60.70 | 86.65 | 8.38 | 36.91 | 22.17 |
| Branch trunk + ordinary head | 33.23 | 48.74 | 85.90 | 7.44 | 29.86 | 18.77 |
| Ordinary trunk + branch head | 37.83 | 46.85 | 84.89 | 6.32 | 26.56 | 19.18 |
| Weight midpoint | 35.04 | 46.04 | 85.16 | 9.77 | 27.08 | 18.44 |
| Norm-matched random 0 | 44.34 | 51.48 | 84.06 | 3.85 | 26.13 | 19.95 |
| Norm-matched random 1 | 42.21 | 51.30 | 85.22 | 1.85 | 25.53 | 18.86 |
| Norm-matched random 2 | 41.98 | 51.44 | 86.64 | 1.20 | 21.58 | 18.06 |

Branch and trunk/head effects for seed45 discovery root (entry, success,
conditional success): ordinary 1.4216,1.4112,99.2698%; branch
91.7452,91.6966,99.9470%; branch-trunk 84.6766,83.5651,98.6874%;
branch-head 5.2708,5.1984,98.6257%. Thus changed representation with
unchanged ordinary output head causally restores most of entry capability.
However this is donor-based patching, and trunk transplant reduces
ordinary training barrier competence and has mixed effects on other seeds.
All four-seed data and per-root probabilities in [results.json](results.json).

For seed45, selected hidden units by sum of three normalized squared
incoming/bias/outgoing parameter differences, without inspecting root score.
Patch all incoming/outgoing weights of chosen top 4,8,16 units from branch
into ordinary, retaining output bias. Exact discovery-root success:
44.66%,69.09%,85.31%; bottom 4/8/16 1.61%,2.25%,3.03%; three uniform
random unit subsets each size in results. Random top-size controls can
also substantially improve (e.g. random16 66.54%), so magnitude identifies
a useful but not unique patch set. This does not establish a localized
interpretable mathematical concept. Root hidden vectors in results.

## Individually weak policies combine into a strong one

Unexpected seed44 result at same discovery root (both donors differ only
post-fork training trajectories):

| Model | Root solve | Gate entry | Solve if entry |
|---|---:|---:|---:|
| Ordinary | 3.11% | 3.15% | 98.74% |
| Branch | 4.13% | 6.11% | 67.6% |
| Branch trunk + ordinary head | 0.036% | 0.046% | 76.57% |
| Ordinary trunk + branch head | 57.23% | 97.07% | 58.95% |
| Weight midpoint | 73.41% | 75.4% | 97.4% |
| Statewise probability mean | 48.46% | 58.19% | 83.29% |
| Statewise logit mean | 76.59% | 77.91% | 98.31% |

Episode-level 50/50 mixture baseline score is 3.62%. Probability/logit means
use two policies each decision, not equal inference cost to midpoint.
Logit mean outperforms weight midpoint here. Therefore local complementary
action distributions are sufficient; no evidence unique to weight-space
synergy. Weight merge compresses the two policies into a single model and
does outperform norm-matched perturbation here, but not generally. Midpoint
train barrier 17.5% versus each donor ~55%. Across roots and four seeds,
train-only selection among ordinary/branch/two hybrids/0.5 midpoint selects
ordinary seed42, branch seeds43–45; no hybrid selected. This is descriptive
because held-out findings motivated analysis, and not a generalizable training
recipe. [Function-space controls](followup.json).

Exact midpoint forecast verified using original independent native rollout:
746/1024 successes. Highest-probability successful midpoint trajectory of
length27 (first gate entry after20 elementary transitions) is replayable.
At root action10 probability is ordinary 1.90%, branch 97.32%, midpoint
21.59%, logit mean 46.06%. At next three matching states the actual
path-action probabilities are ordinary 97.63%,99.81%,93.24% while branch
34.32%,6.24%,2.80%. In other words branch donor opens the gate approach
well but ordinary can continue it; both have near-perfect downstream
path actions. Path log probabilities (prefix before entry / rest):

| Model | Prefix | Suffix |
|---|---:|---:|
| Ordinary | -6.803 | -0.0099 |
| Branch | -13.744 | -0.1046 |
| Midpoint | -4.162 | -0.0104 |
| Logit mean | -2.976 | -0.0132 |

[Exact path and replay evidence](path_diag.json). This is one most-probable
path under midpoint, not proof all success mass uses that exact route.

## Same policy, correct vs incorrect decisions

A feed-forward policy has no internal state across steps: at identical
mathematical input, hidden activations are exactly the same for a successful
and unsuccessful stochastic rollout. One cannot attribute the difference
to distinct representations at the fork before random sampling. Exact
conditional first-action distribution p(a|success) = p(a)Q_63(next)/V_64(root)
versus p(a|failure) = p(a)(1-Q_63(next))/(1-V_64(root)) is stored for all
ordinary/common/branch models. Seed45 ordinary wins and failures usually
both choose action4 (97.55% vs 98.31%). Rare action10 takes 94.9% successful
successor but contributes only 0.047% of wins: ordinary winners typically
reach barrier through a different later sequence. Need match states and
trajectory progress before interpreting activation correlations.

## Prior art and next direction

- [Editing Models with Task Arithmetic](https://arxiv.org/abs/2212.04089):
  direct checkpoint difference/interpolation already standard.
- [Behavior Knowledge Merge in Reinforced Agentic Models](https://arxiv.org/abs/2601.13572):
  explicitly identifies RL-specific sparse heterogeneous task-vector
  merging problems. Weight merging is not new in RL.
- [Interpreting Emergent Planning in Model-Free RL](https://arxiv.org/abs/2504.01871)
  and [Path Channels and Plan Extension Kernels](https://openreview.net/pdf?id=z025sIH4Nq):
  causal intervention on internal planning representations and learned weights.
- [Dormant Neuron Phenomenon](https://proceedings.mlr.press/v202/sokar23a.html)
  and [plasticity loss in on-policy RL](https://proceedings.neurips.cc/paper_files/paper/2024/file/ce7984e36d58659211a8dc7d5457cd6f-Paper-Conference.pdf):
  neuron recycling, reset and shrink/perturb are established methods.

The specific phenomenon is interpretable entry/downstream complementarity
between equally structured same-ancestor policies. A future *testable*
algorithm would have several equally rewarded ordinary lineages and periodically
merge using only training-verifier performance, with matched episode/proposal
budget, function-space mixture and simple averaging controls, and independent
held-out roots. This is related to existing model merging, not a novelty claim.
Given evidence above, selecting merges on familiar root outcome alone may
miss generalizing candidates; this needs a new study, not test-based tuning.
No new training launched.

### Minimal donor-free training-loop proposal (not launched)

Question: does complementary behavior emerge under *ordinary* terminal RL
forks without relying on branching as one donor's special intervention?
Fork each model at identical saved ordinary common checkpoint. For a new
bank with pre-fixed disjoint roots, and each paired seed, continue with
the same root schedule, horizon, primitive alphabet and binary terminal
reward. At each update allocate the original eight groups of 32 proposals
into two four-group halves; both halves preserve same-start relative
reward normalization, and each lineage gets two hard/two moderate groups.
Both lineages start from identical model and optimizer, differ only in
ordinary sampling RNG/task halves. Baseline single policy receives all
eight groups. Compare fixed periodic synchronization by arithmetic
weight mean (e.g. every 100 updates, pre-fixed), independent unsynchronized
half-budget lineages + terminal weight mean, and independent lineages
selected by *training-root* verifier performance. Include no-merge
two-lineage final evaluation with same total proposal counts, statewise
probability/logit averaging at twice model-forward cost as mechanistic
references, and one full ordinary baseline. Norm-matched per-block random
perturbation control if the proposed mean changes parameters materially.
Optimizer-state handling must be a registered factor: synchronize averaged
first/second moments or reset both at synchronization, comparing the same
reset schedule without merging. Do not silently retain one donor's moments.
Single ordinary fused batch can have fewer optimizer parameter operations
than two half-batch lineages; report both actual forward/backward action
calls and parameter updates, not only padded horizon slots. No test set
scores decide merge intervals or coefficients. Primary: independently
generated unassisted root-policy success, not selection or ensembles at
test; secondary exact pre-/post-gateway decomposition and retained train
competence. Key falsifier: terminal mean never improves independent roots,
or periodic synchronization eliminates the useful complementarity in
comparison to unsynchronized endpoint means. This resembles existing
checkpoint/model averaging and population training; establish the actual
mechanistic complementarity and retained gains before novelty claims.

### Broader frozen check (all 400 barrier roots)

A separately motivated exact recurrence expands the same seven fixed
checkpoint combinations to all barrier states, no coefficient tuning.
Four held-out simple-canonical groups contain 128 roots including 4
original reps, nine train groups contain 272 including 9 reps. All are
one cyclic-conjugacy family. Mean exact success across four seeds (%):

| Policy | Four test reps | 124 test-group nonreps | 263 train-group nonreps | All400 |
|---|---:|---:|---:|---:|
| Ordinary | 3.202 | 14.985 | 13.995 | 14.938 |
| Branch | 8.384 | 19.137 | 18.145 | 18.940 |
| Weight midpoint | 9.773 | 14.567 | 14.544 | 14.965 |
| Branch trunk | 7.437 | 13.942 | 13.419 | 13.967 |
| Branch head | 6.320 | 12.401 | 11.914 | 12.592 |
| Probability mean | 12.609 | 16.142 | 15.770 | 16.328 |
| Logit mean | 8.233 | 15.076 | 14.915 | 15.364 |

The dramatic local complementary effect is real but does not establish
broad transfer. Midpoint gains over ordinary on the original test reps
vanish on the much larger held-out-group nonrep bank. Full data:
[merge_frozen_broad.json](merge_frozen_broad.json).

## Donor-free training-loop result

Follow-up executed all five controls, eight paired blocks, under
[MERGE_PLAN](MERGE_PLAN.md). No generic gain. Exact 124 held-out-group
nonrep success: ordinary full 13.80%, full optimizer-reset control
11.12%, sequential half-batch 13.99%, isolated endpoint weight mean
11.11%, periodic mean 12.07%. See [complete merge study](MERGE_RESULTS.md).
