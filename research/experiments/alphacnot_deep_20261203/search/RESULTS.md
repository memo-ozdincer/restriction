# AlphaCNOT optimality access — ordinary-search adversarial controls

**Decision: cull a new search-method claim; retain raw policy-access phenomena, with reward mismatch explicitly separated.** Frozen actual released AlphaCNOT policies can be dramatically improved by very simple terminal-verified candidate diversity. This strengthens the user's original general insight (strong tail competence with poor access) but destroys any claim that the observed algorithmic bottleneck requires a novel intervention. No training, no GPU, no nearest-optimal paths supplied to any search. The exact GL5 distance map is used only for generating invertible states / evaluation and exact oracle diagnostics; ordinary candidate selection only chooses the cheapest scalar-verified identity circuit.

[Registered PLAN](PLAN.md) recorded each stage and its outcome-triggered follow-up before execution. Pinned public source AlphaCNOT d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3, released identity-ALL informed and mixed model checkpoints. Original independent allowed-global NumPy checkpoint reader and MCTS implementation reused, no generic external pickle execution or importing unreviewed upstream code. Native Python3.14/NumPy2.4.2 local CPU for greedy, exact DP and rollouts; isolated /tmp/alphacnot-jax JAX0.10.2/mctx0.0.71/NumPy2.4.6 CPU for fresh MCTS. Original 9,999,360-state GL5 exact distance table and Gold shortest-DAG union SHA256 validated. All actual terminal candidates replayed over all32 bit assignments. Full source/model/benchmark hashes from previous standard discovery alpha5_access.json; source paths reused under ../../standard_discovery_20261203/circuits. Model files not copied.

## A. Temperature and uniform-prefix exact probabilities

[Exact Gold per-instance q](dag_results.json). Recomputed T1 and validated against the previous exact oracle table. Among specifically the source-style50-simulation suboptimal matrices, *without any oracle* the exact optimal-completion probability improves when the proposal distribution is diversified at the prefix, or globally at temperature.

|Mode, source-style failures|Proposal|mean single q(opt)|expected fraction recovered with 50 independent proposals (1-(1-q)^50)|
|---|---|---:|---:|
|informed35|native T1|.1091|.271|
| |T4|.1161|.702|
| |T8|.0604|.707|
| |one uniform first gate, then native|.0723|.817|
| |one uniform first gate, then greedy|.0714|.768|
| |two uniform first gates then greedy|.01764|.470|
|mixed17|native T1|.1153|.538|
| |T2|.1336|.802|
| |T4|.09781|.823|
| |one uniform first gate, then native|.1153|.882|
| |one uniform first gate, then greedy|.10882|.849|
| |two uniform first gates then greedy|.02779|.528|

Global uniform exploration fails (mean q≈2.6e-7 overall). Global T4 lowers mean single-rollout optimality over the whole Gold population (informed .551 vs native .651; mixed .361 vs native .734), yet boosts **terminal candidate selection** because the strongly overconfident native proposals are repetitive on difficult roots. This is not evidence that T4 is better for one-shot use; it is a familiar exploration/exploitation tradeoff.

Gold21 informed is genuinely inaccessible to any one arbitrary initial gate + deterministic greedy tail (exact q=0) but uniform first-two + greedy q=.0075: only3 of400 pairs work. The dramatic oracle q2≈1 is not representative of the probability of finding those choices under blind exploration.

## B. Actual verified candidate search, Gold100

[All 50 candidate proposals per instance, paths and compute](rollout_results.json.gz). Fixed independent seed 20261203 before execution. Termination on identity/cycle/16 gates, no optimum or true distance used during proposal generation. Every successful candidate verified independently, shortest successful chosen. Uniform prefix2 samples distinct pairs without replacement; others sample independently. Gold50 MCTS reference one fixed draw per instance from source-style earlier audit.

|Method|Gold informed optimal/100|mean logical policy calls/root|Gold mixed optimal/100|mean logical policy calls/root|
|---|---:|---:|---:|---:|
|Source-style Gumbel MCTS50|65|~450 (both value and policy)|83|~425 (both value and policy)|
|Greedy|65|8.5|77|8.27|
|50 uniform first1 + greedy|90|407.11|95|399.16|
|50 uniform first2 + greedy|64|388.45|65|380.34|
|50 uniform first3 + greedy|20|364.51|22|356.43|
|50 native T1 stochastic|76|423.49|91|416.34|
|**50 T4**|**91**|432.68|**97**|448.31|
|50 T8|88|464.31|64|522.50|
|**All20 first gates + greedy**|**93**|**162.54**|**97**|**159.33**|
|All400 first-two gates + greedy|100|3089.42|100|3026.20|

The exact actual budget isn't identical: MCTS forward supplies both value and policy and vectorized tree mechanics; candidate rollouts use policy only and avoid novel value evaluations, and exact transposition caching reduces actual unique evaluation calls much further. The table reports logical policy visits before cross-candidate caching, eliminating any artificially generous cache budget. E.g. Gold two-prefix enumeration only91470/93822 unique states for all100 roots (inform/mix). Wall ~17s for seven candidate arms, CPU only. The two-prefix exhaustive search uses larger nominal budget than MCTS50 but compares reasonably to MCTS256 × actual length (both policy and value calls). **The main strong control is the 20-gate first-prefix enumeration, not excessive brute force.** All100 terminal solved in all50-candidate arms.

[Full deterministic enumeration and raw best circuits](enum_results.json). An independently implemented full120 legal conjugation test also yielded informed90/mix98 optimal (fixed first20 85/95), matching root's independent orbit finding. This duplicates part of root's broader test, not additional independent scientific evidence.

## C. Fresh non-Gold bank (prospective)

[Registered bank](fresh_roots.npy), seed7712303. Exactly100 uniform random invertible packed GL5 states; reject all Gold and their 480 legal wire-conjugation/inverse/transpose equivalence classes, 46,320 distinct states excluded. No selection by optimal length/difficulty or model outputs. These are fresh with respect to our analysis, not guaranteed absent from unknown original training stream. Independent oracle distance mean8.34.

|Method|Fresh informed optimal/100|Fresh mixed optimal/100|
|---|---:|---:|
|Native greedy|56|72|
|Source-style Gumbel50|66|87|
|50 T1|71|91|
|50 T4|87|96|
|20 first-gate exhaustive|90|93|
|400 first-two exhaustive|97|97|
|one discrepancy at any native-greedy position (full enumeration)|93|97|
|**fixed20 legal symmetry views, greedy**|**95**|**99**|
|**fixed50 legal symmetry views, greedy**|**97**|**100**|

Raw candidate paths [fresh_results.json.gz](fresh_results.json.gz), [source-style MCTS](fresh_mcts.json), [LDS](discrepancy.json), [fixed orientation bank](orbit_fresh.json). Orientation bank fixed seed3004125, same first50 orientation order at every root across both models; first20 nested subset. Simultaneous wire row/column permutation, inverse, transpose, and inverse-transpose are exact graph symmetries (proof: elementary row-add involutions under conjugation relabel controls/targets, inverse reverses gates, transpose reverses sequence and exchanges control/target). Every mapped circuit independently verified on original 32 input assignments. No learned-state modification or supplied solution. Logical policy calls on fresh: first20 enumeration16958/16578, T4 45640/46859, fixed50 orientation44471/43291 vs nominal MCTS50 43800/42350 (both nets). Comparable budgets and broad improvement. Source MCTS100% correct identity circuits, only optimality assessed.

Among fresh MCTS50 failures, 20/34 informed and5/13 mixed have native q0<.001 and adaptive q2>.9. Thus the *observed access gap* generalizes beyond Gold, but so does ordinary cheap symmetry diversification. Exact freshest mean q0/q1/q2/q3 .5706/.9291/.9897/.9999999 informed; .6910/.9619/.9964/.9990 mixed. Prefix-only oracle .5706/.8960/.9705/.9800 informed; .6910/.9254/.9749/.9778 mixed. The average adaptive extra advantage over prefix-only at 2 corrections is only~.0193/.0215.

## D. Last hard residual: does it survive?

[Raw exact forced3 witness, gate probabilities, and rewards](residual42_trace.json). Fresh42 rows [7,24,9,19,4] optimum9, both source MCTS50, 50 T4 and all400 initial-pair greedies fail at10. Informed q0=2.51e-19, q1=5.65e-9, q2=.02386, q3=.9999968. Prefix3 only2.37e-7. This is a **real delayed choice**, not all prefix:

|Step|Gate|Informed probability|Forced by oracle3?|
|---:|---|---:|---|
|0|3→4|4.44e-11|yes|
|1|2→3|.0238572|yes|
|2|3→1|.9999968|no|
|3|4→3|2.37e-7|yes|
|4|3→2|.997948|no|
|5|0→4|~1|no|
|6|1→0|~1|no|
|7|0→3|~1|no|
|8|2→0|1|no|

**Objective mismatch veto:** this 9-gate optimal circuit receives informed discounted reward -11.40898, but the native10-gate circuit receives -9.03871. The shaping rewards Hamming progress, not primitive circuit size. Therefore informed's behavior is consistent with its actual reward preference; do not use it as evidence of missing gradients for optimum.

Mixed same path: first1 p=.014785, second=.89856, third=.773879 (greedy), fourth=.334298 (off greedy), subsequent p≥.9947. Constant -1 step cost reward gives exact9 return -6.80279 vs native10 -7.73476, genuine mismatch between native policy and objective. Two arbitrary discrepancy search solves mixed after ~31,360 logical calls/7753 unique (one fails); informed requires3, ~451,376 logical calls/78,879 unique. This is a known Limited Discrepancy Search control, not an efficient competing solver on these numbers.

**Final falsifier:** all480 exact legal views of this same residual: informed1 optimal view, mixed3 optimal views, all scalar verified. Expensive relative to typical view success but still a direct ordinary search/caching alternative. This rules out claiming they survive known finite diversification.

Other residuals: fresh13 both models prefix2 fails, T4 solves; mixed25 MCTS already solves; informed90 T4 solves. No compelling new optimization method survives.

## E. Literature and decision

* [Harvey & Ginsberg, Limited Discrepancy Search, IJCAI 1995](https://ijcai.org/proceedings/1995/80) explicitly motivates search around a strong heuristic whose otherwise useful trajectory has a few incorrect decisions. Our adaptive oracle and no-oracle discrepancy controls are a quantitative diagnosis of that familiar principle, not a novel algorithm.
* [Danihelka et al., Policy Improvement by Planning with Gumbel, ICLR 2022](https://openreview.net/pdf?id=bERaNdoegnO) establish improvement with accurate action-values. The published AlphaCNOT's learned values and shaped reward are not the exact minimal-gate value function, and strongly concentrated priors can steer finite search away.
* [Kool, van Hoof & Welling, Stochastic Beams and Where to Find Them, ICML 2019](https://arxiv.org/abs/1903.06059) already supplies standard sequence-diversity alternatives. Temperature, prefix enumeration and legal equivalent representations should be baseline controls for any claimed new approach.

**Survives:** native tail competence is real and exactly quantifiable; pure-step mixed objective has specific delayed non-greedy gate failures; severe access gaps recur prospectively. These are scientifically useful witnesses and a compelling reason to study how learning creates policy support suppression. **Chop:** inability of ordinary exploration/search to uncover this capability, broad coordinated-optimality novelty, inference improvement method, informed objective evidence, GPU scale of these frozen tests. Any proposed learning intervention needs no-Gold training, actual native reward curves, and must outperform cheap terminal-verified 20/50 orientation and first-gate search controls (plus source MCTS), rather than be compared only against its weakest native prior.

## Reproduction notes / debugging disclosure

Run audit.py, rollout.py, enumerate.py, fresh.py, fresh_mcts.py in the isolated JAX venv, discrepancy.py, orbit_fresh.py, residual_trace.py. Initial enumerate run failed at typed NumPy shift in conjugation; cast shift to Python int and reran unchanged plan. Initial discrepancy run kept first prefix instead of shorter same-state prefix at equal discrepancy depth, inadvertently missing informed optimal3; corrected exact dominance to retain shortest prefix and reran before final result. Fresh exact shortest-DAG construction logs harmless uint8 root-distance subtract overflow; all neighbors of identity are invertible with distance1, so no invalid255 neighbor enters union. The verifier and native paths were unchanged. Artifact hashes in SHA256SUMS. All controlled runs localCPU; no scheduler/account. Wall~0.8s exact Gold audit, 16.9s Gold proposal panel, 15.0s deterministic Gold enumeration, 20.0s fresh bank and candidates, fresh MCTS few seconds, 8.9s discrepancy and residual views, 3.1s fresh views. No further scale requested.
