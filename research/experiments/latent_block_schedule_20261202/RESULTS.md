# Phase-specialized transformations: replicated hidden capability, generic averaging lead

Job3003240 completed exit0 in36s. 24 archived local endpoints evaluated on fresh shared banks (512 each), and 24 fresh Trillium matched continuations (3 original competent CE prefixes × CE or terminal RL × hard/fixed/offset/IID). Every fresh continuation trains 600 updates on native 1–4 hops only. Independent NumPy replay of 360 selected native/long panels across all48 endpoints exactly matches all integer scores; maximum expected-probability deviation1.88e-5. Exact task/action/noise/schedule hashes, source/final weight digests, compute and actual per-phase counts verified. No OOD-derived training signal.

## Frozen prospective confirmation

Specific previous standout seed44 weak-soft RL had 27/256 normal vs172/256 block3 alone on old bank. Fresh 512 rows, same 16-key single-cycle semantics, new random seeds, 15-hop true target differs at every loop:

| Inference (unchanged trained weights, except averaging) | All 15 hops exact | Final exact | 11-hop changed-answer pair both /447 | Native4 /512 |
|---|---:|---:|---:|---:|
| Normal periodic |22|50|39|487|
| Single block0 |0|18|2|350|
| Single block1 |100|132|124|485|
| Single block2 |229|254|242|505|
| Single block3 |305|330|313|502|
| All-block weight mean |389|400|361|511|
| Normal first1 then block3 |300|332|319|504|
| Normal first4 then block3 |238|257|244|487|
| Random choice each hop |46|88|53|445|

Block3 was identified on the *old* independent bank; the fresh result is prospective for that block. Weight mean is deterministic and uses no labels. All-block arithmetic weight averaging retains the shared encoder/readout and collapses four 35,856-parameter model blocks to one 10,224-parameter model. Same exact number of block calls as normal; no additional inference parameters. Not a proof of algorithm discovery or learned dynamic block selection.

Mean 15-hop exact accuracy over nine CE and nine RL periodic endpoints (all modes retained):

| Source objective | Normal | Native-only selected single | Native-only selected rotation | Weight mean | Random each step | Cutover after4 | Cutover after1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| CE |35.24|38.52|35.44|38.17|35.96|38.76|39.08|
| RL |17.43|29.17|17.49|39.45|19.21|33.70|37.54|

Across all 18 periodic endpoints normal26.33%, best single selected only from native33.84%, arithmetic mean38.81%, OOD-oracle best single37.98% (diagnostic only). Thus the averaging effect is not just choosing the previously selected standout and is stronger for these RL continuations. Weak-soft RL group (three seeds) normal11.98→50.39% averaged. The fixed source checkpoint family is finite and seed-conditioned. No universal model-averaging claim.

## New same-platform phase-exposure comparisons

All primary inference uses fixed normal order, all mean variants only evaluation. Exact mean % over three seeds. Native 4-hop, 11/15 nonwrapping hops, every intermediate correct, changed-answer pairs. Training objective CE is terminal-label, RL is terminal reward from CE-competent checkpoint.

| Objective | Arm | Native4 | 11 hops | 15 hops | All15 | CF both | 15 hops after mean compression |
|---|---|---:|---:|---:|---:|---:|---:|
|CE|hard|97.46|63.54|19.73|15.82|53.39|19.73|
|CE|fixed free|98.63|63.02|33.79|29.30|54.44|40.49|
|CE|random offset|98.83|55.73|30.79|27.08|43.92|30.27|
|CE|IID phase|99.74|67.38|34.18|30.66|56.67|34.38|
|RL|hard|96.42|49.54|22.79|17.97|33.26|22.79|
|RL|fixed free|98.24|38.54|15.62|8.20|22.07|47.20|
|RL|random offset|85.74|15.30|9.38|1.76|5.37|36.65|
|RL|IID phase|92.12|24.61|10.22|3.97|8.58|34.24|

Randomized phase exposure is **negative** under RL, despite exposing all block/phase contexts. Unconstrained specialized phases are more promising if collapsed *after* training: fixed free RL mean compression makes native4 100%, 11-hop82.16%, 15-hop47.20%, all15 44.40%, CF both73.01%. Is this genuinely due to phase specialization or generic weight-space averaging? The follow-up tests held-out independent/temporal averaging controls and RL-only learned scheduler on frozen blocks. No causal noise claim.

Accounting: Trillium CPU job3003240, 192 cores, def-zhijing compute, exact source/inputs hashes checked. Phase exposure is same per-example block-call count; four-block models have more unique parameters, different optimizer costs. All local prior source checkpoints are reused exactly, but new matched controls run on same Trillium numerical backend; do not compare old local continuations as causal controls. Compact archives contain all training weights/logs and frozen metrics. Original archived input weights are already tracked elsewhere (hashes in inputs.sha256 and archive_inputs.sha256).
