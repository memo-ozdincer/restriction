# TAC optimizer cross-frontier replay — inherited moments reproduce collapse and tail acquisition

**Decisive selected-witness diagnosis:** the *current* explicit negative-credit update is not necessary for the original step-13 collapse. From identical signed pre-step13 weights/moments, an exact zero-current-gradient Adam update loses almost exactly as much competence as signed, positive, or negative current gradients. Clearing inherited first moments prevents most damage in the signed arm. But this intervention also removes the new rare capabilities seen during the coast. This is a retention/acquisition tradeoff, not a general optimizer fix.

Prior evidence: TAC-1a signed vs positive original high-LR paths had diverged before step13, and the previously observed signed step13 training q94.71→80.89% vs positive path97.76→97.43% was not a same-state comparison. F01-G1a's separate prospective 28.52M Kohli gate failed despite clear signed direction sensitivity. The current TAC witness is posthoc selected and cannot reverse that gate.

## Exact authentication

Both 160-update unanchored 3× paths exactly replayed: final parameter arrays bitwise match, maximum error **0.0** for all original recorded training competence, gradient norm, update norm, and fixed-checkpoint scores. Same frozen bank, row union, numpy2.4.2, original Adam. No new proposals or data. Fork point post-step12 of signed path, never the divergent positive path. All original source inputs and output hashes checked.

## Main intervention: same inherited state, then zero gradients

Probability of a native shortest legal CNOT solution (q), exact DP, %; rare n=91, broad n=20,160, training-only n=256. All are previously inspected panels. After first intervention and after ten more exact zero-gradient Adam steps:

| Intervention | Immediate rare | Immediate broad | Immediate training | After 10 rare | After 10 broad | After 10 training |
|---|---:|---:|---:|---:|---:|---:|
| Frozen |1.1016|92.2796|94.7089|—|—|—|
| Positive gradients only |1.2236|80.7387|81.9518|9.8782|65.1164|61.7726|
| Negative gradients only |1.2316|79.3975|80.1935|10.0331|59.1493|57.8737|
| Full signed gradient |1.2290|79.9340|80.8897|9.8913|61.3400|58.7761|
| **Exact zero current gradient** |**1.2308**|**79.9323**|**80.9342**|**10.0990**|**63.5621**|**60.6722**|
| Skip initial update |1.1016|92.2796|94.7089|9.4166|64.7423|61.8870|
| Decay only (clear m) |1.1016|92.2797|94.7090|1.1016|92.2802|94.7095|
| Positive + clear m |1.1011|92.7514|95.1623|1.1004|94.8960|97.4235|
| Negative + clear m |1.1017|91.6390|94.0586|1.1024|83.2892|84.5613|
| **Signed + clear m** |**1.1012**|**92.3091**|**94.7345**|**1.1010**|**91.9522**|**93.9683**|
| Positive + fresh m,v |1.1011|93.3049|95.6847|1.1043|94.9667|97.9786|
| Negative + fresh m,v |1.1024|86.4450|88.1405|1.4642|62.9988|62.1262|
| Signed + fresh m,v |1.1013|91.2279|93.3361|1.2563|76.5451|75.1664|

Skip initial update uses original optimizer counter, so its 10 subsequent steps are the same zero-gradient trajectory shifted by one. Decay-only preserves competence; the source optimizer's explicitly coded 1e-6-per-step decay retained in all arms. Clearing m retains v and scheduled bias correction; fresh resets both moments while keeping same scheduled counter. Fresh and clear m are different dynamics: resetting both can substantially destabilize signed and negative gradients due to changed preconditioning.

Current gradients L2 pos17.6893, neg11.8994, signed15.9107, zero0; dot(pos,neg)=-100.6781, decomposition error L2 2.27e-6 (float aggregation). Immediate respective native weights movement L2 .03136, .03185, .03185, .03087; after 10 extra coasts cum L2 .22356,.22703,.22700,.22005. Frozen norm50.8890. Thus actual first-step signed move ~0.0626% of reference norm, with large competence drop. Neither same-state signed-vs-positive nor negative-only fully isolates original prior history; negative credit still matters under cleared moments and may have helped load the harmful/useful original momentum. We did not exchange original histories' moments at common weights.

## The astonishing raw transitions: same rare finds without current reward

At the initial update, signed and zero-current-gradient both keep rare greedy 1/91. Broad greedy loses **2,888 versus 2,891** previously solved roots (2,875 shared); gains 15 versus 9. Across all 20,160 roots, cosine of changes in q from frozen is **0.999261**, mean absolute q difference .003602; only 35 greedy correctness indicators differ between signed and zero. These are behavioral similarities, NOT parameter-displacement cosine or dimension estimates.

After ten additional zero-gradient steps, both signed and exact zero-gradient arms cross q=.9 on **the same seven rare roots**: 7723,7946,7693,7706,7947,14602,14603. Both gain exact greedy solutions on the same eight rare roots: those seven plus 7993, no initially-correct rare greedy loss. No fresh gradient signal occurred during the coast; the native policy was moving along inherited Adam history. Both positive-only and negative-only first-step arms cross all seven of these q=.9 roots (independently verified directly from the raw arrays). Signed with cleared m crosses none and maintains rare q~1.1%. This is direct evidence that inherited direction can expose existing tail competence while destroying broad competence. It is not proof of new skills, independence of adjacent roots, or benefit at matched retention.

At coast10 full signed vs zero-current-gradient behavioral q displacement cosine .969315, average absolute q difference .038431; broad greedy losses 6,576 and 6,133, shared 5,977. Preserved all per-root transitions, including q-threshold and greedy exact changes. Broader losses and rare gains coexist; no global collapse-only interpretation.

## Direction controls

Signed immediate delta 0.031846 L2 matched to four global directions and their four per-tensor-norm versions (same seed directional pairs, not 8 independent random directions). Broad q across the eight 92.2459–92.3073%, training q94.6790–94.7372%. Greedy correctness lost only 0–1 root. Actual signed broad q79.9340%; opposite direction broad q95.1051% and training97.4126%. At cumulative signed coast10 L2 .22700, matched directions broad q91.5244–92.6297%, training93.9300–95.0636%, rare~1.10%; opposite direction broad95.1193%, training97.5674%, rare falls to .0430%. Actual direction broad61.34%, rare9.8913%. These controls implicate a strongly directional signed tradeoff rather than ordinary local random fragility. No proof of low-dimensional subspace or curvature. All random directions L2 matched and raw norms in records.

Descriptive original post-step12 moments (independently recomputed, exact prestate hashes verified):
- Positive vs signed first-moment norms 7.20791 and 8.72884; dot46.82754; cosine .744279.
- Positive vs signed second-moment norms .585021 and .737013; dot .405438; cosine .940324.
- Weight cosine .99998149, though norms differ. Distinct histories clearly loaded different moments. This does not isolate the earlier signed credit as cause.

## Resources and artifacts

Job 3014415, 2m16s ×192 allocated CPUs =7.253 allocated CPU-hours (single-thread program; allocation coarse). One additional descriptive moment hash audit ran on login as documented small process, 2.56s wall, 2.04s user; scheduler rejected an attempted srun overlap from login, no compute for rejected attempt. No GPU. 151 full-state exact diagnosis conditions, 320 replayed source updates, all branches per PLAN. Input/output SHA256 checks passed; records.json contains 151 conditions and all per-root summary transitions; root_trajectories.npz is the full compact 15MiB exact q/greedy and bank-state action probabilities, included locally with checksum. The raw parameter displacements themselves were not retained; their norms are recorded, so do not infer parameter-vector cosine from behavioral q similarity. Scratch retains source and outputs, original frozen bank unchanged.

**Decision:** no GPU or further run requested. The current negative term is not necessary for this specific event; inherited first moment is the dominant immediate causal factor and explains much of subsequent acquisition/destruction. Current negative-only remains harmful after m cleared; removing momentum may erase beneficial tail movement. F01 prospective scaling failure remains in force; this selected witness changes our interpretation of TAC, not generality or signed-vs-RFT gate.
