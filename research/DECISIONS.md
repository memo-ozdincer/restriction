# Decision Log

Record decisions before running the affected experiment.

## September 12 authorized C5 restart

The user explicitly approved restarting C5 and its C2 comparison, superseding
D-112's pause for this condition only. Prefer `def-zhijing`; do not restart
the separate matched-GRPO control under this approval.

Hypothesis before submission: C5 reward rejection may change coverage and
base-support recovery relative to C2 even though C3 zero-advantage blocking
lost the completed syntactic exploration comparison. Distinguish genuine
reward rejection from C3, without claiming that dominant proofs are invalid.
Preserve pristine initialization, frozen archive, seed, optimizer, and budget.
Reuse the untouched retry-7 prepared directory and checksummed training runner
with fresh scheduler IDs. Preserve its 32 Lean workers and runtime-only node
exclusions; C2 used 64 workers, an operational difference to disclose and audit
through failure accounting. Evaluation uses the identical 467-theorem panel,
128 attempts, 16 workers, and no blocking. Compare pass@k, raw and
equal-correct-draw coverage, six syntactic representations, and symmetric
base support missing from C1. Do not select a favorable representation after
seeing C5. The expected result could falsify a generic blocking benefit.

The legacy preflight default points to a moved environment; rerun using the
actual bundle venv and Lean root before submission. Preserve the frozen
training commit and separately pin the condition-label additions needed for
C5 evaluation/finalization and its new comparison analysis.

## D-001 - Repository base

- Date: 2026-07-18
- Decision: use official repository commit
  `ca1cff05ebdf2cfe9737fd416897da838a93e11a`.
- Reason: preserve a reviewable causal diff from the paper implementation.

## D-002 - Primary model

- Date: 2026-07-18
- Decision: use `deepseek-ai/DeepSeek-Prover-V1.5-SFT` for actor and reference
  initialization.
- Reason: exact paper model; changing it would confound the comparison.

## D-003 - Mode detector

- Date: 2026-07-18
- Decision: deterministic tactic/lemma signature, plus exact normalized proof
  hash as a secondary identity.
- Reason: no learned judge, repeatable enforcement, and auditability.
- Risk: this remains a proxy for mathematical strategy.

## D-004 - Blocking threshold

- Date: 2026-07-18
- Decision: dominant share must be greater than 0.50 with at least 4 verified
  correct proposals.
- Reason: simple majority rule and a minimum evidence guardrail.

## D-005 - Compute accounting

- Date: 2026-07-18
- Decision: blocked proposals consume the fixed proposal budget and are not
  resampled for free.
- Reason: avoid giving the intervention extra inference compute.

## D-006 - Track order

- Date: 2026-07-18
- Decision: test the mechanism in the Rewarding the Unlikely Lean/GRPO
  implementation, then open a Rewarding the Rare implementation, and defer STP
  until the small controlled experiment is interpretable.
- Reason: the first implementation supplies deterministic verification, a
  narrow code seam, and the same DeepSeek-Prover base used by STP without
  requiring STP's conjecturer and large iterative data pipeline.

## Open decisions

### Dataset identity

Verify which checked-in parquet files reproduce the paper's 10K main analysis
and approximately 11K final experiment. Record row counts, content hashes, and
the selected primary split here.

### Exact model revision

Resolved from the local Hugging Face cache:

```text
e9a6e6fbb67620d4e9c4944bc51ff7c435af12da
```

### Cluster compatibility patches

List every required environment or compatibility patch. Keep them separate
from the algorithmic commit where possible.

### D-007 - Scratch-local cluster environment

- Date: 2026-07-18
- Decision: reuse `/scratch/memoozd/rl/prime-rl/.venv` as the GPU environment,
  add only Ray, and keep the verifier checkout and uv cache under `/scratch`.
- Reason: this is the tested cluster CUDA/Torch/Transformers/vLLM stack from
  `../Nowak-coordination`; rebuilding it would be slower and less reliable.
- Compatibility note: this repository's historical pins (`transformers<4.48`,
  `vllm<=0.6.3`) are not re-resolved into the shared venv. The choice is an
  environment reuse expedient and must be validated by the unchanged inference
  smoke before any intervention results are trusted.

### D-008 - Bootstrap status and failed shared-venv repair

- Date: 2026-07-17
- Decision: do not claim C0/C1 until Ray and the historical veRL dependency
  stack pass import, verifier, and inference smoke tests.
- Evidence: the shared PRIME venv has the newer Torch/Transformers/vLLM stack,
  but Ray became an incomplete/mixed install during repair and `tensordict` is
  absent. Lean and Lake are now installed under scratch.
- Consequence: the bootstrap record is documented in
  `research/CLUSTER_BOOTSTRAP.md`; no experiment metrics are entered.

### D-009 - Legacy environment and REPL completion

- Date: 2026-07-17
- Decision: use the separately provisioned `.venv-legacy` for this veRL
  release and leave PRIME-RL's environment untouched.
- Evidence: the frozen legacy stack imports successfully; DeepSeek's REPL
  dependency builds successfully at revision
  `c6199a81de2a7e16cb27d6f85f56cff7043cd27f`.
- Consequence: environment setup is complete and the next gate is one Lean
  verifier acceptance test. C0/C1 remain unrun and unreported.

### D-010 - Upstream verifier runtime paths

- Date: 2026-07-17
- Decision: run the unchanged DeepSeek verifier process with
  `HOME=/scratch/memoozd` and its current working directory set to
  `/scratch/memoozd/rl/DeepSeek-Prover-V1.5`.
- Reason: upstream `prover.lean.verifier` resolves Lake as
  `$HOME/.elan/bin/lake` and the Lean workspace as the relative `mathlib4/`.
  The cluster installation instead uses `/scratch/memoozd/.elan` and the
  `mathlib4` checkout resides in the DeepSeek repository. Neither mismatch is
  an algorithmic choice, so this preserves verifier source and semantics.
- Consequence: do not modify the Lean verifier or create a workspace symlink
  in this repository. Launch baseline inference from the DeepSeek checkout
  with `PYTHONPATH` including this checkout.

### D-011 - Pinned Mathlib build artifacts

- Date: 2026-07-17
- Decision: retrieve the cache for the already pinned DeepSeek `mathlib4`
  revision with `lake exe cache get` before verifier or inference runs.
- Reason: the checkout contains neither `.lake/build/lib/lean/Mathlib` nor
  compiled imports; consequently even the upstream verifier's `import Mathlib`
  fails. `lake build REPL` builds only REPL and does not provide Mathlib's
  artifacts.
- Consequence: this is dependency provisioning, not a source or verifier
  change. Record the resulting revision in the bootstrap evidence.

### D-012 - Cache lookup after the REPL update

- Date: 2026-07-17
- Decision: preserve the DeepSeek checkout's dirty `lake-manifest.json` and
  retrieve any upstream Mathlib cache only from a disposable clean worktree at
  the same source revision.
- Reason: `lake update REPL` changed only REPL's resolved commit from
  `3334a97b268ecc67beb36a75787f7e831208a724` to
  `c6199a81de2a7e16cb27d6f85f56cff7043cd27f`. The cache service rejects the
  resulting dirty manifest (0 of 4650 artifacts available), while changing it
  back would discard an existing environment repair.
- Consequence: do not reset or checkout the user's DeepSeek worktree. If a
  clean worktree cache is compatible, copy only the generated build artifacts;
  otherwise build the pinned dirty workspace and report the extra provisioning
  time separately from experiment time.

### D-013 - No cache for the pinned Mathlib source revision

- Date: 2026-07-17
- Decision: build the pinned DeepSeek Mathlib workspace locally before the
  baseline gate.
- Evidence: a clean disposable worktree at
  `2f65ba7f1a9144b20c8e7358513548e317d26de1` also resolved 0 of 4650 cache
  artifacts, so the issue is not the dirty REPL manifest.
- Reason: retaining DeepSeek-Prover-V1.5-SFT is required for the primary
  experiment. Substituting Qwen would be a separate, non-comparable control.
- Consequence: record build wall-clock time as environment provisioning, never
  as experiment time, and do not start C0 or C1 until verifier acceptance
  succeeds.

### D-014 - Base-inference smoke scope

- Date: 2026-07-17
- Decision: use a deterministic one-row derivative of
  `data/mff-lwb-10k-seen.parquet` for the base-model smoke, with the upstream
  proposal count, prompt, verifier, model, and sampling settings unchanged.
- Reason: this gate checks model loading, generation, proof parsing, and Lean
  verification; it is not a C0 result. Limiting only the number of prompts
  prevents a baseline smoke from becoming an unreported training run.
- Consequence: enable the existing `trainer.sample_only` path and stop after
  its one generated batch. The derivative's path and checksum must be saved in
  the smoke run directory and never used for C0/C3 analysis.

### D-015 - vLLM compatibility correction

- Date: 2026-07-17
- Decision: replace legacy-environment `vllm==0.4.1` with the repository-supported
  `vllm==0.4.2` wheel without changing the repository's vLLM adapter.
- Evidence: the base-inference smoke reached the worker import and stopped
  before model loading because `verl.third_party.vllm` explicitly supports
  0.3.1, 0.4.2, 0.5.4, and 0.6.3, but not 0.4.1.
- Reason: 0.4.2 is the nearest explicitly supported release; the correction is
  confined to the legacy environment and does not alter the algorithm,
  verifier, data, model, or sampling settings.
- Consequence: refresh `research/legacy-env-freeze.txt` after installation and
  rerun the identical one-row smoke from a fresh Ray process.

### D-016 - FlashAttention runtime dependency

- Date: 2026-07-17
- Decision: install the FlashAttention extension compatible with the legacy
  Torch/CUDA environment before rerunning the base-inference smoke.
- Evidence: after vLLM compatibility passed, the unchanged FSDP actor import
  stopped at `from flash_attn.bert_padding import ...`; no model weights or
  rollouts were initialized.
- Reason: this is a direct runtime dependency of the upstream actor path, not
  an experimental factor. It was deliberately absent from the initial login
  node freeze pending confirmation that the legacy run required it.
- Consequence: pin the resolved package in `research/legacy-env-freeze.txt`.
  The smoke must restart in a new run directory; no failed attempt is counted
  as a baseline result.

### D-017 - Supported Torch/vLLM binary pair

- Date: 2026-07-17
- Decision: align the legacy environment to vLLM 0.4.2's declared Torch 2.3.0
  binary dependency and replace FlashAttention with the matching prebuilt
  wheel.
- Evidence: vLLM 0.4.2 metadata requires `torch==2.3.0`; the legacy Torch
  2.2.1 build leaves vLLM's `_C` extension with unresolved
  `c10::cuda::ExchangeDevice(signed char)`. This occurs during vLLM GPU
  profiling after the DeepSeek weights load, not in trainer logic.
- Reason: vLLM's compiled extensions require an ABI-matched Torch release.
  Changing source adapters to accept 0.4.1 would not repair that ABI mismatch.
- Consequence: this is the final environment compatibility correction. Verify
  the legacy veRL imports after the upgrade and refresh the complete freeze
  before restarting the smoke in a new directory.

### D-018 - Registered 10K-split C0 data

- Date: 2026-07-17
- Decision: use `data/mff-lwb-10k-seen.parquet` for the registered C0/C1
  ladder, respecting its checked-in `split` column: 9,655 `train` rows and
  223 `valid` rows. Save immutable derived parquet files and SHA-256 values in
  each run directory.
- Evidence: the paper reports approximately 9,600 Dtrain and 200 Dval
  problems, whereas the checked-in paper-associated file has 9,878 rows with
  the above explicit labels. The repository contains no alternate 9,600/200
  source or split manifest.
- Reason: the explicit checked-in split labels are the least-assumptive,
  auditable choice. The 28K file is reserved for the separately described
  larger-scale condition until its 11K relation is resolved.
- Consequence: label C0/C1 as reproduction attempts against this registered
  split, not exact numerical reproductions of the paper's unpublished
  9,600/200 partition.

### D-019 - Resolved base-model revision

- Date: 2026-07-17
- Decision: pin the local cache's `main` reference for
  `deepseek-ai/DeepSeek-Prover-V1.5-SFT` at
  `e9a6e6fbb67620d4e9c4944bc51ff7c435af12da`.
- Evidence: `/home/memoozd/.cache/huggingface/hub/models--deepseek-ai--DeepSeek-Prover-V1.5-SFT/refs/main`.
- Consequence: record this revision in all C0-C3 run metadata.

### D-020 - Cancel incomplete C0 allocation without treating it as data

- Date: 2026-07-17
- Decision: terminate Slurm allocation `17895062` at the user's request after
  preserving its logs and configuration. Mark
  `runs/c0-base-20260717-grpo-default/` as interrupted, not failed or
  completed.
- Evidence: the run directory contains the immutable split derivatives, launch
  script, resolved Hydra configuration, and initialization log, but no proof
  JSONL or completed rollout batch.
- Reason: the allocation must not continue unattended. An incomplete
  initialization has no valid C0 statistic, archive contribution, or training
  sample count.
- Consequence: do not resume this directory as C0. On a new allocation start a
  fresh C0 directory from the exact base checkpoint and retain this directory
  solely as an auditable interrupted-run record.

### D-021 - Reconcile interrupted C0 transient batch

- Date: 2026-07-19
- Decision: retain `runs/c0-base-20260717-grpo-default/` as interrupted and
  exclude it from all C0 metrics and archive construction.
- Evidence: its `run.log` contains one completed sample-only batch (512
  accepted proposals and 187 verifier errors), contradicting the earlier
  statement that no batch completed. It contains no persisted proof JSONL,
  checkpoint, final counts, or immutable archive input.
- Consequence: describe the run accurately as a partial transient batch with
  no auditable rollout artifact. Never use its console metrics, transient
  proofs, or initialization state as C0 evidence.

### D-022 - Node-local DeepSeek verifier workspace for C0

- Date: 2026-07-20
- Decision: stage the existing DeepSeek-Prover-V1.5 workspace, including its
  pinned Mathlib build artifacts, from `/scratch` to a fresh node-local `/tmp`
  directory before the fresh C0 restart.
- Evidence: the active C0's 64 `repl` verifier processes were predominantly in
  uninterruptible `rpc_wait_bit_killable` NFS wait; `/scratch` was 94% full,
  whereas node-local `/tmp` had approximately 1 TB free. GPU generation was
  only about 8--10 seconds per batch, while Lean verification took roughly
  170--200 seconds. With the identical workspace staged to `/tmp`, the first
  five C0 batches took 63--80 seconds each (approximately 54--71 seconds in
  Lean verification), a 2.4--3x end-to-end improvement.
- Reason: this changes filesystem locality only. It copies the same verifier
  source, pinned Mathlib workspace, model, prompts, samples, and Lean
  semantics; it does not alter the experiment's algorithmic factor.
- Consequence: retain the NFS-bound C0 directory solely as an interrupted
  diagnostic record. The registered C0 restarts in a new directory from the
  pristine base model with the staged verifier path recorded in its metadata.
  `/tmp` contains no authoritative experiment artifact: resolved config, logs,
  proof snapshots, metrics, metadata, and the eventual archive are persisted
  under `/scratch/memoozd/rl/restriction/runs/` before allocation teardown.

### D-023 - Remove the artificial per-worker Lean address-space bottleneck

- Date: 2026-07-21
- Decision: retain the upstream DeepSeek verifier and Lean semantics, but make
  its process address-space limit configurable and set it to 32 GB for future
  full C0--C3 runs on the 1-TB allocation.
- Evidence: the node had approximately 1.8 TiB available memory when C0
  stalled after step 156.  The DeepSeek wrapper nevertheless passed
  `memory_limit=10` to every `Lean4ServerProcess`.  One worker then raised
  `MemoryError` while serializing its verifier result through the Python
  multiprocessing manager; the upstream scheduler has no worker-failure
  recovery path, so the trainer waited indefinitely with all GPUs idle.
- Reason: the 10-GB `RLIMIT_AS` is a runtime resource ceiling, not part of the
  model, data, prompt, sampling, Lean correctness condition, or intervention.
  Raising it prevents an infrastructure-only false failure while leaving Lean
  acceptance unchanged.  A result that cannot be serialized is still never
  accepted as correct.
- Consequence: the individual deadlocked batch (steps 151--156) is excluded,
  but the durable `global_step_150.jsonl` contains exactly 32 completed
  rollouts for each of 2,400 unique training theorems.  Continue C0 over the
  disjoint remaining 7,255 theorem rows from the same pristine base, then
  merge the two proof logs only after verifying 32 proposals per theorem.
  Record `DEEPSEEK_VERIFIER_MEMORY_LIMIT_GB=32` and the compact result-handoff
  patch in the continuation metadata.  This preserves the registered model,
  split, proposal budget, and Lean correctness condition without discarding
  completed compute.

### D-024 - Continuation launcher path resolution

- Date: 2026-07-21
- Decision: resolve every C0 run directory to an absolute path before changing
  into the node-local DeepSeek verifier workspace.
- Evidence: the first continuation start used a relative run path. After the
  launcher changed directory to `/tmp/.../DeepSeek-Prover-V1.5-c0-local`, Ray
  could not open `runs/.../train.parquet` and exited during dataloader setup.
  It produced no rollout, verifier result, or proof snapshot.
- Consequence: `launch_c0.sh` now canonicalizes its input path. The prepared
  continuation directory remains fresh and can be launched on the next GPU
  allocation; this failed start is excluded from all C0 accounting.

### D-025 - Final C0 persistence and dataloader padding accounting

- Date: 2026-08-04
- Decision: stop the active final continuation after its durable step-60
  snapshot, run the remaining 535 registered theorem rows as one last pristine
  sample-only continuation, and persist its final non-periodic step before the
  upstream sentinel exit. During aggregation retain the first 32 proposals for
  every registered theorem and report any physically generated padding group
  separately.
- Evidence: the final continuation has 1,495 rows, so its upstream 16-prompt
  dataloader has 94 batches. Proof snapshots are periodic every five steps,
  while the upstream loop raises its `Stop` sentinel at step 94 before reaching
  the end-of-epoch sample-only save. The final seven-row dataloader batch is
  also padded to the four-worker divisor, physically generating one duplicate
  prompt group (32 proposals).
- Reason: neither periodic persistence nor worker-divisibility padding is a
  scientific factor. Saving before the existing sentinel preserves completed
  verifier output without changing generation or acceptance. Selecting the
  first complete 32-proposal group per registered theorem preserves the fixed
  proposal budget; explicitly reporting the excluded duplicate group preserves
  physical compute accounting.
- Consequence: the aggregate C0 validator must require exactly 9,655 disjoint
  registered training theorems, exactly 32 analyzed proposals per theorem,
  and exactly 32 additional padding proposals. It must report both 308,960
  registered proposals and 308,992 physically generated/verified proposals.
  The padding group contributes to neither pass@N nor the dominance archive.

### D-026 - Persist observational per-proposal verifier telemetry

- Date: 2026-08-04
- Decision: beginning at the durable C0 step-60 boundary, persist deterministic
  proposal/theorem/proof identities, response token count, wrapper parse time,
  verifier queue wait, Lean verification time, verdict, failure class, timeout
  flag, verifier worker identity, tactic-prefix signature, and resolved
  config/environment hashes alongside every proof JSONL row.
- Evidence: the upstream verifier already measures `verify_time`, but its
  aggregation wrapper retained only correctness. The process scheduler also
  carries each request's submission timestamp and worker index, so queue wait
  and worker identity can be propagated without altering request order or Lean
  acceptance. Focused tests prove the emitted verdict equals the existing
  `success_indices` result and cover acceptance, Lean rejection, timeout, and
  wrapper parse failure.
- Reason: these fields make individual stragglers and failure modes auditable.
  They are observational only: model, prompts, generation, verifier inputs,
  timeout, correctness semantics, proposal budget, and sampling remain fixed.
- Consequence: the first 261,120 durable C0 proposals retain their existing
  proof/verdict records and batch timing but cannot acquire exact historical
  per-proof latency without re-verification; do not rerun them merely to fill
  telemetry. The remaining 17,120 registered C0 proposals (plus 32 reported
  padding proposals) and all later runs use the extended schema. `parse_time`
  denotes wrapper code-fence extraction, not Lean tactic execution time;
  per-tactic execution time, CPU consumption, and peak memory remain unknown.

### D-027 - Freeze the complete C0 aggregate and dominance archive

- Date: 2026-08-04
- Decision: declare C0 complete only from the four checksummed authoritative
  proof snapshots recorded in
  `runs/c0-base-20260804-seed42-complete/validation.json`, retain the first 32
  proposals for the one padded theorem, and freeze the resulting tactic-mode
  archive for downstream blocklist construction.
- Evidence: the aggregate and an independent second audit both found exactly
  9,655 registered train theorems, 308,960 registered proposals, 308,992
  physically generated and Lean-verified proposals, 32 excluded padding
  proposals, and 168,029 registered correct proposals. The archive contains
  counts for all 7,785 solved theorems; its counts sum to 168,029 and its
  SHA-256 is
  `fcffb4a3dc9baf837d4780ec30855308ebc7f0c5086d607162889938b5e426d3`.
- Consequence: this archive is the only C0 discovery source for later C3
  blocklist construction. Do not add test rollouts, interrupted transient
  batches, the excluded padding group, or later C1/C2/C3 outputs to it. C0 is
  sample-only and supplies no actor or optimizer checkpoint.

### D-028 - Bound the unchanged C1 engineering smoke to one update

- Date: 2026-08-14
- Decision: run the first 16 registered training rows and first 16 registered
  validation rows, in source order, as the C1 engineering smoke at seed 42.
  Retain 32 proposals per training theorem, the registered C1 optimizer and
  sampling settings, and the unchanged Lean verifier. With
  `problem_batch_size=16`, `train_batch_size=256`, and dynamic updates, this is
  one dataloader step, 512 generated proposals, and exactly one actor update.
- Reason: the smoke tests generation, verification, advantage calculation,
  reference-policy scoring, backpropagation, checkpoint persistence, and fresh
  initialization. Reducing only the number of prompts bounds engineering
  compute without changing proposal count per prompt or the treatment.
- Consequence: label this run as an engineering smoke, never as a C1 result.
  It cannot contribute to scientific metrics, the C0 archive, or any C3
  blocklist. A full C1 run still uses all 9,655 registered training theorems.

### D-029 - Register cross-fitted stable-top blocking as a C4 ablation

- Date: 2026-08-14
- Decision: retain C3 unchanged as the primary registered intervention. Add a
  separate C4 `StableTopBlock-Restart` ablation that blocks exactly one C0
  mode only when candidate indices 0--15 and 16--31 independently have the
  same unique top correct mode, there are at least four correct proposals
  overall, and each half contains at least two correct proposals outside that
  mode. C4 retains the pristine restart, fixed 32-proposal budget, unchanged
  incorrect-rollout treatment, no free resampling, and all-blocked prompt skip.
- Evidence: the checksummed offline report
  `results/c0_crossfit_blocking.json` reconstructs all 9,655 registered C0
  groups from the four frozen snapshots. The per-half alternative-support
  floors 1, 2, and 4 retain respectively 2,425, 2,323, and 1,961 eligible
  theorems. Floor 2 covers 24.06% of training theorems, blocks 27,336 observed
  top-mode correct proposals, and retains 33,678 observed alternative correct
  proposals, or 14.50 alternatives per eligible theorem on average.
- Reason: 32 proposals cannot establish that an unobserved mode does not
  exist. Cross-fitting tests whether both the blocked mode and alternative
  positive support replicate within the fixed C0 sample. Floor 2 retains broad
  coverage while requiring more than a singleton alternative in each held-out
  half.
- Consequence: C4 is exploratory and cannot replace the preregistered C2/C3
  comparison. Build its blocklist only from the frozen C0 training snapshots.
  A later independent pristine-base 32-sample control may calibrate natural
  new-mode discovery, but it must never update either archive.

### D-030 - Persist proposal-level hard-block decisions and run counters

- Date: 2026-08-14
- Decision: before the first C3 smoke, persist `mode_id` and
  `blocked_correct` on every proof record when blocking is enabled, and report
  blocked correct proposals, trained samples, and all-blocked skipped prompts
  in the existing per-step metrics.
- Reason: hard blocking already computed these values to apply the registered
  advantage and skip semantics, but discarded them after the update. The run
  contract requires proposal, verified, correct, blocked, and trained counts
  to be independently auditable.
- Consequence: this is observational telemetry only. It does not change mode
  matching, Lean verdicts, proposal selection, rewards, advantages, prompt
  skipping, sampling, or optimization. Disabled blocking still follows the
  upstream path and reports zero new blocking counters.

### D-031 - Require a 1-TB node-memory request for full training and evaluation

- Date: 2026-08-14
- Decision: request 1000 GB of node memory for full C3 and registered Lean
  evaluation jobs. Execute queued C3 from a node-local archive of the exact
  prepared Git commit, while retaining the allocation with `sleep infinity`
  after training or setup failure.
- Evidence: the first combined held-out C0 evaluation on allocation `19060059`
  completed one 512-proposal batch, then Slurm reported two OOM kills under
  the inherited 256-GB node-memory request. The resulting lost Ray worker
  caused a 600-second NCCL all-gather timeout. D-023 had already established
  the 32-GB per-verifier process ceiling for future runs on a 1-TB allocation.
- Reason: node memory is an infrastructure ceiling, not an experimental
  factor. The model, data, prompts, proposal budget, sampling, verifier,
  rewards, optimizer, and seed remain unchanged. Archiving the prepared commit
  prevents later repository changes from altering a queued scientific run.
- Consequence: the failed evaluation directory is diagnostic only and must not
  contribute metrics. Do not launch full C3 or registered evaluation under the
  existing 256-GB allocation. Preserve the failed log and Slurm OOM evidence.

### D-032 - Prioritize the completed comparison before replication

- Date: 2026-08-16
- Decision: complete and analyze the registered C0/C1/C3 comparison before
  allocating compute to repeat runs. Do not queue additional runs
  merely to establish that a small or operationally irrelevant effect is
  repeatable.
- Reason: the immediate research objective is to determine whether hard
  dominant-mode exclusion produces a material exploration signal. The most
  decision-relevant first evidence is held-out pass@N, correct mode coverage,
  new correct modes relative to C0/C1, block rate, and all-blocked prompt rate
  from the already compute-matched pipeline.
- Consequence: if the comparison shows a material effect, replication becomes
  a confirmation step before a strong scientific claim. If it is null or
  marginal, prioritize mechanism diagnosis or the separately registered C4
  stronger exclusion ablation rather than spending the next allocations on
  identical seeds. Keep C4 exploratory and use the completed comparison to
  select the next mechanism experiment.

### D-033 - Resolve the sample-only evaluation advantage estimator explicitly

- Date: 2026-08-19
- Decision: rerun the registered C0 evaluation in a fresh `retry1` directory
  with `algorithm.adv_estimator=grpo` explicitly resolved. Preserve the failed
  prepared directory and record the operational launcher checksum and resolved
  Hydra config for the retry.
- Evidence: the prepared evaluation launcher omitted an advantage-estimator
  override, so the inherited default resolved to `gae`. Upstream worker
  initialization deliberately raises `NotImplementedError` for `gae`; the run
  stopped before model-worker creation, sampling, or Lean verification. Both
  pinned evaluation commits contain the same omission.
- Reason: evaluation is sample-only and performs no advantage computation or
  optimizer update, but worker construction still requires a supported
  estimator value. `grpo` matches the registered training path and changes no
  model, data, prompt, sampling, verifier, proposal budget, correctness signal,
  or seed.
- Consequence: exclude the failed launch from all metrics. Use the fresh retry
  for C0 and the same explicit estimator for C1/C3 evaluation so every
  checkpoint is evaluated through an identical resolved configuration.

### D-034 - Extend the completed C0/C1/C3 evaluation to pass@128

- Date: 2026-08-20
- Decision: evaluate the pristine C0 actor and the completed seed-42 C1 and C3
  checkpoints with fresh, complete 128-proposal draws on the unchanged 223-row
  registered-valid and 244-row miniF2F-test splits. Do not splice additional
  proposals onto the earlier 32-proposal runs. Reduce the theorem batch from 16
  to 4 so each generation-and-verification batch remains at the already tested
  512 physical proposals.
- Evidence: at pass@32, C3 recovered 481 correct tactic modes relative to C1
  across the two evaluation splits while the theorem identities solved by the
  two models were nearly unchanged. Training-window replay further shows that
  C3 slowed but did not reverse the decline in correct modes per correct
  rollout. The frozen experiment plan already registers pass@128 as a primary
  metric.
- Reason: a larger matched sampling budget tests whether the preserved tail of
  correct modes remains accessible and whether its benefit grows beyond 32
  attempts. Fresh full draws keep candidate accounting and sampling provenance
  simple and auditable.
- Consequence: all three conditions use 128 proposals per theorem, identical
  sampling settings, and no optimizer update or evaluation-time blocking.
  Report pass@1 through pass@128, mode accumulation, rarefied mode coverage,
  and C0 modes suppressed by C1 but retained by C3. This is an extension of
  evaluation, not a new training condition and not evidence that blocking alone
  caused the C1/C3 difference.

### D-035 - Exclude failed pass@128 launches and enforce the worker path

- Date: 2026-08-31
- Decision: exclude jobs `20173754` and `20173755`, cancel the still-pending
  matching C3 job `20173756`, and prepare fresh C0/C1/C3 pass@128 run
  directories after adding `algorithm.adv_estimator=grpo` to the reusable
  evaluation launcher. Add a regression test for the resolved override.
- Evidence: C0 and C1 both stopped before model-worker creation with
  `ray.exceptions.RayTaskError(NotImplementedError)` in
  `ray_trainer.py::init_workers`. Their resolved configurations show
  `algorithm.adv_estimator=gae`; neither run created a proof snapshot. The
  dependent finalizers failed closed because no persisted proofs existed. C3
  was queued with the identical launcher and had not started when cancelled.
- Reason: D-033 already established `grpo` as the required sample-only worker
  initialization path. The pass@128 launcher generalized the proposal budget
  without carrying that operational override into the tracked script.
- Consequence: the failed allocations produce no scientific observations and
  are not combined with any future evaluation. Fresh retries retain the same
  model checkpoints, data, prompts, verifier, seed, sampling settings, and
  59,776-proposal budget per condition.

### D-036 - Transfer the known-working runtime as installed bits

- Date: 2026-08-31
- Decision: package the project under one relocatable top-level directory with
  managed CPython 3.11.4 and the exact installed Python site-packages from the
  completed runs. Include the base model, the final C1 and C3 actors, every run
  record and proof log, datasets, C0 archives, Lean 4.9.0-rc1, and the built
  DeepSeek verifier. Store the full package inventory and a relative-path
  SHA-256 manifest.
- Evidence: the producing environment reports PyTorch 2.3.0 with CUDA 12.1,
  cuDNN 8.9.2.26 and NCCL 2.19.3. A fresh package-index resolution rejects the
  historical Torch/NCCL combination even though those installed bits produced
  the completed experiments and pass the current import checks.
- Reason: resolving again would silently change the runtime during the cluster
  move. Copying the installed files preserves the known-working scientific
  environment and requires no package, model, Lean, mathlib, or verifier
  download at the destination.
- Consequence: the destination requires Linux x86-64, compatible glibc, and an
  NVIDIA driver capable of the bundled CUDA 12.1 runtime. Scheduler account and
  partition directives remain cluster-specific. Transfer verification checks
  registered data/model hashes, exact runtime versions, and optionally every
  file in the bundle manifest.

### D-037 - Destination pass@128 execution on a persistent full H100 node

- Date: 2026-08-31
- Decision: run the already registered C0/C1/C3 pass@128 retries sequentially
  inside one 23-hour `compute_full_node` allocation under `def-zhijing`, using
  all four H100 80-GB GPUs and the node's scheduler-provided 745 GiB of host
  memory. Retain the allocation with `sleep infinity` after the fail-closed
  sequence so intermediate results or infrastructure failures can be inspected
  in place.
- Evidence: destination preflight passed with NVIDIA driver 580.173.02. The
  portable runtime reports the pinned Python, PyTorch, CUDA, cuDNN, NCCL,
  Transformers, vLLM, Ray, FlashAttention, xFormers, and Triton versions. Full
  checksums passed for the registered dataset, C0 archive, base-model shards,
  tokenizer, and configuration. Transfer had dropped executable mode bits from
  the bundled Lean, Elan, and REPL binaries; their contents still match the
  manifest, the owner-executable bits were restored, and a destination Lean
  acceptance proof then passed completely in 6.97 seconds. Preflight and the
  bundle verifier now check these exact executable paths rather than accepting
  an unrelated system `lake`. The destination scheduler does not accept an
  explicit memory request: ordinary four-GPU jobs receive 186 GiB per GPU,
  while `compute_full_node` jobs receive the whole 745-GiB node.
- Reason: the source-cluster jobs did not transfer as live scheduler state.
  One persistent destination allocation allows each condition to be finalized
  and validated before the next begins while preserving the registered models,
  data, prompts, verifier, 59,776-proposal budget, sampling settings, seed, and
  no-update evaluation semantics at commit
  `d031de76343142610036e0e03c216782b10537d9`.
- Consequence: job `868001` is the destination execution record. The three
  source-cluster retry IDs remain historical only. Any host-memory failure on
  the 745-GiB node fails closed and must not contribute scientific results;
  it motivates a separately recorded verifier-concurrency or H200-memory
  infrastructure decision rather than an unlogged change during evaluation.

### D-038 - Freeze the pass@128 accumulation and representation diagnostics

- Date: 2026-08-31
- Decision: before the destination pass@128 results exist, freeze one analysis
  panel that reports observed prefix accumulation and finite-sample expected
  accumulation at proposal counts 1, 4, 8, 16, 32, 64, and 128; paired
  correct-rollout rarefaction; top-mode concentration and effective mode
  counts; C0-mode suppression and C3 recovery; and paired C3-minus-C1 shifts.
  Report the registered ordered tactic-head signature as primary and always
  include sensitivity at five other resolutions: first tactic head, first two
  heads, unordered head set, tactic-head multiset, and normalized exact proof.
- Evidence: the analysis implementation reproduces every finalized pass@32
  pass@K, correct-count, and tactic-mode total, as well as the registered Pratt
  paired-Wilcoxon result (`p = 7.94050299945234e-15`). On that already observed
  pass@32 sample, the C3-minus-C1 direction remains positive at every listed
  representation, including first-head coverage (907 versus 836; paired
  `p = 0.0008603`) and exact normalized proofs (6,675 versus 6,234; paired
  `p = 1.61e-12`). At 16 equalized correct draws, C3 has 10.27 expected tactic
  modes per common eligible theorem versus 9.14 for C1.
- Reason: proposal-level accumulation tests whether C3 preserves accessible
  tail mass as K grows; correct-rollout rarefaction separates mode richness
  from differences in correctness counts; and the full representation panel
  tests whether the result depends on tactic order or fine textual variation.
  Freezing all resolutions prevents selecting a favorable identity after the
  pass@128 results are seen.
- Consequence: none of the sensitivity identities replaces `mode_id_v1` for
  blocking or the registered primary metric. They bound its interpretation;
  no identity is described as semantic mathematical strategy. The analyzer
  must fail closed unless its recomputed pass@K and full-sample counts exactly
  reproduce each run's finalized metrics.

### D-039 - Run the full C3-matched no-blocking causal control

- Date: 2026-08-31
- Decision: run one full seed-42 control from the pristine base model with
  C3's complete optimizer and sampling configuration but with hard blocking
  disabled. It uses all 9,655 registered training theorems, 32 proposals per
  theorem, two PPO epochs, KL coefficient 0.10, rank penalty zero, a fresh
  optimizer and empty rollout buffer, and the unchanged Lean verifier. No C0
  archive is loaded or consulted.
- Motivating finding: C3 produced 56.8% more on-policy correct tactic
  signatures than C1 and a robust held-out mode-coverage gain at pass@32, but
  C1 uses one PPO epoch and KL 0.02 whereas C3 uses two epochs and KL 0.10.
  Pass@128 can characterize the accessible tail but cannot isolate blocking
  from those optimizer differences. This control remains decision-relevant
  regardless of whether the pass@128 gap grows or saturates.
- Hypothesis: at the same 308,960-proposal budget, C3 will retain materially
  greater correct tactic-mode coverage than the matched control, together with
  higher paired correct-draw rarefaction and lower within-theorem
  concentration. A C3 advantage of at least 10% in total correct tactic modes
  with a positive paired rarefaction shift is treated as operationally
  material; a difference within plus or minus 5% is treated as practically
  null pending the held-out evaluation. If the control matches or exceeds C3,
  the current diversity result cannot be attributed specifically to blocking.
- Reason: this is the smallest full-scale run that identifies the causal
  contribution of the blocklist without changing data, model, prompts,
  verifier, sampling, proposal accounting, optimizer, seed, or training
  duration. A short subset run would be an engineering check and would not
  resolve the scientific confound.
- Consequence: the control launcher is mechanically tested against the C3
  launcher after removing `lean.hard_blocking.*` arguments; every remaining
  trainer argument must be identical. The control must persist zero blocked
  proposals, zero all-blocked skips, and a pristine-base lineage. After a
  complete training run, evaluate its final checkpoint on the same frozen
  held-out set and proposal budget used for the C0/C1/C3 comparison before
  making a blocking-specific held-out claim. Destination job `868049` runs the
  committed control at `4d435f29a011f8524e649cb388aed7a5d8a957ec` through
  operational runner SHA-256
  `1126ed1d0efbaac0846bd28bbef26631c13de8c9dda9ff2dc49b7e5f47e56aff`.

### D-040 - Freeze the C3-versus-control training analysis before results

- Date: 2026-08-31
- Decision: analyze the full matched control with a fail-closed, frozen panel:
  total correct tactic modes and exact proofs; paired theorem-level correct,
  mode, exact, top-mode-share, and effective-mode shifts; correct-rollout
  rarefaction at 1, 2, 4, 8, and 16 correct draws; 100-step training windows;
  C0-mode suppression and C3 recovery relative to the control; and separate
  results for the 1,014 C0-archive-eligible versus 8,641 ineligible theorems.
  Apply the D-039 10% material-support and 5% practical-null thresholds
  mechanically.
- Evidence: before control data exists, the analyzer was run end-to-end with
  C1 substituted only as a validation fixture. It exactly reproduced the known
  C1/C3 correct tactic totals (34,336 and 53,825), relative delta (56.76%),
  paired 16-correct-draw rarefaction delta (1.824), and the frozen archive's
  1,014 eligible theorem count.
- Reason: equal-correct-draw rarefaction separates richness from correctness
  count, concentration tests the proposed redistribution mechanism, and the
  archive stratum tests whether effects align with direct intervention
  eligibility while still allowing global policy spillovers. Freezing the
  complete panel prevents metric selection after seeing the control.
- Consequence: the surrogate validation is not scientific evidence about the
  matched control. The analyzer refuses mismatched theorem identities, an
  archive with any eligible count other than 1,014, reused output paths, or
  incomplete finalized runs. A training classification remains explicitly
  provisional until the matched control checkpoint is evaluated held out.

### D-041 - Freeze the matched held-out C3-versus-control analysis

- Date: 2026-08-31
- Decision: make `c3_matched_control` a first-class preparation and
  finalization condition for the unchanged Lean evaluation pipeline. Compare
  its final checkpoint with C3 on the identical frozen 467-theorem parquet and
  proposal budget, reporting expected and observed accumulation through every
  available K; paired correct-draw rarefaction; exact McNemar solved-theorem
  discordance; paired correct, tactic-mode, exact-proof, concentration, and
  effective-mode shifts; and all six D-038 representation resolutions.
- Evidence: before the control checkpoint or its evaluation exists, the held-
  out analyzer was validated end to end with C1 substituted only as a fixture.
  It exactly reproduced the registered pass@32 C3-minus-C1 mean tactic-mode
  delta (1.02998), Pratt-Wilcoxon p-value
  (`7.94050299945234e-15`), discordant theorem counts (3 C1-only and 5 C3-only),
  exact McNemar p-value (0.7265625), and 3,445 versus 3,926 ordered-head modes.
- Reason: the training control identifies the intervention during on-policy
  learning, while the held-out comparison tests whether that causal effect
  persists in the final policy. Freezing accumulation, correctness, richness,
  concentration, theorem identity, and representation sensitivity together
  prevents selecting only a favorable endpoint.
- Consequence: evaluation still performs no blocking, advantage computation,
  or optimizer update. The analyzer fails closed on a condition mismatch,
  theorem mismatch, proposal-budget mismatch, parquet mismatch, incomplete
  finalization, or any failure to reproduce finalized pass@K and full-sample
  counts. The result identifies seed 42 within the C3 configuration and does
  not by itself establish multi-seed generality. The prepared pass@128 control
  evaluation uses commit `5ed24b985f2897709e25556579bf97f3d63d51a9` and may be
  attached to retained job `868049` only after the finalized training metrics
  and `global_step_604` checkpoint exist. The fail-closed operational runner
  SHA-256 is
  `81361510a6f5776b8c15cd239ef4f53145a32ceff3d26fbd8d72d0eaef4b32ee`.

### D-042 - Use the destination's complete 770-GB H100 node

- Date: 2026-08-31
- Decision: run destination jobs `868001` and `868049` on exclusive
  `compute_full_node` allocations with all 96 CPUs, all four H100s, and the
  scheduler's full 770,000-MiB physical-memory resource. Monitor live memory
  and Slurm OOM state once each payload starts. Preserve the existing
  fail-closed finalization rules and exclude any incomplete or OOM-affected
  run from scientific analysis.
- Evidence: `scontrol` reports both jobs requesting
  `cpu=96,mem=770000M,gres/gpu=4` with `OverSubscribe=NO`; every node in the
  destination partition reports `RealMemory=770000`. The earlier excluded
  evaluation failed under a 256-GB limit, while the source-cluster rule in
  D-031 requested 1 TB. A literal 1-TB allocation is therefore unavailable on
  this destination, but these jobs receive roughly three times the known
  failing memory ceiling and the destination's entire node.
- Reason: node memory is an infrastructure ceiling, not an experimental
  factor. Cancelling and resubmitting cannot obtain more memory in this
  partition, whereas the retained allocation allows live inspection and a
  clean stop if memory proves insufficient.
- Consequence: the destination runs keep model, data, prompts, proposal
  accounting, verifier, optimization, seed, and analysis unchanged. Success
  requires the same completed snapshots and finalized metrics as before; the
  full-node request alone is not evidence that the payload completed safely.

### D-043 - Materialize the frozen pass@32 robustness baseline

- Date: 2026-08-31
- Decision: before destination job `868001` starts, execute the complete D-038
  accumulation and representation panel on the already finalized C0/C1/C3
  pass@32 artifacts. Commit the result as
  `results/registered_c0_c1_c3_seed42_pass32_accumulation.json`; do not treat
  it as pass@128 evidence.
- Evidence: the analyzer from commit
  `4cffa92b4467efe2d47781c502bdf683bf26248d` (script SHA-256
  `50e410fa4db84cb993ef32d404b981183ee46cbb1820d414727914f438f6cc86`)
  reproduces 3,445 C1 and 3,926 C3 ordered-head modes and the registered paired
  mean delta 1.02998 with `p = 7.94050299945234e-15`. At 16 equalized correct
  draws, C1 has 9.1403 expected modes and C3 has 10.2722, a paired mean delta
  of 1.1319 (`p = 7.20420168297625e-15`). The C3-minus-C1 coverage direction
  is positive at all six frozen representation resolutions. Expected
  all-proposal mode accumulation moves from -4.3% C3 versus C1 at one draw to
  +1.3%, +5.0%, +9.1%, and +14.0% at 4, 8, 16, and 32 draws. Result SHA-256:
  `5691cc3fb22d8cb4cb52c575628efa1512a2cac2035e87b2909d703dc50fede6`.
- Reason: this gives pass@128 a fixed, directly comparable pass@32 baseline
  and tests whether the existing diversity result depends on correctness
  count or one syntactic mode definition. Running it before any destination
  pass@128 output preserves the prospective status of the larger-sample
  analysis.
- Consequence: equal-correct-draw rarefaction and the representation panel
  strengthen the seed-42 distributional finding, but tactic signatures remain
  syntactic rather than semantic proof strategies. Causal attribution still
  requires the matched control, and sampling-tail claims still require the
  pending pass@128 results.

### D-044 - Make registered analysis inputs fail closed before results

- Date: 2026-08-31
- Decision: before jobs `868001` or `868049` starts, require every training and
  evaluation analyzer input to reproduce the finalized condition,
  classification, completion marker, registered and physical proposal counts,
  padding count, and proof-log hash. Evaluation inputs must also reproduce the
  frozen parquet hash. The matched control must record zero logical and
  physical blocked proposals, zero all-blocked skips, and no blocking archive;
  C3 must record the supplied C0 archive hash. Report separately when the
  control matches or exceeds C3 even if the difference also lies inside the
  registered practical-null band.
- Evidence: commit `bf1e026b9dd54cbc02e43cff21882201e1f4b34c` adds boundary
  and contamination tests. All 34 project tests pass. Replaying the hardened
  loaders on the completed artifacts exactly reproduces 34,336 versus 53,825
  training modes, the paired 16-correct-draw training delta 1.823625, and 3,445
  versus 3,926 held-out ordered-head modes with paired mean delta 1.029979.
- Reason: a valid expensive payload can still support a false conclusion if an
  analyzer accepts the wrong condition, incomplete output, modified proof log,
  or a contaminated control. These checks strengthen provenance and decision
  enforcement without changing any registered metric, threshold, sampling
  rule, or queued experimental payload.
- Consequence: future result generation aborts before statistical analysis on
  any invariant mismatch. The primary 5% practical-null classification remains
  unchanged; an orthogonal attribution status makes the preregistered
  control-matches-or-exceeds-C3 falsification rule explicit.

### D-045 - Split pass@128 before launch to fit the allocation ceiling

- Date: 2026-08-31
- Decision: before any destination pass@128 output exists, supersede D-037's
  three-condition sequential execution only at the scheduling layer. Run C1
  followed by C3 in existing job `868001`, and run C0 independently in new job
  `868076`. Keep the exact prepared directories, models, commit
  `d031de76343142610036e0e03c216782b10537d9`, seeds, prompts, verifier,
  sampling parameters, per-condition 59,776-proposal budget, finalizers, and
  frozen joint analysis. The C1/C3 operational runner SHA-256 is
  `db36ae3bf87502431eec969b74c0f9f3c12bc79cdd7f6dc049508576a8242c6c`;
  the C0 runner SHA-256 is
  `d65e6ee2a6aba5fa2687e3157447540fb13e7c79f6cf7cb643a20a22ac90cf36`.
- Evidence: the three completed pass@32 conditions took 2.133, 2.029, and
  2.126 hours from hardware record to finalized metrics. Pass@128 preserves a
  512-proposal generation batch while increasing each condition from 14,944 to
  59,776 registered proposals, so the direct fourfold forecast is roughly
  8.1--8.5 hours per condition and 24.3--25.6 hours for three, before repeated
  model initialization. That exceeds the 23-hour allocation. Both destination
  jobs request identical exclusive four-H100, 96-CPU, 770,000-MiB nodes; at
  submission, `868001` and `868076` are pending and have produced no run files.
- Reason: splitting before launch prevents a predictable timeout from
  preferentially censoring the last condition. Keeping C1 and C3 together
  preserves the central contrast on one hardware allocation, while C0 is an
  unchanged independent no-update baseline.
- Consequence: node and wall-clock records remain condition-specific and are
  reported in the joint artifact. The scientific comparison remains paired by
  theorem and proposal budget, not by process lifetime. The matched-control
  pass@128 evaluation should use a fresh allocation unless its completed
  training job has at least ten hours remaining; the attached runner must not
  be started merely because the checkpoint exists.

### D-046 - Recover the transferred Ray executables inside the retained allocation

- Date: 2026-08-31
- Decision: exclude each C1 attempt in destination job `868001` that fails
  before a proof snapshot, preserve its directory as operational-failure
  evidence, restore user execute permission only on standalone native programs
  that the transferred environment left non-executable, and require a small
  compiled-GPU smoke before another fresh retry. Continue to C3 only after a
  fresh C1 finalizes and validates. Add explicit native-runtime checks to the
  repository preflight and to the still-pending matched-control and C0
  workbenches.
- Evidence: the first C1 process exited at 21:20:37 during `ray.init` with
  `PermissionError` on `gcs_server`; its fail-closed finalizer found no proof
  snapshot. The preserved `retry1` directory has no model-worker output,
  proof archive, or metrics. Both transferred native files were mode `0644`;
  restoring them to `0744` did not change their SHA-256 hashes
  (`85558423c1152b348c6080dd6d98f418036879569fc397e5e0ef399ff79febb0`
  for `gcs_server` and
  `3cec71f9a2b56c3be743e1d7817774762e281acf19d9df19553994d36215bb97`
  for `raylet`). A short-path node-local Ray smoke then started and shut down a
  local instance successfully. Fresh `retry2-rayexecfix` crossed Ray startup,
  loaded the 6.91B actor and reference on all four H100s, and reached its first
  forward pass, where it failed at 21:31:27 because Triton's bundled `ptxas`
  was also mode `0644`; its fail-closed finalizer likewise found no proof
  snapshot. A complete file-type scan found Triton's three CUDA tools and a
  small explicit set of other package-native programs as the only remaining
  non-executable standalone ELF files; all were restored to `0744` without
  content changes. The relevant SHA-256 values are
  `eb8d520a3df252220ffde7434832c32ba73b2c7912305f083ab1d52f16bb9704`
  (`ptxas`),
  `3376a2b29d52bf8db84f404eaa19f7ac8f763f42be2847019c1dea0f529087ae`
  (`cuobjdump`),
  `bf1ae1c2e724d4f238fd143696277385a20aab12ea3c107fd5b8749cfd95484b`
  (`nvdisasm`), and
  `0e0df3403ba4748f392b8cc5eb565d153b4ede5c938742f57f1565f5240cf16b`
  (`torch_shm_manager`). A node-local `torch.compile` GPU smoke then completed
  a Triton-compiled kernel successfully using the allocation's GCC 12 toolchain.
  Fresh `retry3-nativeexecfix` generated normally, but its first three batches
  each returned 512 verifier system errors. The run was stopped immediately
  after comparison with pass@32 showed that two first-batch theorems previously
  had 30/32 and 15/32 correct proofs. The frozen `d031de7` launcher hardcodes
  verifier home `/scratch/memoozd`, which had no `.elan` on the destination,
  while the pinned runtime was staged allocation-locally. A checked symlink
  from that legacy home to the bundled pinned Elan tree restored the frozen
  path contract. The upstream verifier's own known-correct one-process smoke
  then returned `pass: true`, `complete: true`, and no system error. The
  retry-4 attached runner SHA-256 is
  `1231faf9464c747a5bab032e98c6aa093e438940ccf6084de41f2b93e0460661`;
  the final hardened pending control and C0 runner SHA-256 values are
  respectively
  `7df38267a19e690bb288edb0e395b158988272f84941f62c92c4e2fb79f5b9a3`
  and `69b5d003401e4cd298eb2455eddee8317d2615f657e3e6d85c175ea289af8215`.
- Reason: file modes are transfer/runtime infrastructure, not an experimental
  factor. Reusing the failed output directory would blur provenance, while
  discarding the healthy 23-hour allocation would add delay without changing
  the payload. The retained workbench permits a visible smoke test and fresh
  retry after a failure that occurred before scientific computation.
- Consequence: at the time of this decision, retry 4 was the only eligible
  next C1 directory; failed `retry1`, `retry2-rayexecfix`, and the deliberately
  stopped `retry3-nativeexecfix` were already permanently excluded. D-047
  subsequently excludes retry 4 as well after its independent destination
  memory failure. This native-runtime recovery changes no scientific factor or
  analysis rule.

### D-047 - Cap Lean verification at 32 workers on 770-GiB destination nodes

- Date: 2026-08-31
- Decision: permanently exclude C1 pass@128
  `retry4-verifiersmoke`, add a validated operational
  `RESTRICTION_LEAN_MAX_WORKERS` launcher override, and set it to 32 for every
  remaining destination training and evaluation condition. Run C1, C3, C0,
  and the C3-matched no-blocking control in separate 23-hour full-node
  allocations rather than placing C1 and C3 sequentially in job `868001`.
  Preserve every scientific factor: model checkpoint, dataset, theorem order,
  seed, prompts, proposal count, sampling configuration, verifier and its
  per-proof 32-GiB limit, metrics, finalizers, and frozen analyses. Only the
  number of concurrently resident verifier processes changes.
- Evidence: retry 4 completed its first three 512-proposal batches with normal
  generation and verified-proof counts, then reached approximately 753 of 755
  GiB during batch 4. Ray explicitly reported four model workers killed due to
  memory pressure at 21:57:19; the run was stopped at 21:57:54 without a final
  proof snapshot or metrics. A discovery-only replay then selected the same
  128 frozen C1 pass@32 proofs from theorem positions 12--15, the batch-4
  failure neighborhood, and verified them with 32 workers. It completed in
  247.34 seconds, reproduced the frozen per-theorem correct counts exactly as
  `[0, 32, 9, 17]`, and classified all 128 proofs as 58 correct or 70 Lean
  rejections with no parser or verifier exception. Peak standalone memory was
  483,643,088 KiB (461.2 GiB), leaving 308,625,988 KiB (294.3 GiB) available.
  Adding the approximately 90-GiB model/Ray increment observed in retry 4
  still leaves more than 200 GiB of projected headroom. The replay log and
  memory trace SHA-256 values are respectively
  `c9f904d5151613706b2d2e23b42f6ede6583b2664f1d82ceec69598a967eac5e`
  and
  `c43096bc561ffede287d2141c08f2601613b57554f04f7db6bcb92025a9b26fe`;
  the replay program and runner SHA-256 values are
  `20d4d22e63cf8161967895cfd823486e2032a096b57d1730f2fdf4f37a0987bf`
  and
  `43c281c2d9cb6885eeeac5ea70d336338ef0ddadebe33f350e4804d8884b03d7`.
- Reason: the destination's complete physical node is smaller than the source
  node, and 64 simultaneous Lean processes can consume effectively all memory
  for proof-dependent pathological batches. Concurrency affects throughput
  and resident memory, not the deterministic Lean verdict. The targeted replay
  directly verifies verdict equivalence at 32 workers while preserving enough
  headroom for the four model workers. Separate allocations prevent the lower
  verifier throughput or one condition's tail behavior from censoring a later
  condition under the 23-hour ceiling.
- Consequence: no scientific result may use retry 4 or any prior C1 recovery
  directory. All remaining destination runners must record
  `lean_max_workers=32`, their execution commit, and their own checksum in a
  fresh run directory. The default remains 64 for environments that do not set
  the override; its positive-integer validation fails closed. C3 and its
  matched control receive the identical operational override, so intervention
  status remains their only launcher-level scientific difference. The exact
  execution snapshot is commit
  `8dc756385e70002b6d47de598f563f6eedf2fa77`. C1 uses retained job `868001`;
  C0, control, and C3 use jobs `868076`, `868049`, and `868228`. Their fresh
  32-worker runner SHA-256 values are respectively
  `043c1a082e9719b394ea6203d612ed62eb86cf47d12b3cd2bf51b7c96a9ffeb5`,
  `a2d1c6625c68d4221976b511b3a5709d98d17e685fdb6f8a23a91358ebcd0166`,
  `2fe8bdf5564481fffb513922498f4f6ea042a3949cfc07c9de3b76c420145609`,
  and
  `ee9055c679a98e9c3e77d5d967aa3b5b6a72a1135f5046a373394db58e4c78a3`.
  The separately prepared, fail-closed matched-control pass@128 evaluator has
  runner SHA-256
  `86e48e0d175470614a3e6978dae8c2c6fe1b51811c1b68fafb25f4ddc09b5405`;
  it may attach to retained job `868049` only after finalized training and only
  with enough remaining time to avoid censoring the evaluation.
  The real C1 retry subsequently crossed the original failure boundary: its
  fourth 512-proposal batch completed in 890.985 seconds with 239 correct
  proofs, zero blocking, and no worker death or memory-pressure report. The
  15-second monitor measured a 558.285-GiB peak, leaving approximately 197 GiB
  available. This in-situ result confirms the replay-based concurrency choice;
  it does not make the still-incomplete C1 run eligible for analysis early.
  Independent C0 then crossed the same theorem-position boundary: its fourth
  512-proposal batch completed in 648.638 seconds with 188 correct proofs, no
  system error, and a 548.775-GiB peak leaving approximately 207 GiB
  available. Agreement across two policy distributions supports concurrency,
  rather than checkpoint-specific proof content, as the controlling recovery.

### D-048 - Test dominant-mode rejection as a distinct exploration intervention

- Date: 2026-08-31
- Decision: implement a separate C5 `RewardReject-Restart` experiment. Preserve
  C3's base model, frozen C0 archive, data, theorem order, prompts, proposal
  budget, optimizer, KL, PPO epochs, seed, Lean verifier, and pristine restart.
  Change exactly one factor: a Lean-correct rollout whose tactic signature
  matches the archived dominant mode is not accepted as a successful training
  outcome. Preserve the original Lean verdict in telemetry, assign the blocked
  rollout binary training reward zero, and compute ordinary group-relative
  advantages from that modified reward vector. Do not zero its advantage after
  normalization. Continue to skip a prompt when every Lean-correct rollout is
  blocked, and do not generate free replacements.
- Hypothesis: treating the dominant mode as unsuccessful in the training
  environment will exert stronger exploration pressure than C3's neutral
  zero-advantage exclusion. Relative to C3 at the same proposal budget, C5
  should reduce dominant-mode concentration and increase equal-correct-draw
  tactic-mode coverage; it may trade away raw correct-rollout rate or pass@1.
- Pre-run evidence: replaying the frozen C3 training snapshot through the C5
  acceptance rule finds 859 theorems with both blocked and alternative correct
  rollouts. These groups contain 12,405 blocked correct rollouts, 11,598
  alternative correct rollouts, and 3,485 incorrect rollouts. Under the C5
  reward vector, the blocked rollouts would have mean standardized advantage
  -0.686 while the alternatives would have mean advantage +0.913. Another 347
  all-Lean-correct groups contain both modes and would become trainable under
  C5; 58 groups with no observed correct alternative remain skipped.
- Guardrail: `correct` continues to mean Lean correctness everywhere in saved
  proofs and scientific evaluation. Add a separate
  `training_accepted_correct` field and separate reward-rejection accounting.
  Never describe a blocked proof as mathematically invalid, and never use the
  intervention during held-out evaluation.
- Decision rule: first require unit coverage and a one-update engineering smoke
  that demonstrates negative blocked advantages, positive alternative
  advantages, unchanged incorrect rewards, and complete accounting. Only then
  launch a fresh full C5 run from a committed snapshot. Compare its training
  dynamics and final checkpoint directly with C3; do not pool it with C3 or
  retroactively relabel the existing 56.8% and 14.0% results.
- Execution status: all 44 project tests and the destination preflight pass.
  Commit `0b8c70c` prepares an engineering-only slice of 16 theorems selected
  from the frozen training archive for strong observed support of both the
  blocked and alternative modes. Before any smoke output exists, that slice
  contains 269 archived dominant-mode and 240 archived alternative correct
  proofs; every theorem has at least 15 alternatives, and archived dominant
  shares range only from 0.516 to 0.531. Job `868254` is queued for one hour
  on one four-H100 full node with 32 verifier workers. Its runner SHA-256 is
  `3d4274499301f7f7fa28a3e5bb6e4d68cae07ffc4df6e42891a905f728b0b4a9`.
  The runner validates the signed per-category advantages and separate Lean
  correctness/reward-rejection counters, requires a real optimizer update, and
  parses Ray-prefixed telemetry before accepting the smoke. The first
  scheduler submission attempt created no job because Trillium rejects an
  explicit full-node memory directive; removing that scheduler-only directive
  yielded the automatic full-node 745-GiB allocation request used by job
  `868254` and changed no scientific setting. Pending job `868247` was
  cancelled before allocation and before writing any run artifact when the
  hardened shared workbench runner became available; job `868254` supersedes
  it.
  Historical C1 and C3 one-update smokes completed in 429 and 216 seconds,
  respectively. The pending C5 scheduler ceiling was therefore reduced from
  three hours to one hour to improve backfill eligibility while retaining a
  large setup and finalization margin; this changes no experimental payload.

### D-049 - Give the matched-control held-out evaluation a separate allocation

- Date: 2026-08-31
- Decision: do not attach pass@128 evaluation to matched-control training job
  `868049`. Queue a separate delayed 23-hour full-node workbench using the
  already prepared, still-pristine control evaluation directory and the exact
  `8dc7563` evaluation snapshot. Its runner waits fail-closed for finalized
  training metrics and `global_step_604` for at most six hours, validates zero
  intervention counters and complete 308,960-proposal training, then runs the
  unchanged 59,776-proposal held-out payload with 32 verifier workers. Preserve
  model, data, seed, prompts, sampling, verifier, finalizer, and D-041 analysis.
- Evidence: after 17 completed control updates, observed mean step time was
  114.945 seconds, including startup-tail variation. The remaining 587 updates
  project to 18.742 hours, leaving only about 3.5 hours in job `868049` even if
  that mean remains stable. D-045 requires at least ten hours before attaching
  a pass@128 evaluation. In contrast, conservative observed-mean projections
  left about 7.0 hours for C1 and 11.2 hours for C0, both inside their existing
  allocations; only the control evaluation requires another node.
- Reason: starting held-out evaluation with insufficient retained time would
  preferentially censor its later theorems and compromise the blocking-specific
  comparison. A delayed independent allocation separates training-tail risk
  from evaluation completeness while changing no scientific factor.
- Consequence: the old job-`868049`-bound attached runner is superseded and
  must not be launched. The separate runner SHA-256 is
  `1ab99c316de081b9eb49ed22766c3fa1222d9130976094e7804403567a9646cb`.
  Delayed full-node job `868264` is eligible to start at
  2026-09-01T17:00:00-04:00 and provides a new 23-hour ceiling.
  It refuses any non-finalized or contaminated training dependency, any reused
  evaluation directory, and any output that fails registered pass@128
  finalization.

### D-050 - Preserve sparse Mathlib files in tmpfs-backed verifier staging

- Date: 2026-08-31
- Decision: permanently exclude C1 pass@128 `retry5-workers32` and replay the
  complete condition in a fresh directory inside retained job `868001`.
  Preserve the validated 32-worker verifier cap. Change only node-local
  staging: copy the pinned verifier with sparse-file preservation and fail
  before sampling if its physical footprint exceeds 10 GiB. Apply the same
  fail-closed operational invariant to the not-yet-started C3 evaluation,
  matched-control evaluation, and C5 smoke. Give every pending runner a short
  Ray temporary prefix so its generated sockets remain under Linux's 107-byte
  AF_UNIX limit. Do not reuse any retry5 or retry6 proof or partial state.
- Evidence: retry5 completed 31 batches, then Ray killed its main task during
  batch 32 at 754.64/755.57 GiB node memory. After the failure, the inherited
  verifier workspace occupied 566 GiB under a `/dev/shm`-backed
  `SLURM_TMPDIR`, whereas the authoritative source occupied 4.3 GiB. Removing
  only that ephemeral expanded copy reduced node use from 587 GiB to 20 GiB
  and restored approximately 734 GiB available. In contrast, the independently
  fresh C0 and matched-control verifier workspaces each occupy 4.4 GiB and
  their 32-worker payloads continue normally. Retry5's earlier batch-4 peak
  and the frozen replay therefore remain valid concurrency evidence; they did
  not cover the separate sparse-file expansion defect.
- Reason: the Mathlib build cache contains large sparse files. Expanding their
  holes into tmpfs consumes physical RAM without changing verifier behavior,
  eventually starving Ray and Lean. Sparse preservation affects only the
  physical representation of the same checksummed verifier files. It changes
  no model, theorem, proof, seed, proposal, timeout, Lean verdict, or analysis
  factor. Reducing worker count alone would leave the accumulating 566-GiB
  staging defect intact and unnecessarily increase runtime.
- Consequence: retry6's sparse staging passed at 4,549,392 KiB, then Ray failed
  before worker creation because the generated plasma-store socket path
  exceeded 107 bytes. It is excluded without scientific output. Fresh C1
  retry7 uses the short job-local Ray prefix `/dev/shm/r868001r7` and runner
  SHA-256
  `4d193fe3cd1e18fcecde35aad5a7ea166dffeea5b6bd8a4409cd9ff8fbb2c826`.
  The still-pending C3 evaluation, C5 smoke, and delayed matched-control
  evaluation runners now have SHA-256 values
  `b4c65d7364ab2d7633c2823221d0c5e770bb41f3bb1cedbf0846f54b20bef48e`,
  `490d1ef3ac33ddd92fb708c0d8dd0c96a98a2dd6753db17e9fb8215e2e4ce304`,
  and `f7570e1401b01d9a78415587700bb357745cfd32f975357e38d350347c78a6f3`.
  Each records its own executed runner hash and staged physical size. Retries
  5 and 6 remain retained only as excluded failure evidence.

### D-051 - Advance reward rejection past the one-update gate

- Date: 2026-09-01
- Decision: the C5 engineering gate has passed. Prepare and queue one complete
  fresh `RewardReject-Restart` seed-42 training run with the same pristine base
  actor/reference, frozen C0 archive, theorem order, prompts, 308,960-proposal
  budget, two PPO epochs, KL 0.10, optimizer, seed, verifier, 32-worker cap,
  checkpoint policy, and no-resume semantics as C3. Change only the registered
  hard-blocking intervention from `zero_advantage` to `reject_reward`. Keep C5
  exploratory and secondary: it does not replace the matched no-blocking
  causal control, C0/C1/C3 pass@128 evaluation, or their decision rules.
- Evidence: one-hour H200 backfill job `868506` completed the frozen
  16-theorem smoke and finalized successfully in 438.785 seconds. Across all
  512 proposals it recorded 230 blocked correct, 254 alternative correct, and
  28 incorrect rollouts. Their mean standardized advantages were -0.9676,
  +0.9809, and -0.9504 respectively. All 230 blocked correct rollouts were
  separately marked reward-rejected; none was relabeled Lean-incorrect or
  zeroed after normalization. The update batch contained 512 samples, actor
  gradient norm was 0.9803, and `global_step_1` was saved. Metrics SHA-256 is
  `5d3e79e06f5f87829749f54e16f7a98370873ac623734dd9fd14e3a21b9ab98d`;
  proof-log SHA-256 is
  `2790fb3c64db5dbce300166d0ca1616b5348f66168c0f9c0b196faaf643acccd`.
- Reason: the smoke demonstrates the intended on-policy learning signal and
  unchanged Lean-correctness accounting, resolving the only preregistered
  engineering uncertainty before scale. A full run is now the smallest test
  of whether stronger negative pressure changes the policy distribution; the
  counterfactual replay alone cannot answer that question.
- Consequence: prepare the full run in a new directory and freeze its runner
  before submission. Prefer an H100 full-node allocation to match C3 hardware;
  if a different accelerator is used for scheduling reasons, record that as a
  limitation rather than presenting C5 as a single-factor causal contrast.
  Do not launch held-out C5 evaluation or select further ablations before the
  full training result exists and passes finalization. The available H200 node
  is used under that limitation and the run is classified
  `exploratory_full_seed42_h200`; H100 and H200 share Hopper architecture, but
  hardware-specific sampling or numerical effects are not assumed away. The
  frozen execution snapshot is `a0f1235`, the fresh directory is
  `c5-reward-reject-full-20260901-seed42-a0f1235-workers32`, and the fail-closed runner
  SHA-256 is
  `e1c2238c375c6b05a936e098ef9a211c33569c9943f0cb0e4d224c7dc4d9faf9`.
  It requires 604 telemetry summaries, 308,960 registered and 308,992 physical
  proposals, complete reward-rejection accounting, signed aggregate category
  advantages, and a valid `global_step_604` actor checkpoint. H200 full-node
  job `868543` is queued with that exact runner.

### D-052 - Exclude the slow H200 attempt and rerun C5 on matched H100 hardware

- Date: 2026-09-01
- Decision: permanently exclude H200 full-scale C5 job `868541` after two
  completed training steps, cancel duplicate pending H200 job `868543` before
  allocation, and restart the complete condition from the pristine base actor
  in a new H100 directory. Reuse no rollout, actor state, optimizer state,
  buffer, or node-local state from the H200 diagnostic.
- Evidence: the first two seeded H200 batches took 153.891 and 153.164 seconds
  for generation and 245.550 and 231.617 seconds end to end. The active
  destination H100 matched control generated the same first two batches in
  21.757 and 16.107 seconds; response-length means and maxima were identical,
  confirming like-for-like seeded payloads. Projecting the observed H200 mean
  step time across 604 steps gives about 40.0 hours, while the partition hard
  limit is 23 hours. Job `868541` was cancelled after 13 minutes 8 seconds and
  1,024 proposals, before the step-604 proof snapshot or actor checkpoint, and
  has no finalized metrics. Job `868543` was cancelled with zero runtime and
  no allocated node.
- Diagnostic only: H200 step 2 independently retained the intended mechanism:
  all eight blocked Lean-correct proofs were reward-rejected with mean
  advantage -0.521; 227 alternative correct proofs averaged +0.509 and 85
  incorrect proofs averaged -1.311. These partial observations may diagnose
  execution but may not enter any full-run comparison.
- Consequence: fresh directory
  `c5-reward-reject-full-20260901-seed42-a0f1235-h100-workers32` was prepared
  from clean execution snapshot `a0f1235`, with identical data and archive
  hashes and no pre-existing artifacts. It uses C3-matched H100 hardware, 32
  verifier workers, the complete 604-step payload, and the same fail-closed
  signed-advantage and physical-accounting gate. Runner SHA-256 is
  `3c92fc48c205c50e387c2e97f79e3c26daf294d0d822fb4ec6535d4b9473608e`.
  Full-node H100 job `868606` was queued as the only eligible full C5 run.
  Pending request `868603` was cancelled with zero runtime and no allocation
  solely to bind the submitted batch to an immutable, checksum-named runner
  path; this changed no payload or scheduler resource.

### D-053 - Move materializing verifier workspaces out of tmpfs

- Date: 2026-09-01
- Decision: permanently exclude C0 pass@128 retry2 and C1 pass@128 retry7,
  then replay both complete frozen conditions in fresh directories inside
  their retained allocations. Keep the validated 32-worker Lean cap and short
  Ray socket paths, but stage each sparse verifier tree on disk-backed `/tmp`
  rather than the allocation's tmpfs-backed `SLURM_TMPDIR`. Apply the same
  disk-staging invariant to the not-yet-started C3 pass@128, matched-control
  pass@128, and full C5 runners. Reuse no partial proof or model state.
- Evidence: C0 retry2 began with a 4,555,536-KiB sparse verifier tree and
  completed 31 batches. During step 32, Ray killed the main task at
  718.46/755.64 GiB against its 0.950795 memory threshold and the verifier
  reported `No space left on device`. The same job-local verifier tree then
  occupied 566 GiB under `/dev/shm`; removing only that exact ephemeral copy
  returned the node from 588 GiB to about 16 GiB used. This independently
  reproduces retry5's 566-GiB expansion and shows that a successful initial
  sparse-size gate does not bound later physical allocation. C1 retry7 had
  completed nine batches without error but was stopped before reaching the
  known failure region, so it has no eligible final snapshot. Its exact
  temporary trees were also removed, returning that node to about 16 GiB used.
- Reason: D-056 supersedes this initial sparse-hole mechanism interpretation.
  Sparse Mathlib artifacts can allocate their holes as verifier access
  proceeds. On tmpfs that allocation is charged to node memory; on the node's
  566-GiB disk-backed overlay it is ordinary local disk usage. This operational
  relocation changes no verifier bytes, Lean verdict, worker cap, model, data,
  prompt, seed, proposal budget, or analysis factor. Lowering concurrency would
  neither eliminate the accumulating staging defect nor preserve the required
  throughput within the 23-hour allocation.
- Consequence: fresh C1 retry8 and C0 retry3 use runner SHA-256 values
  `4a53a037576a325aceecea8afaaea137567d959f38f478f9b2eeac39db2b2772`
  and `8d975b5dcd54a30abf678a0089fc3bbd5a140d77bb0d446b6781b48de739d3b0`
  in retained jobs `868001` and `868076`. Both staged at 4,555,536 KiB on
  disk-backed `/tmp` with roughly 555 GiB free and entered the frozen
  evaluation payload. C1's first completed batch reproduced 318 verifier errors
  and 428 unique proofs exactly; C0's reproduced 333 errors and 508 unique
  proofs exactly. Both verifier trees remained 4.4 GiB and the nodes remained
  near 110 GiB used. Pending C3 evaluation, matched-control evaluation, and
  C5 runners have SHA-256 values
  `dc4090d46f2537aae1c9742232941b97d8dde2d43529b9224c95b8edf1806f1d`,
  `2dbc8208e357cd3dd6cdd48e69cec2f98ee2752cacacaca3652eb4de21f39eff`,
  and, after D-055's telemetry-denominator correction,
  `0683a7c6eb8b97b0713015027f61d39d5328188c7f9a7085288e497a0c56b07b`.
  The active matched-control training run remains unchanged because it is
  healthy and already past the observed failure boundary; its verifier tree
  and node memory continue to be monitored. Jobs `868228` and `868264` are
  watched by persistent self-attach processes bound to immutable copies of
  their respective checksummed runners, preserving the requested retained
  `sleep infinity` workbench behavior while preventing an unattended start
  from losing useful allocation time.

### D-054 - Freeze the C5-versus-C3 training analysis before full C5 output

- Date: 2026-09-01
- Decision: analyze the eligible complete C5 run directly against finalized
  C3 with a new fail-closed script, `scripts/project/analyze_c5_training.py`.
  Freeze the panel before any eligible C5 proof snapshot exists: overall raw
  correct tactic-signature and exact-proof coverage; paired theorem-level
  correct, mode, concentration, and effective-mode differences; rarefaction at
  1, 2, 4, 8, and 16 correct draws; archived-dominant-mode concentration;
  archive-eligible and ineligible strata; 100-step chronological windows; C0
  modes absent from C3 but observed in C5; blocked/reward-rejected counts,
  skipped prompts, and update volume.
- Input gate: require the frozen C0 archive, finalized registered full C3, and
  finalized `exploratory_full_seed42_h100` C5. Both training runs must contain
  308,960 registered and 308,992 physical proposals with identical theorem
  identities and the upstream completion marker. Require C3 to contain
  positive zero-advantage blocking and no reward rejection; require every C5
  blocked correct proposal to be reward-rejected and none to be zeroed after
  normalization. Refuse to overwrite an existing analysis artifact.
- Material-support rule: classify stronger exploration as materially supported
  only if C5 improves expected tactic-mode coverage by at least 5% at exactly
  16 correct draws, reduces paired archived-dominant share by at least 0.05,
  and loses no more than 0.05 absolute correct rate. Positive rarefied coverage
  and negative dominant-share deltas below those thresholds count only as
  directional support. A nonpositive rarefied delta or nonnegative dominant-
  share delta does not support the stronger intervention.
- Evidence: four focused C5-analysis tests cover delta direction, archived-mode
  suppression, intervention contamination, and decision boundaries. All 49
  project tests pass. Generalizing the existing training loader to accept one
  explicit expected classification preserves its registered default and
  reproduces the complete committed C1/C3 overall, rarefaction, and C0-recovery
  panels exactly.
- Consequence: after job `868636` passes full finalization, write the frozen
  output to `results/c5_vs_c3_training_seed42.json` and report the rule's
  classification before deciding whether held-out C5 evaluation is warranted.
  Training-rollout findings alone do not establish held-out improvement, and
  tactic-head signatures remain operational proxies rather than semantic
  mathematical methodologies. Dependent job `868637` pins analysis commit
  `39ba50d` and runner SHA-256
  `9d9f013486f90ebdff9957b8b286f77809eea1b48ccdb8d7f128332f429c418b`;
  its `afterok:868636` dependency prevents any artifact if full C5 finalization
  or validation fails.

### D-055 - Correct the C5 telemetry denominator before allocation

- Date: 2026-09-01
- Decision: correct the full-run terminal gate before the queued job receives
  hardware. Keep proof-level finalization responsible for all physical proposal
  and blocked-proof accounting; compare the per-step `[HARD_BLOCKING]`
  categories with `update_batch_samples`, the population on which those
  advantages are computed. Continue to require 604 summaries, all three
  learning categories, reward rejection for every physically blocked correct
  proof, no post-normalization zeroing, and the expected advantage signs.
- Evidence: trainer control flow removes uniform prompt groups before
  concatenating the update batch and computing advantages. In the excluded
  H200 diagnostic, step 1 generated 512 physical proposals but its telemetry
  categories summed to 416, exactly the retained update volume; step 2 summed
  to 320 against 512 physical proposals, again exactly the retained update
  volume. The prior wrapper's comparison with 512 would therefore reject a
  scientifically valid completed run after training.
- Consequence: pending jobs `868606` and `868631` were cancelled with zero
  runtime and no allocated node, so the eligible directory remained pristine.
  Full run `868636` uses corrected immutable runner SHA-256
  `0683a7c6eb8b97b0713015027f61d39d5328188c7f9a7085288e497a0c56b07b`;
  dependent frozen-analysis job `868637` is bound by `afterok:868636`. This
  changes only validation of already-emitted telemetry, not the model, data,
  seed, optimizer, intervention, proposal budget, or analysis rule.

### D-056 - Disable verifier core dumps and retain disk containment

- Date: 2026-09-01
- Decision: set the core-file limit to zero for every live process in C0
  retry3, C1 retry8, and matched-control training, including the Ray main tasks
  and existing Lean workers. Make pending C3 and matched-control evaluators
  inherit the same zero limit through their persistent self-attach wrappers.
  Attach a fail-closed watcher to pending C5 job `868636` that reapplies the
  limit to all job processes throughout staging and initialization, before any
  Lean worker can start. Retain disk-backed `/tmp` staging as an independent
  containment layer.
- Evidence: the authoritative verifier occupies about 4.3 GiB and its largest
  tree, `mathlib4`, is about 4.0 GiB by apparent size; the `.lake` tree is only
  about 3.9 GiB apparent. An initially 4.4-GiB copy therefore cannot become
  566 GiB by filling pre-existing sparse holes, superseding D-053's causal
  interpretation. On all three active nodes, `Max core file size` was instead
  `unlimited`, the kernel core pattern was `core.%h.%e`, PID suffixing was
  enabled, and Lean REPL workers occupy multiple GiB each and are repeatedly
  terminated or restarted by the verifier pool. Accumulated process dumps are
  therefore a mechanism consistent with both the location and scale of the
  removed job-local trees. The failed trees were deleted before this audit, so
  no surviving filename directly proves the mechanism; the limit is a
  fail-safe against the identified risk, not a relabeling of inference as fact.
- Safety check: `prlimit` updated 341 processes in C1, 339 in C0, and 279 in
  the matched control. `/proc/<pid>/limits` then reported zero soft and hard
  core size for each sampled Ray main task and Lean REPL. The running verifier
  trees remained 4.4 GiB, first-batch scientific outputs stayed exactly
  reproducible, and no model or verifier process was restarted.
- Consequence: C3 and matched-control watcher SHA-256 values are
  `51e9ea5d7e7efd6508f6ebd0ffb61a96148419e490e96ff19e693842545bb8ce`
  and `5176e7b1b8f0e641ae8e874004f8fc74f8abec6e4fd1772715cae4a2a12aa55f`;
  both launch their existing immutable runners under `prlimit --core=0:0`.
  C5 core-limit watcher SHA-256 is
  `cf6a05f6406bfb1e473a6a0ede7683c495c86b976f1e8972c9ba0b1fd3186b85`.
  Core dumps are crash diagnostics only: disabling them changes no Lean
  verdict, timeout, worker count, model, data, seed, optimizer, proposal, or
  registered analysis factor.
- Post-change stress boundary: C1 retry8 completed batch 4 with the exact
  historical 273 verifier errors and 1,659 cumulative unique proofs, peaking
  at 583,052,864 KiB used before returning to about 109 GiB. C0 retry3 completed
  batch 4 with the exact historical 1,998 cumulative unique proofs and one
  timing-sensitive verifier-error difference, 323 versus 324, peaking at
  545,911,400 KiB before returning to about 111 GiB. Neither verifier tree
  exceeded 4.4 GiB and neither run emitted a Ray, socket, or space error. This
  is operational recovery evidence, not a substitute for complete registered
  finalization.
- Former failure boundary: C1 retry8 subsequently completed batch 32 in
  534.5 seconds with 395 verifier errors and 12,501 cumulative unique proofs,
  peaking at 530,529,524 KiB used. C0 retry3 completed batch 32 in 545.7
  seconds with 499 verifier errors and 15,830 cumulative unique proofs, peaking
  at 474,690,440 KiB used. Both returned near 110 GiB used; both verifier trees
  remained exactly 4,555,536 KiB allocated/apparent; sampled Lean workers
  retained zero core limits; and both logs contained zero fatal, space, or OOM
  signatures. This directly crosses the prior retry boundary without changing
  scientific inputs, but complete finalization remains required.

### D-057 - Trigger the frozen pass@128 analysis from finalized artifacts

- Date: 2026-09-01
- Decision: wait for eligible finalized C0 retry3, C1 retry8, and C3 retry2
  pass@128 artifacts, then run the unchanged D-038 comparison and accumulation
  panel from execution snapshot `8dc7563`. Publish
  `results/registered_c0_c1_c3_seed42_pass128.json` and
  `results/registered_c0_c1_c3_seed42_pass128_accumulation.json` only after
  both analyses succeed and their terminal invariants pass. This is execution
  of the preregistered panel, not a new experiment or post-result metric.
- Reason: the three evaluations finalize inside retained `sleep infinity`
  allocations, so their Slurm jobs do not provide usable `afterok` completion
  semantics. A result-driven watcher removes avoidable analysis latency without
  changing or observing the panel before the result exists.
- Guards: require a zero runner exit and finalized `metrics.json` for every
  condition. The frozen accumulation loader independently checks condition,
  `registered_evaluation_128` classification, upstream completion sentinel,
  59,776 registered proposals, 59,904 physical proposals, excluded padding,
  proof-log hash, evaluation-parquet hash, theorem identity, and recomputed
  pass@K/full-sample metrics. The wrapper additionally requires 128 samples per
  theorem and the registered combined-parquet SHA-256, writes both outputs to
  temporary paths, and moves neither into place unless all checks succeed.
- Evidence: before any required run had finalized, the runner exited 2 on the
  first missing `metrics.json` and created neither target artifact. Frozen
  runner SHA-256 is
  `5a38c0527cb60b196bf0dd8680e513b7717c38e29b0596dc5f546fc657594316`;
  persistent watcher SHA-256 is
  `d4c4b33b2cd3e131fe6715d3f11de896e026188c0b8bf9bf3fe13ba45cd20837`.

### D-058 - Trigger both frozen matched-control panels from finalization

- Date: 2026-09-01
- Decision: execute the unchanged D-040 training panel as soon as matched-
  control training finalizes, and execute the unchanged D-041 held-out panel
  once both C3 and matched-control pass@128 evaluations finalize. Use analysis
  snapshot `8dc7563` and publish atomically to
  `results/c3_vs_matched_control_training_seed42.json` and
  `results/c3_vs_matched_control_heldout_seed42_pass128.json`. These watchers
  execute preregistered decision rules; they add no experiment or metric.
- Training guards: require zero execution status and finalized metrics for the
  control and completed C3, identical theorem identities, complete registered
  full-run accounting, zero control intervention counters and archive, the
  frozen C3 archive hash, and exactly 1,014 archive-eligible theorems. Validate
  the registered decision classification before moving the temporary output.
- Held-out guards: require zero execution status and finalized metrics for
  both evaluations, matched theorem identities, 128 samples per theorem,
  identical registered parquet hash, and exact recomputation of pass@K and
  full-sample metrics. Validate all three dataset panels and source conditions
  before moving the temporary output.
- Evidence: with control training and control held-out metrics still absent,
  both runners exited 2 at their first missing finalized input and created no
  target artifact. A subsequent pre-start audit caught that file-form
  `mktemp` would pre-create the temporary output and trigger the analyzers'
  overwrite refusal; both wrappers now create a private directory and pass a
  nonexistent child path, preserving atomic publication. Corrected training
  and held-out runner SHA-256 values are
  `6578b1f5f97a2e47e512190e14f01a954c77b6fe836f957ddcd190edff14a828`
  and `b1a25cfa3470bfe831ef68e85ec29d3cb5d329ae0b4bb4cd9d41edf68bf2dec7`;
  their restarted persistent watcher SHA-256 values are
  `5a7baddc73009fb85644874dbfd2128134b8c4ef3f8818cef3fe45289e66ab0a`
  and `2acb4f88321646aa9d43573d50fec2ce52e8e041f2d99f67eee8c38e0b193ee2`.

### D-059 - Publish the frozen C5 analysis atomically at its registered path

- Date: 2026-09-01
- Decision: supersede dependency-blocked C5 analysis job `868637` before
  allocation. Continue to execute analysis snapshot `39ba50d` only after full
  C5 job `868636` succeeds, but write first to a private temporary directory,
  run the terminal source/classification/archive checks there, and move the
  result and log into place only after the entire pipeline succeeds. Publish
  the result to the D-054-registered path
  `results/c5_vs_c3_training_seed42.json`, not the C5 run directory.
- Reason: the prior wrapper passed the final output path directly to the
  analyzer before the wrapper's terminal assertions. An assertion failure
  could therefore leave a valid-looking but ineligible JSON file and block a
  clean retry. It also targeted the run directory despite the registered
  repository result path. Neither issue affects the frozen analysis itself.
- Evidence: the corrected runner fails closed with exit 2 while finalized C5
  metrics are absent and creates neither final result nor final analysis log.
  Old job `868637` was cancelled with zero runtime and no node. Corrected
  immutable runner SHA-256 is
  `5416e9f6dc8225fd06acd1e2f9f298b77611b73146fcc8fd03ac486241cba062`;
  submission-script SHA-256 is
  `178e80a93ebe839d78d47cee2b827e0947b7f6b7dad7e16407fe475ed282987e`.
  Replacement job `868700` is dependency-bound by `afterok:868636`.
- Scope: this changes only output transactionality and path consistency. The
  C0 archive, C3/C5 inputs, metrics, material-support thresholds, analysis
  snapshot, and full C5 experiment are unchanged.

### D-060 - Continue C5 after a measured step-20 runtime gate

- Date: 2026-09-01
- Decision: keep full C5 job `868636` running unchanged after measuring its
  first 20 completed optimizer steps. Do not restart, change verifier workers,
  reduce timeouts, alter checkpoint cadence, or change any scientific setting.
  Continue monitoring the rolling completion margin against the existing
  23-hour allocation.
- Motivating observation and question: through step 7, C5's matched batch
  positions were consistently 15--26 seconds slower than the no-blocking
  control, leaving little projected wall-time margin. The control also had a
  357.6-second verifier tail at step 18. The preselected operational question
  was whether C5 would traverse that stress position and retain a positive
  completion margin by step 20.
- Evidence: C5 completed step 18 in 137.1 seconds and step 20 in 128.2 seconds.
  Across steps 1--20, mean time was 131.46 seconds, median time was 130.34
  seconds, maximum time was 158.0 seconds, and the last-ten mean was 129.30
  seconds. At job runtime 49 minutes, the all-step mean projected 21.33 hours
  for the remaining 584 steps against about 22.18 allocation hours remaining,
  a roughly 51-minute wall-clock margin. The last-ten estimate provided a
  larger margin. An attempted scheduler-only extension to the partition's
  24-hour ceiling was permission-denied and changed no job state.
- Scientific and safety gate: all 20 completed telemetry records matched their
  corresponding metrics. Blocked-correct equaled reward-rejected in every
  batch; intervention-category counts summed to the update volume; every
  nonempty blocked-correct mean advantage was negative; and every nonempty
  alternative-correct mean advantage was positive. The checkpoint accounts for
  7,840 update rollouts and 418 blocked correct rollouts. No fatal log signature
  appeared, and the disk, memory, and zero-core safeguards remained healthy.
- Consequence: continuing the already-valid trajectory is less disruptive and
  better supported than restarting from a runtime projection. No full C5
  scientific result exists until all 604 steps and finalization gates pass.

### D-061 - Pre-register a fail-only 24-hour C5 operational retry

- Date: 2026-09-01
- Decision: leave valid primary C5 job `868636` completely unchanged, but
  prepare one fresh 24-hour retry that Slurm may release only if the primary
  exits unsuccessfully. Job `869096` is dependency-bound by
  `afternotok:868636`; it is not a parallel replicate and cannot consume an
  allocation after primary success. If released, restart the identical frozen
  condition from the pristine base actor in a new directory with no rollout,
  optimizer, actor, buffer, verifier, or node-local state from the primary.
- Trigger evidence: step 25 reached the registered 300-second Lean verifier
  tail and completed in 385.799 seconds, comparable with the matched control's
  397.892-second maximum. It remained scientifically valid: all 15 blocked
  correct rollouts were reward-rejected, blocked mean advantage was negative,
  alternative-correct mean advantage was positive, and no resource or fatal
  error appeared. This single tail does not justify interrupting the valid
  trajectory, but it demonstrates that ordinary verifier variance can consume
  the primary's measured sub-hour completion margin.
- Frozen retry: directory
  `c5-reward-reject-full-20260901-seed42-a0f1235-h100-workers32-retry1-24h`
  contains only prepared metadata and fresh copies of the registered train,
  validation, and archive inputs with SHA-256 values
  `502d3216ced1829a996869fe31400cece726ac83e0fb469bda0cd9d79961382a`,
  `05f6176ec4ca85bff8368c64a09049c0e0dad84b1dd3741ace1f8e7de1b35b15`,
  and `fcffb4a3dc9baf837d4780ec30855308ebc7f0c5086d607162889938b5e426d3`.
  It pins execution snapshot `a0f1235`, 604 steps, 308,960 registered
  proposals, four H100s, 32 verifier workers, `reject_reward`, disk-backed
  verifier staging, zero inherited core limits, and runner SHA-256
  `f3173640a30f7cdcada9a74dfbc66b364c5164c56c70dc2f9b333e98176717dd`.
  A no-allocation preflight exits 2 before writing any run artifact.
- Analysis routing: primary analysis job `868700` remains `afterok:868636`.
  Fallback analysis job `869097` is `afterok:869096`, pins unchanged analysis
  snapshot `39ba50d` through runner SHA-256
  `1225a33f3a84fa531ff7a5ca5445dc067378d68f5f6af75e17cf5700c84ec264`,
  and publishes the same registered result atomically. Its preflight exits 2
  while fallback metrics are absent and creates no result or log. Never
  combine primary and retry samples or select between two completed runs:
  Slurm's mutually exclusive success/failure dependencies predesignate which
  single path is eligible.

### D-062 - Validate C5 intervention telemetry by optimizer update

- Date: 2026-09-01
- Observation: dynamic update buffering does not perform an optimizer update
  on every dataloader step. In the live primary, step 28 retained 224 proofs,
  below the 256-proof update threshold. Step 29 retained another 480 and made
  one 704-proof optimizer update. The log therefore correctly contained 29
  data-step records but only 28 `[HARD_BLOCKING]` summaries. The original
  operational wrapper's requirement for exactly 604 summaries was false and
  would reject a scientifically complete run after finalization. Its second
  equality was also too broad when the last step leaves a sub-threshold buffer:
  finalized `update_batch_samples` counts all retained samples, while telemetry
  describes only samples actually passed to an optimizer update.
- Decision: leave primary training job `868636`, its process tree, execution
  snapshot, and scientific configuration untouched. Validate telemetry by
  reconstructing ordered `Step train batch size` and `Update train batch size`
  events. Require every update to consume the full accumulated buffer, exactly
  one intervention summary per optimizer update, exact three-category coverage
  of each update, all 604 retained-sample steps, agreement between retained
  samples and finalized metrics, and at most 255 samples in a final unoptimized
  residual buffer. Preserve the signed aggregate-advantage gates.
- Evidence: validator snapshot `5a9ef4a` has focused tests for the observed
  224-plus-480 buffering case, excess summaries, and incomplete category
  accounting. Eleven targeted validation, intervention-telemetry, and frozen
  C5-analysis tests pass. Applied to the growing primary log, it reconstructs
  update and residual volumes exactly. This changes no proof, reward,
  advantage, optimizer update, or scientific result.
- Recovery routing: superseded fail-only jobs `869096` and `869097` were
  cancelled at zero runtime. Replacement job `869132` remains dependency-bound
  by `afternotok:868636`. If the primary reaches the step-604 checkpoint,
  proof snapshot, finalized metrics, and every corrected validation gate but
  exits nonzero only at its stale wrapper assertion, the replacement writes an
  atomic `recovery_validation.json` and exits without retraining. If those
  gates fail, it starts the already-registered pristine retry. Dependent
  replacement analysis job `869143`, dependency-bound by `afterok:869132`,
  selects the primary only through a validated recovery record; otherwise it
  analyzes the retry. The immutable training/recovery and
  analysis runner SHA-256 values are
  `e248e119027232670fb0dbea124714c8a36565b7c6872e9d7eb6c6bcc261caa6`
  and `e075e4bd70aeaaca202dccf5ad1f5d17009be09cb0d72c675229eeeaa0a9da27`.
  Primary success still routes normally through analysis job `868700`.

### D-063 - Continue C5 after the step-40 runtime and mechanism gate

- Date: 2026-09-01
- Decision: continue primary job `868636` unchanged. Preserve the 23-hour
  allocation, four H100s, 32 Lean workers, 300-second verifier timeout,
  checkpoint cadence, seed, proposal budget, and C5 intervention. Keep
  fail-only recovery/retry job `869132` and analysis jobs `868700`/`869143`
  dependency-blocked exactly as registered.
- Runtime evidence: steps 1--40 averaged 134.678 seconds with a 127.592-second
  median and one 385.799-second timeout tail. At 1:35 elapsed, applying the
  all-step mean to the remaining 564 steps projected about 21.10 additional
  hours against about 21.42 hours remaining, a roughly 18-minute margin. The
  last-ten mean was 124.426 seconds and projected about 19.49 additional hours,
  a roughly 1.9-hour margin. The last five steps averaged 122.292 seconds.
- Mechanism evidence: 40 dataloader steps produced 39 optimizer updates because
  one sub-threshold step was correctly buffered into its successor. All 14,912
  optimized samples reconciled exactly with 39 telemetry summaries. The 808
  blocked correct proofs had weighted mean advantage -0.656, 9,280 alternative
  correct proofs had +0.543, and 4,824 incorrect proofs had -0.935. No fatal
  log signature appeared, and node memory still had about 587 GiB available.
- Interpretation: the intended exploratory pressure is active and signed in
  the required direction, while the primary remains scientifically and
  operationally valid. These are runtime gates, not a full C5 result or a
  substitute for the frozen D-054 comparison after step 604.

### D-064 - Protect matched-control completion and accept the registered sentinel

- Date: 2026-09-01
- Observation: matched-control job `868049` completed 116/604 steps in 4.63
  measured step-hours and 4.77 allocation hours. Its 143.8-second mean cannot
  be extrapolated uniformly because the completed seed-42 C1/C3 runs had
  materially faster remaining schedules: their steps 117--604 averaged 115.4
  and 115.8 seconds. However, scaling those schedules by the observed
  destination 32-worker slowdown left only roughly 10--20 minutes of primary
  allocation margin. A second audit found that the frozen training-analysis
  wrapper incorrectly required process status zero even though completed C1
  and C3 both record exit `1` as the upstream post-completion sentinel.
- Decision: do not interrupt or alter the valid primary. Submit one 24-hour
  training-only fallback, job `869225`, dependency-bound by
  `afterany:868049`. When released, it must first validate a completed primary
  through analysis snapshot `8dc7563`, including condition, classification,
  completion marker, exact 308,960 registered and 308,992 physical proposals,
  proof-log hash, theorem coverage, zero intervention counters, no archive,
  and a `global_step_604` actor. A valid primary produces an atomic recovery
  record and exits before retry setup; only failed validation starts the same
  control from the pristine base actor in fresh directory
  `c3-matched-control-full-20260901-seed42-8dc7563-workers32-retry1-24h`.
- Resume exclusion: the released FSDP checkpoint writer persists actor weights
  and tokenizer files but not optimizer or scheduler state. Cross-allocation
  resume would therefore change the training trajectory and is scientifically
  ineligible. The fallback is a complete fresh replay, not a continuation or
  pooled replicate.
- Frozen factors and guards: the retry pins execution snapshot `8dc7563`, seed
  42, pristine base actor/reference, registered train/validation hashes
  `502d3216...` and `05f6176e...`, 308,960 proposals, four H100s, 32 Lean
  workers, unchanged optimizer/configuration, disk-backed 4.3-GiB verifier
  staging with a 10-GiB gate, zero core limits, and 24-hour maximum wall time.
  Runner SHA-256 is
  `2120c329c85ffa12bc0b43a50dfc9bc8069771b90c2e3631e0221e256dd06430`;
  submission-script SHA-256 is
  `0868ca140ca11adff7da3e19ed5cdde3b578268e5eb10f7fe5c016183cb4073a`.
  Its no-allocation preflight exits 2 without writing a run artifact.
- Analysis gate correction: replace the stale persistent training-analysis
  watcher with a version that treats exit `1` as the exact registered sentinel,
  waits for `metrics.json`, and then executes the unchanged atomic D-040 panel.
  Corrected analysis runner and watcher SHA-256 values are
  `da060659458061d812aeb09e6e2753682bdd85a879ac03d7eb2cc92b6ae6e069`
  and `bb1babac837a1c74ff490d8866e3a872c6351aa26886d0093d8aa542e8cf4dc2`.
  This changes no analysis metric or decision rule. If the fresh retry becomes
  necessary, its downstream training/evaluation routing must be registered
  before consuming those artifacts.

### D-065 - Recognize the registered sentinel across frozen evaluations

- Date: 2026-09-01
- Observation: the same stale process-status assumption corrected for the
  matched-control training analysis in D-064 was present in the frozen joint
  pass@128 and matched-control held-out analysis wrappers. Completed eligible
  evaluations consistently record exit `1` only after writing their finalized
  metrics and completion artifacts because the upstream launcher raises its
  registered post-completion stop exception. Requiring exit zero would reject
  scientifically valid outputs without testing their actual completion gates.
- Decision: change only the orchestration gate for those two analyses from
  exit zero to the exact registered sentinel exit `1`. Continue to require
  `metrics.json` and all pre-existing frozen proposal, proof-log, parquet,
  classification, completion, and condition checks before either analysis may
  publish. The D-038 joint pass@128 panel and D-041 matched-control held-out
  panel, their metrics, decision rules, and eligible run directories remain
  unchanged.
- Frozen operations: sentinel-aware joint pass@128 runner and watcher SHA-256
  values are
  `b2427e349c5c08ffa19bfa1f8a76c84d1c3f6f170d04741193195d562089516a`
  and
  `ce9190dc0325615272097e455dd805a94d03b5189e36bc7bdfe66acf72b5249d`.
  Sentinel-aware held-out runner and watcher SHA-256 values are
  `3e7b7e912d76be4d1305037e31ecc07142bd0bcd8e2b2095396f80a898f430d5`
  and
  `8f86fbfe3c101d72466a78be156dd762e9de25ddbe62187a58da240104335575`.
  Both runners fail closed with status 2 while required metrics are absent.
  Stale watcher processes were stopped; replacement watchers `3929611` and
  `3929612` are live. This correction changes no training or evaluation
  process and creates no result before its registered inputs finalize.

### D-066 - Release the 24-hour C5 retry on a runtime-only gate

- Date: 2026-09-01
- Observation: C5 primary job `868636` had completed 45 visible valid steps when
  the runtime decision was made, after about 1:50,
  including registered 300-second verifier tails at steps 25 and 44. Step 44
  took 346.379 seconds and step 45 returned to 116.108 seconds. The 45-step
  mean was about 139.07 seconds, which projected beyond the remaining 23-hour
  allocation. A schedule-matched estimate was more discriminating: compose
  the 1.157 destination matched-control/C3 slowdown measured through 123
  steps, the 1.020 C5/matched-control ratio measured through 45 paired steps,
  and the exact completed C3 schedule after step 45. It projected 21.54 more
  hours, or about 23.38 total allocation hours—roughly 23 minutes beyond the
  primary limit but 37 minutes inside the preregistered retry's 24 hours.
- Decision: stop primary job `868636` based only on this wall-clock gate,
  before any complete proof snapshot, finalized metrics, or D-054 result
  existed. Permanently exclude its 46-step partial directory and never resume, pool,
  or select its partial samples. Release already-registered pristine retry job
  `869132` through its `afternotok` dependency; preserve execution snapshot
  `a0f1235`, seed 42, 308,960 proposals, base actor/reference, 32 verifier
  workers, optimizer, archive, and all validation and analysis gates.
- Scheduler evidence: step 46 completed in 115.546 seconds and its log flush
  raced with the cancellation request; all 46 partial steps are ineligible.
  Slurm recorded primary cancellation at
  2026-09-01T03:22:50-04:00 after 1:50:33, automatically cancelled zero-runtime
  primary analysis job `868700`, and made retry `869132` eligible at 03:22:57.
  The released `trig0008` node was then independently marked `IDLE+DRAIN` by
  the root health check for unresponsive `nvidia-smi`; retry `869132` remains
  pending for a healthy full H100 node, with analysis `869143` still
  dependency-blocked. The node recovered at 03:25 and a higher-priority job
  immediately acquired it; Slurm's current retry estimate is 08:58. This
  node-health and queue state is operational evidence only and did not motivate
  the pre-result runtime decision.
- Rationale: continuing the primary had a schedule-matched projection outside
  its hard limit, while restarting at this gate maximizes the only eligible
  24-hour trajectory's completion margin. The retry is not a replicate and no
  scientific output was observed or used to choose between runs.

### D-067 - Release the 24-hour matched-control retry on a runtime-only gate

- Date: 2026-09-01
- Observation: matched-control primary job `868049` completed step 130 after
  18,655.317 measured step-seconds. The exact completed C3 schedule used
  15,864.119 seconds through the same positions, giving a cumulative
  destination/control slowdown of 1.175944. Applying that observed ratio to
  C3's exact remaining 55,259.420-second schedule projects another
  64,981.988 seconds and about 23.36 total allocation hours including elapsed
  startup overhead—roughly 21 minutes beyond the primary's 23-hour hard
  limit. Ratios over the last 80, 40, and 20 paired positions were 1.214,
  1.424, and 1.560, so the cumulative estimate is not made pessimistic by a
  recent speedup. A request to extend the running job to the partition's
  24-hour ceiling was permission-denied and changed no job state.
- Decision: stop primary job `868049` based only on this preregistered
  wall-clock question, before any step-604 checkpoint, proof snapshot,
  finalized metric, or D-040 analysis exists. Permanently exclude its partial
  trajectory and never resume, pool, or select its samples. Release frozen
  fallback job `869225` through its `afterany:868049` dependency. The fallback
  first validates a complete primary and can only start a full pristine replay
  when validation fails; the actor, optimizer, scheduler, and rollout buffer
  all start fresh.
- Preserved factors: execution snapshot `8dc7563`, seed 42, pristine base
  actor and reference, train and validation data, 308,960 registered
  proposals, optimizer/configuration, four H100s, 32 Lean workers, zero core
  limits, disk-backed verifier staging, finalization gates, and the frozen
  D-040 analysis are unchanged. Immutable fallback runner and batch SHA-256
  values remain
  `2120c329c85ffa12bc0b43a50dfc9bc8069771b90c2e3631e0221e256dd06430`
  and
  `0868ca140ca11adff7da3e19ed5cdde3b578268e5eb10f7fe5c016183cb4073a`.
  This retry is not a replicate; no scientific result was observed or used to
  choose between trajectories.
- Scheduler evidence: Slurm cancelled primary `868049` at
  2026-09-01T03:41:52-04:00 after 5:20:03 and cleared the fallback dependency
  shortly afterward. Job `869225` is eligible with a 24-hour limit and a
  current estimated start near 09:38. The primary has no finalized metrics,
  final proof snapshot, or step-604 actor and remains excluded.

### D-068 - Route matched-control consumers through the eligible retry

- Date: 2026-09-01
- Observation: D-067 makes the fresh job `869225` the only trajectory eligible
  to produce the matched-control actor. The existing D-040 analysis watcher,
  delayed held-out job `868264`, and D-041 analysis watcher are bound to the
  now-excluded primary directories. Leaving those routes unchanged would
  either wait forever or spend a full-node allocation that cannot find an
  eligible actor.
- Decision: cancel delayed held-out workbench `868264` before allocation and
  stop only its exact launcher. Submit a replacement retained 23-hour
  four-H100 workbench dependency-bound by `afterok:869225`, evaluating the
  retry's `global_step_604` actor in fresh directory
  `eval128-c3-matched-control-20260901-seed42-8dc7563-workers32-retry1-training`.
  The evaluator remains snapshot `8dc7563`, 467 frozen theorems, 128 proposals
  per theorem, seed 42, no update, no evaluation-time blocking, 32 Lean
  workers, disk-backed verifier staging, and the exact registered parquet hash
  `f9fb4d92b529499fa684f81a01a51249a2b9e1736cf50412ca374f11dbf4d840`.
- Frozen evaluation routing: wrapper SHA-256
  `132b66d85e04f59f311f00f475abc34da9acd8b1233b0e4acd0ffeee0e6e527f`
  verifies base evaluator `2dbc8208...`, substitutes only the eligible
  training directory, fresh evaluation directory, and scheduling label, and
  requires resulting evaluator SHA-256
  `bca5c14fe77ad5dbab851832242fdd9abcc9da0cec240ca9691e70985d83282a`.
  Its no-allocation preflight exits 2 before creating any evaluation artifact.
- Frozen analysis routing: replace only the stale persistent D-040 and D-041
  watchers. Retry-bound training-analysis runner/watcher SHA-256 values are
  `5eae4e0c33a332522717c7a4c2ce246b85eed6bba57f7b8c3d51d629e421cad5`
  and
  `e01c0269e242c5af41f75bac8a9353126e75badac6094aaf81199eee1d4b1872`;
  held-out runner/watcher values are
  `ab9bb5bd06110f72416e6c6ccff5a32a8ddffa3a123592d02b3643705931ee4f`
  and
  `a7593810f7fc2865260ff107e1c2947d446caf55305cf66ef4004ee76978fcda`.
  Each runner verifies its frozen base and exact materialized checksum, fails
  closed while eligible metrics are absent, and executes the unchanged D-040
  or D-041 panel after exact sentinel exit `1`. No metric or decision rule is
  changed.
- Scheduler evidence: old held-out job `868264` was cancelled at
  2026-09-01T03:48:10-04:00 with zero runtime. Replacement job `869396` is
  dependency-bound by `afterok:869225` for a retained 23-hour full-node
  allocation. Retry-aware training and held-out analysis watchers are live as
  processes `877` and `878`; the stale launcher and primary-bound analysis
  watchers were stopped. The independent pass@128 watcher remains unchanged.

### D-069 - Release retained pass@128 nodes only after registered analysis

- Date: 2026-09-01
- Observation: jobs `868001`, `868076`, and `868228` are retained workbenches.
  Their payload runners return to `sleep infinity` after finalization, so the
  three complete H100 nodes would remain allocated until their 23-hour limits
  even after the registered pass@128 result exists. C5 retry `869132` and
  matched-control retry `869225` are both pending for complete H100 nodes.
- Decision: attach one fail-closed release watcher that waits for both atomic
  D-038 outputs, then independently validates the comparison classification,
  59,776-proposal budget, frozen parquet hash, exact three eligible run
  directories, sentinel exits, finalized classifications and completion
  markers, and metrics/proof-log SHA-256 values recorded by the accumulation
  result. Only after every check passes may it cancel exact retained jobs
  `868001`, `868076`, and `868228`, with their expected job names verified at
  cancellation time.
- Rationale and boundary: release occurs only after the scientific artifacts
  have already been produced and validated, so it cannot affect proposals,
  verification, metrics, or analysis. It avoids holding up to three idle
  four-H100 nodes that may delay the already-registered full retries. Watcher
  SHA-256 is
  `a9957319de86632adad6142cf4dcd1cbe2e3159ae8d78c90fcd0bd55a7434a6b`;
  a one-second no-result preflight remained waiting, changed no job state, and
  emitted no output.

### D-070 - Release each pass@128 node after independent source validation

- Date: 2026-09-01
- Observation: D-069 unnecessarily holds a completed condition until the
  slowest of three evaluations and joint CPU-only analysis finish. C1's recent
  ten-step mean is about 114 seconds and places it materially ahead of C0 and
  C3. The joint analyzer reads durable shared artifacts and needs no allocated
  GPU node, so retaining a fully validated source cannot improve or repair its
  scientific output.
- Decision: supersede and stop the still-waiting D-069 watcher before any
  cancellation. Replace it with three independent waits in one fail-closed
  watcher. For each condition, require finalized metrics, finalization log,
  exact sentinel exit `1`, condition and registered classification, completion
  marker, 59,776 registered proposals, physical/padding accounting, frozen
  parquet hash, failure-class totals, local proof-line count and SHA-256,
  mode-manifest SHA-256, hardware-record SHA-256, and both dataset keys. Only
  then verify the exact live job ID/name and release that condition's retained
  workbench. Because the frozen finalizer writes `metrics.json` just before it
  updates metadata and prints its terminal JSON record, also wait for that
  exact completion marker in `finalization.log`, require the completion
  appendix to contain the metrics SHA-256, and atomically normalize only the
  stale pre-finalization status line to complete.
- Boundary: source validation occurs only after evaluation finalization, so
  early node release cannot change any proposal or metric. The unchanged
  D-065 joint-analysis watcher continues to wait for all three durable sources
  and publishes the same D-038 artifacts. New release-watcher SHA-256 is
  `137c32e0ceaf64d91e04e05c43f283ac3ea0925d1853a358b00f6aea6fe3a0f6`.
  No output currently exists, so syntax and live-job identity checks are the
  available no-result preflight; the watcher makes no state change before a
  source finalizes.

### D-071 - Preserve the frozen metadata completion transition

- Date: 2026-09-01
- Observation: the frozen training and evaluation finalizers replace the exact
  line `Status: prepared; no result exists yet.` after durable completion.
  Queue-state annotations had customized that first line in the pending C5
  retry, matched-control retry, and retry-derived held-out directories. Their
  eventual metrics would remain valid, but the human-readable status would
  misleadingly remain pending after the finalizer appended its completion
  record.
- Decision: before any of those three jobs starts, restore only the exact
  recognized prepared status line and retain eligibility, dependency, and
  queue state as separate metadata bullets. Do not change any runner, input,
  checksum, scheduler dependency, scientific configuration, or result gate.
- Consequence: the immutable finalizers will atomically make their intended
  status transition after full completion. Current pass@128 runs already have
  live status annotations; D-070 separately waits for their terminal
  finalization records and normalizes those lines only after validating all
  durable source artifacts.

### D-072 - Route the unallocated C5 retry through the available account

- Date: 2026-09-01
- Observation: eligible C5 retry job `869132` remained pending under
  `def-zhijing`, whose user fair-share factor was about 0.042 and whose current
  allocation was heavily used. The same user has an authorized `rrg-zhijing`
  association with a fair-share factor about 7.05 and no current TRES usage.
  The retry had not allocated a node or produced any model-worker artifact.
- Decision: change only job `869132`'s Slurm billing account in place to
  `rrg-zhijing`. Preserve the existing job ID and `afternotok:868636`
  dependency, immutable runner, run directory, input hashes, execution
  snapshot, requested complete four-H100 node, 24-hour limit, and all
  scientific settings. Keep analysis job `869143` dependency-bound to the
  unchanged retry job ID.
- Evidence and boundary: immediately after the transition, Slurm reported
  account `rrg-zhijing`, priority 1,126,546 rather than about 582,824, and an
  estimated start of 06:25:38 on `trig0008` rather than 10:46. Both jobs still
  had zero runtime; the retry directory still contained only the prepared
  metadata and frozen train, validation, and archive inputs. This is an
  operational queue-routing change before allocation, not a change to the C5
  intervention or comparison.

### D-073 - Bound pathological pass@128 verifier concurrency

- Date: 2026-09-01
- Observation: fresh C1 pass@128 retry8 completed 86 of 117 batches and all 86
  verifier schedulers closed normally. In batch 87, however, 32 concurrent
  Lean REPLs each reached about 21--22 GiB RSS. Ray measured 739.19/755.57 GiB
  node memory, killed the main evaluation task, and the immutable finalizer
  refused completion because no proof snapshot existed. Retry8 is therefore
  permanently excluded; its 44,032 completed partial proposals cannot enter
  any registered metric. The retained job `868001` remains live and has about
  15.15 hours available after Ray cleanup returned the node to 731 GiB free.
- Decision: run one fresh retry9 from the same C1 actor, frozen 467-theorem
  parquet, seed 42, 128 proposals per theorem, sampling settings, 300-second
  Lean timeout, verifier, and execution snapshot, changing only operational
  Lean concurrency from 32 to 16. The observed pathological batch projects
  about 350 GiB of concurrent REPL RSS at 16 workers. The first 86 retry8
  batches used 0.249 generation hours and 3.856 verification hours; linear
  16-worker scaling projects 10.83 hours for all 117 batches, leaving about
  4.3 hours of allocation margin at preparation.
- Routing and boundary: the fresh eligible directory is
  `eval128-c1-grpo-default-20260901-seed42-8dc7563-retry9-workers16-disk`.
  Runner SHA-256 is
  `cc88aea5a3c38e9201d3d1623024ed93dcf232c7345479bb45160f8b57093e97`.
  The pass@128 analysis runner changes only the eligible C1 source path and has
  SHA-256
  `a48dee6239e9767069f324063cfbf0642cb9a76286d034abb4aad4041cb32f02`;
  its sentinel watcher SHA-256 is
  `28030377b96517b429e5f445c6a8a440f0a83ac2e2453fedb0535835d2db010c`.
  The per-source release watcher likewise changes only that source path and
  has SHA-256
  `ad4c35fc58d3f6395ab5a41bcf7d9331910e37db7c89fde6c42dc441281f7d6c`.
  Syntax checks and two-second no-result preflights emitted no output and made
  no state change. Worker count does not affect model sampling, but later D-078
  shows that it can move borderline 300-second verifier timeout outcomes;
  proposal and frozen-source gates remain unchanged.
- Five-batch execution gate: retry9 matched retry8 exactly on every recorded
  scientific field for steps 1--5. The batch-4 stress case finalized all 512
  proposals in 1,561.504 seconds and peak recorded node use was 334.93 GiB,
  less than half Ray's retry8 failure reading. The observed first-five verifier
  ratio is 1.5689 rather than the conservative 2.0; projecting it over retry8's
  measured schedule gives 8.57 hours total and about 6.5 hours of hard-limit
  margin. Continue retry9 unchanged.

### D-074 - Admit the pristine C5 retry after startup validation

- Date: 2026-09-01
- Observation: Slurm allocated retry job `869132` on complete H100 node
  `trig0033` at 05:36:52, earlier than its last projected start. The canceled
  primary remained scientifically incomplete, so the fail-only recovery gate
  selected the pre-registered pristine retry rather than reusing any primary
  state.
- Validation: Slurm allocated exactly one node, 96 CPUs, 770,000 MiB, and four
  NVIDIA H100 80GB HBM3 GPUs. Disk-backed sparse verifier staging consumed
  4,555,536 KiB and left about 550 GiB free. The run-local operational runner
  matched SHA-256
  `e248e119027232670fb0dbea124714c8a36565b7c6872e9d7eb6c6bcc261caa6`.
  The resolved configuration passed its built-in validation and retained the
  base actor with resume disabled, seed 42, exact frozen train/validation and
  archive paths, 604 steps, 32 proposals per theorem, 32 Lean workers, two PPO
  epochs, KL coefficient 0.1, rank penalty 0, and `reject_reward` blocking at
  the registered threshold and support floor.
- Decision and boundary: admit job `869132` as the sole eligible complete C5
  retry and monitor its mechanism, accounting, and runtime gates. Analysis job
  `869143` stays `afterok:869132`; no scientific result exists before all 604
  steps, final artifacts, corrected telemetry validation, and frozen analysis
  complete.

### D-075 - Apply the validated pass@128 memory bound to C0 and C3

- Date: 2026-09-01
- Observation: C0 retry3 independently reproduced C1 retry8's exact failure
  boundary. It completed 86 batches, then 32 concurrent Lean REPLs reached
  about 21--22 GiB each in batch 87; Ray failed at 739.24/755.64 GiB and Slurm
  recorded `NODE_FAIL`. No proof snapshot or metric exists, so its 44,032
  partial proposals are permanently excluded. C3 retry2 was at 82 complete
  batches in the same frozen theorem order. Two independent, near-identical
  failures make another 32-worker batch-87 crash predictable rather than an
  informative experiment.
- Decision: stop only C3 retry2's incomplete evaluator, preserve retained job
  `868228`, and start a fresh C3 retry3 there with 16 Lean workers. Submit one
  fresh C0 retry4 as complete four-H100, 96-CPU, 770,000-MiB, 23-hour job
  `870055` under authorized account `rrg-zhijing`, also with 16 Lean workers.
  Preserve each condition's actor, frozen parquet, seed, sampling, verifier,
  300-second timeout, and 59,776-proposal budget; reuse no partial proposal.
  C0 and C3 runner SHA-256 values are respectively
  `2ab937c91dc1657b66129bbc30bcfe230bf6abf7fec6c348596b43d99299ba79`
  and
  `afa15a5c3f3b8ccc0c298a8d542391ad7fce88740acb5e055c6f98def269f9b6`.
- Result routing: reroute the unchanged frozen pass@128 analysis to eligible
  C0 retry4, C1 retry9, and C3 retry3. Analysis runner and watcher SHA-256
  values are
  `252e3b959840d75460233282b3abdcd91dbbb7b227e216fe04328aabe36844ab`
  and
  `47dbba008806261d4b406a4fd6dc88dcae8c433d4a8ec215f9ac4324dc28adda`.
  The per-source release watcher also accepts a not-yet-allocated eligible job
  as pending, but retains every terminal artifact and exact job-name gate; its
  SHA-256 is
  `13251ab7c7da8ba2bb0d90e6b2054255c5bb356e532fb7727e2bc7cac2af2b8a`.
  Syntax checks and two-second no-result preflights were silent. C3 staging is
  live in job `868228`; C0 job `870055` is pending only on resources.

### D-076 - Admit the 16-worker C0 and C3 replays

- Date: 2026-09-01
- Observation: Slurm allocated C0 retry4 job `870055` on complete H100 node
  `trig0045` at 06:03:43, with the exact requested 96 CPUs, 770,000 MiB, four
  H100s, `rrg-zhijing` account, and 23-hour limit. C3 retry3 retained its exact
  job `868228` allocation on `trig0016`. Both staged the verifier at the pinned
  size and launched exactly 16 Lean workers.
- Gate: C0 retry4 step 1 matched excluded retry3 exactly on every recorded
  scientific field, including 319 verifier errors and 481 cumulative unique
  proofs; duration was 373.516 versus 344.071 seconds. C3 retry3 likewise
  matched excluded retry2 exactly, including 304 errors and 487 cumulative
  unique proofs; duration was 373.100 versus 367.894 seconds. Neither run has
  an OOM, worker-kill, traceback, fatal, or stale-result signature.
- Decision: admit both fresh replays and continue unchanged. These exact first
  batches establish matching sampling and ordinary Lean behavior; D-078 later
  qualifies the verdict claim at the timing-heavy batch-4 boundary. No
  registered result exists until all 117 batches finalize.

### D-077 - Continue C5 after the step-22 mechanism and runtime gate

- Date: 2026-09-01
- Mechanism evidence: the corrected validator reconstructed 22 optimizer
  updates and all 8,608 optimized proofs with zero residual. They comprise 464
  blocked correct, 5,417 alternative correct, and 2,727 incorrect proofs, with
  weighted mean advantages -0.708912, +0.557064, and -0.985947. Every nonempty
  category in every update has the registered sign and every summary names
  `reject_reward`. Step records show 465 physically blocked correct proofs and
  465 reward rejections with no mismatch; one all-blocked-prompt proof was not
  optimized, explaining the one-proof difference from update telemetry.
- Runtime evidence: three steps reached the registered verifier-timeout tail.
  Even so, cumulative timed-step cost through batch 22 was 3,455.93 seconds,
  versus 2,888.82 seconds through the same theorem batches in the excluded
  primary: 9.45 minutes of measured excess. Adding that excess to the frozen
  schedule-matched projection of about 23.38 hours yields about 23.54 hours,
  leaving roughly 27 minutes inside the retry's 24-hour allocation. Node memory
  remained healthy and no traceback, OOM, worker-kill, or fatal event appeared.
- Decision: continue eligible C5 retry `869132` unchanged. Preserve the base
  actor, seed, data order, 32 Lean workers, 300-second timeout, intervention,
  optimizer, checkpoint cadence, and all frozen gates. This remains an
  operational mechanism/runtime checkpoint, not a full scientific result.

### D-078 - Match held-out verifier concurrency after timeout evidence

- Date: 2026-09-01
- Observation: C0 retry4 matched retry3 exactly through five batches. C3
  retry3 generated the same cumulative proof-mode totals as retry2, but its
  timing-heavy batch 4 recorded 296 verifier errors rather than 298. Thus the
  worker bound preserves deterministic model sampling, while existing
  300-second Lean timeout outcomes can vary at the margin. C0 and C3 batch-4
  peaks were 329.17 and 344.18 GiB and both returned near 110 GiB in batch 5.
  Their measured schedules project 9.22 and 7.89 hours total.
- Consequence: the eligible registered C0/C1/C3 comparison is operationally
  matched because all three fresh sources use 16 Lean workers. The pending
  retry-derived matched-control evaluation still specified 32, which would
  introduce avoidable verifier-concurrency mismatch in the separate held-out
  C3-versus-control panel.
- Decision: cancel dependency-blocked job `869396` with zero runtime and no
  artifact. Replace it with job `870226`, preserving dependency
  `afterok:869225`, 23-hour complete-node request, eligible training actor,
  frozen parquet, seed, sampling, verifier, timeout, and proposal budget, but
  using 16 Lean workers and a fresh directory. Evaluation runner SHA-256 is
  `7f45fb60d43fa84d2ed9a62e9f99565374c3342a802eaa600027982117cff301`.
  Reroute the unchanged D-041 analysis to the eligible 16-worker C3 and control
  sources; analysis runner and watcher SHA-256 values are
  `8353c8a605dda89c7bb5b95e8c9aac25634ec3d23864e0b3569a0fcd50d1a9c6`
  and
  `27c5805de4af1323d3db532968a6afd58c00e009365760859572bcec1c6cbf08`.
  Outside-allocation and two-second no-result preflights failed closed without
  creating artifacts. Training analysis routing is unchanged.

### D-079 - Continue C5 after the step-40 decision gate

- Date: 2026-09-01
- Mechanism evidence: the corrected buffer-aware reconstruction finds 40
  optimizer updates, 14,944 retained and optimized proofs, and zero residual.
  The optimized categories are 738 blocked correct, 9,516 alternative correct,
  and 4,690 incorrect, with weighted mean advantages -0.730431, +0.538667,
  and -0.978017. Every nonempty category retains the registered sign. All 739
  physically blocked correct proofs were reward-rejected; one all-blocked
  prompt proof was correctly omitted from optimization.
- Runtime evidence: retry timed-step cost through the same 40 seeded batches is
  6,335.553 seconds versus 5,387.128 in the excluded primary, an excess of
  15.81 minutes. Adding that measured excess to the frozen 23.38-hour
  schedule-matched projection yields about 23.64 hours, leaving roughly 21
  minutes inside the 24-hour allocation. Peak recorded node use is 171.03 GiB,
  with no OOM, worker-kill, traceback, or fatal event.
- Decision: continue eligible retry `869132` unchanged. The mechanism remains
  active with exact accounting and the stronger schedule-matched runtime gate
  remains positive. No full C5 scientific result exists before all 604 steps,
  finalization, corrected validation, and frozen analysis complete.

### D-080 - Continue C5 after the step-60 tail-sensitive gate

- Date: 2026-09-01
- Mechanism evidence: the gate was evaluated immediately after step 61 flushed.
  The corrected buffer-aware reconstruction finds 59 optimizer updates, 21,696
  retained and optimized proofs, and zero residual. The optimized categories
  are 1,322 blocked correct, 13,778 alternative correct, and 6,596 incorrect,
  with weighted mean advantages -0.732884, +0.531680, and -0.963707. Every
  nonempty category in every update retains the registered sign and every
  summary names `reject_reward`. All 1,324 physically blocked correct proofs
  were reward-rejected; exactly two were omitted from optimization because
  their prompts had no accepted alternative.
- Runtime evidence: through the complete 46-step prefix shared with the
  excluded primary, retry timed-step cost is 7,104.606 seconds versus
  6,373.761, an excess of 12.18 minutes. Adding that measured excess to the
  frozen 23.38-hour projection gives about 23.58 hours, or roughly 25 minutes
  of allocation margin. A deliberately tail-sensitive alternative scales the
  exact completed C3 schedule after step 61 by the retry/C3 timed-step ratio
  through step 61 (1.205565); including measured startup overhead projects
  about 23.90 hours, leaving only about six minutes. This conservative estimate
  incorporates the consecutive 400.690-, 353.477-, and 341.364-second tails at
  steps 56--58. Peak recorded node use is 171.14 GiB, with no OOM, worker-kill,
  traceback, or fatal event.
- Decision: continue eligible retry `869132` unchanged. Both schedule-matched
  estimates remain inside the hard 24-hour allocation, although the adaptive
  estimate makes the completion margin operationally fragile. Stopping now
  guarantees no eligible result, while changing verifier concurrency, timeout,
  optimizer, data order, or checkpoint policy would invalidate the frozen
  condition. Continue close runtime monitoring; this remains an operational
  mechanism gate, not a full C5 scientific result.

### D-081 - Replace C5 retry 1 after the step-80 runtime gate

- Date: 2026-09-01
- Mechanism evidence: the exact step-80 prefix remains scientifically valid.
  Seventy-seven optimizer updates account for all 27,680 retained proofs with
  zero residual: 1,606 blocked correct, 17,868 alternative correct, and 8,206
  incorrect. Their weighted mean advantages are -0.777064, +0.517784, and
  -0.975359; every nonempty per-update category has the registered sign. All
  1,608 physically blocked correct proofs were reward-rejected and exactly two
  all-blocked-prompt proofs were correctly omitted from optimization. Peak
  recorded node use is 171.45 GiB and no OOM, worker-kill, traceback, or fatal
  event exists.
- Runtime evidence: retry-1 timed-step cost through step 80 is 12,619.066
  seconds versus 9,995.476 seconds through the same seeded positions in the
  completed C3 schedule, a cumulative ratio of 1.262478. Applying that observed
  ratio to C3's exact 61,128.063-second remaining schedule and adding the
  measured 12,942-second allocation prefix projects 25.03 total hours, about
  62 minutes beyond the hard 24-hour partition maximum. This tail-sensitive
  gate supersedes the less informative 46-step common-prefix projection after
  34 additional observed batches. No complete checkpoint, proof snapshot,
  finalized metrics, or C5 scientific result exists.
- Recovery preparation: before stopping retry 1, stage a pristine retry-2
  directory with byte-identical train, validation, and archive inputs; base
  actor/reference; seed; data order; optimizer; 32 proposals; 32 Lean workers;
  300-second timeout; `reject_reward`; and resume disabled. Immutable training
  runner and submission SHA-256 values are
  `115c03dcbdd10020c3d0dc059951ee19bf79bead11731af9ae7526484df0b04a`
  and `d09f3ad773b6738e7f42e4890a617d2642fdb895e2c66c5aab00226c4efbef32`.
  Job `870750` is dependency-bound by `afternotok:869132`; frozen analysis job
  `870751` is bound by `afterok:870750`, with runner and submission SHA-256
  values `94d24cbb26366fb67b8eaaea7b7ac991a1c70499000831b9f5d6209412db0165`
  and `5a16abcbdbbf633a19c0a0831c7e3129c8779e7c3abc4740a01088118372b0ea`.
  Both jobs have zero runtime and unfulfilled dependencies at registration.
- Decision: permanently exclude retry-1 partial state and stop job `869132` on
  this runtime-only gate. Never resume, pool, compare, or select its partial
  samples. Release only the already dependency-bound pristine retry 2 and route
  the frozen D-054 analysis exclusively through its finalized artifacts. This
  is an operational replacement before any C5 result, not an added replicate.
- Scheduler evidence: retry 1 was canceled at
  2026-09-01T09:17:37-04:00 after 3:40:45. Three additional batches flushed
  while the fail-only successor was staged, so the excluded partial ends at 83
  visible steps; finalized metrics and the step-604 checkpoint remain absent.
  Slurm satisfied retry 2's dependency and allocated job `870750` on the
  freshly released `trig0033` node at 09:18:08. Old analysis job `869143` was
  canceled with zero runtime; retry-2 analysis `870751` remains dependency
  bound. Because the replacement received the same physical node, admit or
  reject its runtime trajectory using a first-five-batch timing gate while
  preserving every frozen scientific setting.

### D-082 - Admit C5 retry 2 after the first-five gate

- Date: 2026-09-01
- Configuration evidence: job `870750` records the exact execution snapshot,
  base model, seed 42, train/validation/archive hashes, resume disabled, two PPO
  epochs, KL coefficient 0.1, rank penalty 0, 32 proposals per theorem, 32 Lean
  workers, 300-second timeout, and `reject_reward`. Slurm allocated the exact
  complete-node request: four H100s, 96 CPUs, and 770,000 MiB. Sparse verifier
  staging used 4,555,536 KiB and left 546 GiB free; the run-local runner matches
  SHA-256 `115c03dcbdd10020c3d0dc059951ee19bf79bead11731af9ae7526484df0b04a`.
- Mechanism evidence: four optimizer updates account for all 1,792 retained
  proofs with zero residual: 106 blocked correct, 1,025 alternative correct,
  and 661 incorrect. Weighted mean advantages are -0.692536, +0.634536, and
  -0.872905; every nonempty per-update category has the registered sign. All
  106 physically blocked correct proofs were reward-rejected. Peak recorded
  node use is 172.72 GiB and no fatal signature exists.
- Runtime evidence: retry 2's first five steps cost 608.530 seconds, versus
  893.026 in excluded retry 1, 681.364 in the excluded primary, and 515.047 in
  the completed C3 schedule. Scaling C3's exact remaining schedule by the
  observed 1.181504 retry-2/C3 prefix ratio and adding measured startup projects
  about 23.39 total allocation hours, leaving roughly 37 minutes inside 24.
- Reproducibility qualification: step 1 matches both excluded predecessors on
  every non-timing scientific field. After the first optimizer update, small
  floating-point update differences and later rollout/verifier outcomes
  diverge despite the same frozen seed. Therefore retry 2 is a scientifically
  matched stochastic execution, not a bitwise replay. Its eligibility follows
  solely from the pre-result D-081 runtime gate; no scientific outcome from an
  excluded partial is used to select it.
- Decision: admit retry 2 and continue unchanged under later mechanism and
  tail-sensitive runtime gates. Do not alter node, worker count, verifier,
  timeout, optimizer, data order, intervention, or checkpoint policy. No C5
  scientific result exists before all 604 steps finalize and pass the frozen
  validation and D-054 analysis.

### D-083 - Continue C5 retry 2 under conflicting step-20 projections

- Date: 2026-09-01
- Mechanism evidence: 19 optimizer updates account for all 7,872 retained and
  optimized proofs with zero residual: 404 blocked correct, 4,981 alternative
  correct, and 2,487 incorrect. Weighted mean advantages are -0.664375,
  +0.544863, and -0.983335; every nonempty category in every update has the
  registered sign. All 404 physically blocked correct proofs were
  reward-rejected. Peak node use remains 172.72 GiB and no OOM, worker-kill,
  traceback, or fatal event exists.
- Direct runtime evidence: retry-2 timed-step cost through step 20 is 2,778.915
  seconds, versus 3,208.902 in excluded retry 1 and 2,629.102 in the excluded
  primary. Thus the fresh retry has recovered 429.987 seconds relative to retry
  1 and is only 149.813 seconds slower than the primary through the same
  positions. The most recent ten steps average 127.199 seconds.
- Projection disagreement: adding the direct retry-2/primary prefix excess to
  the frozen 23.38-hour schedule gives 23.42 hours and about 35 minutes of
  margin. Extrapolating the full 20-step mean with measured startup gives 23.36
  hours and about 38 minutes; the last-ten mean gives 21.45 hours. In contrast,
  scaling C3's exact 68,896.488-second remaining schedule by the 1.247800
  retry-2/C3 prefix ratio gives 24.70 hours, about 42 minutes outside the hard
  limit. The latter changes sharply from the step-10 ratio of 1.18115 because
  C3 steps 11--20 were unusually fast (95.124-second mean) while retry 2's
  corresponding steps averaged a still-healthy 127.199 seconds.
- Decision: continue retry 2 unchanged to a preselected step-40 gate. Two
  independent estimators based on the live trajectory remain inside the limit,
  the run has recovered materially from retry 1, and stopping on a single
  high-variance 20-step ratio would be premature. At step 40, repeat exact
  mechanism accounting and compare the longer prefix under all four estimators.
  This decision changes no scientific or operational setting and does not
  create a partial C5 result.

### D-084 - Continue C5 after the recovered step-40 and live step-66 gates

- Date: 2026-09-01
- Observation recovery: the login node lost its Munge socket after step 22,
  closing the local observer and temporarily preventing Slurm queries. The
  allocation itself remained live: run-log and memory timestamps continued to
  advance with zero fatal signatures. Scheduler authentication later recovered
  and confirmed job `870750` still `RUNNING`. No process, configuration, or
  scientific state was restarted or changed. The exact log permits a complete
  retrospective step-40 reconstruction and an authoritative step-66 gate.
- Runtime evidence: retry-2 timed-step costs are 5,771.667 seconds through step
  40, 8,953.711 through step 60, and 9,585.063 through step 66. Its ratio to the
  exact C3 schedule falls monotonically across the disputed longer gates:
  1.210294, 1.134299, and 1.126293, compared with the noisy step-20 ratio of
  1.247800. At step 66, applying 1.126293 to C3's exact 62,613.264-second
  remainder and conservatively including current elapsed from the partly
  processed step 67 projects 22.40 total hours, about 96 minutes inside the
  limit. The frozen schedule plus the complete shared 46-step primary-prefix
  excess projects 23.42 hours, about 35 minutes inside. Uniform all-step and
  last-20 extrapolations remain outside at 24.52 and 25.69 hours because they
  spread the observed nonuniform verifier-timeout clusters across every future
  step rather than using the known seeded schedule.
- Mechanism evidence: through step 66, 61 optimizer updates account for 22,720
  optimized proofs and a valid 192-proof residual from 22,912 retained. The
  optimized categories are 1,398 blocked correct, 14,387 alternative correct,
  and 6,935 incorrect, with weighted mean advantages -0.723791, +0.528422, and
  -0.950331. Every nonempty per-update category has the registered sign, every
  summary names `reject_reward`, and all 1,398 physically blocked correct proofs
  were reward-rejected. Peak node use is 183.10 GiB with no OOM, worker-kill,
  traceback, or fatal event.
- Decision: continue retry 2 unchanged to step 80. The longer schedule-aware
  evidence has resolved D-083's early ratio spike in the favorable direction,
  while mechanism and resource gates remain exact. Preserve every frozen
  setting and repeat all estimators at step 80; no partial scientific result is
  admitted.

### D-085 - Replace retry 2 at the exact step-80 gate and drain its failed node

- Date: 2026-09-01
- Mechanism evidence: the exact 80-step prefix remains scientifically valid.
  Seventy-three optimizer updates account for all 27,104 retained and optimized
  proofs with zero residual: 1,634 blocked correct, 17,298 alternative correct,
  and 8,172 incorrect. Their weighted mean advantages are -0.751327, +0.526091,
  and -0.963369; every nonempty per-update category has the registered sign.
  All 1,634 physically blocked correct proofs were reward-rejected. Peak node
  use is 183.10 GiB, and no OOM, worker crash, traceback, or fatal signature
  exists. No metrics, finalization log, exit record, or complete checkpoint was
  produced.
- Runtime evidence: retry-2 timed-step cost through step 80 is 12,470.058
  seconds versus 9,995.476 seconds through the same seeded C3 positions, a
  cumulative ratio of 1.247570. At the gate, 12,650 allocation seconds had
  elapsed. Adding that measured prefix to the ratio-scaled exact 61,128.063-
  second C3 remainder projects 24.70 total hours, about 42 minutes beyond the
  hard 24-hour maximum. This exact long-prefix gate supersedes both D-083's
  volatile early estimates and D-084's favorable step-66 estimate.
- Decision: permanently exclude retry-2 partial state and cancel job `870750`
  on the registered runtime-only gate. The job ended at 12:49:39 after 3:31:31
  with exactly 80 visible completed steps. Never resume, pool, compare, or
  select its partial samples. Frozen analysis job `870751` was canceled at zero
  runtime.
- Failed-node evidence: dependency-bound pristine retry-3 job `871169`
  initially received the just-released `trig0033` node. Seven seconds later,
  before the batch runner executed or any run artifact was created, Slurm
  canceled the allocation and drained the node with reason
  `prolog.chk.nvidia-smi.unresponsive`. Dependent analysis job `871170` was
  canceled at zero runtime. The retry-3 directory still contained only its
  metadata and byte-identical frozen train, validation, and archive inputs.
- Recovery: after retry 2 and the failed allocation were terminal, submit the
  exact immutable retry-3 runner again as job `871184`, without a now-redundant
  dependency, pending a healthy complete four-H100 node. Bind frozen analysis
  job `871185` by `afterok:871184`. The training runner, submission, analysis
  runner, and analysis submission SHA-256 values remain respectively
  `1bb835bdf1e06f8394fd52c4665cee358976f8a4a695c33696a4b3b8ad905169`,
  `ddf0cde38c45d4b2755da58202f84150c8f90ba29b64ef48f0da7b8c715d1732`,
  `0c3338515ed38282c276baf031f0ed160e12eb7b14bd7971cc693c6040219e3f`,
  and `d06eddcbb570687e553bcf690bf3c3f976d3dddac27af4e389cb57d72d72fdc3`.
  This is an operational replacement before any C5 result and changes no
  scientific setting.

### D-086 - Exclude the repeatedly infeasible C5 physical node

- Date: 2026-09-01
- New scheduler observation: after D-085's prolog failure drained `trig0033`,
  Slurm automatically returned that node to service and allocated retry-3 job
  `871184` there at 12:51:36. This passed the later prolog but repeated the
  physical node on which two scientifically valid 80-step trajectories had
  projected 25.03 and 24.70 hours against the 24-hour maximum.
- Decision gate: stop job `871184` before any completed training step rather
  than spend a third full trajectory on the empirically infeasible node. It was
  canceled at 12:53:53 after 2:17 of sparse staging/startup, with zero visible
  step records, no metrics, and no final checkpoint. Dependent analysis job
  `871185` was canceled with zero runtime. This startup-only directory is
  permanently excluded and never reused.
- Corrected recovery: stage a separate pristine directory with the same
  byte-identical train, validation, and archive inputs; execution snapshot;
  base actor/reference; seed; optimizer; proposal budget; 32-worker verifier;
  300-second timeout; `reject_reward`; resume disabled; and complete four-H100
  hardware class. Change only the scheduler constraint
  `ExcNodeList=trig0033`. Training job `871191` is pending on resources with
  that exclusion and zero runtime; frozen analysis job `871192` is
  `afterok:871191`.
- Frozen artifacts: training runner and submission SHA-256 values are
  `b9d3e7b44673f242afe9226d8879edbed536785b2c02ce33691fbd0f7e2a3c94`
  and `c250cc4c0de396ff99c524099e11f52945661399e3ada9e1950aba23fc534fa5`;
  analysis runner and submission values are
  `4747f5cf4f9d34d737fb69ab907a8976f872f2f4f456f9f254c161675dbf7dc4`
  and `32d627a255ac1e840bbfb6d86a7cc3847252b547d691ad34987fea9216d8bcb6`.
  Outside-allocation preflights failed closed with status 2 and created no run
  or result artifact.
- Superseded requests: jobs `871187`/`871188` and `871189`/`871190` were
  canceled with zero runtime after their predecessor dependency had already
  become terminal and Slurm therefore removed the satisfied edge. They created
  no artifact and are never eligible. The only C5 training trajectory now
  eligible to start is node-excluding job `871191`.
- Interpretation: excluding a demonstrably infeasible physical node is an
  operational completion safeguard, not a scientific intervention. The GPU
  class, driver requirement, resource shape, verifier, timeout, sampling,
  optimizer, and model condition remain unchanged; no partial scientific
  outcome is selected or pooled.

### D-087 - Admit the finalized C1 pass@128 source and correct its release gate

- Date: 2026-09-01
- Finalized source: C1 retry-9 job `868001` completed all 117 batches and
  finalized at 13:14 EDT with the registered upstream post-completion sentinel.
  Metrics SHA-256 is
  `fcdd5a6dcb76c8ab7735bc8b4c445acf349e7a9805c67a0eb9fc369ee35c26b9`.
  It records 59,776 registered proposals, 59,904 physical proposals, 128
  excluded padding proposals, and 29,172 registered correct proofs. MiniF2F has
  11,101 correct proofs, 2,979 correct modes, and 121/244 theorems solved at
  128; registered validation has 18,071 correct proofs, 5,489 modes, and
  154/223 solved at 128. This is one eligible source, not a C0/C1/C3 result.
- Release-gate observation: the first release watcher correctly refused to
  cancel the retained workbench because it asserted that failure classes cover
  every physical proof-log row. Finalized metrics show the intended accounting:
  failure classes sum to the 59,776 registered proposals, while the proof log
  contains all 59,904 physical rows and `excluded_padding_proposals` exactly
  reconciles the 128-row difference. Treating padding as a registered failure
  class would contradict its explicit exclusion.
- Correction: change only the watcher assertion to require failure-class
  coverage of `registered_proposals`; retain independent checks that the proof
  log has `physical_proposals` rows, the physical/registered difference equals
  excluded padding, all hashes match, the sentinel is present, and metadata
  records completion. Corrected watcher SHA-256 is
  `98398715b991f8c29b7b3aad082c0f3500e80ca1570e0d758b894d6b5de07f1d`.
- Evidence and decision: the restarted watcher passed every guard, normalized
  no scientific artifact, and released finalized job `868001`. Keep the C1
  source immutable and wait for eligible C0 and C3 finalization before the
  frozen joint analysis publishes any comparative result.

### D-088 - Admit the node-excluding C5 allocation through five batches

- Date: 2026-09-01
- Allocation evidence: job `871191` started at 13:15:02 on `trig0031` with
  authoritative `ExcNodeList=trig0033`. Slurm supplied the exact complete-node
  request: four H100 80GB GPUs, 96 CPUs, 770,000 MiB, and 24 hours. Sparse
  verifier staging used 4,555,536 KiB and left 546 GiB free; the run-local
  runner, inputs, intervention, execution snapshot, and hardware record match
  the frozen registration. Analysis job `871192` remains `afterok:871191` with
  zero runtime.
- Mechanism evidence: five optimizer updates account for all 1,856 retained
  and optimized proofs with zero residual: 113 blocked correct, 1,064
  alternative correct, and 679 incorrect. Weighted mean advantages are
  -0.649184, +0.614962, and -0.855614; every nonempty category in every update
  has the registered sign and every blocked proof was reward-rejected. No OOM,
  worker crash, traceback, or fatal signature exists.
- Runtime evidence: the first five timed steps cost 840.692 seconds, versus
  893.026 in excluded retry 1, 608.530 in excluded retry 2, and 515.047 in the
  completed C3 schedule. One 355.882-second verifier tail at step 4 accounts
  for most of the excess. The first three steps otherwise cost 358.866 seconds,
  close to retry 2's 335.140-second prefix.
- Decision: continue job `871191` unchanged to an exact step-20 gate. Prior C5
  attempts established that a five-step prefix containing one timeout cluster
  is not predictive of the longer schedule ratio; stopping now guarantees no
  eligible result. Preserve every scientific and operational setting and
  evaluate exact mechanism accounting, tail distribution, and runtime
  feasibility after 20 completed steps. No partial scientific result is
  admitted.

### D-089 - Allocate the unchanged matched control through its authorized account

- Date: 2026-09-01
- Motivation: the matched control is the discriminating test of whether C3's
  observed diversity gain is caused by hard exclusion rather than its earlier
  optimizer history. Pending job `869225` was delayed solely by its scheduler
  association: the user's effective fair share was about 0.056 under
  `def-zhijing` versus 0.205 under the already authorized `rrg-zhijing`
  account.
- Decision: change only job `869225`'s billing account in place to
  `rrg-zhijing`. Preserve the job ID, immutable runner, pristine run directory,
  base actor/reference, seed, train/validation/archive inputs, disabled
  blocking, optimizer, data order, 32 proposals, 32 Lean workers, complete
  four-H100 shape, resume refusal, and 24-hour limit. Submit no duplicate.
- Evidence: scheduler priority rose from about 279,691 to 1,026,466 and Slurm
  allocated the same job on `trig0044` at 13:32:43 EDT. The submission and
  immutable runner SHA-256 values remain
  `0868ca140ca11adff7da3e19ed5cdde3b578268e5eb10f7fe5c016183cb4073a`
  and `2120c329c85ffa12bc0b43a50dfc9bc8069771b90c2e3631e0221e256dd06430`.
  The account change is scheduling-only and cannot alter the scientific
  comparison. No matched-control claim exists until all 604 steps finalize and
  the frozen training and held-out analyses validate.

### D-090 - Continue C5 after the node-excluding step-20 gate

- Date: 2026-09-01
- Mechanism evidence: 20 optimizer updates account for all 7,840 retained and
  optimized proofs with zero residual: 443 blocked correct, 4,826 alternative
  correct, and 2,571 incorrect. Weighted mean advantages are -0.618396,
  +0.558346, and -0.941512; every nonempty category in every update has the
  registered sign and every summary names `reject_reward`. Step telemetry
  records exactly 443 physical blocked-correct proofs and 443 reward
  rejections, with no all-blocked-prompt residual.
- Runtime evidence: current timed-step cost through step 20 is 2,664.161
  seconds, compared with 2,227.051 for C3, 2,629.102 for the excluded primary,
  3,208.902 for excluded retry 1, and 2,778.915 for excluded retry 2. Thus the
  new node is only 35.059 seconds behind the primary and is already faster than
  both long-node retries at the same positions. Its last ten steps average
  120.786 seconds; the single step-4 timeout remains the 355.882-second
  maximum.
- Projection: adding the measured primary-prefix excess to the frozen
  23.38-hour schedule gives 23.39 hours and about 37 minutes of margin. A
  deliberately conservative alternative uses the current/C3 prefix ratio of
  1.196273, C3's exact 68,896.488-second remaining schedule, and the later
  48:22 allocation observation rather than the earlier step-completion time;
  it projects 23.70 hours and about 18 minutes of margin. Uniform all-step and
  last-ten projections are shorter. Peak use is 181,426,284 KiB (173.02 GiB),
  with no OOM, worker kill, traceback, or fatal event.
- Decision: continue eligible job `871191` unchanged to an exact step-40 gate.
  Both schedule-matched and tail-sensitive estimates retain positive margin,
  the mechanism is exact, and the early verifier tail did not recur through
  step 20. Preserve every frozen scientific and operational setting. This is
  not a C5 performance result; admission still requires all 604 steps,
  finalization, validation, and the frozen D-054 analysis.

### D-091 - Continue the matched control under a tail-sensitive step-20 gate

- Date: 2026-09-01
- Scientific replay evidence: the first batch of eligible control job `869225`
  matches excluded primary `868049` on all 40 recorded non-timing fields,
  including 416 accepted, 96 rejected, 187 verifier errors, 437 cumulative
  unique proofs, and zero blocked proofs. After the first optimizer update the
  matched seeded executions may diverge numerically, as already qualified for
  GPU restarts; eligibility does not require bitwise identity thereafter.
- Mechanism and resource evidence: through step 20, telemetry records 7,488
  accepted and trained proofs, 2,752 rejected proofs, zero blocked proofs, and
  zero skipped all-blocked prompts. The resolved configuration has hard
  blocking disabled and validates all 604 planned steps from the pristine base
  actor with resume disabled. Peak use is 183,188,468 KiB (174.70 GiB), and no
  OOM, worker kill, traceback, or fatal event exists.
- Runtime evidence: the first 20 timed steps cost 2,804.772 seconds versus
  2,538.432 in excluded primary `868049` and 2,227.051 in the completed C3
  schedule. One 402.726-second Lean timeout tail dominates the difference;
  current step-20 mean is 140.239 seconds and the last-ten mean is 154.236.
  Adding the 266.340-second excess over the excluded primary to D-067's frozen
  23.36-hour control projection gives 23.43 hours and about 34 minutes of
  24-hour margin. Extrapolating the live 20-step mean with the conservatively
  observed 51:38 allocation prefix gives 23.61 hours and about 23 minutes.
  Scaling C3's exact remaining schedule by the volatile current/C3 ratio of
  1.259411 instead gives 24.96 hours because it repeats the single early tail
  throughout the run.
- Decision: continue unchanged to an exact step-40 runtime gate. Two estimators
  tied to the matched control trajectory remain inside the allocation, while
  the conflicting C3-ratio estimate is driven by one known early timeout.
  Repeat all estimators at the longer prefix without changing the account,
  node, model, verifier, timeout, worker count, optimizer, data order, or
  checkpoint policy. This is a runtime/replay gate, not a control result.

### D-092 - Admit the finalized C3 pass@128 source

- Date: 2026-09-01
- Finalized source: eligible 16-worker C3 retry-3 completed all 117 batches and
  finalized with the registered upstream post-completion sentinel. Metrics
  SHA-256 is
  `39bbdd944a20f8e01abe0a532cd880e245e28da373588e98ed726ded26724dd1`;
  proof-log, mode-manifest, and hardware SHA-256 values are
  `8c00295eaccbcd50f7da36caf0fb000173664bdb7e906e5050b787e3523f08c7`,
  `850776ee373362539500a06bfa88a75212ad7c90c7a818de575fd359a5f2798f`,
  and `6e1ef9369007ce0665806f8a277e3a597ee60244d25e406ce834c5e0b6ef5447`.
- Accounting: the source contains 59,776 registered proposals, 59,904 physical
  rows, 128 excluded padding rows, and 27,997 correct registered proofs;
  failure classes cover every registered proposal and the proof log covers
  every physical row. MiniF2F has 10,551 correct proofs, 3,915 correct modes,
  and 123/244 theorems solved at 128. Registered validation has 17,446 correct
  proofs, 6,529 modes, and 154/223 solved.
- Descriptive depth signal: relative to the already admitted C1 source, C3 has
  10,444 versus 8,468 total correct tactic modes (+23.3%), 27,997 versus 29,172
  correct proofs (-4.0%), and 277 versus 275 solved theorem/split pairs. This
  is consistent with deeper-sampling diversity separation, but it is not yet
  the registered comparison because equal-correct rarefaction, concentration,
  C0 recovery, and paired uncertainty remain uncomputed.
- Decision: the corrected source guard validated hashes, sentinel, metadata,
  proposal accounting, theorem splits, proof rows, and mode manifest, then
  released retained workbench job `868228`. Keep the source immutable and
  publish no comparative result until C0 retry-4 finalizes and the frozen joint
  analysis succeeds.

### D-093 - Publish the registered deep-sampling result

- Date: 2026-09-01
- Final source: eligible 16-worker C0 retry-4 completed all 117 batches with
  the upstream sentinel and metrics SHA-256
  `300a466dc8307f4d45ddf51cc3b21265213d7cad6aa3340802de1d5515969471`.
  It contains 59,776 registered and 59,904 physical proposals, 25,310 correct
  proofs, 11,477 correct tactic modes, and 276 solved theorem/split pairs. Its
  proof-log, mode-manifest, and hardware hashes validated, and the source guard
  released job `870055`.
- Frozen publication: the immutable pass@128 runner consumed the three
  finalized 16-worker sources and atomically published
  `results/registered_c0_c1_c3_seed42_pass128.json` and
  `results/registered_c0_c1_c3_seed42_pass128_accumulation.json` with SHA-256
  values `8fc154e23b5380230733f8422923b344f67bbe43d058ea43cf30f8ab12885855`
  and `a0943606a80b0c8e6ec01b29191d36b26c70def3b88d1d495c5efaa2be9772f5`.
  An independent re-execution from exact analysis snapshot `8dc7563` reproduced
  both JSON objects exactly after removing only their creation timestamps.
  All 54 focused project tests pass with the expected one verifier parse-failure
  diagnostic.
- Primary depth result: C3 has 10,444 correct ordered-head modes versus 8,468
  for C1 (+23.3%) and 11,477 for C0. C3 produces 27,997 correct proofs versus
  C1's 29,172 (-4.0%) but solves 277 theorem/split pairs versus 275 for C1 and
  276 for C0. MiniF2F pass@128 is 50.41% for C3, 49.59% for C1, and 50.41%
  for C0; registered-valid pass@128 is 69.06%, 69.06%, and 68.61%.
- Correct-count control: on 250 common theorems with at least 16 correct draws,
  expected tactic modes are 10.1773 for C3 and 8.9486 for C1, a paired mean
  gain of 1.2287 or 13.7% (`p = 1.7941e-29`). The relative C3 gain rises from
  9.7% at eight correct draws to 17.1% at 32 and 20.4% at 64, so the observed
  tail advantage has not saturated within the registered depth range.
- Distributional mechanism: at the full sample, C3 adds 4.2313 tactic modes
  per theorem (`p = 4.2076e-32`), adds 4.7572 Simpson effective modes
  (`p = 4.8090e-30`), and reduces mean top-mode share by 0.0643
  (`p = 8.5407e-22`) relative to C1. C3 is higher on 224 theorems, C1 on 43,
  with 200 ties. Exact normalized proofs also increase from 21,505 to 25,421
  (`p = 7.2185e-41`).
- Base-mode recovery and boundary: among modes absent from C1, C3 recovers
  117/165 (70.9%) of C0 modes observed at least four times and 23/28 (82.1%)
  observed at least eight times. The C3-over-C1 direction is positive at every
  frozen representation from first tactic head through exact proof. C3 still
  remains below C0 mode coverage; hard exclusion mitigates but does not erase
  collapse. All claims concern deterministic syntactic proof summaries, not
  semantic mathematical strategies.
- Decision consequence: the registered depth question is answered; do not run
  a larger repeat merely to increase significance. Complete the already active
  matched causal control and C5 reward-rejection experiment, then let those
  discriminating outcomes determine any next experiment.

### D-094 - Continue C5 after the node-excluding step-40 gate

- Date: 2026-09-01
- Mechanism evidence: 40 optimizer updates account for all 15,008 retained and
  optimized proofs with zero residual: 801 blocked correct, 9,474 alternative
  correct, and 4,733 incorrect. Weighted mean advantages are -0.691218,
  +0.534199, and -0.952321; every nonempty category has the registered sign and
  every summary names `reject_reward`. Step telemetry records exactly 801
  physical blocked proofs and 801 reward rejections, with no all-blocked-prompt
  residual.
- Runtime evidence: the first 40 timed steps cost 5,636.892 seconds versus
  4,768.814 in C3, 5,387.128 in the excluded primary, 6,335.553 in excluded
  retry 1, and 5,771.667 in excluded retry 2. The current/C3 ratio improves
  from 1.196273 at step 20 to 1.182032 at step 40. Last-20 mean is 148.637
  seconds and the maximum is a 395.715-second Lean tail.
- Projection: adding the 249.764-second primary-prefix excess to the frozen
  23.38-hour schedule projects 23.45 hours and 33 minutes of margin. Applying
  the current/C3 ratio to C3's exact 66,354.725-second remaining schedule and
  conservatively using the later 1:40:08 allocation observation also projects
  23.46 hours and 33 minutes. Uniform live-prefix extrapolation is 23.75 hours,
  leaving 15 minutes. Peak use is 189,061,124 KiB (180.30 GiB), with no OOM,
  worker kill, traceback, or fatal event.
- Decision: continue eligible job `871191` unchanged to the exact step-80
  runtime gate. All three estimators are inside the hard limit, mechanism
  accounting is exact, and the new physical node is faster than both excluded
  long-node retries at the same prefix. Preserve every scientific and
  operational setting; no C5 performance claim exists before finalization and
  frozen analysis.

### D-095 - Continue the matched control to a predeclared step-80 stop gate

- Date: 2026-09-01
- Scientific and resource evidence: through step 40 the eligible matched
  control records 14,304 accepted and trained proofs, 6,176 rejected proofs,
  zero blocked proofs, and zero skipped all-blocked prompts. The resolved
  configuration remains the pristine base restart with blocking disabled and
  resume refused. Peak use is 184,089,464 KiB (175.56 GiB), with no OOM,
  worker kill, traceback, or fatal event.
- Runtime evidence: 40 timed steps cost 6,140.924 seconds versus 5,301.079 in
  excluded primary `868049` and 4,768.814 in C3. The current prefix contains
  five steps above 250 seconds (17, 23, 25, 28, and 33), versus three in the
  excluded primary (18, 25, and 40). At positions where neither control has a
  timeout tail, current mean is 122.168 seconds versus 112.772 in the excluded
  primary. Thus stochastic verifier-tail placement explains most, but not all,
  of the 839.845-second excess.
- Projection disagreement: adding the measured excess to D-067's frozen
  23.36-hour control schedule projects 23.59 hours and 24 minutes of margin.
  Uniform live-prefix extrapolation projects 25.84 hours, while scaling C3's
  exact 66,354.725-second remainder by the current/C3 ratio of 1.287726 and
  including the observed allocation prefix projects 25.52 hours. The latter
  two spread the unusually dense early timeout pattern over the future; the
  former assumes no persistent node slowdown.
- Decision: continue job `869225` unchanged to exactly step 80. At that gate,
  use the cumulative current/C3 ratio applied to C3's exact remaining schedule
  as the operational stop rule: if it still projects beyond the hard 24-hour
  limit, permanently exclude the partial and launch a pristine replacement on
  a different node. Do not inspect or use partial diversity outcomes in that
  choice. Preserve every model, data, verifier, timeout, worker, optimizer,
  seed, proposal, and checkpoint setting. This is a runtime-only decision.

### D-096 - Replace C5 retry 3 at the exact step-80 runtime gate

- Date: 2026-09-01
- Mechanism evidence: the prefix through the exact step-80 metric line contains
  74 optimizer updates accounting for all 27,424 retained and optimized proofs
  with zero residual: 1,623 blocked correct, 17,413 alternative correct, and
  8,388 incorrect. Weighted mean advantages are -0.750267, +0.523674, and
  -0.941946; every nonempty per-update category has the registered sign and
  every summary names `reject_reward`. Step telemetry records 1,623 physical
  blocked proofs and exactly 1,623 reward rejections. Peak use is 183,436,064
  KiB, with no OOM, worker kill, traceback, or fatal event.
- Runtime evidence: retry 3's first 80 timed steps cost 12,135.690 seconds
  versus 9,995.476 for the same seeded C3 positions, a cumulative ratio of
  1.214118. Applying that ratio to C3's exact 61,128.063-second remaining
  schedule and adding the conservatively later 12,373-second allocation
  observation projects 24.0527 hours, 3.16 minutes beyond the hard 24-hour
  maximum. The observation includes seconds after step 80 flushed; subtracting
  that small delay does not recover the more than two-minute deficit. Uniform
  extrapolation is still slower at 25.52 hours.
- Decision: permanently exclude retry-3 job `871191` on the registered
  runtime-only gate and cancel zero-runtime dependent analysis `871192`.
  Retry 3 ended after 3:28:47 with exactly 80 visible completed steps and no
  complete checkpoint, finalized metrics, or scientific result. Never resume,
  pool, compare, or select its partial samples.
- Recovery: stage a pristine retry-4 directory with byte-identical train,
  validation, and archive inputs, the frozen base actor/reference, seed, data
  order, optimizer, 32 proposals, 32 Lean workers, 300-second timeout,
  `reject_reward`, and resume disabled. Exclude only the two physical nodes
  that independently failed pre-result step-80 feasibility gates (`trig0031`
  and `trig0033`). Training job `871725` is pending; frozen analysis job
  `871726` is bound by `afterok:871725`. Training runner, submission, analysis
  runner, and analysis submission SHA-256 values are respectively
  `042ad98684dd1e9e179ea479d1b6a998763a73dbbffcf0ab18c58a7e1f65d9e2`,
  `76a661c79fc3c2e78e98a30f2ba92817454c03d2d95df133a98f427c96bab199`,
  `ea05ee6389bb569a34600af7a95c669ed3460a3115eea1117328a496ea229f79`,
  and `fd1a53426226255be1dbdbb1c9b0e07654a6d0b4164fadc75a00fbcd59756453`.
  This is an operational replacement before any C5 performance result and
  changes no scientific setting.

### D-097 - Replace the matched control at its exact step-80 runtime gate

- Date: 2026-09-01
- Runtime evidence: retry 1 completed the predeclared exact step-80 gate with
  12,441.829 timed seconds versus 9,995.476 for the same seeded C3 positions,
  a cumulative ratio of 1.244746. Scaling C3's exact 61,128.063-second
  remaining schedule by that ratio gives 76,088.913 seconds. Adding the
  conservatively later 12,712-second allocation observation at the first
  visible step-80 watcher event projects 24.6669 hours, about 40.0 minutes
  beyond the hard 24-hour maximum. Even adding only the timed prefix projects
  24.5919 hours.
- Integrity evidence: the prefix contains exactly 40,960 physical proposals,
  zero blocks, and zero skipped all-blocked prompts under the frozen pristine
  no-blocking configuration. No OOM, worker kill, traceback, or fatal event
  occurred. This is a runtime-only exclusion; partial outcomes did not enter
  the stop decision and cannot serve as the registered full control.
- Decision: permanently exclude retry-1 job `869225` on the D-095 rule and
  never resume or pool its partial trajectory. Stage a pristine retry-2 with
  byte-identical train and validation inputs, frozen base actor/reference,
  data order, seed, optimizer, 32 proposals, 32 Lean workers, timeout, and
  resume disabled. Exclude only runtime-infeasible node `trig0044`.
- Recovery: training job `871853` is submitted and frozen training-analysis
  job `871854` is dependency-bound by `afterok:871853`. Training runner,
  submission, analysis runner, and analysis submission SHA-256 values are
  respectively
  `a18ce509c20b69d03146b8fddcb8ad1bc147f4ec4b7e5d387e2f80819446fd8c`,
  `b097fdcc0d8f57401daa776279ed8a0a0e11d571cc58059f92c46249706f0b51`,
  `2e69724055134fd92f932e01e2aac92e5be44d0d77c4332256bf48b1e6084bd5`,
  and `c2e67ab314f602b01c8d049f207d85f929b576f52f9864764cbbc19971d710d9`.
  This replacement changes no scientific setting.
- Scheduler and evaluation routing: move pending job `871853` in place from
  `def-zhijing` to the already authorized `rrg-zhijing` account, raising its
  scheduler priority without changing its ID, runner, node exclusion, or any
  experimental setting. Bind fresh 16-worker pass@128 evaluation job `871859`
  by `afterok:871853`, using the same frozen 59,776-proposal panel as the
  eligible C0/C1/C3 sources. Evaluation runner and submission SHA-256 values
  are `d166f33419e962bbde1dc3bb083bdd06dd12bedbb7b1522bb96a3d47227312ff`
  and `2ac008943fe9f88b177657c32fb92664ec315330acff9fcc35c877680465c4af`.

### D-098 - Admit C5 retry 4 startup and continue to step 20

- Date: 2026-09-01
- Startup integrity: job `871725` allocated `trig0058` at 16:56:02 EDT with
  exactly four H100 GPUs, 96 CPUs, 770,000 MiB, and scheduler exclusions
  `trig0031,trig0033`. Frozen runner and input hashes match registration. The
  resolved configuration validates `reject_reward`, blocking enabled, control
  false, threshold 0.5, minimum verified count 4, 32 proposals, 32 Lean
  workers, seed 42, 604 steps, the pristine base actor/reference, and resume
  disabled. Its first optimizer step matches eligible retry 3 on all 47
  recorded non-timing fields.
- Mechanism evidence: through step 5, all 1,856 optimized proofs reconcile
  with zero residual: 119 blocked correct, 1,043 alternative correct, and 694
  incorrect. Their weighted mean advantages are -0.611737, +0.624662, and
  -0.833898. Every nonempty category has the registered sign, all five
  summaries name `reject_reward`, and all 119 physical blocks were
  reward-rejected.
- Health and early performance: the first five timed steps cost 703.308
  seconds versus 515.047 for C3 and 840.692 for excluded C5 retry 3. Peak used
  memory is 182,364,424 KiB with no OOM, worker kill, traceback, or fatal
  event. Correct proofs are 1,322 versus C3's 1,324; raw unique proofs are
  2,165 versus 2,180. These five-step outcomes are diagnostic only.
- Decision: continue the unchanged eligible run to the exact step-20 gate.
  Five-step runtime ratios were not predictive in prior attempts, so do not
  select or stop on this prefix. No C5 scientific result exists before full
  finalization and frozen tactic-level analysis.

### D-099 - Admit matched-control retry 2 through first-batch replay

- Date: 2026-09-01
- Allocation and integrity: pending job `871853` moved in place to the
  authorized `rrg-zhijing` account and immediately allocated eligible node
  `trig0036`, with exactly four H100 GPUs, 96 CPUs, 770,000 MiB, a 24-hour
  limit, and authoritative exclusion of `trig0044`. Frozen runner and input
  hashes match; resolved configuration has blocking disabled, no archive, 32
  proposals, 32 Lean workers, seed 42, 604 steps, the pristine base
  actor/reference, and resume disabled.
- Replay evidence: the first optimizer step matches excluded original primary
  `868049` on all 46 recorded non-timing fields: 416 accepted and trained, 96
  rejected, 187 verifier errors, 437 cumulative unique proofs, zero blocked,
  and zero skipped prompts. The run-local operational runner SHA-256 is exactly
  `a18ce509c20b69d03146b8fddcb8ad1bc147f4ec4b7e5d387e2f80819446fd8c`.
- Runtime and health: step 1 costs 152.397 seconds versus 146.484 in retry 1
  and 138.232 in the primary. Peak observed use is 185,289,576 KiB with no
  OOM, worker kill, traceback, or fatal event.
- Decision: admit retry 2 unchanged to the exact step-20 runtime gate. Preserve
  every scientific and operational setting, keep partial diversity sealed,
  and use runtime/replay evidence only before finalization. Frozen training
  analysis `871854` and pass@128 evaluation `871859` remain dependency-bound;
  no causal-control result exists yet.

### D-100 - Confirm matched-control retry 2 through step 5

- Date: 2026-09-01
- Startup integrity: job `871853` allocated `trig0036` at 17:13:18 EDT with
  exactly four H100 GPUs, 96 CPUs, 770,000 MiB, and scheduler exclusion
  `trig0044`. Frozen runner and input hashes match registration. The resolved
  configuration validates blocking disabled, no archive, 32 proposals, 32
  Lean workers, seed 42, 604 steps, the pristine base actor/reference, and
  resume disabled.
- Accounting and health: through step 5, 2,560 physical proposals contain
  1,301 correct proofs and 2,188 cumulative raw unique proofs. All 1,728
  retained samples were trained, with zero blocks and zero skipped all-blocked
  prompts. The first five timed steps cost 667.525 seconds versus 515.047 for
  C3 and 632.624 for excluded control retry 1. Peak used memory is 185,417,796
  KiB with no OOM, worker kill, traceback, or fatal event.
- Early matched panel: at the same five batches, C5 retry 4 has 1,322 correct
  proofs and 2,165 raw unique proofs versus control's 1,301 and 2,188. Thus
  the small raw-uniqueness direction seen in the excluded step-80 control
  prefix is not stable at this depth. These prefix outcomes are diagnostic
  only and do not alter either run.
- Decision: continue the unchanged eligible control to the exact step-20 gate.
  Do not select or stop on the five-step outcome. No causal full-run result
  exists before finalization and frozen training/held-out analysis.

### D-101 - Continue C5 retry 4 under conflicting step-20 projections

- Date: 2026-09-01
- Mechanism evidence: 19 optimizer updates account for all 7,712 retained and
  optimized proofs with zero residual: 399 blocked correct, 4,948 alternative
  correct, and 2,365 incorrect. Weighted mean advantages are -0.671200,
  +0.536702, and -1.009638; every nonempty category has the registered sign
  and every summary names `reject_reward`. All 420 physical blocked proofs
  were reward-rejected. One all-blocked prompt containing 21 proofs was
  correctly omitted from optimization, exactly explaining the difference
  between physical and optimized blocked counts.
- Runtime evidence: the first 20 timed steps cost 2,794.836 seconds versus
  2,629.102 in the excluded primary, 2,778.915 in retry 2, 2,664.161 in retry
  3, 3,208.902 in retry 1, and 2,227.051 in C3. Only step 9 reaches a timeout
  tail at 337.061 seconds. Peak use is 184,283,376 KiB with no OOM, worker
  kill, traceback, or fatal event.
- Projection disagreement: adding the 165.734-second primary-prefix excess to
  the frozen 23.38-hour schedule projects about 23.43 hours; uniform live-prefix
  extrapolation with the observed allocation prefix projects 23.52 hours and
  29 minutes of margin. In contrast, applying the volatile 1.254949 current/C3
  prefix ratio to C3's exact remaining schedule projects 24.87 hours. This is
  the same early-ratio conflict seen in retry 2, whose ratio improved from
  1.247800 at step 20 to 1.210294 at step 40 and 1.126293 at step 66.
- Decision: continue eligible job `871725` unchanged to the exact step-40 gate.
  Two estimators based on the live/primary trajectory remain inside the hard
  limit, mechanism accounting is exact, and prior evidence shows the early C3
  ratio is not stable. Repeat all estimators at 40 without changing any
  scientific or operational setting. No C5 performance result exists yet.

### D-102 - Replace matched-control retry 2 at the step-20 runtime gate

- Date: 2026-09-01
- Integrity evidence: through step 20, the pristine no-blocking control has
  10,240 physical proposals, all 7,584 retained samples trained, zero blocks,
  and zero skipped all-blocked prompts. Resolved configuration and first-step
  replay remain exact; peak use is 185,417,796 KiB with no OOM, worker kill,
  traceback, or fatal event.
- Runtime evidence: the first 20 timed steps cost 3,409.699 seconds versus
  2,538.432 in the excluded primary, 2,804.772 in retry 1, and 2,227.051 in
  C3. Retry 2 contains three verifier tails above 250 seconds (411.176,
  379.651, and 399.533 seconds), while each comparator contains one. Adding
  the 871.267-second primary-prefix excess to the frozen 23.36-hour schedule
  projects about 23.60 hours and 24 minutes of margin. Uniform timed-prefix
  extrapolation projects 28.68 hours and the current/C3-ratio projection is
  30.32 hours.
- Persistent-slowdown evidence: after excluding tail positions from both runs,
  the current node remains 15.463 seconds slower per step than the primary
  across 16 paired positions (130.670 versus 115.207 seconds). It is also
  4.266 seconds slower than retry 1 across 16 paired non-tail positions. Thus
  the direct-prefix estimate's remaining 24-minute margin would be erased if
  the observed non-tail slowdown persisted; two independent live projections
  are already 4.7--6.3 hours outside the hard limit.
- Decision: permanently exclude job `871853` on this runtime-only evidence and
  never resume, pool, or inspect its partial diversity. The exact decision used
  the step-20 prefix; step 21 completed while the pristine replacement package
  was being validated but is likewise ineligible. Cancel zero-runtime analysis
  `871854` and evaluation `871859`.
- Recovery: submit pristine retry-3 training job `872222`, excluding only the
  two nodes rejected by pre-result gates (`trig0036`, `trig0044`). Frozen
  training analysis `872223` and 16-worker pass@128 evaluation `872224` are
  bound by `afterok:872222`. Training runner, submission, analysis runner,
  analysis submission, evaluation runner, and evaluation submission SHA-256
  values are respectively
  `78078aa9db8a5625982e765b9bb89b23c117bfc3b99a273ca06319f638944274`,
  `ea4b1fb05b8648989e61ae47b6ea61c71a43dd7688d2eb3b3e764206c6d86606`,
  `7c56a0bd266e0b1d3674192442f5962ba33bade3517d8a7b90be558e89e3b563`,
  `6de6975a539ce80d9c09f4cde7695886f15871ec41094a0e03e5cb7058b850e2`,
  `08d4ddbe1c1125b4549fdd9313046d2027c833f7b858b2a27a4a2317cfe72787`,
  and `8618cfa19d5b41b588a24be252f2ccd57b9be623f0e2449256ba012ef0d73029`.
  Every scientific setting remains unchanged.

### D-103 - Admit matched-control retry 3 startup and continue to step 20

- Date: 2026-09-01
- Startup integrity: job `872222` allocated eligible `trig0038` at 18:26:18
  EDT with four H100 GPUs, 96 CPUs, 770,000 MiB, and exact scheduler
  exclusions `trig0036,trig0044`. Frozen runner and input hashes match. The
  resolved configuration validates blocking disabled, no archive, 32
  proposals, 32 Lean workers, seed 42, 604 steps, the pristine base
  actor/reference, and resume disabled.
- Accounting and health: through step 5, 2,560 physical proposals contain
  1,328 correct proofs and 2,192 cumulative raw unique proofs. All 1,792
  retained samples were trained, with zero blocks and zero skipped all-blocked
  prompts. The first five timed steps cost 670.766 seconds versus 592.690 in
  the excluded primary and 515.047 in C3. Peak use is 184,825,548 KiB with no
  fatal signature.
- Decision: continue unchanged to the exact step-20 runtime gate. Five-step
  timing is diagnostic only; at step 20, audit timeout-tail placement and
  paired non-tail slowdown before deciding feasibility. No partial scientific
  outcome enters that decision.

### D-104 - Replace C5 retry 4 after the exact step-40 gate

- Date: 2026-09-01
- Mechanism evidence: through step 40, 38 optimizer updates account for all
  14,752 retained and optimized proofs with zero residual: 747 blocked correct,
  9,386 alternative correct, and 4,619 incorrect. Their weighted mean
  advantages are -0.715487, +0.537984, and -0.977496, respectively, with the
  registered signs and `reject_reward` intervention. Physical telemetry records
  768 blocks and 768 reward rejections. The 21-proof physical/update difference
  is exactly one all-blocked prompt that was correctly omitted from optimization.
- Runtime evidence: the first 40 timed steps cost 6,239.379 seconds versus
  5,387.128 in the excluded primary, 6,335.553 in retry 1, 5,771.667 in retry
  2, 5,636.892 in retry 3, and 4,768.814 in C3. Five current verifier tails
  exceed 250 seconds, at steps 9, 23, 25, 28, and 38. Across the 35 positions
  where neither retry 4 nor the primary has a timeout tail, retry 4 is 4.426
  seconds per step faster (125.462 versus 129.888), so the prefix excess is
  tail clustering rather than persistent node slowdown.
- Projection: adding the 852.251-second primary-prefix excess to the frozen
  23.38-hour schedule gives about 23.62 hours and 23 minutes of margin. Uniform
  live-prefix and exact-C3-ratio projections are outside at about 26.2 and
  25.9 hours. More importantly, retry 4 is already slower at step 40 than
  retries 2 and 3, whose more favorable prefixes nevertheless failed the
  predeclared exact step-80 feasibility gate. The same direct-prefix estimator
  was optimistic for both predecessors, so it is no longer credible as the
  sole positive estimate. Peak use is 185,936,628 KiB with no OOM, worker kill,
  traceback, or fatal event.
- Decision: permanently exclude job `871725` on this runtime-only evidence and
  cancel zero-runtime dependent analysis `871726`. Step 41 flushed while the
  replacement was staged but is likewise ineligible; never resume, pool, or
  inspect the excluded trajectory for performance.
- Recovery: submit pristine retry-5 job `872448`, excluding only the three
  nodes rejected by pre-result feasibility gates (`trig0031`, `trig0033`, and
  `trig0058`). Frozen analysis job `872449` is dependency-bound by
  `afterok:872448`. Training runner, submission, analysis runner, and analysis
  submission SHA-256 values are respectively
  `e7eed4008a00636cf9ec6c21501cc30c412cbe33c9cafc3f311ef1d27febd9bb`,
  `6fca0fd7361bc98869989412c4459f0a775d9fd58deb26186d520aa9b7e6e7d6`,
  `05cc5ecd1a0f4ae4d9d4fac0af271846272b6808f33a68249cd62adac9561023`,
  and `7871f1848ac7dd77e6d1a3937fd4d5fc2e3ff02ba9a6a66ab316b2c725463e9d`.
  Every scientific and operational setting is unchanged. Duplicate requests
  `872446` and `872447` were canceled at zero runtime during concurrent
  submission reconciliation and produced no artifacts.

### D-105 - Admit C5 retry 5 startup under the existing step-80 gate

- Date: 2026-09-02
- Integrity: job `872448` allocated eligible `trig0048` at 06:47:00 EDT with
  four H100 GPUs, 96 CPUs, 770,000 MiB, and exact exclusions
  `trig0031,trig0033,trig0058`. Frozen inputs, runner, commit, pristine base
  restart, `reject_reward`, 32 proposals, 32 Lean workers, 604 steps, and
  resume-disabled configuration all match registration. Its first optimizer
  step matches retry 4 on all 46 recorded non-timing fields.
- Mechanism and health: through step 5, all 1,856 retained proofs are optimized
  with zero residual: 103 blocked correct, 1,070 alternative correct, and 683
  incorrect. Weighted mean advantages are -0.752876, +0.616059, and -0.851591;
  all 103 physical blocks were reward-rejected. Timed cost is 700.028 seconds,
  peak memory remains healthy, and no fatal signature exists.
- Decision: admit the pristine retry unchanged under the already registered
  exact step-80 feasibility rule. This startup replay is mechanism/runtime
  evidence only, not a partial performance result.

### D-106 - Replace C5 retry 5 at the exact step-80 runtime gate

- Date: 2026-09-02
- Mechanism evidence: through exact step 80, 74 optimizer updates reconcile all
  27,904 optimized proofs with zero residual: 1,572 blocked correct, 17,984
  alternative correct, and 8,348 incorrect. Their weighted mean advantages are
  -0.767000, +0.519215, and -0.974106. All 1,572 physical blocks were
  reward-rejected, and no all-blocked prompt residual exists.
- Runtime evidence: 80 timed steps cost 12,500.609 seconds versus 9,995.476 in
  C3, a ratio of 1.250627. Applying that ratio to the complete exact C3 schedule
  projects 24.708 hours before adding allocation startup or finalization. The
  prefix is 364.919 seconds slower than retry 3, which already missed the hard
  limit by 3.16 minutes. Peak batch-step memory is 194,117,840 KiB with no OOM,
  worker kill, traceback, or fatal event.
- Decision: permanently exclude job `872448` on runtime evidence only. The
  overnight observer reconstructed the exact step-80 prefix; step 89 flushed
  before cancellation but is also ineligible. Cancel zero-runtime analysis
  `872449`; never resume, pool, or inspect the partial trajectory for C5
  performance.
- Recovery: pristine retry-6 training job `875430` excludes only the four
  nodes rejected by pre-result runtime gates (`trig0031`, `trig0033`,
  `trig0048`, `trig0058`). Frozen analysis `875431` is bound by
  `afterok:875430`. Training runner, submission, analysis runner, and analysis
  submission SHA-256 values are respectively
  `68e822957cdfdde1f8ba08ba38af1d075e3a8acd2976b2d4d28420211192dbaa`,
  `4b0ab18cb6a03893e19777273100dbde51d9e830d432025a6ace6362fd648349`,
  `d1bc1bebe9c0cb47c180b690285b1e629ffbc8a1e27b9607e2a0cfaa4d693507`,
  and `24817e2fa9f9389ecfae4b8795f14a1286137f248e745d70d6aa1664d787e4c7`.
  Every scientific and operational setting is unchanged.

### D-107 - Replace matched-control retry 3 on decisive long-prefix runtime evidence

- Date: 2026-09-02
- Integrity: through 387 completed steps, all 104,864 retained samples from
  198,144 physical proposals were trained, with zero blocks and zero skipped
  prompts. Frozen configuration and first-step replay remain valid. Peak batch
  memory is 609,313,396 KiB with no OOM, worker kill, traceback, or fatal event.
- Runtime evidence: the 387 timed steps cost 57,926.124 seconds versus
  48,017.425 through the identical C3 positions, a ratio of 1.206356. Scaling
  C3's exact 23,106.114-second remaining schedule by that ratio requires
  another 7.743 hours. At the decision observation the allocation had already
  used 16:16:26, projecting about 24.02 total hours before finalization. Across
  105 paired positions where neither retry 3 nor the excluded primary has a
  timeout tail, retry 3 remains 18.614 seconds per step slower.
- Decision: permanently exclude job `872222` on runtime evidence only and
  cancel zero-runtime training analysis `872223` and held-out evaluation
  `872224`. No final checkpoint or metrics exist; never resume, pool, or
  inspect its partial scientific outcomes.
- Recovery: pristine retry-4 job `875440` excludes only the three nodes rejected
  by pre-result control gates (`trig0036`, `trig0038`, `trig0044`). Frozen
  training analysis `875441` and 16-worker pass@128 evaluation `875442` are
  bound by `afterok:875440`. Training runner, submission, analysis runner,
  analysis submission, evaluation runner, and evaluation submission SHA-256
  values are respectively
  `9f5d7c5afe56a9f5bb1c364c75c4652b0fb9984e5827a799338394b2bd5328ea`,
  `58ebc158c95f8f388f0dd19cd21a14ae715a25c5627c56a3bf85034a65384a15`,
  `cac3094530682e210b0ac031c16f68129a4d6d31b881b8bb4d9c7cdbf1a9afdb`,
  `668394363c344e67e332ec042d0389f74a16ac0d7a990f484b30049594b6dd52`,
  `25b491a73b5f51ae90a89537ccdf2bdaa4554ad52f127d358589a4dda7d03435`,
  and `57dd2dfa3ccf9dbe4a90d877a6dff1e3e29f82dea8a9cc3e99c7b330d2a52be8`.
  Every scientific setting remains unchanged.

### D-108 - Admit C5 retry 6 after the first blocking-bearing update

- Date: 2026-09-02
- Integrity: job `875430` allocated eligible `trig0011` at 11:24:01 EDT with
  four H100 GPUs, 96 CPUs, 770,000 MiB, and exact exclusions
  `trig0031,trig0033,trig0048,trig0058`. The immutable runner hash, execution
  snapshot, pristine base actor/reference, frozen inputs and archive, 32
  proposals, 32 Lean workers, `reject_reward`, 604 steps, and resume-disabled
  configuration all match registration. Sparse verifier staging occupies
  4,555,536 KiB on disk-backed `/tmp`.
- Mechanism evidence: step 1 reproduces retry 5 on every recorded non-timing
  field. At step 2, all eight blocked Lean-correct proofs are reward-rejected
  and have mean advantage -0.520815; 227 alternative correct proofs have mean
  advantage +0.509245; 85 incorrect proofs retain mean advantage -1.310965.
  All 320 retained samples are trained, with zero accounting residual and no
  all-blocked prompt at this prefix.
- Runtime evidence and decision: steps 1 and 2 cost 142.750 and 113.357
  seconds. Peak observed node use is 172,572,028 KiB, with no OOM, worker kill,
  traceback, or fatal event. Admit the pristine retry unchanged under the
  existing exact step-80 feasibility rule. This is intervention and runtime
  evidence only; no partial C5 performance result is eligible.

### D-109 - Continue C5 retry 6 under the registered longer-prefix gate

- Date: 2026-09-02
- Mechanism evidence: through step 20, all 7,968 retained samples are trained.
  The 20 optimizer summaries reconcile exactly to 381 blocked correct, 5,051
  alternative correct, and 2,536 incorrect samples, with weighted mean
  advantages -0.710236, +0.541945, and -0.972699. All 411 physical blocked
  correct proofs are reward-rejected. The 30-proof difference between physical
  and optimized blocked counts is exactly one all-blocked prompt at step 18,
  which is correctly skipped.
- Runtime evidence: the first 20 timed steps cost 2,999.666 seconds, compared
  with 2,227.051 for C3 and 2,629.102 for the original C5 prefix. Uniform
  extrapolation projects 25.164 hours and the current/C3 exact-schedule ratio
  projects 26.611 hours. In contrast, adding the 370.564-second direct-prefix
  excess to the frozen 23.38-hour C5 schedule projects about 23.48 hours.
  Steps 7 and 15 are verifier-timeout tails at 380.046 and 390.153 seconds;
  earlier C5 retries show that early ratios move materially as tail positions
  accumulate.
- Decision: continue the unchanged eligible run under D-108's predeclared
  exact step-80 feasibility rule. The conflicting early estimators do not
  justify selecting or rejecting the trajectory at step 20. Peak node use is
  180,387,828 KiB with no OOM, worker kill, traceback, or fatal event. This is
  mechanism/runtime evidence only and no partial performance outcome is
  inspected or admitted.

### D-110 - Preserve the exact step-80 C5 feasibility gate after step 40

- Date: 2026-09-02
- Mechanism evidence: through step 40, all 15,136 retained samples are trained.
  The 40 optimizer summaries reconcile exactly to 782 blocked correct, 9,559
  alternative correct, and 4,795 incorrect samples, with weighted mean
  advantages -0.701395, +0.532042, and -0.946256. All 812 physical blocked
  correct proofs are reward-rejected. The 30-proof physical/optimizer
  difference remains exactly one all-blocked prompt, correctly skipped.
- Runtime evidence: the first 40 timed steps cost 5,883.359 seconds versus
  4,768.814 for C3 and 5,387.128 for the original C5 prefix. The exact-C3,
  uniform-prefix, last-20, and direct-original-prefix projections are 24.374,
  24.677, 24.223, and 23.518 hours, respectively. Four verifier tails above
  250 seconds occur at steps 7, 15, 25, and 38. This prefix is faster than
  retries 1 and 4 but slower than retries 2, 3, and 5, so it does not resolve
  the same tail-sensitive estimator conflict observed in prior attempts.
- Decision: continue job `875430` unchanged to the predeclared exact step-80
  gate. Peak observed node use remains 180,387,828 KiB, with no OOM, worker
  kill, traceback, or fatal event. No partial quality, correctness, or
  diversity outcome was inspected or admitted.

### D-111 - Replace C5 retry 6 at the exact step-80 runtime gate

- Date: 2026-09-02
- Mechanism evidence: through exact step 80, 77 optimizer updates reconcile all
  27,808 optimized proofs with zero residual: 1,599 blocked correct, 17,840
  alternative correct, and 8,369 incorrect. Their weighted mean advantages are
  -0.756769, +0.513240, and -0.949473. All 1,630 physical blocks were
  reward-rejected. The 31-proof physical/update difference is accounted for by
  two correctly skipped all-blocked prompts.
- Runtime evidence: 80 timed steps cost 12,184.507 seconds versus 9,995.476 in
  C3, a ratio of 1.219002. Applying that ratio to the complete exact C3
  schedule projects 24.083 training hours before allocation startup or
  finalization. The prefix is also 48.817 seconds slower than retry 3, which
  already missed the allocation ceiling. Peak observed use is 182,016,520 KiB
  with no OOM, worker kill, traceback, or fatal event.
- Decision: permanently exclude job `875430` on runtime evidence only and
  cancel zero-runtime analysis `875431`. Step 80 is the last eligible runtime
  observation; never resume, pool, or inspect this partial trajectory for C5
  performance.
- Recovery: pristine retry-7 excludes only the five nodes rejected by
  pre-result runtime gates (`trig0011`, `trig0031`, `trig0033`, `trig0048`,
  and `trig0058`). Training job `876746` is queued with frozen analysis job
  `876747` bound by `afterok:876746`. Frozen training runner, submission,
  analysis runner, and
  analysis submission SHA-256 values are respectively
  `317be131c461f698c29915856b0aa4e4556868678f8fc8de019e39a25362d990`,
  `a4969f279c9005c8a5d1cbd78814470445be03bf9c314774265bc8aae4d0564a`,
  `a499d1c33d8c6b5d123aba0c1cbfafc61a652ae2adcf2d0e6b947aacc268c418`,
  and `416c5653f6143b48de0d7170db79e362418144a7984c41173cdfecd0af0c1216`.
  Every scientific setting is unchanged; the runtime-only node exclusion is
  the sole operational change.

### D-112 - Pause the discriminating experiments before allocation

- Date: 2026-09-02
- Decision: at the user's explicit request to wrap up and include scheduler
  cancellations, cancel C5 retry 7 (`876746`), its dependent frozen analysis
  (`876747`), matched-control retry 4 (`875440`), its frozen training analysis
  (`875441`), and its held-out evaluation (`875442`). Stop the live scheduler
  watcher. Do not queue replacements during the pause.
- Evidence: Slurm records all five jobs as `CANCELLED` by user `3151331` at
  16:27:12 EDT with `00:00:00` elapsed, no node assignment, and no experiment
  artifacts. Thus the pause consumes no rollout budget and creates no partial
  scientific result.
- Resume boundary: preserve the frozen runners, pristine prepared inputs,
  runtime-only node exclusions, and preregistered analyses. A future restart
  requires an explicit new request and fresh scheduler job IDs; never treat
  these canceled IDs as active or completed evidence.

### D-113 - Resume with the registered soft-unlikeliness exploration comparator

- Date: 2026-09-09
- Motivation: the completed C3 result establishes broader syntactic proof
  coverage than GRPO-Default but has not been stress-tested against another
  explicit exploration intervention. The user explicitly requested the
  Rewarding-the-Unlikely comparison to test the novelty and nuances of the hard
  persistent mechanism. This is a discriminating mechanism experiment, not a
  significance-only repeat, and therefore ends the D-112 pause only for C2 and
  its frozen evaluation/analysis chain.
- Decision: run the already registered C2 `GRPO-Unlikeliness-2` condition from
  the exact pristine DeepSeek-Prover-V1.5-SFT actor/reference revision at seed
  42. Match C3's 9,655-theorem order, 308,960-proposal budget, two PPO epochs,
  KL coefficient 0.10, optimizer, prompts, response length, Lean verifier, and
  sampling configuration. Change the exploration mechanism only: C2 uses the
  released within-group likelihood-rank penalty `0.25`, loads no dominance
  archive, and performs no hard blocking. C3 remains the already finalized
  registered run; never pool or resume an excluded partial C2 attempt.
- Hypothesis: persistent theorem-level hard exclusion preserves a broader
  correct proof tail than soft, batch-local likelihood reweighting at the same
  optimizer and proposal budget. The mechanism predicts lower dominant-mode
  concentration, higher equal-correct-draw tactic-mode coverage, and recovery
  of C0 modes absent from C2; it may trade away raw correct-proposal rate or
  shallow pass@N.
- Frozen training analysis: before any C2 rollout exists,
  `scripts/project/analyze_c2_unlikeliness.py` registers raw and paired mode,
  exact-proof, correctness, concentration, effective-mode, 16-correct-draw
  rarefaction, chronological-window, archive-eligibility, and C0-recovery
  comparisons. Material training support requires C3 to exceed C2 by at least
  5% in both raw tactic-mode coverage and expected coverage at 16 correct draws,
  with no more than a five-percentage-point correctness-rate loss. Differences
  within 5% on both diversity measures are a practical null; C2 exceeding C3
  by at least 5% in raw coverage without losing the 16-draw comparison supports
  the soft intervention instead.
- Frozen held-out analysis: evaluate the finalized C2 checkpoint on the exact
  checksummed 467-theorem pass@128 panel used by C0/C1/C3, with blocking and
  training disabled. `scripts/project/analyze_c2_c3_evaluation.py` registers
  pass@1--128 accumulation, paired full-sample shifts, equal-correct-draw
  rarefaction through 64, top-mode/effective-mode changes, C0 recovery, and all
  six existing proof representations. Material held-out support additionally
  requires a positive C3 direction at every frozen representation. All claims
  remain about syntactic tactic signatures under one seed, not semantic proof
  strategies.
- Operational boundary: use the complete four-H100 node, disk-backed verifier
  staging, disabled core dumps, immutable committed execution snapshot, fresh
  run directory, memory telemetry, and fail-closed finalization established by
  D-053 through D-056. Use 64 verifier workers to match the registered C3
  training config; this is safe only while complete-node memory is monitored.
  Abort without admitting partial science on OOM, incomplete proposal counts,
  config mismatch, missing sentinel, or any preregistered runtime safety gate.
- Priority: C2 precedes C4, C5, new seeds, and larger repeats. The separate
  matched no-exploration control remains necessary to determine whether either
  exploration intervention beats the matched optimizer alone, but it is not a
  substitute for the C2/C3 mechanism comparison requested here.

### D-114 - Queue the immutable C2 training and pass@128 comparison chain

- Date: 2026-09-09
- Training registration: pristine run directory
  `runs/c2-unlikeliness-2-full-20260909-seed42-bc282d6-h100-workers64`
  contains the frozen 9,655-row training parquet with SHA-256
  `502d3216ced1829a996869fe31400cece726ac83e0fb469bda0cd9d79961382a`
  and 223-row validation parquet with SHA-256
  `05f6176ec4ca85bff8368c64a09049c0e0dad84b1dd3741ace1f8e7de1b35b15`.
  Execution snapshot `bc282d66c415f3857939449b045d55fd302f6414` contains the C2
  launcher, fail-closed finalizer support, both frozen comparison panels, and
  62 passing project tests. Immutable training runner
  `run_c2_unlikeliness_full_bc282d6.sh` has SHA-256
  `f2939edc51c6c74bc7a590dd018f94dfbf267095fa698fa19f07fbf175770a6e`.
- Scheduler state: job `902537` requests one complete 770,000-MiB node, four
  H100s, 96 CPUs, 24 hours, and account `rrg-zhijing`. Nodes rejected by the
  preregistered C3-control/C5 runtime gates are excluded. At submission the job
  is pending for maintenance reservation with zero runtime and no output; this
  is not a scientific result. The runner executes the required preflight after
  staging the verifier, monitors memory and Lean processes, disables core
  dumps, finalizes only all 604 steps, and checks the resolved rank penalty,
  hard-block flag, optimizer settings, proposal/padding counts, checkpoint,
  and zero intervention counters.
- Evaluation registration: directory
  `runs/eval128-c2-unlikeliness-2-20260909-seed42-bc282d6-workers16`
  contains the same 467-theorem parquet used by the completed C0/C1/C3 deep
  evaluations (SHA-256
  `f9fb4d92b529499fa684f81a01a51249a2b9e1736cf50412ca374f11dbf4d840`).
  Job `902538` is bound by `afterok:902537`; it cannot consume hardware unless
  C2 training and finalization succeed. It uses the validated 16-worker
  pass@128 verifier bound, finalizes exactly 59,776 registered proposals, and
  then writes the two preregistered comparison artifacts only after all source
  gates pass. Immutable evaluation/analysis runner
  `run_eval128_c2_and_compare_bc282d6.sh` has SHA-256
  `db9a19cfddaacf414bd4ce5baa6331305889d2b8ee28a267e8b7ebf94b9f303c`.
- Failure policy: an incomplete or invalid training job leaves `902538`
  dependency-blocked. Never relax a scientific gate, reuse a partial actor or
  optimizer, or inspect partial C2 quality to decide whether to retry.

### D-115 - Treat the facility shutdown as an external execution block

- Date: 2026-09-09
- Evidence: after submission, `squeue --start` gives no estimated start for C2
  job `902537`. The authoritative Slurm reservation `shutdown` covers all
  Trillium H100 nodes and its single H200 node from 2026-09-08 through
  2027-09-08; the B200 fleet is separately reserved to account `scinet` and is
  unavailable to the project's accounts. Job `902537` remains pending with
  reason `ReqNodeNotAvail, Reserved for maintenance`, and dependent job
  `902538` remains pending on `Dependency`. Both have zero runtime.
- Alternative checked: the original Nibi cluster that produced the registered
  C3 result resolves and answers SSH, but Alliance now requires interactive
  MFA and rejects the noninteractive session available here. No remote command
  or scheduler action occurred there.
- Decision: do not change GPU generation hardware, scientific settings,
  budgets, or frozen gates merely to make the run schedulable. Preserve the
  immutable C2 chain and the literature-level comparison in
  `research/C2_COMPARISON.md`. Execution can move to Nibi after an authorized
  interactive login or proceed when an equivalent four-H100 allocation is
  available. Pending jobs are not results and must be revalidated before any
  future allocation.

### D-116 - Interpret the shutdown reservation using operator information

- Date: 2026-09-09
- New evidence: the user reports that the unavailable GPUs return on September
  10. This supersedes interpreting the scheduler's September-2027 reservation
  endpoint as an expected year-long outage; that endpoint is an administrative
  placeholder rather than the operative availability date.
- Decision: preserve jobs `902537` and `902538` and re-audit their live state
  when the September 10 maintenance window ends. This operational correction
  changes no experiment, frozen input, or result status.

### D-117 - Measure concise novel proofs and sampled recovery symmetrically

- Date: 2026-09-09
- Motivating hypothesis, stated by the user before analysis: C3's broader
  support may contain unusually direct, human-recognizable proofs that ordinary
  GRPO did not sample, or may recover good base-policy proofs suppressed by
  GRPO. The decision-relevant question is whether this is a repeatable effect
  rather than a collection of favorable anecdotes.
- Data boundary: use only the complete frozen C0/C1/C3 pass@128 panel. Select
  exactly the first registered 128 proposals per theorem as the finalized
  evaluation did, fail closed on every metrics, manifest, parquet, proposal,
  and proof-log hash, and recompute proof identities. No new inference is
  required and no held-out output may affect training.
- Automatic metric: `CNP@128` counts a common-solved theorem when a condition
  has a correct tactic mode absent from its comparator's sample and a proof in
  that mode weakly improves both generated-token and parsed top-level tactic-
  head counts over every correct comparator proof, strictly improving at least
  one dimension in every pair. Report both C3-over-C1 and C1-over-C3; do not
  collapse the two dimensions into an arbitrary weighted score.
- Interpretation: Lean establishes correctness, but tokens and parsed tactic
  heads are only auditable concision proxies. They do not establish semantic
  proof identity or mathematician-rated elegance. Likewise, absence from 128
  samples does not prove zero probability or literal policy forgetting.
- Result: CNP@128 is 25 C3-over-C1 versus 24 C1-over-C3, a practical tie. C3
  wins the minimum parsed-head comparison 44 to 24 with 207 ties, while C1
  wins the minimum-token comparison 123 to 88 with 64 ties. Two C3-only solves
  and the `mathd_algebra_170` and `imo_1964_p2` examples remain notable,
  auditable qualitative findings. Any stronger human-elegance claim requires
  condition-blinded expert comparison rather than tuning a post-hoc proxy.
- Decomposition: the 25 C3-favored theorems contain 26 qualifying tactic modes
  absent from both C0 and C1 and 21 modes present in C0, absent from C1, and
  recovered by C3. The recovered subset contains 11 modes with at least two C0
  observations, five with at least four, and two with at least eight. State
  theorem counts and mode counts separately.
- Frozen output: `results/proof_elegance_c0_c1_c3_seed42_pass128.json`,
  SHA-256
  `15131dd3ffd10f46135deec3fd4e4aad5cac2d4c118c0d8be75c3dee0aecf421`.

### D-118 - Audit completed C2 and assess capability-retention applications

- Date: 2026-09-12
- C2 training `902537` completed all 604 steps September 11. Evaluation
  `902538` is running; C5 and the matched optimizer control remain canceled.
- Execute the already-frozen training analyzer to a separate file under the
  completed C2 run, avoiding the running job's registered output paths.
  Its SHA-256 is
  `fa1c33bc07861e89a54982ecedb66363611d6fcab5ff6642ec88640d9c7a84c4`.
  The registered rule favors C2 over C3, including after correct-draw
  rarefaction and within archive-eligible theorems. No partial held-out
  performance was admitted.
- Record the user's application hypothesis: reject dominant shortcuts during
  source training to preserve capabilities needed on a separate target domain.
  Current C3 results do not establish superiority over soft exploration, and
  C5 remains untested at full scale.
- Preliminary dataset inspection finds 246 training-name overlaps and 378
  normalized-statement matches in the nominal holdout-800 file. ProofNet is
  a literature-motivated candidate with zero such observed overlaps, requiring
  validation of the exact formalizations and a base-capability feasibility
  check. No new GPU experiment is registered or launched by this audit.
- Evidence, competing mechanisms, and a decision sequence are recorded in
  `research/CAPABILITY_RETENTION.md`.

### D-119 - Prioritize executable procedures and transfer

- Date: 2026-10-26
- User authorizes a new major-mechanism research program, GPU work under
  `def-zhijing`, a persistent Slurm node held by a Python sleep loop, and
  hypothesis-driven experimentation. Historical narrow experiment permissions
  do not restrict this newly authorized track. Standing GitHub publication
  instructions still apply.
- Prioritize controlled practice of weak continuation procedures, then verified
  subproof contracts and unseen composition. Add retention mechanisms only
  when interference is observed. Deprioritize full C5 retries, cap sweeps and
  seed replication without a new discriminating question.
- Preserve original model and Lean verifier for the first mechanism test.
  Optional exact proof prefixes change the initial-state distribution;
  suffix-only loss and assembled-proof verification separate context from
  actions. Existing experiments remain reproducible with the feature absent.
- Freeze a train-only source panel before inference, including separate
  diagnostic theorem identities; explicitly acknowledge the information
  supplied by successful-proof prefixes. The first screen tests signal
  availability and does not itself demonstrate learning or OOD transfer.
- Research priorities, gates, costs, failure criteria and interpretation are in
  `research/PARADIGM_PROGRAM_2026-10-26.md`; primary source review is in
  `research/FRONTIER_RL_SOURCES_2026-10-26.md`. Current evidence does not establish
  that a revolutionary outcome is inevitable.
- Submit persistent workspace1176227 under def-zhijing, four H100s/96 CPUs/24h.
  No automatic training or renewal. A separately initiated one-shot launcher
  may wait for this allocation, enter it over SSH, and run only the frozen
  base screen after source, cgroup, and witness validation. Record failed
  launches without blindly repeating potentially started work.

### D-120 - Separate interface creation, execution, and data acquisition

- Date: 2026-10-26
- An independent critique identified a counterexample to automatic composition:
  a policy can master supplied subgoals without learning to invent the invariant
  or generalization needed to reach them from a theorem root. Closed Lean
  contracts prove mathematical compatibility, not internal neural options.
- Keep the frozen base screen, training comparison, and sixteen statement-only
  transfer tasks unchanged. No diagnostic outcome may select training rows or
  replace a frozen task. A positive prefix pilot remains execution evidence.
- If atoms become competent without root transfer, investigate endogenous
  interface creation with a separately frozen producer–consumer crossover.
  Reuse each same certified artifact across base/trained consumers, hide the
  downstream target from its producer, and count invalid/unhelpful artifacts.
  No crossover is launched or bank declared complete by this decision.
- Distinguish frontier-guided acquisition from the update rule: same-information
  SFT matching frontier-discovered data challenges the need for RL updates,
  but acquisition needs its own matched-total-collection-budget comparison.
  Counterexample-guided interface synthesis is a possible redirect, not a
  demonstrated novel method.
- Build only the prerequisite observation instruments now: persistent exact
  source replay and explicit closed theorem/adapter certification. Refuse
  arbitrary proof cuts; visible single-goal checks cannot prove independence
  from hidden shared obligations. Preserve the production correctness path.
- Actual CPU instrument checks and limitations are documented in
  `research/contracts/RESULTS_2026-10-26.md` and
  `results/procedure_repl_instrument_20261026.json`. Their success is not a
  model result. Once this instrumentation milestone is published, the next
  decision depends on the live GPU screen; do not expand scheduling machinery
  or launch further training solely because the allocation is pending.

### D-121 - Preserve recovered work for migration, without resuming research

- Date: 2026-11-18
- The user explicitly requests recovery of the latest Codex work and publication
  to GitHub so the project can continue away from the unstable cluster. Prioritize
  source, decisions, panels, proof records, and run evidence; large weights and
  checkpoints are lower priority. Do not submit a new experiment for this task.
- Preserve and publish the surviving SSH fix and recovery launcher. Reconcile
  Git, filesystem artifacts, surviving transcripts, and offline copies of damaged
  history databases. Publish only reviewed project extracts, with missing/partial
  recovery explicit; do not publish raw account databases or unrelated material.
- Correct stale queue status: job 1176227 timed out after the base screen stopped
  during prefix validation. Four training prefixes were already complete; all
  536 full witnesses passed. No model proposals or training occurred. The proposed
  v2 repair was not found and remains pending, not implicitly approved as a new
  scientific panel by this backup decision.
- Publish actual archived evidence and a Git bundle, with per-file checksums,
  independent readback, exclusions, pinned environment provenance, and a migration
  handoff. Keep the research branch and GitHub default branch unchanged; do not
  force-push. Missing weights are not represented as backed up by their metadata.

### D-122 - A small target-blind lemma-discovery experiment

- Date: 2026-11-18, before any model sampling for this pilot.
- The user asks for an ambitious idea we can run with a small model/experiment,
  emphasizing the concrete exciting result we hope to find in samples. Test
  whether a cached 7B model can invent a lemma without seeing downstream targets,
  and reuse it on two problems where standard GRPO gets 0/128 bare successes.
- Freeze two related quadratic-invariant worlds, four downstream targets, base
  and existing C1 producer/consumer models, first-four-valid selection, oracle
  and irrelevant-lemma controls, at most 2,624 proposals, and one H200-hour under
  `def-zhijing`. No parameter updates or automatic renewal. The exact protocol
  and narrower inference-only interpretation are in
  `research/INTERFACE_DISCOVERY_PILOT_2026-11-18.md`.
- Panel manifest SHA-256:
  `f8ccedeb56e4ada3111beceb4664325b85332fd588e9bdc10f431edda1a42f45`.
  Authored targets/oracles and two rejection controls passed all eight checks
  with the pinned environment. The first attempt timed out on two checks; both
  failed and successful runs are preserved. No task statement or proof was
  changed between attempts. Four focused protocol tests pass in the bundle
  interpreter; an earlier system-Python discovery imported an unrelated e2e
  package without NumPy and failed before the configured rerun.
- This newly authorized inference probe does not change the old prefix-screen
  panel or satisfy its matched-training gate. It is a restricted feasibility
  test of interface discovery, not the broader graph-shift training study, not
  a claim of novel mathematics, and not evidence of learned generalization.

### D-123 - Completed interface-discovery audit and local-context diagnostic

- Date: 2026-11-19, recording November 18 execution. All 2,112 proposals pass
  the independent frozen-request/source audit. Neither base nor GRPO solved any
  of 2,048 downstream proposals, including the authored-invariant conditions.
  Preserve and publish the full null, original parser failure/recheck, engine
  admission correction, partial first allocation, and terminal scheduler records.
- A local-context diagnostic was registered after observing base oracle failures
  and before any diagnostic sampling. It adds only `have h := reusable_fact n`
  to the existing oracle/irrelevant proof prefixes, keeps all targets/models and
  original request seeds, and budgets 512 proposals. Six Lean preflight checks
  passed. Its first launcher rejected insufficient allocation time; no diagnostic
  model sample exists. This is an execution block, not a measured failure.
- Keep the original discovery criterion unchanged. The diagnostic addresses
  consumer invocation/execution, not discovery, novel mathematics, or training.

### D-124 - Resume the unrun local-context probe under a fresh bound

- Date: 2026-11-19, before any materialized-prefix model proposal. The user
  explicitly requests continuation and frequent GitHub publication. Original
  pilot source/results are pushed in 95aacfd; all 113 archived files were
  downloaded from the new release and verified against the tracked hashes.
- The old launch generated nothing. Permit one fresh 30-minute H100 allocation
  under def-zhijing in debug, preserving the registered 512-proposal contrast.
  Verify model/tokenizer hashes against the original experiment, retain the
  original seeds and all targets, and request automatic allocation release
  after terminal status and analysis are saved. No automatic resubmission.

### D-125 - Preserve weak sampling result and exact procedure crossover

- Date: 2026-11-19. Job 1371859 completed all 512 local-context samples and
  automatically released its H100 after 11m19s. Base and GRPO each solved one
  quadratic2 nonzero proposal. Every other cell is zero; eight base proposals
  timed out and remain unresolved. The registered 4/32 threshold was not met.
  Exact-request/source auditing passes. No parameter update occurred.
- Before any transport check, record the post-hoc hypothesis that both successful
  suffixes can be reused unchanged for both nonzero worlds with the true
  invariant, but not the irrelevant helper. Run all eight specified CPU checks.
  The GRPO suffix passes both oracle worlds and fails both irrelevant worlds.
  The base suffix passes quadratic3/oracle and fails its irrelevant control;
  its two first, original-world CPU replays timed out. Preserve all outcomes.
- This demonstrates one exact reusable procedure under human-supplied invariant
  interfaces. It does not establish held-out transfer, a causal sampling-rate
  improvement, useful model-discovered lemmas, or a new training paradigm.
  Prioritize a separately registered fresh-family procedure-learning study over
  additional seeds or blind lemma proposals on this already-inspected panel.

### D-126 - Test whether reusable-procedure credit supplies a learning contrast

- Date: 2026-11-19. The previous goal turn made progress: two completed model
  comparisons, a verified exact-procedure crossover, GPU release, and published
  raw evidence. It did not establish a new training paradigm.
- Motivated by that crossover, prepare a distinct training-only bank and compare
  source correctness with source-gated peer-context validity. Every emitted body
  is executed unchanged in four contexts of its own family. Never credit an
  incorrect source proof or use unresolved judgments as negative evidence.
- Freeze 20 tasks / five families, 16 base samples each (320 total), up to 1,280
  logical checks with exact-source caching, unchanged 60-second Lean checking,
  and one at-most-45-minute H100/H200 allocation under def-zhijing. The signal
  gate requires mixed robust/brittle local successes in at least two families.
  No optimization is authorized by this screen alone; freeze a matched training
  design only if the registered signal exists. Do not resample a failed gate.
- All 20 hidden authored witnesses, 20 empty-continuation controls and two
  invalid-proof controls passed their expected Lean judgments (42 calls, no
  system errors). A separately charged import warmup passed in 39.2 seconds.
  Three focused reward/provenance tests pass. Panel manifest SHA-256:
  131818321e273d93c2bf687437cc4b6d814e24db72787dfe9b534fd107f029b0.
- This is separate from the historical prefix/frontier experiments; their gates
  and results are unchanged. The training generator does not read held-out
  multi-edge graph tasks or witnesses. The November recurrence examples have
  already informed development and are excluded from held-out claims.

### D-127 - Credit contrast exists; require a length control before attribution

- Date: 2026-11-19. Screen 1372689 completed 320 proposals / 1,280 logical
  judgments via 540 byte-identical-source-deduplicated Lean checks, all resolved
  without errors. The independent matrix/reward audit passes. The registered
  gate passes in three families, and three fully locally solved source groups
  acquire nonconstant cross-context credit. No parameter update occurred.
- A post-screen shorter-proof reward permutation matches 19/20 groups exactly.
  Preserve this alternative explanation. Require a length-matched credit arm
  in addition to local/cross credit; do not attribute a gain to reusability
  without separating it from brevity. Same-information replay is also required
  before claiming a distinct RL mechanism rather than demonstration learning.
- The inference records omit exact generated token IDs. Capture fresh exact
  token trajectories and old-policy probabilities before scientific policy
  updates; do not silently treat retokenized decoded strings as on-policy data.
- PEFT 0.19.1 cannot import with pinned Transformers 4.40.1. Preserve the shared
  environment; stage hash-verified PEFT 0.10.0 in an opt-in overlay. A tiny
  random-model CPU check passes frozen-reference, adapter update, save/reload
  and merge checks. This fixture is not scientific training or a 7B GPU test.
- The screen's own allocation was automatically released after 12m55s. Archive
  and publish the complete screen, confound analysis, runtime fixture and wheel.
  The research goal remains active and unachieved; next work is the exact-trace
  collector, matched loss implementation, frozen evaluation and actual updates.

### D-128 - Freeze a matched four-arm policy-update test

- Date: 2026-11-19. D-126 passed its registered gate; D-127 identified a
  proof-length confound and missing token traces. Collect a fresh exact-token
  batch and compare local/cross/length/replay with identical initialization,
  optimizer steps and candidate passes. Do not train on retokenized old traces.
- Freeze 40 updates per arm and complete-root evaluation before allocation.
  All original sixteen October roots remain; four fresh tree/product composition
  tasks add multi-premise structure without selecting on model performance.
  All twenty witnesses accept and twenty empty controls reject with no system
  errors. Six focused loss/reward/adapter tests pass.
- Transformers SDPA replaces vLLM only for this new, symmetrically evaluated
  training track, allowing exact behavior traces and adapter-preserving reload.
  Explicit GenerationConfig prevents checkpoint-specific sampling defaults.
  Keep the shared runtime intact; use the documented PEFT 0.10.0 overlay.
- One bounded two-hour H100 def-zhijing keeper allocation is authorized by the
  user's continuation; manual SSH launches the finite controller and the
  controller releases the allocation on terminal state. No parameter update
  or positive training result is claimed by this registration.

- Launch follow-up: debug advertised two hours but the site submission hook
  rejected requests over one hour. No debug job was created. Submit the unchanged
  two-hour single-H100 request to `compute` instead: job 1373078, def-zhijing,
  node trig0015, frozen commit 46c4274. The source archive and launch receipt are
  preserved. Manual SSH launches the frozen controller inside its job cgroup.

### D-129 - Repair pre-update probability mismatch without relaxing its gate

- Job 1373078 terminated collection at shear_3 after preserving 176 candidates.
  Cached generation/full-sequence mean absolute probability discrepancy exceeded
  the registered 0.05-nat tolerance; maximum discrepancy was 0.3881 nats. No
  reward matrix, parameter update or evaluation occurred. Job cancelled after
  9m36s. The failing group was not saved; all available evidence is preserved.
- Keep the probability tolerances, model checkpoint, all tasks, seeds, update
  budgets and outcome criteria. Change compute uniformly from bf16 to float32
  with TF32 disabled. This tests a numerical-runtime explanation, not a new
  scientific hypothesis or a selected reroll for better proofs. Persist full
  groups before checking consistency in the repaired collector. Re-freeze source
  and config; retain the original manifest and failed source snapshot.

### D-130 - Completed training does not isolate a cross-context benefit

- Job 1373310 completed all four 40-step adapters, 320 fresh trajectories,
  1,280 reward checks and 3,200 evaluation proposals. Float32 collection passes
  the unchanged probability gate; disabled-adapter references are bitwise intact
  and saved adapters reload with zero probe discrepancy. Independent audit passes
  with no unresolved evaluation judgments. H100 released after 32m59s.
- Cross and length both score 34/320 composition samples, 17.7083% schema macro,
  versus base 27/320 (14.0625%). No cross-only task meets the registered criterion;
  all five models score zero on every original October composition root. All
  successes lie in the four fresh product/tree tasks, already solvable by base.
- Preserve the concrete nested-induction proofs without calling them new
  capabilities. Cross and length differ on only 12/320 training reward
  assignments. The registered exciting-result criterion fails. Do not seed-sweep
  or scale this version. Further work needs a meaningful contrast beyond proof
  brevity and a mechanism for recursive-state composition. No paradigm claim.
- Publish the actual small adapters plus exact training and evaluation evidence
  as two release archives; read back and verify every member. Exclude bulk base
  weights and optimizer state explicitly. Keep the broad goal active.

### D-131 - Test causal repair before another reward-only update

- D-130 closes the static cross-context pilot without a distinct benefit. Saved
  original-root failures repeatedly use an induction hypothesis fixed at the
  initial state, while recursion changes that state. This motivates a compiler
  state-lifting / transactional rollback analogy, with exact proof bytes and
  quantified state variables as concrete objects.
- Register all 256 original-root base attempts, exactly one supported induction
  clause edit, unchanged continuation, and all leave-one-variable-out checks
  for accepted repairs. No fresh sampling, GPU allocation, teacher witness or
  weight update. These inspected examples are explicitly post-hoc diagnoses.
- Before execution, require the frozen design and three byte-preservation/syntax
  tests. The training-feasibility gate is four distinct successful repaired
  bodies spanning at least two target schemas, with no unresolved checks.
  Do not resample this panel or claim learned competence from a compiler edit.

### D-132 - State-scope repair unlocks complete continuations in one schema

- All 256 fixed base samples were retained. Exactly 201 supported the registered
  one-clause edit. It converts 43 previously rejected proofs into closed Lean
  proofs: 12/16, 9/16, 10/16 and 12/16 on the four invariant variants. Every
  remaining byte is identical; there are no successes on the other twelve roots.
- All 172 leave-one-variable-out controls reject. The 189 primary plus 152
  ablation distinct-source checks have no unresolved verdicts. The independent
  original/repair/ablation audit passes. No GPU, new model samples or updates.
- This supports a specific causal state-binding bottleneck in generated proof
  continuations. It is an inference-time compiler intervention on inspected
  examples, not learned competence or broad generalization. The two-schema
  training-feasibility gate fails despite 38 distinct repaired strings; do not
  conflate string count with semantic strategy diversity.
- Do not scale or resample this screen or start its planned broad training study.
  The repaired invariant procedures motivate a different next question: can
  verified prerequisites compose into consumers that the root model cannot
  solve? Register any such experiment separately with information-matched
  controls. Publish all source records, exact checks and original comparison
  evidence, then verify the downloaded archive.

### D-133 - Link repaired prerequisites into controlled consumers

- D-132 identifies 43 usable invariant continuations, but scope repair alone
  fails the other schemas and its broad training gate. Register a distinct
  inference-composition test: first accepted repaired prerequisite per variant,
  exact-definition identifier rename, closed kernel recheck, typed local fact.
- Eight existing nonzero/witness roots, bare/linked/irrelevant conditions, 32
  base proposals each, 768 total. Hide prerequisite proof bodies from the model
  and include them in the final closed verifier source. No human invariant
  witness is substituted. Control prompts may differ in input length; report it.
- All sixteen transferred/irrelevant library theorems accept; twenty-four empty
  consumer prefixes and two invalid-proof controls reject. No system errors.
  Maximum prompt length is 515 tokens. Final pre-registration authoring adds
  exact-continuation ablations; all validated source records remain byte-identical.
- Every accepted linked continuation is replayed under both control prefixes.
  The registered outcome needs >=8/32 linked versus <=1/32 each control on a
  root in both schemas, at least one actually dependent continuation per such
  root, and all verdicts resolved. No new sampling is added for ablations.
- One at-most-one-hour H100 keeper under def-zhijing, manual SSH, automatic
  release. This is not training, new held-out evidence, or retroactive passage
  of D-131's failed training-feasibility gate.

### D-134 - Useful prerequisite supports one schema, not witness construction

- All 768 proposals completed. Linked nonzero counts are 5, 12, 3 and 7/32;
  linked witness counts are all zero. Every bare and irrelevant cell is zero.
  All 27 successful linked continuations reject under both exact-body controls.
  All 651 distinct checks resolve; the independent audit passes.
- Only pt_05 meets the root threshold. The two-schema exciting-result criterion
  fails. Preserve the causal dependency evidence without asserting learned
  transfer, model-invented invariant statements, or passage of prior gates.
- Release the H100 (20m13s), publish all evidence and verify downloaded members.
  Do not seed-sweep. A separately registered typed-composition test can connect
  this prerequisite with the existing locally valid model witness constructor
  base/witness_2/15. Compiler closure and learned component selection are distinct
  claims; eventual learning requires fresh tasks and scaffold-free evaluation.

### D-135 - Test bounded type-directed composition of saved procedures

- The useful invariant alone leaves all witness roots at zero, while the fresh
  base trajectory base/witness_2/15 already contains a valid local constructor.
  Register a different representation: closed procedures joined by type-directed
  search, using the same existing mathematical statements and proof bodies.
- Freeze solve_by_elim at depth four, with only available components, equality
  transitivity and the original hypothesis. No manually materialized hbridge.
  Four both-component checks, twelve omission/irrelevant controls, four explicit
  wiring diagnostics, constructor recheck and invalid control: 22 checks total.
- Require all positives to accept and all controls to reject with no unresolved
  checks. Do not tune depth after outcomes. This is inspected-root compiler
  closure, not model training, autonomous discovery, or a new paradigm claim.
  Neither this test nor a success retroactively passes earlier training gates.

### D-136 - Repair typed-composition runtime without tuning search

- Preserve the first 22 checks: 16 subprocess errors, five invalid configuration
  syntax errors, one successful explicit wiring. No valid aggregate outcome.
- Pinned Lean requires `(config := {maxDepth := 4})`. Correct that syntax only;
  keep depth four, component order, all cases and the registered outcome.
- Lake re-cloned ImportGraph at its existing pinned revision and removed compiled
  files. Direct Lean confirms the missing package, which the REPL masks with
  downstream errors. Rebuild only that dependency at the identical revision;
  use sequential verification and an arithmetic-import warmup. No verifier
  source or correctness predicate changes. Re-freeze before rerunning.

### D-137 - Components admit explicit closure; bounded search remains unsolved

- All four explicitly wired witness proofs accept, using the unchanged sampled
  constructor and repaired invariant. All four depth-four searches fail, as do
  all twelve omission/irrelevant search controls. Original constructor accepts;
  invalid proof rejects. All 22 corrected checks resolve; independent audit passes.
- Registered positive outcome is false. The explicit term is a human-specified
  connection, and searched/explicit systems receive selected verified components.
  Do not call this autonomous discovery, a matched model pass-rate improvement,
  learned transfer or passage of prior two-schema gates.
- Preserve both runtime attempts, complete sources/verdicts and four standalone
  proofs. No GPU was used. Diagnose the failed search's actual proof state before
  selecting another intervention; no depth sweep or training escalation follows
  merely from these four inspected successes. Broad research goal stays active.

### D-138 - Observe the fixed failed search before changing its representation

- Hypothesis: the bounded search loses the connection through the order in which
  it creates or resolves dependent arguments, rather than missing component
  proofs. Trace only the already checked pt_08/both attempt at unchanged depth
  four, theorem bodies, lemma order and proof text. Enable the existing Lean
  Meta.Tactic.solveByElim trace; do not add a solution or retry another bound.
- Preserve the complete instrumented source and upstream verifier output. This
  is a diagnostic, not an additional success test. It determines whether a
  representation/goal-scheduling intervention has an evidenced rationale. An
  observed depth exhaustion alone would not justify calling a larger bound a
  new training mechanism.

### D-139 - Interpret traced search fuel and register compiler source-map credit

- The unchanged pt_08/both trace reaches witness_constructor, Eq.trans,
  linked_contract and h. Pinned Backtrack.run checks zero fuel before checking
  whether the goal list is empty, so four applications require another closure
  call. This is not evidence for the hypothesized deep dependency-order defect.
  Do not tune that search or claim a new solver mechanism.
- Register a new learning question: does source-map-focused likelihood on the
  binding and connection spans outperform full-proof likelihood and an equal-size
  rotated mask on identical complete, verified demonstrations? Eight training
  roots; fresh 24-root structural panel plus 20 retention tasks; library/repair
  fully removed at evaluation. Mathematical statements and connections remain
  human-specified; this is off-policy distillation, not on-policy RL.
- The compiler-credit protocol freezes all arms, masks, budgets and criteria
  before outputs. CPU validation and token/source-map checks must pass before
  GPU allocation. Earlier failed two-schema gates retain their outcomes.

### D-140 - Freeze, launch and preserve the compiler-credit comparison

- All 65 closed-proof/empty-prefix/invalid checks pass. All eight token sequences
  decode exactly; masks match source spans, and rotated masks match counts.
  Binding masks have six tokens; witness masks have 47. Rotated overlap is zero
  for invariant examples and 12,12,12,7 tokens for witness examples. Three
  objective-gradient tests pass before allocation.
- Frozen source a295ff8, panel SHA 905fad57bc5ca27cb40c81a39c6877758420d9b1808fd2716a308d23b65af74d.
  Job 1374137, def-zhijing, H100 trig0024, two-hour compute keeper. Site rejects
  explicit --mem before submission; use its automatically assigned 187.5 GiB.
- All three arms complete 80 steps and change 120 adapter tensors. Disabled
  references remain bitwise identical. Preserve the adapters now, separately
  from the ongoing empty-root evaluation. No interpretation of training loss
  substitutes for the frozen comparative outcome.

### D-141 - Distill a bounded conditional witness generator

- One-step expression training transfers to unseen discriminants but fails under
  renaming and when intermediate coordinates are absent. Test a materially
  stronger supervised object: an eight-step conditional generator, with no
  globally named declarations and no current pair or iteration count in prompts.
- Compare final C1 and two matched 32-step adapters: final coordinates versus
  the program yielding those exact coordinates. Train on powers two/three for
  D=2,3,5,7; test new D=11,13 at powers two/four/six and training D=3,7 at six.
  This is supervised program consolidation, not discovery of Pell theory or a
  claim that the original blocking/training gates passed.
- Require the preregistered comparative counts plus four exact fuel-two ablations
  demonstrating dependence on execution beyond the training computations. Fixed
  program budget, shared seeds and 384 proposals; no prompt/depth/seed tuning.
- Authoring initially failed on an implicit Nat.rec motive, then because norm_num
  did not reduce the closed recursor. Preserve both panels. An explicit motive
  and kernel decide repair the demonstration only; all 48 final fixture checks
  pass before sampling. No verifier source or correctness predicate changed.

### D-142 - Preserve the negative generator result and its one longer execution

- Frozen comparison completes 384 proposals and 280 unique Lean checks, with
  48 fixture checks and no unresolved judgments. Base and literal score zero;
  generator scores 1/16 only on D=3 power six. All unseen-D cells score zero.
- The accepted conditional program makes five state changes, versus at most two
  in training, with fixed authored fuel eight. This is a concrete sampled proof,
  not evidence of unbounded iteration or unseen-discriminant generalization.
- Both registered criteria are false. No primary proof qualifies for fuel replay;
  report zero ablations rather than substituting the lone familiar-D success.
- Preserve both small adapters, all proposals, training and authoring attempts,
  frozen source and independent audit. Job 1399388 releases its allocation after
  12m29s. No seed/epoch extension follows just to increase the success count.

### D-143 - Screen universal constructor contracts before training on them

- The numerical-generator trial failed all unseen-discriminant cells. Test a
  different supervised/rewarded object: a function whose contract is proved for
  every integer input, so one accepted rollout certifies a family of behaviors.
- Freeze quadratic composition and Bezout transport, 64 proposals each from
  unchanged C1, without reference implementations. All four positive/zero-function
  fixtures pass before sampling. Specifications themselves are human information.
- Require positive and negative proposals on both tasks and no unresolved verdicts
  before designing a learning comparison. No human repair or seed extension.
  Accepted existential theorems do not yet imply extracted executable witnesses;
  this screen makes no learned-transfer or paradigm claim.

### D-144 - Universal-constructor support gate fails

- Frozen C1 screen returns 0/64 quadratic and 0/64 Bezout contracts. All 128
  proposals, 64 unique source judgments and four fixtures audit successfully;
  no parse errors or unresolved judgments. No parameters were updated.
- The most repeated exact quadratic response uses the wrong first-coordinate
  sign; the most repeated Bezout response returns unchanged coefficients. These
  examples are not a systematic classification or repaired success claim.
- Preserve all raw tokens, sources/verdicts and execution metadata. Job 1399519
  releases its H100 after 5m27s. No sparse-reward training, authored-solution
  substitution, or extra sampling follows this failed reward-support gate.

### D-145 - Compare checked failure information, preserving the failed binary gate

- Select each prior group's modal exact failed response, without replacing the
  candidate based on subsequent outcomes. Generate deterministic numerical and
  symbolic feedback from its first contract law. All four feedback certificates
  and four original positive/negative fixtures pass before model sampling.
- Freeze failure-only, counterexample and residual conditions: 16 proposals per
  condition per task, same seed per task, unchanged C1, 768-token cap, 96 total.
  This changes feedback information, not the historical binary reward outcome.
- Require the same feedback arm to reach >=4/16 on both tasks against <=1/16
  failure-only, with no unresolved results. No human repairs, additional rounds
  or training on the pair. Any later learning comparison requires a new disjoint
  contract split and matched successful-proof replay control.

### D-146 - Checked feedback comparison yields no verified repair trajectories

- Each of six cells scores 0/16. All 96 proposals, 37 unique source judgments
  and eight fixtures audit successfully. Two Bezout/failure parse errors remain
  in the denominator; there are no unresolved judgments.
- Modal responses retain the rejected functions under all conditions. This is
  not a classification of every output and does not separate candidate-copying
  from failure to exploit semantic feedback. No universal feedback-null claim.
- Both registered feedback criteria fail. No repair training, second feedback
  round, human patch or seed extension follows. Preserve every prompt/token,
  feedback certificate and source/verdict. Prior binary-reward gates stay failed.
- Job 1399674 completed on compute under def-zhijing and released its H100 after
  5m11s. A pending-job partition update raced its start and was rejected; no
  replacement job was submitted. Preserve that operational record as well.

### D-147 - Separate program validity from proof-certificate failure

- Whole-proof rejection does not classify every sampled algorithm. Before
  discarding both failed banks, freeze a CPU audit of all 224 saved proposals.
- Extract direct polynomial tuple lambdas with a conservative parser. Preserve
  exact function bytes, independently expand all contract residuals, and check
  a fixed simplification/ring certificate for every unique supported function.
- Keep unsupported syntax unclassified. No candidate-specific edits, operator
  repairs, additional samples, or retrospective changes to previous pass counts.
  Compiler-assisted validity is a separate diagnostic; require support in both
  families before motivating a separate learning comparison.

### D-148 - Certificate generation does not rescue the sampled algorithms

- All 112 quadratic and 109 of 112 Bezout proposals admit unchanged polynomial
  extraction. None satisfies the complete universal contract under the fixed
  certificate. One unsupported witness and two prior parse failures remain
  unclassified; do not label their algorithms invalid from this audit.
- All 17 unique Lean checks resolve, including four correctly classified
  reference/zero-function controls. Symbolic and kernel judgments agree, and
  the independent audit reconstructs exact function bytes and every edge.
- No new sampling, operator repair, parameter update or GPU allocation occurred.
  This fails the separate two-family support criterion without revising prior
  whole-proof counts. Future work must address construction errors, rather than
  spending more compute on certificates for these same invalid functions.

### D-149 - Infer achieved contracts and compare context-contrastive learning

- The supported outputs are wrong algorithms for the original contracts. Test
  whether they are valid unchanged programs for an inferred signed quadratic law.
  Solve coefficient identities, check basis laws, and kernel-check unchanged
  complete responses. Original correctness labels never become successes.
- Use the original 64 quadratic outputs only. Select first eight distinct
  verified c=+1 responses that are algebraically invalid for original c=-1;
  stop if fewer exist or any check is unresolved. No authored answers or repairs.
- Freeze positive replay versus context contrast, 32 matched updates, and the
  original/renamed/scaled/nonlinear signed-contract evaluation before mining.
  No positive c=-1 response enters updates. Prior two-family and feedback gates
  remain failed; this is a different learning-signal hypothesis on one family.
- HER and Hindsight Instruction Relabeling are explicit prior art. Neither
  relabeling nor contrasting contexts is claimed novel. A strong result would
  motivate further research into transferable construction, not a paradigm claim.

### D-150 - Hindsight mining supplies verified successes without response repair

- The inferred c=+1 contract accepts 46 of 64 unchanged complete responses;
  all 30 unique checks resolve and the zero-function control rejects. Independent
  reconstruction confirms the first eight distinct qualifying selected responses.
  Original c=-1 correctness stays zero. This is one signed quadratic law.
- All 32 positive/negative training and evaluation fixture edges pass. Synthetic
  joint and sequential objective gradients agree within 6e-8 in both arms.
  The driver checks unchanged frozen references and exact serialized adapters.
- Freeze the complete training and evaluation implementation before GPU execution.
  Two independent 32-step adapters, identical selected responses and processing,
  with only the context-contrast loss added. All 384 evaluation proposals count.

### D-151 - Hindsight training consolidates a familiar law but not the missing target

- All 384 proposals and 261 unique evaluation checks resolve; no parse errors.
  Independent audit passes, including exact tokens, data selection, references
  and saved adapter hashes. Both adapters complete 32 updates.
- Replay scores 16/16 on original +1 versus base 1/16; contrast scores 11/16.
  Contrast also scores 3/16 on scaled +1, versus zero for both controls. Those
  three universal proofs are saved as secondary concrete examples.
- Every -1 cell remains 0/16, as do renamed +1 and nonlinear +1. Both the target
  and retention criteria fail. Reduced invalid-context response likelihood is
  not evidence of correct alternative construction. No seed/epoch extension.
- Job 1399987 releases its H100 after 12m10s. Preserve both adapters, all raw
  records and actual successful functions, with prior gates and claim limits
  unchanged. The broad research objective remains active and unachieved.

### D-152 - Construct missing target programs through inferred contract transport

- Use only the first hindsight-selected program and its verified whole proof.
  Infer a degree-at-most-two integer substitution for its universally quantified
  parameter by matching source and target signed norm coefficients. The target
  implementations are not inputs to the solver; the contract family is authored.
- Freeze eight inspected specifications and 34 checks: abstract-contract proof
  transport, transparent executable wrapper, identity binding and wrong-sign
  binding per target, plus valid/invalid source controls. No model sampling.
- Require every transported target to verify, expected identity successes to be
  reported, every wrong-sign binding to reject, and all checks resolved. Preserve
  exact source-function bytes and full certificates. No per-target repair.
- This creates compiler-assisted training candidates, not a learned capability
  or revised model pass rate. Any later learning study must remove the compiler
  at evaluation and preserve all previous failed gates and claim boundaries.

### D-153 - Finish a propositional residue uniformly in transport certificates

- First attempt: logical transports 7/8, executable transports 8/8, identity
  2/8 as expected, wrong-sign 0/8. All 34 checks resolve; overall criterion false.
  The nonlinear/+1 logical proof leaves `True ∨ b = 0` after ring normalization.
- Preserve that complete attempt and its frozen auditor. Append one final simp
  to the common basis-law proof template for every logical/control path. No
  target-specific adjustment, input, substitution, sampled code or expected
  result changes. Re-freeze and rerun all 34 checks separately; compare exact
  inputs and binding plans across attempts before interpreting the result.

### D-154 - Contract transport constructs every target with a checked origin

- Final frozen attempt accepts all eight abstract-contract proofs and all eight
  executable wrappers. Identity accepts exactly the expected two targets and
  wrong-sign accepts none. All 34 judgments resolve; independent audit passes.
- Both attempts together have 68 executed checks, no unresolved judgments, and
  byte-identical inputs, provenance and substitution plans. The common finishing
  repair changes no sampled function or synthesis result. Preserve the first
  failed overall criterion separately.
- The original target follows from instantiating the source contract at -d;
  scaled/nonlinear targets use the inferred corresponding polynomials. Proofs
  of transport need only the abstract contract. Executable proofs separately
  authenticate the unchanged raw lambda wrapped at that argument.
- This is a compiler-assisted construction result on eight inspected relatives
  of one law, not new model success or broad program synthesis. No GPU or model
  update occurred. A future learning study must remove compiler access at test
  and compare closure-generated data against matched hindsight replay.

### D-155 - Learn from contract closure with executable and abstract-proof controls

- Test whether verified closure of a failed program provides transferable
  construction experience beyond hindsight replay. Compare unchanged C1 and
  three independently initialized, equally stepped LoRA adapters: hindsight,
  executable wrappers and proofs using the abstract source contract.
- Executable/transport use the same eight inspected targets and functions.
  Transport must prove its source lemma inside its response. Test prompts contain
  no source lemma, compiler assistance or reference implementation.
- Freeze eight new cubic/quartic/arbitrary-function/renamed-function targets and
  two original-target diagnostics, sixteen responses each: 640 total. Higher
  order coefficient functions and degree-above-two targets never enter updates.
- Separate the closure-data gate from a transport representation advantage.
  Record unequal response lengths instead of claiming token/compute matching.
  This is offline learning within one mathematical family, with no new RL or
  paradigm claim. Verify all responses/fixtures before allocating GPU resources.

### D-156 - Closure-learning fixtures pass before GPU allocation

- All 24 training responses and all 20 positive/invalid test fixture edges behave
  as expected: 44 unique checks, zero unresolved. The arbitrary-function and
  renamed contracts are satisfiable under the unchanged Lean verifier.
- Independent panel reconstruction checks exact responses, source-contract
  placement, target separation and all verdict hashes. The two original tasks
  remain explicitly training-target diagnostics, not held-out transfer.
- Freeze the auditor and manually driven Slurm wrapper before execution. Use
  one bounded def-zhijing H100 allocation; no changes to scientific settings.

### D-157 - Closure learning yields two isolated transfers, not reliable abstraction

- All three adapters finish 32 updates with reference invariance and exact saved
  tensor checks. The 640 proposals and 453 unique evaluation judgments audit.
  Two hindsight quartic/+1 proofs reach the fixed 60-second limit and remain
  unresolved; two other proposals are parse failures. Keep all in denominators.
- Executable reaches 1/16 on quartic/+1; transport reaches 1/16 on renamed
  arbitrary-function/-1. Other arms score zero on these same cells. All other
  new-specification cells have no verified success. Both registered gates fail,
  independently of how the two unresolved control proofs might be classified.
- The quartic response really wraps the original sampled function at a new
  degree-four argument. The arbitrary-function response constructs a direct
  formula and uses ring normalization; it does not prove/reuse a local source
  contract. Literal source_contract/have counts are zero in all 640 responses,
  a descriptive observation rather than a semantic classifier.
- Hindsight retains 16/16 on the familiar positive law; executable has 5/16 and
  transport 10/16. Original negative training-target diagnostic is executable
  1/16, others zero. Do not turn isolated transfer examples into a strong-gate
  claim or launch a seed/epoch sweep. Preserve actual proofs and all adapters.
- Job 1400174 releases its H100 after 20m15s. No broader paradigm is established;
  the central missing mechanism remains reliable construction and abstraction.

### D-158 - Distinguish initiation from conditional execution of contract proofs

- The completed transport adapter has low demonstration loss but no sampled
  local lemma in 160 natural responses. Test the proposal's explicit distinction
  between a rarely initiated method and one that cannot execute once started.
- Freeze two incomplete syntactic starts, trained source_contract and unseen
  auxiliary, supplying no proposition or proof. Compare exact saved transport
  with unchanged C1 on four arbitrary-function targets and two training
  diagnostics. Reuse 192 natural responses; generate 384 conditional responses.
- Prefix tokens count against the original 768-token budget; record exact
  conditional prefix probabilities, checkpoint reload equality and all raw
  continuations. This changes initial information and is not unassisted success.
- Require broad conditional correctness under both names before considering a
  separate selection/execution mechanism. Even a passing correctness gate would
  require proof-level validation of actual contract reuse. No new training.

### D-159 - Supplied starts do not unlock reliable contract execution

- The 384 new continuations, 368 unique checks and 192 saved natural responses
  reconstruct under the independent audit. Exact adapter reload probes match.
  Three new parse errors and three 60-second verifier timeouts remain explicit;
  no timeout is reclassified as known mathematical invalidity.
- Transport reaches 1/16 on each renamed arbitrary-function sign with the trained
  local-lemma name; both corresponding C1 cells are zero. All arbitrary-function
  cells with the unseen name are zero. No cell reaches the registered threshold,
  regardless of the three unresolved judgments. The conditional gate fails.
- Both accepted new-target proofs locally restate their target proposition
  exactly up to whitespace and construct the direct solution. They do not
  specialize the trained abstract source contract. Preserve these complete proofs
  without calling them evidence of learned contract reuse.
- The exact trained start is much more likely after updates but remains between
  3.38e-10 and 1.31e-8 across these prompts. This is one exact token sequence,
  not the mass of a strategy family. Poor initiation and poor conditional
  execution coexist; a selection-only training intervention is unsupported.
- Job 1400389 releases its def-zhijing H100 after 22m05s. Archive the exact reused
  transport adapter and natural comparison banks for portability. No additional
  training, prefix tuning, or unconditioned seed sweep follows this failed gate.

### D-160 - Correct the standalone C1 interface before capability inference

- An implementation audit finds that standalone C1 drivers prepend BOS through
  default tokenizer.encode and omit the proof-boundary BOS used by the producing
  trainer. All 128 saved final training prompts reconstruct exactly with native
  formatting: trailing BOS, no leading BOS. The producing commit and resolved
  config corroborate the saved tensors. This is a standalone implementation error.
- All eight recent transport training records are internally tokenization-consistent;
  this is a mismatch to the parent model's interface, not a shifted training label.
  Their low mean token loss does not establish reliable sequence generation.
- Qualify recent standalone C1 reports without changing saved counts or raw
  artifacts. Native-interface capability/GRPO-suppression conclusions are not
  established by those failures. Historical trainer-based C1/C3 experiments use
  their recorded native interface and are not revised.
- Freeze a 2x2 leading/trailing BOS comparison on unchanged C1: four inspected
  tasks, sixteen samples each, 256 total, same seeds and generation/verifier
  budgets. No learning or adapter. Require a >=4/16 native-versus-legacy gain
  on at least two tasks for the registered large-correction-effect gate.
- Add an explicit token-interface helper for new C1 work; legacy formats are
  named interventions. Preserve closed historical drivers and artifacts so they
  continue to reproduce their actual recorded formats. No marker tuning.

### D-161 - Native formatting does not rescue the constructors; decoded training drops BOS

- All four prompt formats score 0/16 on every task: 256 proposals, 87 unique
  checks, no parse errors or unresolved judgments. The independent audit passes;
  the large-correction-effect criterion fails. This control does not erase the
  observed construction failures or establish a new training mechanism.
- Raw token inspection finds every no-boundary response (128/128 across neither
  and legacy) first generates BOS, while native/both never do (0/128). Decoding
  with skip_special_tokens conceals that generated protocol token.
- In the preceding closure comparison, unchanged C1 starts all 160 responses
  with BOS; the three adapters start none of their 480 responses with it. All
  24 training response records omit BOS. Record this measured interface change,
  not a claim that it caused every transfer failure.
- Exact no-intervening-BOS head probabilities are not probabilities of the visible
  strategy when generation can first emit an invisible BOS. Qualify the earlier
  initiation interpretation accordingly. Its literal likelihoods remain correct
  for their specified token sequences.
- Future C1 adaptation must place BOS in the authenticated native prompt and
  validate the full prompt/response boundary. A prospective native-format
  adaptation comparison is justified by this discovered confound; a new paradigm
  claim or unqualified GRPO capability-loss inference is not.
- Job 1400589 releases its def-zhijing H100 after 9m23s. Publish raw training
  tensor evidence and all token banks needed to reconstruct the BOS analysis.

### D-162 - Test native-boundary adaptation with old-adapter crossover controls

- The authenticated interface discrepancy and concealed generated BOS motivate
  a prospective learning correction. Reuse the exact eight-example curricula,
  32-update settings and ten evaluation tasks; no new mining or seed/epoch sweep.
- Train native hindsight/executable/transport independently from unchanged C1.
  Evaluate these, unchanged C1, and exact saved legacy executable/transport
  adapters under identical native prompts. The two old adapters get no updates;
  their exact saved probes must match after reload. Total 960 fresh responses.
- Retain closure and representation gates and add a training-interface gate:
  native training exceeds its same-representation legacy adapter by >=4/16 on
  two new tasks including an arbitrary-function target. All judgments must
  resolve for a gate to pass. Preserve previous failed gates and limitations.
- CPU token checks authenticate 24 training records and ten evaluation prompts.
  Response IDs are identical to prior training; native prompt IDs equal the old
  IDs with leading BOS removed and proof-boundary BOS appended. Full joint
  encoding matches the split. Both reused adapter hashes match their receipts.
- Freeze source before GPU execution. If corrected learning remains weak, stop
  this small curriculum/representation branch under this budget instead of
  continuing adjustments. An interface correction is not itself a new paradigm.

### D-163 - Native crossover fails all gates; close the small closure curriculum branch

- All 960 fresh responses and 610 unique checks pass independent accounting.
  Native executable training solves five new-target responses across three cells;
  legacy executable solves seven across five cells under the same native prompts.
  Both transport adapters solve zero new targets. Preserve all twelve accepted
  programs and their complete universal Lean contracts.
- Closure, abstraction and training-interface gates all fail. No native compiled
  arm beats its legacy-trained counterpart by the required +4/16 on any new cell;
  the largest advantage is +2/16. This is no reliable native-training rescue.
- Six response judgments correspond to five unique verifier timeouts; two other
  responses fail parsing. Preserve these categories. Even an optimistic resolution
  cannot satisfy the numerical gates, independently of the all-resolved requirement.
- All 44 fixtures, native token checks, three saved new adapter equality checks
  and two reused adapter reference probes pass. Training/test bytes match the
  earlier protocol. This resolves the planned correction comparison without
  revising historical results or treating prompt correctness as scientific novelty.
- Close this eight-example mathematical-law curriculum/representation branch
  under the present budget. No further epoch, seed or prefix sweeps. The larger
  research goal remains open and requires a different learning mechanism and
  a concrete prospective result. Do not claim a revolutionary paradigm.
- Job 1400728 releases its def-zhijing H100 after 31m58s. Publish all five actual
  adapter dependencies, raw continuations/verdicts, frozen source and recovery
  instructions; exclude bulk parent weights and optimizer state explicitly.

### D-164 - Test whether failed model experience admits verified cross-attempt joins

- Leave the closed constructor curriculum untouched. Investigate complementary
  fragments in the historical C0 train archive instead: 32 fixed all-failure roots,
  32 original attempts each, at most 128 byte-preserving joins per root.
- Use only exact model-written prefixes/suffixes; no authored mathematical repair,
  external successful proof, new tactic, goal-string equivalence or test-set data.
  Original, fragment-only and within-attempt-deletion controls separate composition
  from simply removing a bad line. All theorem/environment checks remain intact.
- Freeze selection and joins before fresh verification. This is CPU-only signal
  acquisition, not an RL result. Require four fully resolved roots and eight
  accepted distinct joined bodies, with all simple controls rejecting, before
  considering a separately registered learning experiment. Do not extend a null.
- Register per-command and per-root limits, all raw protocol exchanges, independent
  fresh-process confirmation of positives, and continuous GitHub publication in
  research/FAILED_EXPERIENCE_JOIN_2026-11-24.md.

- Operational amendment before execution: Trillium rejected the CPU-only request
  (no job created), requiring one or four GPUs and disallowing explicit memory.
  Use the existing one-H100 Python keeper/manual SSH pattern under def-zhijing;
  release immediately after CPU checks. This incurs a GPU allocation despite no
  model computation. Panel, four workers and scientific limits remain unchanged.

### D-165 - Investigate recoverable work in natural failures across model stages

- User designates failed-proof recoverability as a new research direction.
  Preserve same-target repair, changed-target hindsight and joining as distinct.
- Recover and authenticate C0/C1/C2/C3 pass@128 proof banks; use a frozen
  literal single-line sibling screen as a descriptive discovery proxy.
  Record rates and limitations in FAILED_PROOF_KNOWLEDGE_2026-11-25.md.
- Acquire public small-model natural rollout data before new sampling. Keep
  raw datasets local, track pinned inventory, do not pool incompatible
  verdicts or treat unverified labels as new Lean results.

### D-166 - Track specific pre-RL near misses instead of aggregate failure rates

- Freeze all distinct rejected C0 bodies with literal one-line accepted
  sibling; track any exact known corrected sibling and the original failure.
  Separately track multi-line retained scaffolds with at least two unchanged
  lexical lines. Do not equate syntactic identity with semantic strategy.
- First-64 discovery and independent last-64 C0 observation calibrate
  finite sampling versus first-64 observations from each trained checkpoint.
  Full 128 comparisons remain descriptive. Report equal-root weighting.
- Exact correction recurrence improves for C1; strict scaffold recovery
  declines versus C0 resampling. Preserve explicit contrary cases and
  ambiguous edit categories, no causal erasure claim.
- Apply same frozen definitions to the public released V1.5-RL comparison
  with four-draw controls; it cannot isolate training because protocols differ.
  Acquire matched WM8 SFT/GRPO raw candidates, but do not use internal predicted
  feedback as Lean labels. Independent EPFL-LARA 4B/7B/8B labelled corpus
  provides a further separate generalization check.

- D-166 completion: in each frozen pre-RL accepted-support stratum the
  strict scaffold unobserved fraction rises versus independent C0 resampling;
  exact correction recurrence for C1 rises in each. No uniquely rare-strategy
  erasure claim follows. External public V1.5-RL four-draw comparison remains
  sparse and does not replicate the gain. The EPFL-LARA compiler-labelled
  external benchmark confirms strict near misses in all three independent
  small provers; an observed Goedel->DeepSeek corrected scaffold in ProofNet
  supports cross-model recurrence, not learning transfer. Record nulls,
  provenance and complete evidence without new compute.


### Deduction versus witness construction — November 25 user-designated direction

- Inspect actual rollouts and distinguish the operation required from the outer
  logical connective. Separate candidate selection, mathematical validity,
  proof closure, and admissibility; retain ambiguity.
- Authenticate and compare C0/C1/C2/C3's fixed pass@128 output banks on identical
  statements. Lexical strata are descriptive; seven of nine outer existential
  roots are unsolved in every policy. The factorial-square case isolates
  two recognizable valid expressions and measures their observed acceptance,
  not a causal witness-substitution effect.
- Preserve examples and all selected attempts; existing right-triangle
  substitution and local-invariant comparisons establish different mechanisms.
  Prior literature and actual public rollout evidence are catalogued in
  research/DEDUCTION_WITNESS_CONSTRUCTION_2026-11-25.md.
- No new generation, training, or verifier calls. If a future controlled
  pre/post-RL comparison is registered, use a matched P(X,Y) family with the
  witness fixed versus unknown, unchanged Lean, native prompt authentication,
  and independently selected evaluation tasks.

### D-167 - Isolated mathematical-speculation CLI pilot

- User requests Luna Low vs Terra High, with conditional escalation.
  Freeze eight exact-answer mathematical problems independent of Lean RLVR.
  Preflight missing local GPU and Lean pinned runtime; do not change historical
  verifier or attempt to claim natural-language derivations kernel-certified.
- Measured 1/8 vs 7/8; no escalation. Freeze seven valid teacher insights
  and matched-count control prompts before running hinted arms. 1/7 in both,
  no rescue. Two pre-registered sharper content diagnostics also fail.
  Record one proof-quality improvement and same-method observations.
- No new model training or inference-acceleration claim. Keep separate branch;
  report measured null rather than extend it solely to obtain a positive.

### D-167 - Test frozen HELP composition using Luna Low/Medium via CLI

- User selects Luna Low/Medium for the first frozen experiment. Current work
  branch is work/mathematical-speculation, separate from historical Lean RLVR.
- New four-root core Lean 4.9.0-rc1 pilot, no Mathlib due absent local
  cluster environment. Use the existing downloaded pinned arm64 toolchain;
  all fixtures must independently verify before any model calls.
- Fixed K=3 Medium arbitrary typed proposals and direct proofs, Low bare,
  isolated and bundle continuations; same independent partner bank reused
  for counterfactual exposures. Charge all requests and actual verification.
  No task-specific aid, no filtering by usefulness, no training. See
  research/FROZEN_HELP_LUNA_2026-11-26.md.

- Frozen HELP pilot D-167 terminal result: entire-target delegation dominates;
  60 primary calls and 3 registered diagnostic calls complete, no training.
  All 75 saved Lean judgments independently rerun. One independently generated
  general reverse lemma verifies after removing only its stray binder name.
  Isolated diagnostic Low succeeds 2/3 with local omission controls rejecting.
  No evidence of composition; no compute-matched superiority claim. Preserve
  the main result, format failure, corrected-format diagnostic and proof-use
  failure on tree separately.

### D-168 - Lean mathematical speculation and idea-only cost diagnostic

- Correct the earlier natural-math pilot by using pinned Lean and frozen
  MiniF2F roots, independent of the historical training path. Selective
  Mathlib imports differ from the historical full environment; record
  rejected header fixture and fix before model generation.
- Freeze all eight Low ideas, three divergent Medium ideas, three checked
  teacher facts, then eight idea-only plans before respective handoffs.
  No model escalation after Terra High establishes a 4/8 versus 0/8 gap.
- Charge both model calls. Neither handoff variant increases success or
  reduces sequential time versus Terra direct. End this pilot without
  additional repetitions; retain the separate learned routing hypothesis.

### D-169 - Cross-platform numerical replay for longer subset-sum panel

- Trillium CPU job 2938839 output all 72 registered 60,000-update runs,
  then exited 1 in the final aggregation assertion because the original
  local Apple Silicon step-600 logits were compared bit-for-bit with AMD
  EPYC output. The original 48 prefixes have **zero** mismatches in all
  sampled evaluation, reward-hit and exact-hit checkpoint counts; the
  maximum absolute step-600 logit discrepancy is 2.858824288409778e-15.
  All 16 sustained/late-switch fork pairs on the same compute platform
  reproduce their first 600 updates exactly. NumPy is 2.4.2 on both hosts.
- Preserve the original failed job, all source scripts and the complete
  per-run artifacts. Aggregate them offline without another training run.
  Treat cross-platform float64 logits as numerically reproduced if maximum
  absolute difference is within 1e-12 (zero relative tolerance), while
  requiring exact equality for all observable integer checkpoint outputs,
  task data, source hash and same-platform paired forks. This tolerance is
  many times larger than the observed few-bit roundoff yet negligible for
  Bernoulli sampling; report numeric rather than bit-exact reproduction.
  No learner, task, reward, optimizer or run budget is modified.
- See research/experiments/subset_long_trillium for the preregistration,
  original batch script, scheduler evidence, recovered aggregate and audit.

### D-170 - Tree-polynomial normalized policy-gradient constant-group bug

- Job 2956895 (snapshot 6f0f8dc) completed 186 runs/24,379,392
  verifier calls. Strict independent replay detected 32 normalized-PG
  runs where update counts exceeded nonconstant objective groups.
  The independent reconstruction matches 16,120 extra updates exactly
  to isomorphism-singleton batches. Repeated floating scores can produce
  nonzero NumPy standard deviation through mean-rounding, yielding
  artificial equal-sign policy updates. This is a trainer bug, not
  merely cross-platform replay tolerance.
- Preserve submitted source hashes and all original results. Do not
  use affected normalized-PG comparisons as clean intervention evidence.
  Binary PG, exact raw-score PG (no observed counter violations), CEM,
  random and search arms unaffected by this observed error.
- Add explicit equal-objective group guard before float normalization
  and a regression test. Rerun all 33 normalized-PG runs (including the
  one without reported extra updates) with identical config/seeds/budget
  to restore matched controls. The motivating question is whether
  score-induced star collapse and no-success result survive the fix,
  not improving statistical significance. No other trainer changes.

### D-171 - ACSolverX released checkpoint metadata length mismatch

- Pinned upstream 6a12515fe1d95178a483b76d5553266e61122417,
  checkpoint 610model/1000: solve_data saved shape (157217,96)
  differs from released AC19_extended.txt count 156762; unchanged
  upstream loader raises ValueError when constructing the restore target.
- For the frozen transport audit, restore the exact saved metadata shape
  rather than pad/truncate data or alter trained policy weights. Restrict
  claimed index provenance to the first 634 verified benchmark-prefix
  entries; independently replay every selected stored witness under
  native and elementary AC operations. Do not assume remaining saved
  indices align with the released data or claim full upstream beam
  reproduction. Record actual shapes, counts and replay failures.

### D-172 - ACSolverX saved path/index replay mismatch

- In the D-171 frozen audit the checkpoint marks 607 of the first 634
  entries solved; initial independent replay against released positional
  roots validates 352 and fails 255. Native replay is being checked
  separately. Do not silently reinterpret indices, edit the verifier or
  infer that all saved paths correspond to released roots.
- Parent selection was registered to require both native and independent
  successful replay. Restrict to that explicitly verified subset,
  report rejections and the resulting selection bias, and preserve
  the model and action distribution unchanged. No claim of reproducing
  610 reported beam solves. If native/independent disagree, investigate
  before evaluation.

- D-172 resolution (same session, before panel inference): native JAX
  replay validates all 607/607 flagged roots. The independent checker
  had assumed lexicographically minimal cyclic rotation, whereas the
  pinned padded masked-Booth implementation can return a different
  orientation (e.g. (-2,-1,-2) rather than (-2,-2,-1)), which changes
  subsequent packed action indices. Mirror actual native orientation
  in the independent scalar transition replay, keep mathematical
  canonicalization separate for split deduplication. Corrected scalar
  replay also validates 607/607; no exclusion of flagged roots for
  the earlier mismatch. No upstream code or weights changed.

### D-173 - Maturation timing local smoke versus Trillium common fork

- Local Mac smoke of the AC timing panel fails strict equality of
  recomputed common float32 weights against previously archived Trillium
  weights. This is a cross-host training reproduction discrepancy, not
  evidence that a specific numerical tolerance has been validated.
- Permit a clearly labeled integration-only local smoke with one update
  per block and equality check bypassed; do not include its metrics in
  scientific results. Keep strict equality required for all actual
  Trillium common checkpoint weights, preserved optimizer reconstruction,
  and within-seed forks. If cluster equality fails, stop and diagnose.

## 2026-11-30 — Dyck causal suffix diagnostic cross-host roundoff

Noise-generalization job 2981028: the Dyck test failed before training
because logits from geometrically identical local suffixes differed
by 7.45e-9 in float32 on AMD/NumPy while Mac results were bitwise equal.
The suffix inputs themselves remain bitwise identical. The intended
test is causal indistinguishability before information can propagate,
not bitwise equality of BLAS reductions across hardware. Changed only
the logit comparison to rtol=1e-7, atol=1e-8; no learner, verifier,
reward, seed, data, or scientific setting changed. Five local tests and
actual CLI smoke pass. Retry only the missing Dyck panel; preserve
other job outputs and failure log.

## 2026-12-02 — Published looped-model release versus paper settings

Fan et al., ICLR 2025, `looped-tf` pinned
33650c3c0cec3dd1d466b32489aaf30df4bda796: Appendix F discusses an
EMA factor 0.9999 as helpful for parity/binary sum, but released parity
YAML omits EMA and the schema default is False. The explicitly reduced
CPU pilot follows the released YAML (no EMA) in both arms; no claim of
exact paper reproduction. Documented after cross-reading source and
appendix during the already registered run; no settings changed.
Kohli et al., COLM 2026, `Loop-Think-Generalize` pinned
bb22b192977b1b136fde985c8e7a2392d172d97a: paper adaptive criteria
KL<.01/entropy<3 differ from released helper defaults KL<.5 and
entropy<3+12/50. Predeclared evaluation reports both criteria as distinct
non-oracle metrics, plus fixed-loop curves. No silent choice based on
held-out performance. See respective pilot READMEs.

### D-AlphaCNOT-20261203 — historical reward/protocol discrepancy

Pinned public AlphaCNOT revision `d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3`.
Public legacy `main_train.py` default is 17,500 updates with Hamming/n
informed penalty and identity reward +1. Released all-to-all five-wire
checkpoints record 500,000 updates and protocol labels
`column-excess-informed-reward-v3` / `two-environment-minus-one-reward-v4`.
The historical exact trainer is unavailable; the protocol string by itself
is not proof of a reward formula. Current public validation uses Hamming
for informed and −1 per nonterminal step for final mixed phase. Frozen
audits compare both plausible shaped definitions. Any continuation here
uses current unshaped mixed reward as a controlled NEW experiment, not an
exact historical reproduction. Resume original optimizer only if safely
decoded and mapping validated; otherwise matched reset explicitly recorded.
No Gold roots or exact optimal paths enter training. Prior source-style MCTS
reproduced current validation source settings, not unverified historical
training. See `research/experiments/alphacnot_deep_20261203/training/PLAN.md`.

### D-GL4-depth-selector-20261203 — flat-return numerical residual
Original tied GL4 policy and first learned budget selector use float32 standardized returns with epsilon denominator. Independent replay of selector reveals 8,966 of15,482 constant-return groups had nonzero float32 residual advantage. Preserve original frozen core and record discrepancy; rerun selector only with exact zero for constant returns and identical other settings. Corrected result .4730 optimal mass vs .4746 original, fixed4 .4623. Original core not claimed to satisfy exact zero flat-advantage invariant; this is a new exploratory circuit task, not primary Lean trainer. See looped_access/RESULTS.md.

### D-AccessTopology-20261203 — released topology checkpoints use legacy terminal field
Access council frozen AlphaCNOT L4/Y4 checkpoint files are legacy packaged schema, contain `config.terminal='identity'` rather than newer `config.terminal_mode='identity-only'` used by prior all-to-all checkpoints. Their official filenames/directories are top-id and README defines those as exact identity. Both config reward fields are uninformed. Preserve checkpoint weights unchanged, accept only explicitly matching legacy identity field (or newer identity-only field), use same exact identity verifier and source-defined topology action order. First loader assertion failed KeyError before policy inference; no training or results were produced. This is a frozen diagnostic, not historical trainer reproduction.

### D-Access-proof-20261203 — duplicate theorem occurrence in retrospective access audit
The original matched evaluation archive has 59,904 rows, 467 theorem/context groups, including mathd_algebra_141 twice (256 rows, candidate indices0..127 repeated). Initial new audit asserted exactly128 per group and stopped. Preserve prior track_near_misses.py convention: first128 in original file order, then candidate-index order, verify original hashes, theorem/context/environment fixed. This is an evaluation-only audit; never construct a training blocklist. No new verifier calls or model changes.

### Manuscript work, 2026-12-03 — BFJ GL5 benchmark discrepancy
The literal Theorem 5.3 C++ transcription yields 2,376,038 tight GL5 cases, single-orientation variant 2,344,718, versus published Figure XII 2,313,398. Exact distance histogram matches all 9,999,360 states. We do not silently tune the baseline to reproduce the publication. Preserve both transcriptions and compare missing-control against the stronger literal theorem (combined 3,300,218 tight, zero violations). [Details](experiments/paper1_gl5_bounds_20261203/RESULTS.md).

### 2026-12-03 — Online dual-moment baseline numerical replay discrepancy
The original signed seed archive and current exact same-protocol source path differ in two action slots of a single invalid failed proposal (all admitted actions, roots/budgets/validity and rewards identical). Final parameter max absolute difference 8.94e-8, exact q deviations <2.1e-7. Strict historical bitwise assertion failed; do not claim exact historical replay. Preserve both original and actual completed arms; a technical rerun solely recovered the missing report and matched the actual completed arm bit-for-bit. No scientific parameter or source choice changed. Report current six-arm comparison as internally controlled evidence with historical authentication caveat, not a clean registered historical replay pass. See research/experiments/frontier_online_dualmoment_20261203/RECOVERY.md and RESULTS.md.
