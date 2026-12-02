# Published Looped Transformers for Length Generalization: parity pilot

## Hypothesis, registered before training

Fan et al., ICLR 2025, [Looped Transformers for Length Generalization](https://arxiv.org/abs/2409.15647)
already obtains strong length extrapolation on parity with an adaptive
inference horizon. Our negative global-UT and scratch-controller pilots
therefore do not demonstrate a general inability of looped attention to
execute learned algorithms. Test whether our internal perturbation improves
a published strong architectural/objective baseline in a *controlled
downscaled parity setting*. If the downscaled ordinary learner does not
acquire native parity, this remains an acquisition probe, not an
extrapolation superiority result.

## Provenance

Official source https://github.com/UW-Madison-Lee-Lab/looped-tf pinned
33650c3c0cec3dd1d466b32489aaf30df4bda796. Use unmodified archived
`src/models.py` (GeneralTransformerModel and repo-local modified GPT2
backbone), `src/generate_training_data.py` (parity generator),
`src/utils.py`, `src/curriculum.py`. The official training and evaluation
files/configs also in source snapshot for audit. No published model files
in pinned tree and no GitHub releases at time checked; no pretrained
checkpoint used. Archive SHA256 in upstream.sha256; full snapshot also held
in remote scratch. User repo tracks our wrapper and provenance, not third
party model dependencies/large source archive.

Original config: H256, heads64, one layer, max position4096, batch64,
100001 updates, curriculum n_points2→21 interval500, AdamW LR1e-4.
Ours: H64, heads16 (same 4-dimensional heads), one layer, positions128
(inactive learned position table but causal mask support), batch16, 4000
updates, curriculum n_points2→21 interval100. Exact max train length20
as official generator uses exclusive bound n_points. AdamW LR1e-4,
gradient clipping1, cosine scheduler activated strictly after 21*100 as
in official train.py, no EMA (official default). No GPU or wandb logging.
CPU PyTorch2.14.1 replacing official CUDA2.1.2. This is **not an exact
paper replication** or direct numerical comparison to published test
curve; reduced model, batch, training steps, and altered curriculum are
declared. Compare only paired arms under this shared configuration.

## Training

Two paired seeds 100,101, two conditions each:
- ordinary: call official looped_forward unchanged;
- internal perturbed: exact same input injection and forward_single
  recurrence, previous output hidden state plus iid N(0,0.3²) before its
  next use; clean per-loop readout. No perturbation of initial zero or final
  logits. Independent noise stream consumed in ordinary too. This probes
  computational state stability, not answer-logit stochasticity.

Training for each example selects official loop `batch_num-1` (zero-based)
from horizon n_points+2, then CE of every official masked target position
(answer **and padding targets**, preserving objective). No intermediate
state labels, but **terminal-label supervised**, not terminal-reward RL.
The official per-example output depth is a structural prior; do not call
this the user’s unsupervised scheduling method.

## Evaluation

At each 1000-update checkpoint evaluate current max training length on
a fresh fixed 64-word bank, never select checkpoints. Final length
20 native; OOD 24,30,40,50,64. All 128 fresh examples per length paired,
official generator with exact requested length and max_len=n+2. No noise
at inference. Verify parity and padding labels independently. Primary
official fixed-n exact match over full output mask. Secondary official
confidence-adaptive choice among n+20 loops, minimum CE against own
greedy argmax (not true labels), on same bank. Record all depth curves,
oracle-best depth separately (diagnostic), parity-bit accuracy and
padding accuracy. Native qualification: >=95% exact official fixed-n
accuracy at length20; report unconditional all seeds and whether
qualified. No additional training simply because native fails.

Decision: if a competent downscaled baseline learns parity on20 but fails
OOD, and noise acquires materially better parity exact accuracy at longer
lengths under matched adaptive/fixed depths, examine whether the result
survives the original-scale architecture. If baseline already perfect,
the intervention lacks headroom. If all native fail, this CPU-downscaled
training regime is insufficient and no comparator-outperformance claim
can be made. No automatic increase from 4000 to 100k updates.

## Operational notes

Dependencies installed only into unique remote scratch target
`/scratch/memoozd/rrl/ut-published-length-20261202-01/deps` from Alliance
offline wheelhouse; base shared venv untouched. Existing torch from
`/scratch/memoozd/rrl/noise-external-dnar-20261130/.venv`.
Official model import and real forward succeeded without upstream edits.
The local upstream archive is excluded from Git; reproduce via
git archive of exact pinned commit paths: src/models.py,
src/generate_training_data.py,src/utils.py,src/curriculum.py,src/transformers,
src/conf/parity.yaml,src/conf/models/parity.yaml,src/train.py,src/test_func.py.
