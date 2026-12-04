# F01-G1a — exact FP32 prospective optimizer coast: FAIL, directional sensitivity survives

**The registered scale gate fails.** All four checkpoints qualified (short accuracy 139/140 each, long 83–97/140); none met ≥10 pp long net degradation in the actual AdamW coast, at any of 1/5/10/20 zero-current-gradient steps. No GPU escalation or optimizer intervention race justified by this gate. This does not erase corridor F06, nor does it rule out different interventions for actual nonzero-gradient destructive updates.

A smaller but unusually clean **directional sensitivity** finding survived stronger controls. In particular, checkpoint 16 lost 13 previously correct long roots and gained 4, while the same-size structured random perturbations did not change a single prediction. The *sign* of displacement matters, and momentum sometimes helps, not merely harms.

## Registered 16-loop full-vocabulary exact score

Short: 139/140 in every row of all four arms at every horizon (also identical count for every random control). Long: counts out of 140. No model weights learned from evaluation.

| Pre-update | Frozen | Actual 1 | Actual 5 | Actual 10 | Actual 20 | Momentum-only 20 | Opposite 20 | Decay-only 20 | 20-step actual L2 / reference L2 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|0|97|99|95|92|93|93|95|97|0.07216%|
|16|97|97|93|91|88|88|95|97|0.01681%|
|32|83|83|83|82|81|81|90|83|0.01123%|
|48|97|97|103|105|105|105|83|97|0.05241%|

Actual and momentum-only accuracy agree on these primary horizons, unlike decay-only and no-momentum/no-WD, grad=None controls. Last two are bitwise zero displacement at all four checkpoints. There is no evidence for a selective loss >=10 pp from the actual direction. At pre-48 the actual direction improves 8/140 (+5.71pp), while *opposite* loses 14/140 (−10pp). At pre-0 both signs lose modest net accuracy, consistent with but not proof of a narrow directional ridge. Many different roots move in the two directions; not universal destabilization nor proven curvature.

## Raw root transitions at 20 zero-gradient steps

| Pre-update | Actual loss/gain | Opposite loss/gain | Lost by both signs | Exact 16-loop predictions changed (both bands, actual) | Min/max changed by any 12 matched controls |
|---:|---:|---:|---:|---:|---:|
|0|11 / 7|12 / 10|3|37|0–2|
|16|13 / 4|9 / 7|2|27|0–0|
|32|4 / 2|4 / 11|2|15|0–0|
|48|1 / 9|14 / 0|0|20|0–0|

Wrong-to-wrong changes count in the prediction-change column. At 5 steps actual changes are 25,11,7,12 versus zero changed predictions in each set of 12 matched random arms. Across *all* 96 matched perturbations (four checkpoints × two horizons × three control families × four draws), every control retains the frozen long score except pre0 20-step tensor_3, one fewer correct. Global-norm, per-tensor norm, and preconditioner-proxy controls included; relative L2 matching error ≤0.0057% of target norm. This is compelling evidence of aligned, structured functional change, not evidence that stale optimizer momentum is generally pathological. Our biggest effect in the original harmful direction is only 6.43pp net. The stronger original F06 phenomenon did not reproduce at the chosen scale/horizons.

For concrete root provenance, pre16 actual-only losses include official indices 613,663,717,718,719,752,753,758,760,763,815. Roots 767 and 855 lost under both signs. At pre48 opposite exclusively loses 14 roots (613,657,661,663,664,703,717,718,764,769,810,815,818,863), despite actual acquiring nine new correct roots. The raw per-root logs preserve these gains/losses, all predictions and logit margins for recurrence ticks 1–16. These are from reused official test rows, not a fresh independent replication.

## Provenance & resources

- Authentic pinned Kohli checkpoint stored FloatStorage exclusively (inspected serialized tensor storage metadata); restored model and optimizer moments explicitly asserted FP32, nonzero first moments, no autocast. CPU deterministic computation, TF32 off. Exact initial and final checkpoint hashes checked; final 64-update replay hash 43571679561d00bccea9a43b795f1879cd9c704afd2a0137dd0633d8291bd53e and loss error 0.0. Loader restored actual release moments and continuation lr 2e-5 (upstream original lr 6.525e-5); no changes to this replay choice. Four authenticated prospective snapshots retained only in scratch, hashes in captured.sha256.
- Replay+failed loader job 3014045: 1m40s × 192 CPUs = 5.33 allocated CPU-hours; completed actual replay, failed before evaluation due to safe config loader (see RETRY.md).
- Retry 3014054: 13m04s × 192 CPUs = 41.81 allocated CPU-hours, exit 0, max RSS 14,199,440 KiB. Total 47.15 allocated CPU-hours; no GPU. 172 total conditions × 280 roots × 16 loops = 770,560 root-loop evaluations (including negative/reference conditions), no new updates with nonzero gradients beyond the 64-step authenticated replay.
- All remote per-root output SHA256 verified on local copy before lossless gzip compression. outputs.sha256 applies to decompressed originals and replay.json; compressed.sha256 to tracked compact gzip files. Run python3 summarize.py > summary.json to reproduce locked gate from compressed or original rows. Full raw artifact bytes are 4.8 MiB each uncompressed, 1.8 MiB compressed; no model bulk backup. Scheduler logs record account and job IDs, including failure.
- Gate completeness: 43 conditions each × four checkpoints. Eligible all four, passing none. Status FAIL. Keep small but real signed directional phenomenon as a diagnostic observation; do not promote the optimizer-only collapse mechanism at scale on this evidence.
