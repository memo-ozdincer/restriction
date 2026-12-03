# Actual pretrained latent model: reusable computation without decoded intermediate
Independent frontier wave candidates, grounded in raw pointer interface
rescue and MIN/RPS child interface failure:
1. **Fixed-size persistent continuous computation.** Reuse a model's own
computed hidden state across naturally segmented command streams, with no
decoded midpoint. Long-term endpoint one frozen shared model accurately
executes 100–1000 hops, trained only short segments, and retains computation
that is not faithfully expressible by its current argmax or soft-token
distribution. This is the selected bounded pilot.
2. **Program-as-function latent object.** Compile an arbitrary command list
without a start entity into reusable hidden representation; query many
independent starts and compose two such objects. Near-exact 200-entry
permutation on unseen program families and composition of 2–8 latent
objects would demonstrate higher-order learned computation vs simple
latent scalar memory. However prior Ouro sealed workspace failed despite
many rewards, and query-blind compression risks same shortcut. No job.
3. **Heterogeneous latent value join.** Compute independent arithmetic/
logical subprograms through native language model, then consume their own
hidden states in an unseen mixed operation, without copying text answers
or supplying semantic labels. Hard endpoint single latent interpreter
retains independent useful computations and combines them across unseen
mixed-depth DAGs. Requires actual competent primitives, not assumed.
External token decode + recomputation and exact interpreter are critical
controls. No job.

Selected first test uses real released Kohli et al. 28.5M recurrent
Transformer (Loop, Think & Generalize, arXiv:2604.07822), checkpoint
epoch5019 from official 12-hop dynamic model, pinned prior manifest SHA256
6d27c776e7e3a1b94ba6acdef573ea5bbfa3e22225211789809a28f969b23794; original
source revision bb22b192977b1b136fde985c8e7a2392d172d97a, unchanged model,
50-token pad, vocabulary, no positional embeddings or input injection.
Actual checkpoint cached locally; SSH GPU/CPU auth unavailable (root
instructed no alternative hosts). Local isolated Python3.13 Torch2.8.0,
Transformers4.53.3, Apple MPS; FP32 only, CPU fallback if MPS fails.
No Ouro sealed workspace duplication. No new model architecture or training
until frozen qualification; first measure actual continuation interface.

Task exact native relation-chain answer with 200 entities and 10 known
random permutation relations, verified by complete released atomic table.
New disjoint test bank: 24 families each for 4+4 and 8+8 split. Two
different prefix histories converge to identical intermediate entity by
valid deterministic relations (diagnostic pairing only, no intermediate
oracle state used in primary). Two suffix chains differ at one relation
and have different final answers, yielding four cases per family.
Reject exact full query matches anywhere in released training artifact;
prefix/suffix exact train-overlap recorded. Original official 12-hop
50-record test panel is compatibility gate (at least80% exact at8 loops
before proceeding). Full combined native direct prompt at8/16 loops;
same allocated16 blocks as 8+8 separate prefix/suffix. Each actual
continuation uses identical model and compute; vary only first-position
input representation: native greedy prefix token (explicit token baseline),
raw prefix last-position hidden vector, same vector norm-matched to mean
entity embedding norm, final-LayerNorm output norm-matched, model's own
soft-token probability weighted embedding, same norm-matched soft token.
Same ordinary native token embedding oracle of true midpoint **diagnostic
only**, never primary. All continuation prompts have only suffix relations;
no source commands, no oracle position or chosen intermediate answer.
Prefix computation output vector from exact frozen real network. Store
all output readouts over8/16 steps, prefix vectors and following
readouts, full raw pairs, native hard/soft and direct controls. Exact
classical verifier uses relation composition; wrong prefix token cannot
lead to correct suffix under exact permutation, so any recovery audited
for whether model's own discrete suffix computation made a compensating
error (not evidence of covert correctness). Each history pair same target
and new suffix counterfactual target; both must work. External split is
explicitly provided and **not self-orchestration**; this measures functional
streaming interface only. Full source native task always unchanged;
stopping at fixed8/16, oracle-best loops diagnostic only.

Hypothesis: some computationally correct frozen hidden states remain
useful when passed to next program despite differing geometry from input
embeddings, and at least some retained information survives wrong
intermediate readout better than soft-token baseline. Strong native
frozen alternative interface gate: >=20% exact total in latent arm
at8+8 with matched controls, >=5 distinct complete changed-query
families, and >=3 wrong-argmax prefix recoveries missed by both unmodified
hard and normalized soft token, with oracle suffix competence. If no
native flexible capability, cull and no training. If latent interface
nearly ceiling but hard/soft equally good, only retain narrow interface
observation, no further research. If real signal but below token baseline,
one small terminal-only adapter pilot possible contingent on result;
not pre-authorized indefinite tuning. The ambitious result eventually
needs fixed-size continuous carry to outperform ordinary token-based
segmentation under matched FLOPs on long unseen sequences, not beat an
exact classical interpreter. Prior art soft token Coconut, continuous
compute Huginn, neural compositional representation; no claim generic
latent state transfer is novel. Record raw negative trajectory first.

Implementation smoke failed exact equality of last-token readout vs
native full-sequence projection on local MPS (before any panel scored).
Corrected hook to apply identical full-sequence LayerNorm+LM head shape
before slicing, rather than sliced hidden-only matmul; same mathematical
result but avoids known backend shape-dependent numerics. Keep failure log,
assert exact parity. No changed outcome threshold or task.
