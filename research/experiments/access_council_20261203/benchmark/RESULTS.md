# Actual constrained AlphaCNOT: dynamic frames and delayed local departures both culled

## Exhaustive small topology test

Released legacy exact-identity L4 and Y4 checkpoints; explicit source topology action order, verified loader discrepancy D-AccessTopology-20261203. Full independent GL4 BFS (20,160 states each), diameters15/11. Legal graph automorphisms2 (line),6 (star), combined with inverse/transpose gives8/24 static frames. Every state/action map checked against exact transition table, including left/right action exchange; all distances invariant. Exact numerical shortest-hit DP for T1/2/4/8 under native, static random frame, oracle max static frame (diagnostic), frame persistence .25/.5/1, conjugation-only and all-frame mixing. One neural call per action conceptually; full static logit census used for exact DP. Left/right assembly mathematically legal; no free hardware gates.

Best static L4 pass@64 mean .9999061 vs best dynamic .99990694. Y4 both1.0. Gold4 also effectively solved. Static-starved criterion (max over every static frame and temperature pass@64<.1) finds only2 L4 states, zero Y4. Dynamic rescue zero. No meaningful aggregate improvement.

Raw L4 starved roots5609 and6250 are equivalent, both d8. Maximum static q=.00126488 at T8, dynamic best q=.00123962; T1 dynamic1.73016e-18. Even optimistic per-decision oracle choosing best frame yields T1 q3.41739e-18. Exact autopsy: universal **first-action** suppression in all eight frames (max total optimal action probability3.41739e-18). After legal first deviation, native tail virtually perfect. Uniform one legal first gate then static T1 tail q=.1666598, two-prefix .0555513; forcing any later step yields ≈1e-19. This is exactly the trivial prefix-access case, not a compositional mode-switching consequence. Verified path [1→2,0→1,1→2,2→3,2→1,1→2,0→1,1→2] for root5609; raw all-frame probabilities and matrices in autopsy.json. Cull dynamic representational mixing.

## Outcome-triggered larger L6 departure audit

Parent requested actual larger constrained model delayed access census, not undirected scale. All100 author Gold6 matrices, actual released L6,8 legal frames. Same initial exact incumbent mean23.39 gates from shortest solved frozen greedy frame. Compare 20k policy call cap per root static temperature/frame portfolio, exhaustive 1/2 initial action choices across all frames and greedy closure, exhaustive delayed single-action deviations (prefix depth≥2) from actual solved greedy frames and greedy tails. No exact distance supplied; strict incumbent improvement only.

| Arm | Final mean | Improved roots | ≥2 gate improvement | Logical queries | Unique rows | Forced actions |
|---|---:|---:|---:|---:|---:|---:|
|Static T0/1/2/4/8|23.34|5|0|2,000,000|848,286|0|
|Root 1/2 prefix|23.33|6|0|1,623,827|521,988|152,000|
|Delayed departure|23.34|5|0|1,211,223|305,432|1,569,077|

All five delayed improvements (depth2,2,5,5,9) also found by both ordinary controls. Root98 only prefix improves26→25, other arms26. **Zero delayed-only gain**, no ≥2 improvement in any arm. Registered gate ≥10 unique late wins and≥3 roots with3-gate gain decisively fails. Cannot infer mathematical optimality: simple independent sum of cut off-diagonal GF2 ranks yields lower bound average15.67, no root incumbent reaches it. This bound follows because each neighboring gate crosses exactly one cut, changes only one corresponding off-diagonal block by rank at most1, while within-side gates preserve that rank. The measured solver is robust to these search explorations, but not established near true mathematical optimum.

Independent raw audit verified all complete successful candidates on all64 inputs, both framed and native backtranslation; static23, prefix29, late19; every logical query and forced-action count reconstructed. Fresh T6 prepared input not run; no meaningful new access intervention follows from these data. No new training.

## Provenance
L4/Y4 local exact census and autopsy. L6 staged on Trillium with matching source hashes; debug submission rejected because another user debug job3012627 active (no allocation or job ID). Identical local runner used6 workers;25.01s aggregate runner wall. Smoke root0 excluded from final100. All full candidate gzip files stored in larger/L_runs and independently audited. Actual source revision d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3; metadata/weight hashes per input summary. No external file backups beyond compact artifacts; no policy weights modified. Reports deliberately retain negative results.
