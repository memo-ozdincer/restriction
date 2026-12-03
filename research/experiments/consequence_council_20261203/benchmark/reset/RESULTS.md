# Actual AlphaCNOT blind-spot output reset: native access recovers, ordinary symmetry search still dominates

Registered single-shot superiority gate **fails**. Important narrower consequence: retained trunk + only 3,084 trainable output parameters acquires many reward-inaccessible tasks, including genuinely held-out root orbits; native-coordinate pass@N coverage substantially exceeds stronger T4 continuation. But a simple known legal representation portfolio of the original training-free solver is much stronger than all these native-coordinate policies. No novel global search method established.

## Setup and exact reward support

Actual released mixed identity-only GL4 policy (width256, 9-layer residual ELU) trained historically through AlphaZero. Source checkpoint identified in inputs.json. Prior exhaustive native audit identified 84 d5 /162 d6 states with q0<1e-4. Fixed disjoint conjugation+inverse+transpose orbit split after excluding actual Gold roots: train154 (50 d5/104 d6) from20 orbits; heldout91 (34/57) from9 orbits. Budget is fixed 5 or6 per root category; only reward identity by that budget. Exact graph distances **not used as action labels, reward shaping, or loss/selection oracle**; train.npz only includes legal dynamics and prescribed root categories; full distance file opened for evaluation after training. No dataset or weight intervention on heldout evaluation. Actual trajectories touching heldout or Gold root IDs excluded from gradient, counted as proposals; this forbids actual states, not all their orbit-equivalent intermediate forms. Each arm exact same train root RNG and categorical uniforms, 160 ×16×4096=10,485,760 proposals, strict terminal binary group-relative objective; same Adam hyperparameters. Fresh and reset arms share exact zero initial output logits, so first trajectories identical. Manual residual backprop checked versus independent JAX on actual checkpoint: relative gradient errors <1e-4, typical ≈5e-7. No historical trainer reproduction claim.

| Arm | Valid proposals | Valid rewards | First-update valid rewards | Mixed groups | Optimizer updates | Training process seconds |
|---|---:|---:|---:|---:|---:|---:|
|Ordinary T1|9,784,562|**0**|0|0|0|72.51|
|Ordinary T4|9,721,216|2,128,352|75|928|160|74.59|
|Reset output, train all|9,639,359|747,013|1|1511|136|102.33|
|Reset output, frozen trunk|9,607,252|241,956|1|1497|136|**5.61**|
|Full fresh, same zero output|9,487,734|51|1|47|41|68.80|

Each arm 59,531,264 logical active policy decisions; exact terminal budgets mean successful paths do not complete early. Actual forward computation enumerates all20,160 legal policy inputs once each optimizer epoch, 3,225,600 forward rows per arm (frozen-head only output rows plus one20,160-row trunk precompute). Accumulated nonzero backward rows 0 /25,311 /858,202 /1,081,198 /80,723 respectively; full backward versus head-only not equal FLOPs. Same Trillium node, concurrent arms, so observed process wall ratio T4/head13.3× is not independent dedicated equal-wall benchmark. No saved checkpoint at 5.61s for T4; no claim of head-only superiority over a frozen-trunk T4 continuation (untested). Ordinary showed zero sampled rewards and unchanged weights while zero output + trained trunk and same initial uniform behavior as fresh progressed significantly.

## Native held-out and competence tradeoff

Numerically exact finite-state DP over actual policy softmax probabilities (float64) and independently reconstructed shortest distances. Not a confidence interval or Monte Carlo estimate; finite heldout panel, one initialization, no assertion about new populations. Full exact replay of all52,428,800 sampled legal trajectories reproduced every per-group reward/validity count and logical-action count on Trillium.

| Arm | Native heldout mean q | Heldout greedy exact | Heldout q≥.01 | Native train mean q | Gold100 mean q | All GL4 mean q |
|---|---:|---:|---:|---:|---:|---:|
|Ordinary T1|4.20e-7|0/91|0|1.68e-7|.98897|.98436|
|T4|.25629|23/91|25|.39652|.83944|.81288|
|Reset all|.17495|19/91|71|.25921|.42144|.35904|
|Reset head|.09237|9/91|69|.09687|.27258|.23561|
|Fresh|4.45e-6|0/91|0|4.88e-6|.00041|.00022|

T4 strongest single-shot mean and greedy; reset learning substantially wider but forgets ordinary competence. Native old model initial exact q over train/heldout tiny (<1e-4 category), uniform q mean train4.37e-6 /heldout4.03e-6. No hard-task oracle reward; original exact goal and output budget. This is independent evidence that suppressed access can live in readout versus retained trunk, but not universal superior intervention.

## Posthoc consequential coverage audit (registered before computation)

At native T1, T4 continuation concentrated on23 heldout roots q≥.9 and25 q≥.01. Head reset q≥.01 on69 roots (24 shared with T4,45 reset-only,1 T4-only,21 neither); full reset71 (24 shared,47 reset-only,1 T4-only,19 neither). Exact independent-proposal success per root =1-(1-q)^N. This motivates coverage instead of mean q, and was not original registered pass criterion. Test all five frozen endpoints at inference T1,2,4, fixed equal-total temperature portfolios and mixed-policy portfolios. Best aggregate over inference temperatures below is a posthoc upper envelope, not prospectively tuned. Same inference proposal budget and actual neural solver per proposal.

| Arm | best pass@32 | best pass@128 | best pass@1024 |
|---|---:|---:|---:|
|Original native|.0383|.0809|.1934 (T4 inference)|
|Trained T4|.3557|.4011|.4765 (T4 inference)|
|Reset all|.6260|.8250|.9927 (T2 best at1024)|
|Reset head|.5714|.8318|.9789 (T1)|
|Fresh|.00014|.00057|.00454|

Native-coordinate reward-only head adaptation therefore improves exact heldout multi-proposal coverage even against trained T4 evaluated at T4, about2× at128, for less than one-thirteenth observed training process wall, but lower one-shot quality and major ordinary competence loss. Matching T4 frozen-head training was not tested, so no general efficiency claim. Fixed equal-temperature portfolios do not beat best single temperature; equal proposal mix original/T4/reset head .677 at128, reset-all .705, both weaker than reset alone on this focused panel.

**Critical cull:** known legal frame search (uniformly sample one of all96 wire-conjugation/inverse/transpose frames per original model proposal, no oracle frame selection) yields one-shot mean q=.81390 and all91 q≥.5; pass@4=.996209, @8=.9999622, @16=.9999999957. No training required. Thus overall search superiority or a novel way to solve these actual hard circuits is decisively false. Native orientation access is the finding, not benchmark optimization.

## Raw individual heldout witness

Root ID14637, not in training roots or full algebraic training root orbit; exact d6 matrix rows [1111,1011,0101,1100] in column order0..3. Original native probability of any exact6 gate solution 8.13e-18; final T4 continuation4.36e-12; reset-head .26610. Actual greedy path states [14637,7596,2466,568,89,9,0], action IDs [10,2,4,3,10,8] corresponding [3→1,0→3,1→2,1→0,3→1,2→3]. First action probability old1.29e-19, final T4 4.40e-12, new head .50908. Third action old1.19e-5, T4 .999996, new head .41907. All six actions exact native legal sequence ending in identity. This illustrates re-expressed retained representation after only output reset; not proof of latent semantic equivalence or optimal policy training. Full per-action probabilities and raw root overlap in coverage.json.

## Provenance and artifacts

Job3012529 def-zhijing debug, tri0004 192 CPUs, COMPLETED exit0,1m58s. Remote /scratch/memoozd/rrl/consequence-cnot-readout-reset-20261203/. Local immutable inputs, sources, resolved schedule, data hashes, exact final weights and per-arm summaries, per-update fixed first/first successful witnesses, roots, scheduler/runner/eval logs, complete per-root finite-state q and coverage grids retained. All transferred artifacts checked against remote RESULT_SHA256SUMS. Raw bulk action logs (five 62,914,688-byte NPY files) and intermediate checkpoints remain remote, not backed up on GitHub; hashes for action arrays in RESULT_SHA256SUMS. Exact outcome replay of all raw actions already run on cluster before retrieve. No further training. Registered plans PLAN.md, COVERAGE_PLAN.md; actual local computation coverage.py. No literature novelty claim (readout resets, frozen features, temperature exploration and algebraic symmetry search known prior work). Report strongest narrow consequence and explicitly cull stronger global claims.
