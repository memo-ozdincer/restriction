# Soft tying in reusable attention computation — registered plan, 2026-12-02

## Hypothesis

Soft weight sharing may preserve an already-learned reusable computation when
layers specialize away from an exactly tied recurrent processor. Test whether
soft tying improves *productive progress*, rather than holding fixed answers,
compared to completely free untied blocks at identical effective depth. Inspired
by Saunshi et al. [Reasoning with Latent Thoughts](https://arxiv.org/abs/2502.17416),
Section 4; not a reproduction of their synthetic or LLM experiments.

Use all three archived static-memory attention checkpoint seeds 42–44 of
`../ut_frontier_pilot`, each independently qualified after terminal CE
(>90% native 1–4-hop correctness). These already learned a meaningful
transition and have 15-hop generalization headroom. Model sees a query and
unordered input key/value records; does not receive attention edges, read
schedule or intermediate correctness labels. Number of iterations equals
requested hop count (a supplied budget, not a supplied computation path).
Existing fork code and exact independent verifier are snapshotted as base.py
and base_audit.py. The source prefix checkpoint model+Adam+RNG is copied
byte-identically; input SHA256s verified against original record.

## Matched intervention

Expand hard-tied single block into 4 independently trainable block copies,
identical at fork, shared input encoder/final norm/output head as in source.
Corresponding Adam moments and step counters are cloned independently to
preserve each block's initial optimizer state. Train with original 1–4-hop
bank, 600 updates, batch24 × G8 proposals, exact same RNG/action streams,
Adam .003 and grad clip 1. Two separate objectives (original terminal-label
CE, or group-centered binary terminal-reward RL). Within each objective
compare: original hard tie (10,224 parameters), periodic untied 4-block model,
and same periodic untied model with soft tying at lambda=.1 and 10. Initial
logits identical across all three architecture families. Untied/soft models
use block0,1,2,3 cyclically at every iteration, no inferred phase or loop
index features. Native task horizon<=4. All arms have identical forward/
backward query ticks and attention pair ticks; hard tying has fewer unique
trainable parameters and different gradient aggregation, so this is a
parameter-count/architecture comparator, not isolated regularizer contrast.
For soft-vs-untied, everything except the penalty is matched. No internal
noise included: prior work has covered that, and combining interventions
would obscure the central causal question. No change to task or readout.

Penalty: mean of `1 - cosine(flatten(W_i),flatten(W_{i+1}))` over six
matching attention/MLP weight matrices (Q/K/V/O/FF1/FF2) and three adjacent
block pairs. Paper's displayed equation appears to add cosine similarity
while text describes encouraging similarity; we implement the latter intent
by minimizing cosine distance and document choice, not a literal loss
reproduction. Biases and norms not penalized. λ10 matches paper's illustrative
strength; λ.1 explores weaker regularization without assuming transfer of
loss scaling. Report matched recurrent compute plus regularized tensor element
pairs processed, separate parameter-regularizer overhead (no claim FLOP
match including auxiliary regularizer). Report adjacent weight cosine and
mean/max loss across training, final all-pair cosines and actual weights.

Primary: exact expected/greedy answer and every intermediate hop correct on
same original 16-key single-cycle banks 7,11,15. These do not wrap and require
longer distinct traversals than any training case. Independent counterfactual
value swaps (same multiset, changed target) test both answers correct.
At each loop compare to *that loop's* true target f^t(start), not a fixed
answer; dynamic progress rather than retention. Secondary: 8-row random,
16-row random banks, 17/31-hop wrapping cycles (not distinct path extension).
Native retention across all four held-out banks is mandatory: if a gain
only occurs with native collapse do not label it superiority. Frozen prefix
metrics retained, not selected. Inference all clean; no oracle stopping.
Original `evaluate` supplies independent target checks. Additional independent
NumPy replay from archived weights (selected primary banks) audits outputs,
training streams and evidence. All seeds retained; no post hoc tuning.

Decision: if soft ties preserve native competence and materially improve all-step
and final correctness over free untied and hard-tied continuations on longer
non-wrapping paths, study reusable block specialization. If soft only matches
hard tie, it protects generalization from untying, not a superiority result.
If no arm improves over frozen prefix, don't imply new generalization merely
because clean continuation worsens. If soft penalty dominates RL, report openly.

Operational: source commit/dirty status and file SHA manifests tracked; trusted
small checkpoints from previous in-repo experiment retained in compact result
archive or referenced by SHA. Isolated unique remote path
`/scratch/memoozd/rrl/saunshi-soft-tying-20261202` with def-zhijing/compute,
192 allocated cores. If Trillium authentication unavailable, local fallback
requires parent approval and limits at most two concurrent single-thread jobs;
record independent runtime versions and cross-host drift. No changes to
shared code or project metadata. No unrelated files copied/pushed.

### Local fallback decision before any outcome

Trillium authentication denied in parent preflight (user notified, no alternate
host/account attempted). Parent approved local pilot of seed42 CE four arms
(hypothesis test from competent checkpoint), all 600 updates. This is the
first deterministic seed, not selected by current outcomes. Remaining paired
seeds 43/44 and all terminal-RL branches remain pending cluster access and
scientific decision, not completed here. Local Torch 2.15.0/Python3.13 and
NumPy installed in shared isolated `/tmp/saunshi-cpu-venv`; at most two
single-threaded processes run concurrently alongside other council pilots.
Cross-host old endpoint digests need not reproduce; all initial logits and
10-step original hard CE equivalence unit checks passed locally before run.
