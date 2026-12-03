# Short native waits teach targeted longer-wait liveness, at expense of static traversal

Registered [plan](PLAN.md) before run. Motivation: frozen native full-cycle vs fixed-point delay with equal endpoints revealed radically different continuation competence. Here all three original qualified **terminal-label CE-acquired** t0 width32 shared-block checkpoints forked with exact optimizer state. New training is terminal RL only, fixed200 updates, 4 recurrent calls per rollout, 24×8 terminal samples per update, 38,400 proposals per arm/seed. For fairness all arms use controlled single-cycle 8-row inputs rather than original IID random-permutation generator. Static, irrelevant same-duration one-swap (leaves actual true path unchanged), or meaningful one-swap wait/release (bridge self-loop). Wait arm only ever sees 1–2 wait ticks. Evaluations use ordinary static original banks and fresh legal waits longer than training. All paired seeds have equal source, base-data/length, action RNG, proposal and attention-call digests. Distinct terminal answers under actual edit schedule are checked by independent exact dictionary and matrix oracle; no intermediate labels, no noise. Extra no-grad trajectories recorded identical diagnostic compute across arms. No GPU.

## Primary target results

Final (F) and *correctly decoded at release AND every remaining suffix hop correct* (R) counts pooled over three seeds ×256 each. Not a claim of statistical significance; all raw per-case traces retained. Delay adds genuine loops at evaluation but not training. Long bank 4 genuine moves plus L wait calls: at cut1, 3 suffix hops; cut3, 1 suffix hop.

| Fresh bank | Initial F/R | Ordinary F/R | Irrelevant F/R | Wait F/R |
|---|---:|---:|---:|---:|
|Train shape total4, wait1|766/766|719/713|712/708|712/707|
|Train shape total4, wait2|746/746|672/671|673/669|703/700|
|8 keys, cut1, wait4|403/338|313/242|296/218|420/393|
|8 keys, cut1, wait8|29/4|43/10|35/9|90/59|
|16 keys, cut1, wait8|24/3|28/4|23/2|61/33|
|8 keys, cut3, wait8|54/53|91/86|70/67|276/274|
|8 keys, cut1, wait16|3/0|21/0|22/0|26/1|
|8 keys, cut1, actual 8-cycle delay|558/535|488/467|546/516|423/390|

### Restrict to exactly the same cases for which *all four* policies correctly decode the release state

This excludes better/worse ability to hold key itself as explanation. All models in each row have reached same expected decoded key; different state histories remain opaque. Counts of entire suffix correct, including actual release correctness by selection. All models do not have to be correct at all prior ticks; separate wait-only whole path count below. Pooled cases not independent across different delay banks.

|Bank|Common scope|Initial|Ordinary|Irrelevant|Wait|Wait only, other three fail|Wait-only entire path correct|
|--|--:|--:|--:|--:|--:|--:|--:|
|8, cut1, wait4|594|258|213|181|318|93|92|
|8, cut1, wait8|529|2|9|9|43|42|40|
|16, cut1, wait8|449|3|4|2|27|26|26|
|8, cut3, wait8|484|33|66|47|197|144|139|
|8, cut1, wait16|454|0|0|0|1|1|1|
|8, cut1, full 8-cycle|427|297|297|337|270|2|2|

For cut1 wait8, common scope per seed42/43/44 is204/213/112 and wait arm full suffix4/35/4 vs initial1/1/0, ordinary3/4/2, irrelevant4/4/1. Improvement concentrated seed43; later-cut one-hop gain present all three. No generalization to arbitrary-length wait, no claim of learned mathematical invariant.

## Individual traces: literal recovery after an unseen wait

**Seed43, 8 keys, cut1 wait8, test10.** Original mapping `4→3→12→2→7→8→6→9→4` starts4. At first move reaches3; edit swaps successors of4 and3, valid permutation makes3→3 (and4→12). After eight wait ticks restores original map. Native truth `[3,3,3,3,3,3,3,3,3,12,2,7]`.

- Initial `[3,3,3,3,3,3,3,3,3,12,12,3]`
- Ordinary `[3,3,3,3,3,3,3,3,3,12,3,3]`
- Irrelevant `[3,3,3,3,3,3,3,3,3,12,12,12]`
- Wait-trained `[3,3,3,3,3,3,3,3,3,12,2,7]`

Same case, all four exact first nine predictions, including all legal wait steps. Only meaningful short-wait exposure gives the previously unseen full three-step correct continuation. This is stronger than terminal match. **Seed42 cut3 wait8, test2**, true `[6,12,8,8,8,8,8,8,8,8,8,14]`, all four entire trajectories exact until final release move; initial/ordinary/irrelevant stay8, wait gives14. No human intermediate target taught it to do that. **Seed44 cut1 wait8 test93** gives analogous `0` held nine ticks and then exactly `13,6,2` only in wait arm; initial/ordinary stay0 after release, irrelevant gives0,4,4.

## Important failure and cost to native static performance

Original static four-hop random exact terminal totals initial767, ordinary707, irrelevant737, wait703 /768. Original static 16-key15-hop cycle: initial237, ordinary289, irrelevant309, wait145 /768; corresponding whole-path correct210/254/262/95. Meaningful wait training therefore reduces ordinary long compositional ability; this is **specialized transfer**, not broad improvement. Exact matched static loss witness seed42 test180:

- truth/initial/ordinary/irrelevant identical `[5,7,9,4,13,3,14,6,15,8,11,12,2,10,1]`.
- wait-trained `[5,7,9,4,13,3,14,6,15,7,9,9,4,4,4]`.

This is the inverse of desired universally reusable operation: new liveness does not preserve old active progression on longer computation. Also full native 8-cycle delay (same total calls) wait-trained suffix390 vs initial535; no hidden assumption that delay alone caused all differences. At unseen16 waits almost all cases across arms fail despite majority of common release keys decoded correctly. A longer training schedule is not approved: do not scale or claim robust reasoning gain.

## Compute and terminal learning signals

Per seed42/43/44 ordinary wins38121/38038/37250 and mixed groups94/87/150. Irrelevant wins38322/38010/37091, mixed51/89/200. Wait wins36629/34235/33532, mixed338/393/506. Mean-centered terminal policy gradients encounter more mixed comparisons with meaningful edits; not all are newly useful successes. Training native-shape endpoint wait2 improves relative controls but wait1 not, and original static capacity suffers. Exactly200 updates ×3 ×3, each 38,400 sampled final proposals and153,600 recurrent block ticks (1,382,400 attention pairs), plus19,200 no-grad block ticks for complete training-path audit. Independent original-base NumPy replay ([audit.py](audit.py), [audit.json](audit.json)) checked every hop across8 key test banks×12 initial/final models, **0 prediction mismatches**, independent exact oracle for all. All collected SHA256s verified.

Trillium CPU job3007465, def-zhijing/debug, tri0098,192 allocated CPUs, completed24s exit0. Remote unique `/scratch/memoozd/rrl/frontier-native-wait-20261202`; torch2.14.1, np2.4.2. [Source and input hashes](source.sha256), [exec log](slurm-3007465.out), [resolved provenance](repo_revision.txt), [scheduler](scheduler_evidence.txt), [all raw outputs and compact weights checksums](results.sha256), [summary](summary.json), [script](run.py). All raw gz files in out/ preserve per-query rows, edit maps, full actual/oracle traces, and per-sample training actions and binary reward; compact final models retained. No training data derived from evaluation cases. No learned judge.

**Decision:** Positive targeted long-wait liveness from 1–2 tick legal waits, but losses on original static long paths and near absence of 16-wait reactivation rule out general compositional improvement. Retain specific mechanisms/trajectories; stop at this fixed pilot. This is an experimentally distinguishable behavior, not a novelty claim for dynamic environment exposure.
