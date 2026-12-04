# Frozen Deep Thinking premise-change: robust incremental re-entry with one exact age-dependent exception

**Primary large non-reentrance/slowing gate NOT MET.** All three authentic models qualify native (32/32 exact at30 loops). Every model demonstrably re-enters from a settled hidden state, updates the changed suffix, preserves every unchanged prefix bit, and often takes far fewer additional loops than cold reset. Universal absorbing-latch pathology is refuted. Nevertheless, a single exceptionally clear aged-input hysteresis witness survives: on one archived width64 progressive root, after settling, a true premise change fails to change a *single* affected output bit for the entire 128-loop followup despite successful early edit and cold reset.

No training, no modified architecture, no artificial hidden perturbations, no additional run. The task is native prefix parity, not generated prompts or arbitrary latent-state manipulation.

## All fixed settled comparisons: new loops after edit, not total spent

At fixed age W, all roots qualify at each edit (pre correct, no-op correct every future tick, modified native reset exact by W). Median first-persistent correct whole-word tick after edit versus reset from edited native projection. Counts are exact at final W new loops. Positions zero-based.

| Checkpoint | Input width | Edit index | Qualified carry vs reset exact | Carry median | Reset median |
|---|---:|---:|---:|---:|---:|
| Released public progressive w400 |128|16|16/16 vs16/16|49|41.5|
| Released public progressive w400 |128|64|16/16 vs16/16|29|49|
| Released public progressive w400 |128|112|16/16 vs16/16|9|48|
| Ordinary w64 |128|16|16/16 vs16/16|104|108.5|
| Ordinary w64 |128|64|16/16 vs16/16|60|106.5|
| Ordinary w64 |128|112|16/16 vs16/16|16|105|
| Progressive w64 |128|16|16/16 vs16/16|36|39|
| Progressive w64 |128|64|**15/16** vs16/16|22|38.5|
| Progressive w64 |128|112|16/16 vs16/16|6|39|
| Ordinary w64 |512|64|8/8 vs8/8|408|388.5|
| Ordinary w64 |512|256|8/8 vs8/8|233.5|447.5|
| Ordinary w64 |512|448|8/8 vs8/8|59.5|450|
| Progressive w64 |512|64|8/8 vs8/8|140|157.5|
| Progressive w64 |512|256|8/8 vs8/8|81|156|
| Progressive w64 |512|448|8/8 vs8/8|24|153|

Failures counted as W+1 for persistence median. Across all 192 settled edit-case observations, **191 pass**. Every edited reset succeeds by W. No primary 128-bit position reaches the registered ≥20pp carry exact deficit or ≥1.5× median slowdown (maximum slowdown published early edit49/41.5=1.18; one progressive failure6.25pp). At 512 ordinary early-index edit is also modestly slower than reset, demonstrating that warm state is not automatically faster. The strict all-case/always-at-least-as-fast alternate gate is not literally satisfied; the broadly functional incremental update and isolated exception are the actual evidence.

Matched extra compute counts W new recurrent ticks in both carry and reset; the original age A loops are sunk for realistic edit latency. In the total-compute sensitivity, cold reset from modified input is also allowed A+W ticks; each still succeeds. Therefore late-edit speedups are **incremental latency** reductions, not claims warm computation costs fewer total loops than if the final input had been known in advance. At 512 progressive late edit, 24 new vs153 reset loops, total from original start536 vs reset153 (if final premise known initially). At 128 public late edit, 9 new vs48 reset, total137 vs48. Exact raw masks capture all ages/ticks and both comparisons.

## The real propagation geometry

At settled ages, **zero unchanged-prefix errors at any tick across all 192 qualified edit cases**, including the one failed suffix. Updating just one input bit triggers a rightward correction wave through the changed suffix. Example per-position median first persistent ticks (local edit, quarter-suffix, midpoint-suffix, last bit):

| Model / width / edit | Edited position | Quarter | Midpoint | End |
|---|---:|---:|---:|---:|
| Ordinary64 /512 /64 |2.5|104|205|408|
| Ordinary64 /512 /256 |2.5|62|119.5|233.5|
| Progressive64 /512 /64 |3|37.5|70.5|140|
| Progressive64 /512 /256 |2.5|19|40.5|80.5|
| Public400 /128 /16 |3|15|26|49|
| Public400 /128 /64 |3|9|16|29|

Per-bit median last position can differ from median whole-word latency; every bit's first and persistent latency is deterministically regenerated in latency.json. This is evidence of local incremental re-computation and spatially restricted behavioral interference in the learned recurrent dynamics. Does not establish a particular hidden causal subroutine or formal absorbing-state mechanism. Native progressive has approximately three-times faster propagation in same width64 family, ordinary also clearly reentrant. Width400 released model is not directly matched width/loss comparison.

## Exact exceptional witness: official 128-bit root2876, progressive64, input bit64 flips 0→1

- Original trajectory stable exact at ages64 and128; no-op remains exact every test tick.
- Same edited input cold-restarts and solves persistently at tick38.
- If edit arrives at age16 (before original solves), the carried state recovers persistent correct whole word by **22 new ticks**.
- If edit arrives at either age64 or128, **all 64 affected suffix bits are wrong at every one of129 measured ticks (t=0…128)**; every unchanged prefix bit remains correct. Whole word is exactly stale old solution throughout; no brief correct excursion or propagation wave. This is not a mere late error or slower-than-usual recovery.
- Same root/position public and ordinary models successfully revise. Progressive width64 also succeeds on every other tested root/position, including all 512-bit examples. The two aged failures are one same root with two starting ages, not independent failures.

This is an actual semantic-premise/re-entry difference, stronger than generic random-direction perturbation results: robustness of output for old problem can coexist with inability to accept changed problem. It falsifies an unrestricted claim that such recurrent computation is *always* reentrant, but also does not establish prevalence, absorbing mathematical fixed point, or a universal "stable states cannot update" diagnosis. Preserve raw witness as selected mechanism lead, not an optimizer/training method result.

## All earlier-age trials and resources

W/8 and W/2 fixed ages included; early edit before solved succeeds for every model/width/position at final W. Some earlier-age rows are not qualified settled examples because original answer not yet exact. Progressive/public W128 have 16/16 original exact at age64; ordinary only1/16. Progressive64 W512 age256 8/8, ordinary0/8. The second root2876 aged occurrence fails; all other carry endpoints succeed. Raw counts total574/576 across all age/position/case trials, including duplicate age-specific failures; primary paired denominator191/192. No selecting new time horizons.

Authentic width400 published checkpoint SHA081b44d4... from pinned public Deep Thinking source and official data; width64 ordinary/progressive checkpoints from W2 paired supervised training, not new RL models. Source and checkpoint hashes verified, same recall architecture, native manual recurrence and head bit-identical to vendor forward on original and edited smoke. Official labels independently verified by cumulative XOR; edited suffix target independently recomputed. Excluded 248 known older 32-bit IDs and 96 each at128/512 according to prior evidence inventory and seed24610+width; full IDs/input bits retained. The earlier W2b shared512 IDs were not listed in the prelaunch exclusion JSON (summary used shared_ids instead of ids); post-run exact intersection with our eight512 IDs is empty, so no overlap occurred. FP32 source venv torch2.14.1, uv run pinned Python, deterministic CPU. Native trajectory and all recurrence masks preserved; no checkpoint tuning/no training.

Trillium job3014775 completed43s ×192 allocated CPUs =2.293 allocated CPU-hours, max RSS2014MiB. Public recurrent node-ticks4,487,168, head4,514,816, projection9,216; ordinary and progressive each recurrent40,138,752, head40,219,648, projection25,600, plus explicit smoke overhead24 recurrent/head node ticks per input position and8 projection per input position at each evaluated width. Actual worker wall14.47/27.01/26.56s respectively. No GPU. All output SHA256 checked; compact raw archives contain every per-case/per-bit/per-tick error (and input/target identities, hence exact prediction), derived latency.json includes per-root first/persistent and per-position curves. Use python3 analyze.py to regenerate. Stop this experiment; no new run.
