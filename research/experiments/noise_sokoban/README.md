# Native push-Sokoban: generalizing internal-noise training

Registered before smoke. Hypothesis: independent internal noise during six recurrent thinking ticks teaches a computation that extrapolates to more ticks and longer-distance/multi-box Sokoban configurations even after noise is removed. Distinguish this from action-logit exploration using matched logit perturbation and fixed-budget ordinary control. This is actual push Sokoban, not full DRC reproduction. Native primitive moves walk or push a box; each model action chooses a legal push (walking is executed along deterministic shortest legal free path to the required standing cell). This removes walking search but preserves irreversible pushes and all push-order decisions; verifier replays native primitive actions independently. Terminal score is 1 if all boxes on target before push horizon; no progress or distance reward. Goal and environment distribution fixed across arms; only internal-noise mechanism changes.

Small randomly generated solvable boards, reverse-pull sampled from solved states. No generating walks, solver states or solution information available in training. Exact bounded BFS used to select training configurations with 1–3 minimum pushes, held-out fresh 1–3, longer 4–6 and two-box 4–6. Test on heldout distributions with noise-free 6/12/18/32 ticks. Fixed horizon 6 pushes (absorbing terminal and deadlocked states, padded compute). This is a small accessible benchmark, not evidence about Boxoban full benchmark.

Shared tanh graph recurrence, floor-node observations wall mask, goals, boxes, player reachable cells; reachable-cell mask is exact legal push accessibility (not a solution oracle). Candidate push readout uses cell embeddings for box, destination, required standing cell and shared role vectors. Train with REINFORCE, group-centered terminal only. Pair seeds and task draws, budget same. Native six-tick performance primary, longer tick extrapolation secondary. If ordinary baseline cannot learn, report no useful test rather than selecting on noise outcome. Exact board semantics and evaluation trajectories replay independently.

Cluster startup recovery: job 2978499 had an UnboundLocalError from
shadowing the banks function with the name of an evaluation variable.
All 12 arms failed before training. Renamed local variable (no scientific
change). Added subprocess CLI smoke across all three modes and ran
100-update fixed CLI (same1 60/64, same2 58/64, long1 33/64,
long2 35/64 at six ticks). Five tests passed. Retry only Sokoban.

## Retry results and verification

Original scheduler attempt failed before training due to local name
`banks` shadowing the board-bank function. Renamed the local variable;
added an actual subprocess CLI test in every mode. No experimental
condition or budget changed. Retry results under ../noise_sokoban_retry.

All 12 policies independently reloaded, every one of 192 sampled
evaluation panels replayed through exact primitive move verifier,
identical scores. All resolved training settings (ignoring mode, seed
and output file), training/heldout task bank hashes, update, episode
and padded recurrent tick counts matched. Each arm has 288,000
episodes across four seeds; note noise requires additional Gaussian
RNG work (not equal total machine work): typical fixed ~59s / logit
~59s / noise ~73s per seed. This is a recurrent-tick and environment
attempt matched control, not exact wall-clock matching.

Evaluation counts pooled across four seeds; each cell n=1024
(256 board-policy sampled episodes per seed):

| Split | Fixed6 / Noise6 / Logit6 | Fixed12 / Noise12 / Logit12 | Fixed18 / Noise18 / Logit18 | Fixed32 / Noise32 / Logit32 |
|---|---|---|---|---|
| same1 |1013 /1000 /1012|696 /678 /777|676 /744 /715|646 /721 /666|
| same2 |997 /992 /993|706 /709 /704|627 /745 /638|587 /705 /596|
| long1 |906 /911 /900|310 /154 /534|323 /314 /375|344 /305 /356|
| long2 |852 /843 /828|382 /272 /460|310 /373 /346|325 /385 /321|

All arms learn high native competence and substantial success on
heldout 4–6-push boards, so this is not reward starvation. But noise
does not produce robust deeper inference improvements. Most models
degrade greatly when recurrent computation is extended. Same-scale
noise at18/32 modestly improves over fixed, long-path outcomes mixed,
noise distinctly worse at12 ticks. Individual seeds differ strongly
(e.g. fixed44 retains much more extrapolation than noise44; logit42
retains strong extrapolation where other arms fail). Do not infer
arithmetical signal propagation findings automatically generalize to
Sokoban planning. This uses push macro actions with exact legal
walking, not a full DRC benchmark replication.

Audit: `OPENBLAS_NUM_THREADS=1 python3 audit.py` replays all panels and
writes audit.json. No further training.
