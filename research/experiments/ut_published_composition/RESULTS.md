# Official published composition checkpoint — retention improves, extrapolation worsens

## Completion and exact baseline

Trillium job **3000577** completed 2m47s, def-zhijing compute, one 192-CPU node (four workers each pinned to 24 distinct cores). The actual public 12-hop dynamic RecurrentGPT2Block checkpoint was strictly loaded into the authors' unchanged code, 28,519,680 parameters, no positional embeddings, 50-token padding with last-token readout. Initial 12-hop test compatibility was 49/50 at8 recurrent steps (98%). This is the authors' established architecture and released checkpoint, not our own reduced synthetic model. The frozen evaluation uses 810 prespecified items from their official test_small file, not the full paper test bank; the reproduced baseline is for that subset. No claiming exact numerical reproduction of their entire figure.

Smoke measured a four-loop training batch at 0.706s, so all three terminal-CE continuations received the registered 100 steps with original Adam moments restored (original saved lr6.525e-5; common new fixed lr2e-5). The exact same 3,200 unmodified official train records, original objective, dynamic recurrence sequence (390 total loops), CPU bf16 training/float32 clean eval, dropout configuration and perturbation RNG come from the same weights. All branches received 624,000 recurrent token-ticks and 2,496,000 transformer-layer-token-ticks, 124,800,000 attention-pair-ticks. Each generated 479,232,000 perturbation draws; fixed arm used zero noise. Mean detached latent per-token RMS fixed6.13, noise.1=6.19, noise.3=6.96; mean applied per-loop noise RMS 0/.740/2.383 respectively. Relative perturbation changes hidden states substantially; all three arms otherwise matched.

## Fixed clean inference

Exact top1 counts on identical sampled cases at each horizon, grouped by actual hop complexity. Noise is OFF at evaluation.

| Region | Policy | 8 loops | 16 loops | 24 loops | 32 loops |
|---|---|---:|---:|---:|---:|
| 2–11-hop /200 | frozen |199|199|185|152|
| 2–11-hop /200 | fixed |198|198|180|138|
| 2–11-hop /200 | noise10 |200|199|186|153|
| 2–11-hop /200 | noise30 |197|200|198|187|
| 12-hop /50 | frozen |49|49|49|49|
| 12-hop /50 | fixed |47|47|45|43|
| 12-hop /50 | noise10 |48|48|48|47|
| 12-hop /50 | noise30 |6|47|47|43|
| 13–19-hop /140 | frozen |27|97|94|80|
| 13–19-hop /140 | fixed |43|88|78|69|
| 13–19-hop /140 | noise10 |22|73|65|55|
| 13–19-hop /140 | noise30 |0|23|20|13|
| 20–24-hop /100 | frozen |3|0|1|1|
| 20–24-hop /100 | fixed |3|0|0|0|
| 20–24-hop /100 | noise10 |3|0|0|0|
| 20–24-hop /100 | noise30 |0|1|0|0|
| 25–40-hop /320 | frozen |1|0|2|3|
| 25–40-hop /320 | fixed |0|0|3|1|
| 25–40-hop /320 | noise10 |0|0|3|2|
| 25–40-hop /320 | noise30 |3|2|3|3|

## Non-oracle adaptive halting and retention

The released code and paper appendix use different thresholds. Paper appendix: KL<.01 and entropy<3; released helper: KL<.5 and entropy<3+12/50. Both halt on predicted distributions only, never target correctness. We preserve both, rather than silently choosing one; derived code threshold predictions/halting steps match the actual upstream helper on the separate smoke batch.

| Policy | 2–11-hop persistent from16 through32 | 2–11-hop code adapt32 /200 | 12-hop code adapt32 /50 | 13–19-hop paper adapt16 /140 | 13–19-hop code adapt16 /140 | 13–19-hop paper adapt32 /140 | 13–19-hop code adapt32 /140 |
|---|---:|---:|---:|---:|---:|---:|---:|
|frozen|152/199|199|49|97|98|81|92|
|fixed|138/198|198|47|88|89|71|82|
|noise10|153/199|200|48|72|73|60|64|
|noise30|187/200|200|44|23|23|14|14|

## Interpretation

**No evidence of beating the published model on compositional depth extrapolation.** At the fixed 16-loop horizon the frozen checkpoint scores 97/140 on held-out 13–19-hop inputs; ordinary continuation drops to 88, relative noise.1 to73, noise.3 to23. The noisy arms also lose to frozen and ordinary at the longer horizons and to the non-oracle adaptive controls. Across all arms there is no meaningful gain beyond19-hop in this reduced sample.

An independent **retention result** does emerge on the *already easy* 2–11-hop native tasks: noise.3 has 200/200 at16 loops and 187/200 persistently correct through32, compared with frozen152/199 and ordinary138/198 among initially correct cases. At32, 37 cases become correct relative to the frozen baseline and only 2 become incorrect (same examples). But the same branch is much slower on the 12-hop training boundary: 6/50 at8 loops vs49/50 frozen, then47/50 at16. The slowdown and deeper-composition collapse show that stable late predictions are not sufficient evidence of productive computational reuse. This does not establish a specific hidden mechanism (e.g., lower update speed); behavior is compatible with increased stability at the expense of useful state transitions. The strong adaptive frozen model already solves 199/200 easy cases, hence the late-loop easier-domain effect does not produce superior practical halting accuracy.

These results are an actual strong published-checkpoint negative, not the acquisition failure of our own earlier tiny serialized attention model. Competence existed before the intervention; the negative is therefore informative. No claim that all internal noise methods fail on looped Transformers: this is one released checkpoint, two predetermined relative strengths, one small terminal-CE continuation bank, and one schedule. A future discriminating question may compare perturbation restricted to *post-computation* states with perturbing productive transitions (but care is needed to avoid supplying intermediate supervision or a label oracle). Do not tune repeatedly on these held-out tasks.

## Verification, scope and provenance

Independent audit rebuilt labels by following the actual atomic permutation table from the original train file, verified all selected test labels and indices, all per-item predictions/halting counts/persistence metrics and per-mode bank and compute counters against source records. It did not independently rerun all heavy weights; model readout hook was checked against normal official final logits every eval batch. Source weights were exact across all arms and optimizer moments loaded from the same file. Adaptive stopping rule was validated independently against upstream helper on the smoke; all recorded adaptive answers correspond to the selected fixed-loop predictions. Actual source and output SHA256 manifests retained; the upstream full source train and test datasets/checkpoint hashes recorded in artifacts_manifest.json.

Compact raw JSON and logs in results.tar.gz (archive.sha256); extract to recreate results/ for audit.py. The three ~109MB continuation weights are intentionally not copied into Git or local archives; preserved remotely under /scratch/memoozd/rrl/ut-published-composition-20261202/results/{fixed,noise10,noise30}.pt, SHA256 in results.sha256 and per-record weight provenance. Public originals remain local in /tmp/ut-pub-artifacts-20261202 (temporary cache; redownload from exact public Drive IDs if needed), with verified source checkpoint and selected banks staged on Trillium. Source code pin and checkpoint provenance in README.md and artifacts_manifest.json.
