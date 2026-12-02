# Unordered in-context pointer programs: looped attention pilot

## Prespecified question (2026-12-02)

Does the recurrent attention processor learn a reusable memory routing
operation, or merely solve the shallow training instances? Can changing
hidden-state training noise improve routing after native competence?
This is a distinct step beyond our NAND DAG experiments: no attention
adjacency, topological order, parent indices, intermediate pointer labels,
or next-action supervision is passed to the model. The model sees a
query ID and an unordered set of key/successor records; it decides which
records to read through full learned attention. The table itself is
provided in context, so this is execution of a memory program, not
algorithm synthesis or general planning.

Each instance is independently generated: choose 8 distinct labels from
a fixed 16-ID alphabet, assign a uniform random permutation of successors,
shuffle records, choose a uniform start. The answer is f^k(start). The
successor records are exact task inputs, not semantic state hints. Random
permutations have differing cycle lengths, including fixed points; test
cases include one long cycle and successor-swapped counterfactuals. The
loop count equals k, a strong recurrent inductive bias; no k embedding
or time-dependent weights. This forces the same update rule to work at
many horizons without requiring a separately learned halting policy.

Primary processor is shared residual self-attention/FF with row-input
reinjection and changing query, no explicit position bias. A deliberately
stronger read-only-memory variant keeps records fixed and updates only the
query via the same projections, eliminating one possible drift source.
These differ in compute and inductive bias; primary comparisons are within
architecture. Width 32, 4 heads, 16 labels. Two objectives (end-label CE
and terminal-reward group centered RL), 3 initializations each. Native
curriculum 800 updates one hop, 1200 updates uniform 1-4 hops, one table
size (8), batch 24 x group 8, Adam 0.003, no noise. No intermediate labels
or judge. All seeds evaluated at 1,2,3,4 hops on a shared independent
native bank; fork only if greedy >=90% separately on each of four banks.
Report all failures rather than selecting better checkpoints. If CE
qualifies but RL does not, the fork tests RL from an existing supervised
base, not RL-from-scratch algorithm acquisition.

From each qualified checkpoint, identical optimizer, data/action/noise
streams and 600 matched updates, compare ordinary RL, noisy RL, ordinary
CE, noisy CE. Independent zero-mean Gaussian std0.25 on the updated
dynamic state per tick; no noise in any evaluation. Noise is never
supplied to labels or table generator. Static-memory architecture
perturbs query only, unlike recurrent full-memory; this is part of its
architectural definition. Report actual proposal/mixed/reward counts,
node-ticks and attention pair-ticks. Compare initial frozen checkpoint.
If native competence fails, retain negative finding rather than use OOD
scoring for training/model selection.

Evaluate 1,2,3,4-hop native, fresh 8-table 5,7,11,17,31 hops; 16-table
1,4,7,11,17,31 hops, 16-table single-long-cycle 7,11,15,17,31 hops.
Measure clean intermediate query correctness along true path (diagnostic
only, no training use), and paired same-query successor-swapped records
filtered for changed answers. Check that row permutation changes neither
task nor model output except floating-point tolerance. No evidence of
routing if native fails or if longer cases merely wrap cycles; long-cycle
and counterfactual banks are mandatory to interpret extrapolation.

Hypothesis: a noisy competent fork can retain high shallow accuracy but
improve 16-row long-cycle 11/15-hop exact performance and paired
counterfactual accuracy over ordinary continuation. An alternative is that
stable memory routing depends primarily on architecture: read-only memory
without noise catches up. Decision: if neither architecture has native
competence, fix acquisition before making stability claims; if static
clean succeeds, don't attribute everything to noise; if intervention gains
are present only for wrapped cycles, reject the strong reusable-routing
claim. Small exploratory panel, no publication-level significance claim.

Prior art: Universal Transformers (Dehghani et al., 2018,
https://arxiv.org/abs/1807.03819) supplies the repeated shared block concept.
The user bibliography describes looped-transformer multi-hop and retention
experiments; this pilot differentiates through freshly randomized
in-context memory, paired terminal-reward forks, and exact counterfactual
tests, not a claim of first pointer-chasing transformer. K-hop target
selection resembles established pointer-chasing/associative recall tasks.
