# Exact cross-frame preparation sharing: why the opportunity evaporates

**Question.** Is the 95% preparation bottleneck a repeated-evidence opportunity rather than just a faster implementation opportunity? The frame-specific permutation determines both argmin tie breaks and first nonzero helper row; equivalent orientation alone does not identify the preparation path. We cache canonical residual row/column bitsets including eliminated zero rows and use exact pivot and helper indices as transition keys. For each frame we re-sort emitted targets by the original permutation, retaining the exact ordered gate stream. Orientation inversion and identical normalized chunk bounds are memoized in both packed arms, so only transition sharing differs within those arms. The full candidate representation (including chunk sizes, mapped gate sequences, residual matrices and every lower bound) is hashed and compared; final winner and gate list must match exactly.

**Job 3027698:** Trillium CPU tri0058, def-zhijing, 27 s allocated, sixteen new synthetic roots, 16 frames per root; 8 concurrent roots. Randomized arm order. 48/48 arm outputs match whole preparation digest, winner ID, length and sequence; independent reverse-gate replay passes 48/48. Timing sums by width (not concurrent makespan); audit hash included equally in these initial timings.

| Width | NumPy prep / wall | Packed prep / wall | Packed + shared-state prep / wall | Shared transitions |
|---|---:|---:|---:|---:|
|128|1.969 / 2.095 s|1.873 / 2.010 s|2.636 / 2.764 s|1,140/15,360 (7.42%)|
|256|7.143 / 7.579 s|11.432 / 11.868 s|14.910 / 15.346 s|1,268/31,744 (3.99%)|

Cache-on slower than cache-off for all sixteen roots. Transition reuse by family and width:
- 128w local 10.47%, block 4.53%, shallow 12.19%, dense 2.50%.
- 256w local 4.52%, block 1.36%, shallow 6.33%, dense 3.77%.

The cache has very little to reuse as width increases; distinct tie choices fragment otherwise equivalent orientations. This sharply limits exact-equal-state sharing, but not more ambitious partial-state sharing or a different candidate construction. No claim about those. Original implementation used Python per-bit transpose updates that made packed dense roots artificially slow; this is an independent representation cost, not the explanation for low reuse.

**Rank-one follow-up:** combine all left target XORs into a column mask, all right target XORs into a row mask, and use adaptive first-nonzero selection. Both packed arms use exactly this substitution. Local preregistered pilot at 256 dense reduced prep including audit from 2.348 s NumPy to 1.207 s packed, while shared 1.429 s despite unchanged 187/3968 reused transitions. 128 block 0.225 / 0.109 / 0.117 s, 60/1920 reused. Optimized CPU panel submitted as job 3027704; pending. Audit hash removed from reported timings in optimized runs. 

**Completed optimized panel job 3027704:** same fresh roots and frames as initial panel, Trillium CPU tri0302; same preconditioned compiler; 48/48 full candidate digest equality and independent reverse replay. Audit hashing time subtracted from reported preparation and end-to-end time for all three arms. Reuse counts identical to the first run.

| Width | NumPy prep / wall | Optimized packed prep / wall | Optimized packed + shared prep / wall |
|---|---:|---:|---:|
|128|1.913 / 2.039 s|0.942 / 1.075 s|1.148 / 1.275 s|
|256|6.982 / 7.421 s|3.482 / 3.922 s|4.226 / 4.666 s|

Packed no-cache improves end-to-end time 1.90× at 128 and 1.89× at 256, preserving the entire portfolio. Cache-on slows compared to same packed no-cache in all sixteen roots again, 21.9%/21.3% preparation overhead at 128/256 respectively. This is ordinary exact elimination engineering, not a new evidence sharing law. The result is a useful baseline for any truly distinct future approach. The scientific implication is that equality-based cross-frame memoization has rapidly vanishing opportunity under the diverse tie-breaking required to generate different candidates. A more ambitious mechanism must share partial obligations, not equal full state; e.g. factor independent blocks or derive a lower certificate directly on a common pre-elimination form. These latter approaches have not been demonstrated.
