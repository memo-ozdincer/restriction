# Reduced local i-GSM-inspired equation pilot: retrieval and arithmetic acquisition failure

Trillium SSH authentication expired before submission. The preregistered reduced local fallback ran two paired seed42 terminal-label CE endpoints (tied6 and untied6), with the same 800 updates (12,800 distinct sampled tasks, four identical input copies per task to preserve the RL-compatible budget; 51,200 total proposals). **Neither qualified**; no terminal-RL noise suffix launched. Full 2,400-update two-seed architecture panel remains unsubmitted, not a result. This is not the published symbolic i-GSM dataset or its model, and there is no comparison to Saunshi et al.'s accuracy. The local failure does not establish inability to acquire the task with larger budgets or different architecture.

## Native acquisition and OOD (exact final class, out of 128)

Both models used width32, six calls per training example, identical bank, action, and perturbation RNG draws (noise unused). Tied has 12,485 unique parameters; untied has 55,525. Both run 2,445,312 token-ticks and 19,771,392 attention-pair ticks. Approximate iso-compute in update/token terms; untied has distinct parameter matrices and optimizer cost. No learning signal except terminal answer label. Sampled win/mixed counts during CE are diagnostic, not training rewards. Uniform class chance is 20%.

| Depth D, total equations N | tied6 at6 | untied6 at6 | tied6 at12 | tied6 at32 |
|---|---:|---:|---:|---:|
|0,8|54|43|52|52|
|1,8|26|25|27|27|
|2,8|26|29|24|25|
|3,8|23|22|21|21|
|1,12|30|27|28|29|
|3,12|24|33|22|22|
|4,12|15|16|14|15|
|6,12|26|24|25|25|
|8,12|29|26|30|29|
|3,24|34|24|32|31|
|6,24|31|24|29|29|

See raw curves for every horizon (tied6 through32, untied6 only through6). In particular no meaningful short composition at six loops. Changed-answer paired evaluation D3/N8, D6/N12,N24: tied both-correct 0/64 across both pair families/all panels at registered horizon; untied at most 1/64. Record-order invariance exact greedy for all tested permutations across all measured horizons (max probability abs diff 8.94e-8). This negative control makes clear that an architecture invariant to equation order does not necessarily resolve dependencies.

Training mean CE 1.59696 tied / 1.59782 untied, final100 mean 1.61195 / 1.61170; chance log(5)≈1.609. Native direct lookup is above chance, but composed programs not acquired; test-time extra loops did not rescue them. This is an **acquisition failure**, not a fair test of noise on a competent model or of deeper learned computation.

## Discriminating frozen diagnostic

Pre-registered after observing the acquisition failure: [DIAGNOSTIC.md](DIAGNOSTIC.md). Same native test examples, same exact targets, same weights, same six-loop readout, but remove all oracle-irrelevant equations. The resulting shorter input contains only the query dependency closure. No training, no target value supplied; **oracle relevance is supplied**, so this is not unassisted performance or part of the main comparison. Shorter length is also OOD.

| D | tied full N8 | tied relevant-only | untied full N8 | untied relevant-only |
|---:|---:|---:|---:|---:|
|0|54|**121**|43|**76**|
|1|26|23|25|19|
|2|26|20|29|25|
|3|23|27|22|32|

The primitive constant-read capability exists more strongly than the native task suggests, especially tied. Its failure under distractors is consistent with variable binding/retrieval being a separate bottleneck. Removing distractors does not recover any meaningful D1–3 competence, so retrieval alone does not explain the failure. Next task-specific design should establish one-hop arithmetic and variable retrieval without ambiguity before testing robust compositional progress. No new training launched; don't blindly scale this configuration.

## Audit and operation

Two local Python processes, one CPU thread each. Torch 2.15.0 / NumPy 2.5.5 shared isolated venv; see [environment](local_environment.txt). Exact initial/paired task, action and unused noise hashes and matched node-/pair tick counts preserved. Independent fixed-point symbolic interpreter reconstructs all 25,600 training labels across the two paired streams, all evaluation labels and one-field changed-answer counterfactuals. Independent NumPy/SciPy attention, LayerNorm, GELU and recurrent state replay reproduces 34/34 scored banks at all recorded loops exactly in integer correctness counts; maximum mean true-class-probability difference 2.98e-8. [Audit](audit.json), source [audit.py](audit.py). Parent agent coordinated local fallback due expired SSH, no remote Slurm job exists. Local training times 8.95/10.18s per endpoint, full 10.22/10.74s; no retries or extra training. Source snapshot and result archive SHA recorded. Compact JSON weighs include all learned arrays and full curves; local archive includes both logs and metrics. Full prospective cluster design is in README and sweep.sbatch, not run.
