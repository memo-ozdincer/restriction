# History-conditioned continuation in a hidden-symbol puzzle

## Registered hypothesis (before any execution)

A learner may acquire more reusable interpretations of its own experience if
multiple continuations follow the same observed history. A second, distinct
hypothesis: a stable public entity encoding removes accidental identity-binding
friction. Neither mechanism supplies the hidden rules, a preferred action,
a posterior or a success trace. Terminal task score alone trains every arm.

**Puzzle.** A hidden uniformly sampled bijection of four visible object labels
to four outcome labels persists for an eight-trial episode. On each trial the
target outcome and the inventory order are sampled independently; choosing one
object reveals its outcome. One point for a match, zero otherwise, but the
learner is only trained on the final eight-trial total / eight (no per-step
returns, shaping or learned judge). Each policy gets current target, current
inventory order and raw prior events (prior target, prior order, chosen action,
observed outcome). All choices are legal. No belief-state computation is coded
into the network. This is a toy partially observed puzzle, not DeepMind Alchemy.

**Factorial controls.** Native action indices are slots; the public-identity
arm instead addresses the same four objects using their persistent labels.
History stores the chosen native index or persistent label accordingly; prior
inventory order is retained in both. These interfaces are invertibly related
and the network and feature dimensions match. Both are evaluated natively in
their own interface; a separate cross-interface test would require learning an
adapter and is not claimed here. The identity intervention is environment design,
not evidence of a new RL algorithm.

Each training batch has independent groups of four episodes sharing the same
latent permutation. The independent arm samples four separate prefixes and
futures. The branching arm samples one prefix (three trials, no outcome
filter) per group, replaying it into all four rows, then samples independent
future targets/orders and policy decisions. Both use the same batch shape,
full forward/backward action-slot accounting, primitive replay budget, same
number of latent task draws and updates. Branching generates fewer fresh prefix
samples; log that difference. The prefix action gradient is weighted by mean
return across the four child suffixes (via duplicated log-probabilities and
normalization), not treated as four independent discoveries. Baseline reward
uses leave-one-group-out, independent of the current group. No off-policy replay.

**Evaluation.** Always ordinary (unbranched) fresh histories, deterministic
train/eval split of hidden permutations, same evaluation episodes and action
sampling seeds across arms. Report trial-wise success, early/late success,
terminal mean, perfect episodes, success on previously observed versus
unobserved targets (a history-use diagnostic), fresh episodes on train chemistries and
held-out chemistries. Independently replay every evaluated action list using
scalar semantics to verify score. An explicit history-lookup policy is a
reference diagnostic, not a training source or optimality claim. This is small
MLP REINFORCE (not GRPO or LLM). Holdout generalization measures new bijections,
not a new rule class. Compare branching to independent within each encoding,
and identity to native within each trajectory sampler; do not conflate the two.

**Decision:** If branching increases held-out late-trial score with no extra
inference compute, inspect whether learning extracts more value from evidence;
if no improvement or a loss, shared histories may reduce diversity or increase
correlation instead. If public identity helps but branching does not, treat
this as representation engineering rather than an exploratory-RL breakthrough.

Pilot sweep: four paired seeds (42–45), 2000 updates, batch 128, hidden width
48, learning rate 0.003, 8 trials, branch after third trial, group size four.
Training horizon fixed; no test data used in training. Evaluate at start and
500, 1000, 1500, 2000 updates with 512 episodes per split. Full run command
and exact output schema are in run.py. Local smoke only validates code paths.
