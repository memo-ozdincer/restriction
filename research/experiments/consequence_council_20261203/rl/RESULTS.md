# Terminal reward bundling: negative; reciprocal starvation and recovery

## Initial matched experiment

[Predeclared hypothesis](PLAN.md): exact conjunctive reward across jointly proposed complete task answers may improve acquisition of both operations compared to separately rewarding easy successes. Actual old 44,096 parameter shared attention actor, fixed n4 p1/p2, terminal binary complete-map rewards only, 1500 updates, each 6,144,000 proposals per task. Same physical samples per condition, no row rewards; conjunction forms all 786,432,000 virtual pairs without additional forward or verifier calls by exact marginalization. Explicit joint gradient matches expanded Cartesian score-function test. Original model architecture byte-for-byte copied as baseline.py. All paired conditions have exact matching initialization/root/uniform and compute digests; Torch 2.14.1 on CPU. Two seeds discriminate known path dependence, not a statistical claim. Prior mixed p1/p2 experiment differs in root stream and optimizer schedule, so cross-experiment differences not a causal comparison; current matched conditions are.

|Condition|Seed|n4 p1 cycle/random|n4 p2 cycle/random|n4 changed both|n64 p2 cycle/random|n64 changed both|
|---|---:|---|---|---:|---|---:|
|independent|42|128/128|128/128|128|114/111|110|
|independent|43|128/128|0/47|0|not gated|not gated|
|conjunction|42|128/128|128/128|128|74/90|86|
|conjunction|43|128/128|0/47|0|not gated|not gated|
|alternating|42|128/128|128/127|127|5/3|3|
|alternating|43|128/128|128/128|128|30/42|29|
|staged|42|0/0|128/128|128|not gated|not gated|
|staged|43|128/128|127/128|128|20/19|22|

All denominators 128. **Cull product-reward method:** neither seed improves over independent concurrent reward; seed43 both fail, seed42 ordinary heldout stronger. Ordinary alternating acquires both but weak wider transfer. No novel objective claim. Earlier mixed failure is not inevitable: independent/concurrent seed42 succeeds, alternating succeeds both. Hand-ordered p2-first also not a universal solution: seed42 p1 native completely fails even after enabling p1 reward.

### Raw trajectory surprise: reciprocal starvation

All seed43 arms had identical root and random sampling uniforms. Independent reward's last nonidentity p2 sampled success at update37 (171 total across complete training). Conjunction last at53 (292 total); both continue receiving many trivial identity rewards but never recover. Alternating43 p1 is already almost perfect by100, while nonidentity p2 success stays near zero through ~290; then abrupt acquisition, without p1 loss:

|10-update window starting|Nonidentity p2 actual successes|Mean predicted exact nonidentity q|p2 mixed groups|p1 successes|
|---:|---:|---:|---:|---:|
|260|37|.001413|21|40703|
|270|242|.007254|20|40819|
|280|173|.005825|28|40771|
|290|1033|.033243|51|40825|
|300|5952|.192747|121|40819|
|310|16773|.512189|194|40849|
|320|25923|.776509|175|40809|
|330|29763|.890665|124|40751|

Staged42 is opposite: p2 exact after first phase, p1 overall253 sampled successes, **0/3,072,000 p1 sampled successes during second phase when p1 actual reward was enabled**, and 0 mixed groups. Thus 'easy p1' is not intrinsically easier after the representational/optimizer trajectory changes. This is concrete support disappearance, not just poor final scores. It motivates whether output-interface relearning can recover lost tasks while preserving learned computations, registered in FORK_PLAN.md.

Independent verification of archived 31 sampled batches per condition (253,952 actual rewards), all saved targets via independent scalar walks, all actual reported eval counts, all advantage formulas, all histories and paired compute/identity digests passed (`verified.json`). Initial cluster job3012427 failed numpy import with zero compute; corrected module load only; job3012429 completed31s on tri0342, eight independent workers, runtime ~9s/train. Logs and sacct archived. Large files total ~37MB; all compact weights/traces preserved here.

## Targeted interface reset and actual acquisition of a missing operation

[Predeclared FORK_PLAN](FORK_PLAN.md). Forked the two reciprocal starved endpoints. All five conditions use identical 500 n4 batches / 4,096,000 sampled terminal proposals (2,048,000/task), same roots/uniform digests, both objectives independent GRPO, reset optimizer equally. The output interface is exactly outnorm,outq,outk = 8,448/44,096 parameters. Reset sets those values back to pristine seed initialization; core is untouched at fork. Freeze holds e,key,block exactly byte-for-byte. Native predictions only, no external composition. Source and final exact heldout all widths checked independently.

|Starved source|Fork|n4 p1 cycle/random|n4 p2 cycle/random|n4 changed both|n64 p2 cycle/random|n64 changed both|
|---|---|---|---|---:|---|---:|
|p2 mastered; p1 starved (42)|continue|0/0|127/128|128|25/27|20|
|p2 mastered; p1 starved (42)|freeze|0/0|128/128|128|82/78|79|
|p2 mastered; p1 starved (42)|reset-freeze|0/0|128/128|128|81/84|86|
|p2 mastered; p1 starved (42)|reset-all|0/0|128/128|128|92/87|86|
|p2 mastered; p1 starved (42)|pristine|128/128|128/128|128|11/7|7|
|p1 mastered; p2 starved (43)|continue|128/128|0/47|0|0/0|0|
|p1 mastered; p2 starved (43)|freeze|128/128|0/47|0|0/0|0|
|p1 mastered; p2 starved (43)|reset-freeze|128/128|0/47|0|0/0|0|
|p1 mastered; p2 starved (43)|reset-all|128/128|128/128|128|116/111|108|
|p1 mastered; p2 starved (43)|pristine|128/128|0/47|0|0/0|0|

All denominators128. **Asymmetric result:** freeze+reset cannot recover either starved objective, so the originally hypothesized reuse-with-frozen-core method is culled. But selectively reinitializing the output interface and then training all from a p1-competent/p2-starved seed43 yields a new operative p2 capability, while equal-budget pristine restart and ordinary continuation both fail. This successful branch's head3 has 127/128 complete correct address maps on n64 cycles versus 0/128 for every source head; source head3 already had 5,904/8,192 correct individual addresses, so a partial retrieval primitive was present and gets refined into near-exact local computation, rather than simply decoding an intact one. Native n64 p2 exact116/111 with108 changed pairs, and p1 remains exact. All ten branches train on n4 only. Opposite staged42 cannot recover p1 with either reset, even though p2 primitive generalization improves (source56/62 → reset-all92/87). Only full pristine seed42 learns both, but n64 p2 just11/7. Ordinary continuation decreases p2 wider generalization to25/27, while frozen existing head-only optimization increases it to82/78 without p1 recovery. Dependencies on source state are real; this is not a universal restart recipe.

### Actual reward supports in the rescue

The same seed43 stream has zero nonidentity p2 terminal successes in first100 updates during ordinary continuation (3 total across the full fork); full pristine gets222 in first100,224 total. Reset+freeze gets64 total. Reset-all gets53 nonidentity successes in first10,168,510 in first100,1,467,317 total. Reset restores initial mean p1 expected terminal q from pristine .00441 to .04221 (roughly10x, preserving some useful p1 state despite lost old output decoder); initial mean p2 q .02359 vs pristine .00393, but identity cases contribute to mean. No claim initial q alone explains recovery. The important contrast is reset-freeze identical initial computation/decoder but p2 support disappears, whereas trainable core turns early successes into genuine new primitive.

|Reset-all43 window|p1 expected q|p2 expected q (all)|p2 nonidentity actual successes|
|---:|---:|---:|---:|
|0–9|.1352|.0482|53|
|10–19|.4921|.1395|47|
|20–29|.7882|.2179|138|
|30–39|.9182|.2526|2,463|
|40–49|.9580|.5564|14,492|
|50–59|.9755|.8223|26,269|
|60–69|.9793|.9194|30,455|
|90–99|.9921|.9839|31,561|

No novelty claim of partial reinitialization; this is a targeted intervention derived from reciprocal reward-support starvation, with demonstrably different outcome on identical proposals. Selection after observing two specific pathological endpoints means no population effect estimate. Computational cost to obtain source checkpoint must be counted: this is an incremental rescue from an already-spent run, not proof cheaper total training than ordinary learning across lucky seeds. Frozen arms use fewer backward FLOPs.

[Independent audit](verify_fork.py) covers 90,112 actual archived reward maps per branch, every source/final label (75,264 each), all condition digests, and frozen core/retrieval identity. All passed. Cluster job3012448 completed25s tri0003, ten independent CPU workers; individual train1.7–2.4s, excluding eval overhead. Full raw and weights `fork-results/`.


### Chronological exact replay: where the useful support comes from

[Registered REPLAY_PLAN](REPLAY_PLAN.md), job3012464 completed30s on tri1187. Replay of reset-all43, pristine43, continue43 verifies exact stored training history, sampled actions and rewards/uniforms at all archived checkpoints, exact final parameter digest and all final evaluations. No new parameter search or conditions; extra fixed heldout diagnostics are not used for training. See `replay-results/*/timeline.json`. These data refine the interpretation: source head3 was already 5,904/8,192 correct rows (~72.07%) on n64 cycle queries despite ZERO full native p2 cycle solves; other heads essentially never correct. Reset keeps those intermediate weights. Immediately after reset before any update, p1 native101/128 even with original pristine output interface (full pristine2/128); p2 native0 at every width. Thus source contains substantially useful representations, not a wholly unlearned primitive.

Exact first informative nonidentity p2 reward:
- Reset and pristine: identical root10, rollout26 at t0, ids [525,971,280,879], f=[1,2,3,0], correct fully composed map=[2,3,0,1], actual sampled complete map identical. Its predicted exact probability is .009297 following reset vs .004637 pristine. Both have initial terminal successes, but ordinary fresh training wastes them.
- Ordinary continued starved actor: first nonidentity reward was t348 root10 rollout20, f=[3,1,0,2], correct and actual answer=[2,1,3,0]. Only three such terminal successes across entire fork; no acquisition.

|t (before update)|reset head3 correct n64 rows /8192|reset whole head maps /128|reset native p1 n4|reset native p2 n4|reset native p2 n64|pristine head3 rows|
|---:|---:|---:|---:|---:|---:|---:|
|0|5904|0|101|0|0|179|
|10|6625|0|127|0|0|258|
|20|7236|0|128|0|0|304|
|30|7591|2|128|2|0|268|
|40|7854|10|128|33|0|298|
|50|8042|38|128|107|0|335|
|60|8100|67|128|124|0|350|
|70|8133|82|128|127|0|427|
|80|8146|90|128|128|0|636|
|90|8150|93|128|128|0|927|
|100|8151|94|128|128|3|1110|
|500|8191|127|128|128|116|see raw|

The newly informative terminal reward predates emergence of accurate whole-map head and native solutions, and the approximate head becomes nearly exact. Critically, pristine had MORE nonidentity terminal reward in first ten updates (117 vs53) yet no acquisition; raw success access alone therefore cannot explain this result. Partial learned representations, restored access, and continued trainability jointly matter here; cannot isolate unique causal mediator from trajectory chronology. This is a useful concrete consequence of examining native output starvation in an already-spent training run. Not evidence that resetting all/output-head parameters is new, or that resets generally recover arbitrary missing abilities. The opposite starved checkpoint fails recovery, and all frozen-core hypotheses fail.

## Final decision

- Cull joint product reward as better objective.
- Cull frozen-core output reset as general rescue.
- Keep targeted interface restart as a **specific successful reward-only rescue**, with actual matched baseline failures, exact replay, heldout native width, and partial computational prior evidence. Do not generalize/novelty claim without separate motivating application.
- Keep reciprocal starvation and sudden alternate recovery as raw path-dependence examples, not a universal multitask mechanism.
- No additional experiments. 8 initial +10 fork policies, 3 matched exact replay trajectories, physical sampled proposals 98,304,000 +40,960,000 +12,288,000; vectorized verifier, model forward once per 32 roots, total cluster short debug jobs 31s+25s+30s (plus4s failed import and queue wait; each whole node 192 allocated cores). Actual compute counts in per-run reports and Slurm accounting. No active jobs remain.
