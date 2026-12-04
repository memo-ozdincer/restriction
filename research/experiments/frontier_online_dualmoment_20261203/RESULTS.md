# Online asymmetric optimizer memory: no advance

**Registered gate FAIL (qualified source replay).** Neither removing negative first-moment history nor separating second moments nor making both negative moments memoryless robustly improves native performance in this online AlphaCNOT protocol. Ordinary signed Adam retained the most final broad competence on both seeds, although it too narrowly missed the fixed retention floor. This is a narrow optimizer experiment, not a dismissal of functional geometry as a broader research frontier.

| Arm | Seed 812603 rare % | Broad % | Seed 947221 rare % | Broad % |
|---|---:|---:|---:|---:|
| Signed Adam | 19.3125 | **96.2750** | 22.4782 | **96.0878** |
| Positive only | 21.8167 | 93.8529 | 23.3703 | 95.0949 |
| First-only memoryless negative/shared signed v | **23.5510** | 93.5029 | 23.5149 | 94.9102 |
| Independent dual EMAs | 12.2086 | 95.1460 | 17.9135 | 95.6270 |
| Independent v, negative first memoryless | 21.6835 | 94.4005 | 23.2841 | 94.7960 |
| Both negative moments memoryless (damped sign-like) | 21.5166 | 94.4008 | **23.5444** | 94.7969 |

Frozen broad q98.4361%, rare q0.00004195%; retention floor96.4361%. None meets floor on either seed at step160. The maximum rare advantage over positive-only is +1.7343 pp (first-only seed812603) and +.1741 pp (bothmemless seed947221), far below ≥5 pp on both seeds. This is on-policy own sampled trajectories with exact verifier, 327,680 physical proposals **per arm**; 3,932,160 primary proposals total. All 12 raw arrays independently checked by packed CNOT replay, including invalids, admitted hits, budgets, and group counts. All training roots follow same paired seed schedule, but realized sampled outcomes and update counts can differ.

## Raw behavior: acquisition and retention aren't interchangeable

At seed812603 step40, signed native rare q7.69%, broad96.81%; positive9.40%/94.02%; first-only9.44%/93.24%. The first-only variant stays worse broad throughout the rest of the run, while signed broad recovers from 95.53% step120 to96.28% final. Independent dual EMAs preserve broad96.72% at step80, rare7.69%, but final acquisition is substantially worse and broad below ordinary signed. Seed947221 shows analogous relative retention advantage of signed.

One actual *newly accessed* hard training root repeats across the two dual-EMA seeds: root13609 is never solved by either signed or positive-only same-seed control, but dual solves at update89 and update137, respectively, in each case via exact same six-action path **[5,11,2,10,8,3]**. Dual's other exclusively accessed training roots are [4057,7485,7531] (seed812603) and [4621] (seed947221). This is a real behavioral difference worth retaining, not a demonstration of improved overall competence: both dual models finish with lower native rare and broad than signed.

First-only seed812603 produces two held-out q≥.9 roots absent from both controls' q90 union (13479,14626) but loses four union q90 roots; seed947221 has no such exclusive gains. The remaining asymmetric arms show no held-out q90-exclusive root vs both controls. All root IDs, first-hit updates, raw action arrays, actual native exact DP, and per-root q values saved. No search-specific claim based only on aggregate counts.

| Arm | Hard roots solved (seed1/2) | Unique hard hit paths (seed1/2) | Hard hit proposals (seed1/2) |
|---|---:|---:|---:|
| Signed | 79 / 75 | 106 / 103 | 60,805 / 64,930 |
| Positive | 73 / 78 | 103 / 109 | 59,353 / 63,575 |
| First-only | 75 / 79 | 101 / 108 | 61,903 / 63,156 |
| Dual | 78 / 74 | 99 / 100 | 60,498 / 62,219 |
| Negmemless | 74 / 77 | 105 / 104 | 60,148 / 64,313 |
| Bothmemless | 76 / 76 | 104 / 105 | 60,097 / 64,596 |

## Actual optimizer geometry diagnostics (seed812603)

| Arm | Mean g+/g− cosine | Mean normalized step cosine | Mean pos component L2 | Mean neg component L2 | Cumulative actual delta L2 | Final net displacement L2 |
|---|---:|---:|---:|---:|---:|---:|
| Signed | −.194 | −.414 | .009680 | .007288 | 1.09635 | .63311 |
| Positive | −.053 | n/a | .007285 | 0 | 1.14394 | .62315 |
| First-only | −.071 | −.116 | .009323 | .003798 | 1.17832 | .63251 |
| Dual | −.160 | −.333 | .007895 | .007489 | 1.32728 | .70120 |
| Negmemless | −.084 | −.085 | .007375 | .002743 | 1.18097 | .62072 |
| Bothmemless | −.083 | −.060 | .007469 | .003348 | 1.21752 | .62284 |

Component values include LR and exclude source weight decay; signed components use separately tracked shadow first moments with actual shared denominator (small arithmetic split residual, recorded); actual weight deltas independently measured before/after all updates. Different *online* visited data and gradient geometry confound across-arm moment statistics; do not interpret these as counterfactual direction-matched causal estimands. The data are consistent with signed opposite components cancelling more strongly after momentum averaging; removing negative history produces less cancellation and inferior retention in this experiment. This directly contradicts the simple premise that negative-moment accumulation always causes competence loss. Independent dual second moments alter geometry because original v includes cross-term; first-only preserves that second-moment geometry, while bothmemless is explicitly a damped sign-like term. No unsupported optimizer inflation inference.

All arms computed signed and both split gradients for diagnostics, not a speed-matched deployment implementation; actual total backward rows seed812603 signed29,938, positive32,337, first-only33,698, dual30,678, negmemless31,806, bothmemless32,763, and reported for both seeds. Actual policy evaluations 160×20,160 rows per arm. Equal physical proposal/horizon budget; distinct admitted rows and optimizer step counts remain naturally different.

## Authentication and technical recovery

Primary job3014752 ran 1m39s on Trillium CPU tri0441, one allocated 192-CPU node, 12 parallel single-thread workers via uv using pinned module Python3.11.5/NumPy2.4.2. Job3014742 failed at uv cache permission **before training**, resolved by scratch-local UV_CACHE_DIR without numerical dependency changes. All source/data/weights hashes verified. Primary job trained all arms but strict historical replay assertion after saving signed-seed812603 raw/weights prevented its report write. As documented in RECOVERY.md: original historical vs new signed archive exactly identical roots, budgets, success and validity, all admitted actions; two of 1,966,080 action slots differ in a **single invalid failed trajectory** at update94, group5 rollout118 root7540 (swapped two moves). Final weight max difference8.94e−8, L2 4.53e−6; rare/broad q deviations 2.02e−7/1.11e−7. The strict historical bitwise-authentication condition therefore technically failed; no exact historical replay claim. This is negligible relative to the preregistered 5pp and 2pp thresholds, and all actual run arms used identical protocol, so directional conclusion is qualified rather than discarded. One *technical* recovery 3014763 (1m37s) recomputed only missing report from identical original run seed, validating all raw outputs and final weights bitwise vs primary completed actual run. No additional discovery budget counted, no alternative outcome selected. All original raw and original weights preserved.

## Artifacts and decision

`summary.json` contains all exact paired per-root outcomes and earliest training-root hits; `results/*/report.json` actual metrics each20 updates plus per-update moment, gradient, delta, admitted count details. `results/*/raw.npz` all proposals (compact) independently verified via summarize.py. Final model files preserved locally/remotely, inventoried with hashes. No further LR sweep, GPU, or Lean scaling.

This experiment does **not** show optimizer decomposition is useless in all contexts. It shows the specific proposal that negative history is harmful and should be made memoryless is not supported in this online task; indeed the strongest control on retention is conventional signed Adam. Preserve the repeated dual-exclusive raw route as a local difference in access, but do not promote a new training algorithm absent a larger consequence.
