# Compiler-terminal-cost training on actual AlphaCNOT GL8 — negative

[Registered plan](PLAN.md), motivated by actual raw rank inversion in the locked frozen compiler-selection experiment. Source released identity-mix GL8 557,368-param policy, weight SHA0941c3a628670052c86153906c75f21bf1f8c65656c64a76a6d1029320d6a082; exact architectures/Adam and manual gradient code from prior checked AlphaCNOT experiment. Fresh 1,024 uniform invertible training roots, 100 disjoint fresh heldout, exclude all prior Gold/random panels as roots. Two arms identical actual sampled T1 terminal RL proposals (8192 each), no MCTS, no compiler actions supplied, binary validity dominates cost. Every valid path compiled with identical deterministic exact five-wire compiler, both arms charged; raw arm discards compiler cost in training only. Native outputs evaluated greedily in same old50 algebraic frames, every valid path compiled and checked, no checkpoint selection.

## Locked heldout result

|Policy|K1 compiled|K4 compiled|K8 compiled|K50 compiled|K4 warm seconds / calls|
|---|---:|---:|---:|---:|---:|
|Frozen source|24.03|18.86|18.31|17.59|.265 /9035|
|Raw terminal training|24.82|19.06|18.41|17.59|.253 /8953|
|Compiled terminal training|24.69|19.02|18.38|17.62|.258 /9011|

Means over 100 locked matrices; failure penalty100. At K1 native solve counts frozen96, both trained95; K4+ all100. Compiler-aware training **does not** meet frozen K8 compiled 18.31 using K4 and is weaker than frozen K4. Compiled-trained K4 vs raw-trained shorter/tied/longer27/48/25, vs frozen14/62/24. K8 vs raw26/54/20, vs frozen20/57/23. K50 vs raw13/71/16, frozen13/71/16. No superiority, and no reason to extend this bounded pilot.

Warm measured K8 wall .529 frozen, .531 raw-trained, .527 compiled-trained. Startup ~.347s frozen, .352s raw, .347 compiled; cold K4 approx .612/.606/.605, frozen K8 .876s. These concurrent CPU timings measured within same full-node allocation, each 8 BLAS threads, include actual per-frame native model calls and complete compiler+verification; no optimized solver lower-bound claim. Previously established frozen compiler-in-loop selection advantage remains separate; do not downgrade that result because training failed. No new same-panel classical competitor; no claim superior classical.

## Training support actually exists

|Arm|Actual valid complete trajectories|Mixed reward groups /1024|Rank reversal groups /1024|Neural active decisions|Gradient backward decisions|Compiler probes|Train wall|
|---|---:|---:|---:|---:|---:|---:|---:|
|Raw cost|8180|1001|485|192649|181158|15,687,732|13.96s|
|Compiled cost|8169|978|498|194253|178759|15,964,548|13.85s|

Each valid raw and compiled complete answer verified on all256 assignments. Compiler+verifier warm call time1.354/1.378s across all valid training proposals. Both optimizer updates64, sampled root/uniform digests match. There is **no initial reward starvation** explanation: near all paths valid, near all groups mixed, many rank reversals. The learned policy never gets rewritten trace actions.

Two actual largest strict ranking reversal examples archived in [rank_witness.json](rank_witness.json) with entire legal sequences and matrix. Compiled-trained update31 root14: raw-selected 23→23 gate path receives standardized terminal advantage **-1.134**; different longer raw25→17 gate path receives **+1.134**. This is precisely the desired reversal, not just theoretical. Raw-trained update36 root6 prefers raw25→24 with advantage+2 over longer raw26→19 with +1. Exact terminal preference changes do occur during training. Yet these local reward corrections do not deliver a better heldout candidate generator at this budget. Compiled trained K50 eval reversals69/100 vs frozen58/100; greater reversals not improved final quality.

## Verification and cull

Independent scalar GF(2) matrix replay ([verify.py](verify.py), [verified.json](verified.json)) checks all16,384 sampled training paths plus all18,900 heldout candidates across both arms and frozen source. Every valid compiled path verifies independently; every invalid path fails; all serialized group advantages, rank reversals, raw and compiled final costs, weight hashes, and proposal/compile counts reconcile. Source/public checksum, manifest, cluster job3012550 (def-zhijing/debug, tri0115, COMPLETED 28s), exact raw arrays and actual final policies archived. 3 parallel processes, compiler built from byte-identical original source. No GPU use or further experiment.

**Cull terminal compiler-cost learning as a useful extension at this pilot budget.** Exact compiler-aware selection already has a useful deployed consequence, but moving that scalar cost into terminal policy training did not improve it. No novelty claim; broad compiler-aware RL has direct precedent. Do not tune/extend absent a genuinely separate observation.
