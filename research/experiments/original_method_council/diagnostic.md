# Frozen computational compatibility: individual historical traces, then a live pilot

2026-12-02. Registered [frozen cross-checkpoint plan](checkpoint_handoffs/PLAN.md) before running. This is a trajectory investigation; no claim of original learning mechanism. Exact same native pointer tasks and terminal correctness used throughout.

## Critical individual case: both models have literally the same wrong trajectory

Independent seed44 hard-tied terminal RL checkpoints t550 and t600. Fresh diagnostic bank, native 8-key four-hop problem, item24. Start key 12; mapping edges on the true path are 12→10→9→5→0, continuing 0→3→12. Complete eight-key mapping: 0→3, 3→12, 5→0, 6→6, 9→5, 10→9, 12→10, 13→13. Input row order and full traces archived in compressed output.

| Execution | Hop 1 | Hop 2 | Hop 3 | Hop 4 |
|---|---:|---:|---:|---:|
| Exact symbolic path | 10 | 9 | 5 | 0 |
| t550 only | 10 | 9 | 12 | 10 |
| t600 only | 10 | 9 | 12 | 10 |
| t600 first 2 → t550 remaining 2 | 10 | 9 | 5 | **0** |
| t600 first 3 → t550 final 1 | 10 | 9 | 12 | **0** |

The handoff transfers the actual opaque hidden query, NOT its decoded key. The recipient computes immutable input rows under its own encoder and uses its own block and final decoder. At hop3, **both producer and recipient decoders classify the transferred state as 12**, yet the recipient's next hop returns 0 rather than 10 (the symbolic successor of 12). No value 5 is manually given. Handing across t600's encoded input rows as well produces the exact same two rescues. Moving the cut to hop1 and reversing direction rescues terminal-only with query transfer and every hop with full transfer. This is not final checkpoint selection; neither independent trajectory has the correct final answer. It also is not proof that the hidden state had an internally represented key 5, or that recurrent state is equivalent to a symbolic pointer. Strongly motivates avoiding an externally defined intermediate correctness target.

The number of recurrent calls is unchanged. Results are **post-observation characterizations**, not a deployable selector. A learner permitted to sample these executions could receive the original terminal reward, but the frozen result does not show it can discover such handoffs.

## Additional native examples: both independent failures and independently correct but incompatible

Seed44 t250 vs t300, cut1 (fresh native bank).

| Item | Exact trajectory | t250 native | t300 native | t300 prefix→t250 suffix |
|---|---|---|---|---|
|182|5,2,0,11|5,2,5,2|5,2,0,10|**5,2,0,11**|
|252|14,15,14,15|14,15,9,10|14,15,14,14|**14,15,14,15**|
|238|7,10,12,3|7,10,12,3|7,10,12,3|7,10,12,10|

Item182: mapping has 7→5→2→0→11→9→7; all first-hop decoders agree on 5. Recipient alone nonetheless fails at hop3; with producer's opaque state it executes the whole path. Item252 is a two-cycle; the composition need not be a long sophisticated algorithm to be informative. Item238 is important negative control: both native computations work with the exact correct entire trace, and crossing creates an error although all first-three readouts remain right. **Matching observed computational traces is insufficient to ensure compatibility.**

The six unique RL native (snapshot pair, example) rescues from query-only handoff are item118 (seed42 t550→600), item253 (seed43 t250→300), item175 (seed43 t550→600), items182/252 (seed44 t250→300) and item24 (seed44 t550→600); direction/cut and every trace are in archived results. This is six of nine total pair-example opportunities where both independent diagonal terminals fail, across all fixed seams, not six of a selected sample. CE had zero pair-example opportunities on these native banks, hence no comparative inference that RL alone permits rescue. Query handoff damages 79/2935 native RL pair-examples where both diagonals succeed, under at least one of the fixed directions/cuts. Six unique rescues are rare in absolute terms (24×256 pairs across objectives, 12×256 RL). Training mostly already solves these native tasks; there is not evidence yet of abundant additional native gradients.

## Same number of hops, genuinely new long path

Seed43 RL t0/t600, OOD16 15-hop single-cycle item2. Cross after hop7, t600→t0, full latent rows.

- Exact: `4, 6, 15, 7, 5, 0, 3, 2, 9, 11, 14, 8, 13, 1, 10`
- t0: `4, 6, 15, 7, 5, 0, 3, 2, 9, 2, 9, 9, 9, 9, 9`
- t600: `4, 6, 15, 7, 5, 0, 3, 2, 9, 11, 7, 9, 11, 7, 5`
- Cross: `4, 6, 15, 7, 5, 0, 3, 2, 9, 11, 14, 8, 13, 1, 10`

Both conventional algorithms execute the entire first seven steps, independently acquire a late error, and then loop. Crossed version has every hop correct. Another item14 was correct for both through hop10; t0 correct through hop14 then stuck at 7, t600 loses at hop11; the same t600→t0 seam7 completes every hop. Not just a terminal coincidence. But OOD labels are not legitimate training reward here. The next diagnostic must test fresh native rewards, not train on these heldout examples.

## Frozen panel accounting and guardrails

All six seed/objective trajectories, four fixed checkpoint pairs, 256 examples each bank, 3 native cuts, 5 OOD cuts, each direction with query-only and full transfer (192 panels, 768 crossed executions, 196,608 example executions). Same-version continuation negative controls matched all ordinary trajectories exactly. Independent symbolic array-index oracle matched the prior audit's dictionary oracle. Source checkpoint hashes matched archived reference, local CPU 19.23s, no GPU. See [results](checkpoint_handoffs/results.json) and [raw per-instance paths](checkpoint_handoffs/traces.json.gz), script and manifests for complete outcomes including failed controls. All events below are non-independent repeated seams of same input/pair; use for exact characterization, not p-values.

| Bank/continuation | Query rescue | Query both-win→fail | Full rescue | Full both-win→fail |
|---|---:|---:|---:|---:|
| Native RL | 16 (14 whole path) | 99 | 15 (14 whole path) | 68 |
| Native CE | 0 | 20 | 0 | 6 |
| OOD RL | 1149 (700 whole path) | 470 | 1434 (976 whole path) | 423 |
| OOD CE | 280 (167 whole path) | 145 | 292 (172 whole path) | 127 |

Native RL query rescue with wrong boundary decoder: one event/item24, every transferred-state observation is provided as raw latent tensor. There are six unique sample/pair rescues across seams. OOD query-only native-diagonal-fail rescue covers 584 of 1923 unique RL pair/example opportunities (407 unique seed/example); CE 160 of 2017. OOD query crosses spoil 194/331 same-pair both-success cases under some cut, CE 63/475. These counts do not establish a selection rule: any claim about a model choosing where/how to cross would require fresh unassisted evaluation and training without access to heldout labels.

## Within-model control: encoder/readout drift isn't required

Registered [follow-up](checkpoint_handoffs/BLOCK_PLAN.md) **after** case24 discovery, then ran all six weak-soft four-block source snapshots (seed42–44 RL/CE), first block 0 and last block 3, comparing repeated single blocks, a single switch in either direction, and ordinary periodic schedule. Encoder, decoder, immutable encoded rows and weights do not change. This separates actual submodule compatibility from across-version encoder/decoder drift. Native periodic schedule already solves at least one of each triple (no both-block AND periodic triple-failure opportunities), so no claim of a new native reward from these same-version controls. OOD has substantial exact triple-failure rescues: 256 of 419 unique RL model/example opportunities, 45 of 459 CE. For RL 487 crossed successes where all three baselines fail, including 314 whole-path correct (repeated event count across seams). CPU 3.45s. [Panel](checkpoint_handoffs/block_results.json), [all paired raw traces](checkpoint_handoffs/block_traces.json.gz).

Example: seed42 weak-soft RL, OOD item8, switch from block0 to block3 at hop1. Truth `10,3,0,14,5,2,11,7,9,12,6,4,1,15,8`; block0-only `10,3,0,14,5,2,11,11,11,11,13,11,11,3,0`; block3-only `10,3,0,14,5,2,11,7,9,12,6,4,4,1,14`; original cyclic `10,3,0,14,5,2,11,7,7,9,12,6,4,14,15`; cross `10,3,0,14,5,2,11,7,9,12,6,4,1,15,8`. Thus even a one-hop alternative prefix can enable a much later reliable mathematical procedure while equal decoded values conceal incompatibility.

## Interpretive outcome

The strongest observation is not "stale states are good" or "swapping blocks improves performance." Raw trajectories exhibit **an observable equality of failing computations but latent inequality of their useful continuations**. Both versions emit the same incorrect symbolic sequence, yet actual latent states differ in whether they permit a correct continuation. This extends the Lean and reversible search observation: a correct future depends on a computation's *actual implementation*, not just its observed outcomes. It also falsifies a universal conservative stability criterion. For sample24, forcing boundary 3 to match the human-declared key would discard a native successful continuation.

Could a new method let a model discovered during training expose its own alternate implementations rather than use a human-selected prefix? Candidate exact protocol is the live A/B handoff documented in the council; tests below. No novel claim: related recurrent-state staleness is a serious precedent even if this exact terminal-signal purpose is different.

## Executed live handoff miniature (not expanded)

[Registered before running](checkpoint_handoffs/LIVE_PLAN.md) in direct response to native item24. Replayed original seed44 hard-tie RL run exactly through t550, including optimizer and RNG. Then 25 pairs (50 updates) using original native problem generator, exact final answer reward, optimizer, sampling budgets. Each pair uses fresh A and B; B performs standard update. Ordinary arm recomputes A completely after B; stop arm computes detached same-version A prefix after B; live arm computes detached A prefix before B then resumes with updated parameters. Cut floor(h/2); h1 unmodified. Old/new diagonal logits and sampled actions audited using the same uniforms per A group; never used for training. Ordinary endpoint hash **exactly** historical t600. All three arms start from identical model+Adam hash and use identical data/noise/action digests. No heldout state, goal, reward, route, or result used for training.

| Arm | Actual attempts | All train successes | All mixed groups | Split A mixed (h≥2) | Split A wins (h≥2) |
|---|---:|---:|---:|---:|---:|
| Ordinary | 9600 | 9449 | 17 | 6 | 3938/4032 |
| Same-version stop | 9600 | 9447 | 17 | 6 | 3938/4032 |
| Live old→new | 9600 | 9423 | 21 | 8 | 3920/4032 |

The live arm's own fresh same-version A comparator has 6 mixed groups; its old comparator has 9. **No** live native A group was mixed when both diagonal groups were homogeneous. No sampled live A success occurred where both old/new sampled outcomes failed with the same random uniform. No greedy-native cross-only completion occurred. This is a negative result for the desired *newly available terminal success* mechanism on these batches despite the earlier frozen discovery at 50-update separation.

### Exact raw explanations of the newly mixed groups

Every A sample retains original 8 terminal-action samples, verifier truth, old/new diagonal and live greedy paths. Precisely three live groups have different binary outcomes from their own post-B fresh version:

- Pair4 h3 group18 (target path 8,8,8): all three greedy paths are 8,8,0 (wrong). Fresh new group is 0/8; old group is 2/8, specifically fourth and sixth samples. Live group is exactly old 2/8. This preserves an older stochastic success probability but does **not** discover a new route unavailable to both.
- Pair16 h2 group20 (target 9,10): old path 9,2; fresh new 9,10; live 9,2. Both old/live make 0/8 correct while fresh new is 8/8. One actual optimizer update had learned a capability that the stale prefix prevented it exercising. Entire old/new groups are homogeneous; live does not make them mixed either.
- Pair24 h2 group11 (target 12,8): all three greedy paths are fully correct. Old is 7/8, new 8/8, live 7/8 with same one sampled failure as old. The additional mixed group is made by **degrading an otherwise successful output**, not discovering useful new success.

Thus one of the two extra A mixed groups preserves older weak probability, the other introduces a failure into a fresh fully successful group. Additional mixed-gradient opportunities are not automatically interesting. The decisive raw evidence is the absence of any new joint success in the actual one-update experiment.

### Frozen unassisted endpoints

| Arm | Split4 native4 exact | Split4 long15 exact | Split4 whole 15-hop path | Original long15 exact |
|---|---:|---:|---:|---:|
| Start t550 | 243/256 | 75/256 | 57/256 | 87/256 |
| Ordinary | 253/256 | 102/256 | 88/256 | 106/256 |
| Stop | 253/256 | 103/256 | 85/256 | 102/256 |
| Live | 256/256 | 113/256 | 95/256 | 110/256 |

This is at most a small, unreplicated OOD difference conditional on the selected motivating historical seed, not the predicted new terminal signal. The exact pre-registered test therefore ends here. No further training or larger job.

### Provenance/accounting

Trillium CPU 3006965, def-zhijing, compute partition, tri0226, 192 allocated CPUs (one node), COMPLETED exit0, 25s scheduler elapsed; measured Python elapsed 11.33s. Debug submission was rejected because another user job already occupied debug; first compute submission rejected for 10-minute walltime (minimum15), both rejected scripts/logs retained; final allocation only one job. No GPU. Remote isolated directory /scratch/memoozd/rrl/original-live-handoff-20261202. Source and results checksums verified; source repository commit 147a703e28c5b007059838b6c04f92d57745adf3 with current council work untracked. Script and staged base.py, soft_base.py, source prefix checkpoint, producer reference archive hashes in [source manifest](checkpoint_handoffs/source.sha256). All three arms use 21,504 actual recurrent node-forward ticks, 193,536 attention-pair ticks, 21,888 extra diagnostic no-grad forward ticks (A old/new). Ordinary 21,504 backward-bearing ticks, stop/live 17,088; the latter two are exactly matched. Historical t550 replay done once, native 550×192 proposals, 105,600 historical proposals. Audits consume additional encoder/readout work and not perfectly FLOP-matched to original training (they are symmetric across arms; split arms intentionally omit prefix backward). No training result relies on diagnostic computation. Full [live raw outcomes](checkpoint_handoffs/live_results.json), [scheduler evidence](checkpoint_handoffs/scheduler_evidence.txt), [checkpoint/output checksums](checkpoint_handoffs/results.sha256), compact terminal weights and [independent replay](checkpoint_handoffs/live_audit.json). Independent dictionary/symbolic replay verifies all 75 A group-record bundles and all primary final bank predictions. Local independent NumPy final replay has a single integer discrepancy on secondary stop-arm 16-17-long: archived cluster Torch 70/256, local NumPy 71/256 (same other tick counts, all path not different, no claim of exact tie cause without raw secondary logits). No metric adjusted; authoritative primary results agree, both secondary counts retained explicitly. This is an audit discrepancy, not a silently chosen new upstream config.

## Prior-art veto and open question

- [R2D2 (2019)](https://openreview.net/pdf/387fb2fcee8f74c53cf707a9856f40c458f33933.pdf#page=1) explicitly investigates stale recurrent-state representations caused by actor/learner parameter lag. A live in-flight handoff intentionally produces a closely related condition; even though our verifier-only purpose differs, staleness itself is not an original operation.
- [Training Recurrent Neural Networks via Forward Propagation Through Time (2021)](https://proceedings.mlr.press/v139/kag21a.html) updates during the sequence itself. Our two-task same-terminal-objective interleaving is narrower and different, but novelty over online updates is not established.
- [Revisiting Model Stitching to Compare Neural Representations (2021)](https://arxiv.org/abs/2106.07682) uses frozen bottom/top cross-model compositions to diagnose functional representational consistency. Our unadapted actual same-initialization/recurrence switch and both-failed→correct native examples are valuable raw evidence, not an unprecedented method of discovering neural computations.

Ideas generated and vetoed: (i) make a model choose a recurrent block or checkpoint continuation based on its own hidden state (adaptive routing/latent mixture-of-experts and our own already run scheduler); (ii) cross independently generated latent queries from distinct inputs with equal remaining computation (state transplant/model stitching, risk of human-imposed equivalence); (iii) train a network to produce same symbolic intermediate under independently executable prefixes (imposes the exact representation target item24 falsifies; consistency regularization); (iv) use terminal-agreeing but hidden-different rollouts as a sampling criterion (prioritized sampling and consistency objectives; may collapse useful different implementations). No clean new method emerges from these. The strongest new question remains whether a learner can autonomously exploit alternative implementations of its own **observationally identical** computations without an externally imposed seam, clock, state equality test, or reward change. One-step live handoff failed to make the counterfactual opportunity computationally available. A new protocol would need to address discoverability, not merely demonstrate that a researcher can select a working splice.
