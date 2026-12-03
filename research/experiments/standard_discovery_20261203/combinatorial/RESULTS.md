# Standard combinatorial discovery round — canonical Gset MaxCut and historical constructive MIS

## Decision tally (strict)

| Lead | Decision | Evidence |
|---|---|---|
| Neural recurrence natively performs coordinated, nonmonotone escape | **SURVIVES as a narrow raw behavioral finding**, not solver claim | G55, original frozen ordinary seed42 draw3; exact 2-flip local optimum10021 at tick293; autonomous score valley10013; higher10022 at377, 127 node differences. Exact 3-flip improving moves exist (7 among 62,700 connected triples), 9/32 cheap neutral-flip controls escape. |
| Neural algorithm superior to classical MaxCut methods | **CULL** | G55 neural raw10099 at337, scalar baseline10106 at506, ILS10096 with 64 kicks. No exact best-known match or compute-matched win. |
| Generalization of useful learned local initialization across graph size | **SURVIVES descriptively, LOW priority** | Learned G55 n5000 useful seed, mean48 10010 vs scalar9854, raw seed43 10072, 1/2 repair10082 vs initial 16 random/greedy/spectral best9930. Scalar+long rollout catches/exceeds maximum; no method novelty. |
| Immediate multi-flip local-optimum exit | **CULL** | No 1-flip optimal cuts in original 3840 events; extending to40960 events gives115 (G55 only), zero immediately improving exits. |
| Learned MIS selects necessary non-min-degree actions | **CULL** | Exact 3786 audited decisions; zero cases where all min-degree options lose optimum and model preserves it. |
| Learned MIS tie-breaking gives modest improvement | **LOW priority / CULL as breakthrough** | 426/512 vs396/512 feasible exact opt, but initial action worse than feature min-degree; mixed ties only modest gain. No clear distinct algorithmic principle. |

The only candidate worth preserving as a **behavioral** research lead is the raw autonomous escape trace, not a new training or solving method. It suggests watching latent optimization trajectories on actual native benchmark states, not benchmarking aggregate quality or assuming a recurrent cut is a monotone local optimizer. None of these findings independently justifies GPU training.

## Established Gset benchmark

Downloaded original unit-weight [Gset instances](https://web.stanford.edu/~yyye/yyye/Gset/G55) from Yinyu Ye's Stanford mirror, G1/G14/G35/G43/G55, files in this directory (SHA256 below). Historical frozen ordinary MaxCut graph learner trained on cubic n8–20, 16-dimensional shared recurrent update, old original graph mean adjacency and degree feature, no additional labels or noise. All objective values independently checked as integer cut edges. Four archived seeds × four random symmetry-breaking features × 48 native calls, then follow-up512. All first48 decoded scores replay exactly in follow-up. Original n<=20 weights retained at source `noise_combinatorial_optimization/results`. No task-specific fine-tuning. [Original prior result](../../noise_combinatorial_optimization/RESULTS.md) had weaker aggregate performance than spectral+repair on larger random graphs; no claim to matching published near-optima.

| Gset | n | Learned raw ≤48 | Learned+1/2-repair from best48 | Scalar raw ≤48 | Scalar+repair | Classical best multiple starts | 64-kick ILS | Best learned ≤512 | Best scalar ≤512 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|G1|800|9823|11504|10812|11469|11490|11508|9823|10812|
|G14|800|2981|3022|2948|3010|3008|3026|2991|2965|
|G35|2000|7429|7537|7351|7532|7515|7589|7456|7422|
|G43|1000|6513|6594|6509|6570|6519|6576|6569|6571|
|G55|5000|10072|10082|9979|10039|9930|10096|10099|10106|

These are **best observed** counts with different compute envelopes (oracle best tick, multiple starts). Not a fair efficiency or quality competition. Classical multiple starts includes 16 random +16 random-order greedily seeded and original spectral/4 common random starts, each strict 1/2 flip repair. ILS starts from best classical, 64 kicks at 5% nodes, exact local repair, accepts equal-or-higher. Scalar recurrence was selected on old cubic-32/64 bank only, top four of 64 fixed parameter triples; same number of calls and original x. No Gset selection to choose scalar parameters. All 80 model/graph/feature trajectories retained in gzip. Original learned decoder unexpectedly unstable on dense G1 (mean raw tick6 6605→512 6300); scalar also collapses after early 10k scoring because of synchronous dynamics. G55 learned mean grows from 9481 at6 to10036 at512; scalar from8796→9991. Example G55 learned seed43 draw1 score6109→9524→9856→9981→10048→10058→10080→10096→10093 at1/6/12/24/48/96/192/384/512 (peak10099 at337). Scalar a=1,b=.03,c=.5 draw2 corresponding6255→8486→9223→9703→9910→9999→10046→10093→10106; demonstrates no superiority over simple dynamics. Both use exact graph and 1-dimensional scalar baseline has far fewer train-free operations.

## A real learned non-monotonic escape on a canonical 5000-node benchmark

At G55, one ordinary frozen learned model seed42 draw3 reaches a cut of10021 at tick293. Graph contains no weights other than1. Check all single flip gains; maximum0. Adjacent pair gain = g_i+g_j-2*s_i*s_j, maximum0. Every nonadjacent pair's gain is sum of two already nonpositive single gains. The connected pair formula was verified by explicitly flipping each graph edge endpoint pair and independently recounting all scores. This establishes exact **2-flip local optimality**, not a heuristic claim.

Over the next84 recurrent calls, the unchanged model drops down to10013, crosses a prolonged valley, then exceeds former cut by1 (tick377 score10022, 127 vertices net differ from start). Full before/after cut and score time path in `gset_escape.json.gz`. This is actual algorithm behavior from a learned local network, no intervention, no imitation, no new planner and no injected noise. In the whole512 sweep 115 distinct one-flip-optimal G55 cuts (modulo global sign, within each feature draw/seed); none immediately improves, 41 eventually improve. Two distinct two-flip optima, one eventually improves, the other at tick485 remains unbeaten. All other tested Gset graphs remain nonoptimal wrt single flips at all512 ticks.

But simple controls substantially reduce novelty:

- At the exact same 10021 cut, fresh 32×1% random vertex kicks + ordinary exact strict 1/2 repair yield4 wins (best10023), 2% gives9/32 (best10024),5% gives21/32 (best10028). Different compute per kick, not efficiency-matched.
- Uniform sequence of ten **neutral**, zero-objective-change single flips followed by strict 1/2 repair gives9/32 higher cuts (best10023), mean repair steps0.344. This is a strong easy escape control requiring no deep learning.
- Exhaustive local connected triple enumeration yields exactly7 positive among62,700 sets, max gain1. Disconnected triples are sums of nonpositive smaller sets; exact witness zero-based vertices (3,1771,3602) raises cut10021→10022. This is only a 3-flip basin, not proof of a deep NP-hard barrier. It does not mean the learned trajectory specifically used that triple.
- All16 scalar long trajectories yielded35 distinct one-flip optima,10 later exceeded,3 two-flip optima, none later exceeded. This supports narrow learned behavior in one case, not a robust statistical difference or benchmark win.

**Interpretation:** useful scientific existence witness for what a terminal-trained neural dynamical system naturally does on a real standard instance, but a simple native neutral local search already solves that basin. Do not label this a new shortcut-finding solver; no GPU scaling justified.

## Exact frozen constructive MIS audit

Replayed all32 old heldout cubic16/20 graphs, 4 feature draws, 4 ordinary seeds42–45, 512 legal maximal independent set trajectories, 3786 selections. Exact bitmask DP computes optimum residual MIS and every action value. Terminal independent sets independently verified. At every actual selection under the network, count whether it chooses an optimal action when *all* min-degree actions would be suboptimal.

- Zero such necessary higher-degree events.
- The network chooses above minimum degree238 times;237 preserve optimum, but in every such state some minimum-degree action also preserves optimum.
- Network reaches actual exact maximum IS on426/512 native initial states vs396/512 deterministic min-degree with matched original feature tie-break.
- At initial regular graph choice, network picks an optimum-preserving vertex431/512, matched min-degree raw-feature picks448/512, uniformly selected min-degree expected433.4/512. No evidence of superior first-choice lookahead.
- 352 neural visited states where min-degree candidate set has varying exact action values: network chooses optimum-preserving267, feature tie-break259, uniform expected232.89. Observations correlated, weak tie improvement; not evidence new algorithm.

Concrete raw row85 (graph5 seed43 draw1 exact optimum7): network selects vertices `[9,0,13,6,14,15,8]`; min-degree `[1,7,9,0,6,14]`. First actions both degree3 (regular graph), exact residual action values7 vs6. Good individual tie decision, but no evidence of necessary superior high-degree strategy. Complete exact residual masks, all legal values, logits, paths and graph features saved.

## Scope and reproduction

All experiments run locally CPU with NumPy/SciPy; no Trillium or GPUs, no training. Hypotheses recorded incrementally in PLAN.md, including observed result motivating each next test. All raw outcomes archived, no heldout labels used in training; only scalar control selection on existing old graph bank. Source and result checksums in SHA256SUMS. Reproduce from repository root:

```sh
python3 research/experiments/standard_discovery_20261203/combinatorial/gset_audit.py
python3 research/experiments/standard_discovery_20261203/combinatorial/gset_control.py
python3 research/experiments/standard_discovery_20261203/combinatorial/mis_audit.py
python3 research/experiments/standard_discovery_20261203/combinatorial/gset_depth.py
python3 research/experiments/standard_discovery_20261203/combinatorial/gset_escape.py
python3 research/experiments/standard_discovery_20261203/combinatorial/gset_escape_control.py
python3 research/experiments/standard_discovery_20261203/combinatorial/barrier_strength.py
```

No further scale recommended unless a distinct hypothesis emerges from another benchmark. Strong reference values not claimed here; all comparisons point to limitations of our simple learned policy and original architecture, not RL as a whole.

### Final exact-state scalar restart control (supervisor review)

Independently reconstructed the **entire** 85-cut trajectory from tick293 through377; every raw bit assignment and score in `exact_replay.json.gz`. Source hidden16D state and actual output margins at293 retained, independently validated against the previously archived exact score path and both boundary cuts. To isolate whether escape is in the carried high-dimensional learned trajectory, restart each of the four historically selected scalar recurrences from the exact same decoded 10021 cut and same features, with three different scalar internal initializations: raw signs ±1, tanh of actual learned output margin (same signs), and same exact signs multiplied by that scalar model's actual retained per-node magnitudes at tick293. All preserve exact initial cut. This does not claim equivalence of the full16D and scalar latent states. All first84/512 scores retained.

| Scalar parameters (a,b,c) | Initialization | First improvement | Best next84 calls | Best next512 calls |
|---|---|---:|---:|---:|
|1,.03,.5|sign|54|10060|10157|
|1,.03,.5|actual learned margin|52|10059|10148|
|1,.03,.5|scalar retained magnitudes|56|10080|10156|
|2,.03,.5|sign|18|10054|10096|
|2,.03,.5|actual learned margin|18|10054|10096|
|2,.03,.5|scalar retained magnitudes|18|10057|10106|
|2,.1,.5|sign|35|10074|10111|
|2,.1,.5|actual learned margin|35|10074|10111|
|2,.1,.5|scalar retained magnitudes|35|10073|10114|
|**Native learned carried16D**|actual original hidden|84|10022|not run from seam for full512|

The remaining scalar setting (1,.1,.5) produces no improvement. This is an effect of ordinary optimization dynamics, not evidence of an inaccessible neural computational shortcut. **Final decision: cull as novel algorithm or flagship experiment; the exact autonomous nonmonotone learned trace survives only as a reproducible behavioral observation.** Do not scale it. Run `python3 research/experiments/standard_discovery_20261203/combinatorial/exact_replay.py` to reproduce after preceding scripts.

## Standard TSPLIB transfer — narrow learned move scoring survives controls

**Tally addition: SURVIVES learned-feature effect, cull solver breakthrough.** Existing trained TSP policy is only a 15-feature linear scorer (not a neural latent reasoner), trained on one fixed NICO uniform50 instance with gain coefficient initialized10. Original weights archived at `exposure_cpu_launch/results/common-results/tsp-root-{seed}.json`; exact source `exposure_tsp_puzzles/run.py`. Loaded TSPLIB EUC_2D eil51/berlin52/st70 via raw plain-text [TSPLIB mirror](https://github.com/mastqe/tsplib) files stored locally; exact integer nearest-distance rounding, validated independently via math.dist. Unit-coordinate scale common to both axes. Every tour remains complete legal permutation, verified. Eight greedy strict-2opt local minima per task, common matched group16×16 native moves and shared sampling RNG, no tools, no training. Original source feature function used unchanged; new terminal metric integer standard rather than raw Euclidean. Initially file parser rejected extra space in header, fixed before running. Exact score path and actions retained in gzip.

### Raw comparison, four archived model seeds

For each seed, compare exact reconstructed initial weights from original training seed and pure gain10. Best group per start, averaged improvement relative to same starting local optimum.

| Case | Learned seed44 mean gain / best tour | Exact init44 mean gain / best | Gain10 mean gain / best | Best of all trained seeds | Best of all initialized seeds |
|---|---:|---:|---:|---:|---:|
|eil51|13.875 /431|11.75 /436|11.25 /437|431|436|
|berlin52|332.75 /7596|161 /7596|158.75 /7543|7547|7542|
|st70|19 /676|9.25 /675|9.25 /675|676|675|

Published standard comparison references eil51=426, berlin52=7542, st70=675 ([LKH comparison, primary source](https://openreview.net/references/attachment?id=WoFvpqBVbl&name=supplementary_material)). Therefore *not* a near-SOTA claim. Initial scorer with mild random feature coefficients already reaches exact known optimum on Berlin and st70; learned policy favors consistent progress over finding rare best endpoints under this small horizon. No test learning.

One raw case Berlin52 draw6 seed44: start8223, paired trained rollout reaches7601 via
```
8223,8230,8271,8268,8171,8164,8138,8235,7946,7989,7813,7814,
7829,7664,7602,7601,7683
```
Same start initial44 best8176, pure gain10 best8024, 16 blind uniform 2opt kicks with strict repair all fail to beat8223. Actual trained move sequence, start and best tour saved in `tsplib_raw.json.gz`.

### Falsification 1: not merely softmax temperature

Trained seed44 gain coefficient is7.6515; other coefficients are geometry and distance terms. Compare same seed weights, same starts, same matched uniforms; controls isolate exactly gain coefficient, and at each control rollout's own state match pure gain-only action entropy to trained policy (numeric positive scalar bisection before sample, no verifier feedback). Learned model non-gain geometry features retained but original gain10 is additional control. Full unmodified trained trajectory exactly reproduced.

| Case | Learned mean gain | Gain-only learned beta | Initial full learned beta | Trained geometry gain10 | Entropy-matched gain |
|---|---:|---:|---:|---:|---:|
|eil51|13.875|12|12|12.875|11.75|
|berlin52|332.75|138|170.375|342.75|112.75|
|st70|19|10.5|11.25|16|6.625|

Berlin raw draw6 exact same case learned7601; gain-only learned beta8194, initial full learned beta8209, trained geometry gain10 still7601, entropy control8203. The original gain/temperature explanation is substantially ruled out. Learned linear scoring uses geometry features beyond immediate gain, no claim of exact algorithm identity.

### Falsification 2: geometric symmetry

Six equivalent representations of each exact tour/task: original, x reflection, y reflection, xy coordinate transpose, tour reversal, tour rotation n//3. Objective unchanged; reorder changes categorical inverse CDF order, so compare group aggregates not paired individual paths. Same four archive seed44 training comparison, all24 starts. Trained mean gain exceeds its initialized counterpart and pure gain10 in every representation of every bank:

| Case | Original / x reflect / y reflect / transpose / reverse / rotate trained mean gains | Init range | Gain10 range |
|---|---|---|---|
|eil51|13.88 /12.88 /13.50 /14.50 /14.75 /15.12|11.25–12|11.25–12.12|
|berlin52|332.75 /331.25 /361.12 /358 /312.50 /310.62|115.50–164.75|125.88–158.75|
|st70|19 /17.25 /21.75 /19.12 /21.62 /22.75|9.25–13.88|9.25–13.50|

This is not proof the learned scorer is symmetry equivariant; absolute coordinates and move orientation indeed differ. But mean learned advantage is robust across tested equivalent representations. `tsp_symmetry.json.gz` retains all raw per-rollout paths.

### Falsification 3: stronger classical optimizer

Allocate exactly256 full candidate sweeps per start (16 rollouts×16 moves; one neural action scores all candidate slots). Classical ILS uses strict 2-opt repair after a kick, counts every delta computation including termination, charges each standard uniform random 2-opt kick one full sweep, accepts lower/equal. Stronger standard double-bridge 4-edge kick plus same descent charged conservatively three full sweeps. Candidate scan counts match; feature computation costs still differ and no wall-time superiority claimed.

| Case | Learned44 mean gain / best | Equal-sweeps 2opt kick+repair mean / best | Equal-sweeps double bridge+repair mean / best |
|---|---:|---:|---:|
|eil51|13.875 /431|7 /433|17.875 /429|
|berlin52|332.75 /7596|11.5 /7596|464.125 /7542|
|st70|19 /676|3.875 /676|17.625 /676|

Same Berlin52 draw6: learned7601 beats double bridge7774 and equal-sweep 2opt ILS8223, but stronger classical search wins overall and achieves exact known optimum. Multi-start nearest-neighbor+2opt best429/7657/685. All exact legal tours and candidate counts retained, no K-sweep hidden work.

**Final decision:** retain a narrow positive finding that terminal RL on one fixed small TSP develops feature-weighted move scoring transferable to a few standard benchmark instances beyond simple immediate gain, matched temperature, and tested geometry symmetries. Classical double-bridge largely dominates; no near-SOTA, no unusual latent mechanism, no GPU recommendation. This is a low-priority surviving behavioral/heuristic observation, alongside exact G55 autonomous nonmonotone escape. All other hypotheses culled as above. Reproduce with `tsplib_transfer.py`, `tsp_score_control.py`, `tsp_symmetry.py`, `tsp_equal_cost.py` and `tsp_equal_cost.py --double`, in that order.
