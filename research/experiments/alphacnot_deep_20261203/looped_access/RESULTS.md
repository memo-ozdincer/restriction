# Exact depth access vs learned allocation
Actual local CPU tied Transformer trained from scratch with terminal gate-count reward; 1,600 updates, 409,600 proposals, 399,817 exact independently verified successes. Frozen final policy on 512 uniform held-out GL4 roots: native greedy solve98.63% (not necessarily optimal). Finite dynamic-programming audit of all 20,160 matrices; exact shortest distances diagnostic only; held-out intermediate states may occur in native train trajectories, no held-out reset root or optimal-path supervision. Primary data and full training actions archived in artifacts/.

| Budget (exact distance d used only in diagnostic) | Best fixed per root | Adaptive oracle |
|---|---:|---:|
| 2d | .3715 | .6073 |
| 4d | .5776 | .7219 |

Native depth4 no-override exact optimal probability .5527. Root55754 distance7: all fixed depths1..16 best .00899, budget4d oracle .69993; one exceptional depth .08075. Separate rare actions prefer depth1 and10. But fixed4 best algebraic frame .99169; oracle best96 frame mean .96770 overall. Root5099 adaptive .98286 vs all-fixed .85870 and best frame .72816, a residual specific witness, not a deployable method. T2 best-of32 427/512 vs per-decision depth mixture411, logical costs differ. No new method claim.

## Can the model learn to choose depth itself?
[Registered selector](selector/PLAN.md), frozen core, native terminal reward, hard24-block episode budget independent of exact d, 600 updates×256 proposals. Learned state-dependent selector chooses among {1,2,4,8,16}; no oracle or intermediate training target. Actual gate sampling via cached frozen policy table (no physical transformer inference time claim), logical block calls charged; all153,600 training actions and 32 evaluation proposals per root independently replayed. Initial random and native depth controls.

Numerical audit found 8,966/15,482 identical-return groups gained a spurious float32 constant advantage due to mean rounding divided by epsilon. Same expression used in original core training, so original core is as-trained, not a mathematically exact zero-advantage baseline. We repeated selector with strictly zero identical-return advantage, same seed and no other changes. [Corrected plan](selector_corrected/PLAN.md). Verified every transition, reward, budget and advantage; exactly0 flat residual groups in corrected run. No claim that original core was unaffected by numerical error.

| Policy | Exact optimal pass@1 | At least one optimum /512 (32 proposals) | Logical block calls |
|---|---:|---:|---:|
| Initial learned selector | .2240 | 373 | 374992 |
| Uniform depth selector | .2458 | 387 | 367501 |
| Fixed2 T2 | .2484 | **391** | 251664 |
| Fixed4 T1 | .4623 | 309 | 363184 |
| Learned original | .4746 | 362 | 360945 |
| Learned zero-flat corrected | .4730 | 361 | 361302 |

Corrected learned depth distribution: 95.778% depth4, 3.913% depth2, 0.245% depth1, 0.050% depth8, 0.014% depth16. Original selector's mild gain persists after correction, but learned policy essentially chooses fixed4. Other controls achieve more distinct exact optima at lower compute. Thus **cull adaptive selector as a useful intervention**, retain striking diagnostic separated barriers and collapse to common depth. No further training. The policy could in principle choose very different depths by state, yet terminal reward concentrated on near-uniform depth in this competent frozen core setting. That does not imply all learned controllers fail.

All exact root and path arrays, compact learned params and provenance in artifacts, selector and selector_corrected. Original checkpoint audit arrays for other times remain /tmp/alpha-looped-access-20261203, reproducible using run.py. No GPU allocation for this arm. Agent originally interrupted mid-follow-up due host suspension; root implemented bounded selector. 
