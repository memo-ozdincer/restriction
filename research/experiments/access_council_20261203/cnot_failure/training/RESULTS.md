# Terminal-reward failure-conditioned acquisition on actual released AlphaCNOT

**Narrow positive learning consequence with strong caveats.** Failure-conditioned native-score training improves actual native hard-task heldout probability relative to T1/T4/T8 while retaining most ordinary competence. Strict preregistered Pareto gate narrowly misses (all-state competence loss2.161 percentage points vs strongest original T1, cap2.0). No further scaling. Strong original algebraic-frame inference remains superior; no general optimizer or novelty claim.

## Setup and real reward acquisition

Actual frozen GL4 mixed identity AlphaCNOT initial weights identical across arms (prior zero-update baseline). Fixed160 updates ×16 roots ×128 proposals =327,680 per arm. Each update8 hard roots from prior154 q<1e-4 rare class,8 ordinary competent roots from7986 category5/6 q≥.99 pool, excluding all7194 states in any heldout/Gold full algebraic orbit at root selection. Hard root split unchanged (20 train,9 heldout orbits). Strict terminal binary identity within fixed category5/6 budget, no exact-distance action labels, process supervision, or reset. Exact all-state DP only eval after training.

All sampled trajectories visiting actual forbidden heldout/Gold state excluded from gradient. Failure trie also **never excludes invalid paths**, avoiding test-state information modifying proposal distribution; this causes repeated invalid-path mass and lower valid hard sample count for failure arm. Same roots and actual categorical uniforms per arm; terminal objective unchanged, proposal/estimator differ. Ordinary T1/T4/T8 use their own temperature log-score; failure-only samples native conditionals excluding only verified failed valid complete paths within each group, retains successes, resets trie each group/update, then uses **biased native-score GRPO** without importance correction. Full Markov state logits precomputed once per update each arm, all weights trainable. Manual residual-network backprop exact source snapshot previously verified against JAX.

| Arm | Valid hard proposals | Valid hard rewards | Hard mixed groups | Valid easy rewards | Easy mixed groups | Optimizer updates | Process seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
|T1|150491|0|0|153845|0|0|69.99|
|T4|151958|4875|63|152996|245|139|71.20|
|T8|146900|13175|450|145892|999|160|71.52|
|Failure-only|77844|60805|391|153693|53|148|75.82|

Per category163,840 total proposals. Actual failure hard valid fraction47.51% (substantial contamination restriction effect; retain and account invalid episodes without exclusion); ordinary hard valid fractions≈90–93%. Failure creates much higher verified hard reward exposure despite fewer valid proposals. Every arm exactly1,843,200 logical active decisions,3,225,600 actual full-policy forward rows. Backward nonzero rows T1=0,T4=4732,T8=33049,failure9978. Extra failure operations:17,150 valid failed path exclusions,58,130 unique trie prefix nodes accumulated,1,843,200 trie action decisions,94,751 repeated invalid episodes. One same-node concurrent process time comparison, not controlled equal-wall timing.

Independent packed legal replay every1,310,720 complete proposal across four arms, all per-group valid reward counts, mixed groups and all logical decisions exact; every valid failed path distinct within actual failure group. Full raw actions and all final weights saved.

## Native learning and retention (primary endpoints)

Numerically exact finite-state shortest-hit DP across all GL4, separate heldout91, Gold100 and full graph. Single fixed paired seed and finite panels (not Monte Carlo estimates or population confidence).

| Arm | Heldout native q | Heldout greedy exact | q≥.001/.01/.1/.5/.9 counts (of91) | Gold q | Full GL4 q |
|---|---:|---:|---|---:|---:|
|T1|4.20e-7|0|0/0/0/0/0|.98897|.98436|
|T4|.01087|1|2/1/1/1/1|.99000|.98376|
|T8|.13853|13|17/15/13/13/12|.99965|.97337|
|Failure-only|**.19313**|**18**|21/21/20/18/16|.97856|.96275|

Hard heldout mean gain+5.46 pp vs strongest T8 and only−1.06 pp full-graph competence relative to T8. Relative to best ordinary T1 full-graph .98436 loss2.161 pp, narrowly exceeds registered max2 pp; therefore gate fails by.161 pp. All-state and Gold≥.90, hard q≥.10 and≥10 greedy pass. No scale. Prior reset specialized all-state competence .359/.236, Gold.421/.273 while new failure retains.963/.979 (different mixed easy stream/budget, not direct isolated mechanism comparison). New method is useful native access evidence but cannot claim strictly dominates ordinary continuation or repeat-free general training recipe.

## Frozen multi-proposal consequence

Posthoc exact DP at inference temperatures1/2/4/8, global best envelope per fixed proposal cap (not per-root oracle). Both trained failure and T8 stronger at T8 inference for N≥4.

| Arm | Best pass@32 | Best pass@128 | Best pass@1024 |
|---|---:|---:|---:|
|T1|.2252|.4271|.7156|
|T4|.2336|.4278|.6838|
|T8|.3909|.5513|.7759|
|Failure-only|**.5033**|**.6669**|**.8474**|

Native q≥.01 overlap T8/failure:12 both,3 T8-only,9 failure-only,67 neither; q≥.9 overlap9 both,3 T8-only,7 failure-only,72 neither. Six actual heldout roots have exact greedy solution under failure but T8 native q<.01. Frequency counts and all q trajectories in posthoc.json. Strong original random legal frame policy already solves91/91 by3 in frozen actual sampling and exact pass@4≈.996; this remains decisive broader inference veto.

## Raw actual delayed bottleneck witness

Heldout root14603, exact category6, matrix rows [1101,1011,0111,0011] in column order. Native shortest-hit q initial T1=1.58149e−18, T4 final5.668e−23, T8 final1.890e−25, failure-trained **.999957**. Best T8 inference q over temperatures≤8 only .0008355. New greedy legal trajectory states [14603,6723,2041,438,64,6,0], action IDs [0,5,11,9,7,5] = [0→1,1→3,3→2,3→0,2→1,1→3]; independently verify all16 inputs. First action probability1 in all arms. **Second** action at exact residual6723: original1.58e−18, trained T4 5.67e−23, trained T8 1.89e−25, failure-trained.999957. All later new probabilities near1. This is actual delayed native access acquisition on a heldout root rather than first-prefix rescue or reweighting only at inference. Six such greedy witnesses saved; the chosen root maximizes final failure q among T8-native-failed actual greedy solutions, thus illustrative not distributional.

Actual early positive training witness update1 group0 root6236: verified d5 sequence action IDs [7,11,5,3,7], first action native p2.98e−19, native full log mass−42.658, remaining allowed log mass−42.495, actual terminal positive advantage+.378. The same path's final native log mass−19.858 (large increase but still rare, unlike heldout example; no overclaim of per-trajectory reliable consolidation).120 early hard positive witnesses with native logp<-30 found among fixed first-success raw witnesses; first8 retained in posthoc result.

## Provenance

Job3013361 def-zhijing debug, tri0458 192 CPUs, COMPLETED exit0,1m30s. Remote /scratch/memoozd/rrl/access-cnot-failure-native-20261203/. Source hashes identical local/remote. All final/initial weights, full sampled action and validity arrays, logs, group summaries, fixed witnesses, inputs, evaluator, full finite per-root q, plans and checksums retrieved locally; remote RESULT_SHA256SUMS all passed. No further training or queued jobs for this thread. Narrow positive experimental consequence of failure-conditioned native-score RL; explicit biased estimator and prior conditional nonreplacement methods mean no novelty claim from sampling arithmetic alone.
