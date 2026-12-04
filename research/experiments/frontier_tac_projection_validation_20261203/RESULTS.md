# Track A fixed-checkpoint validation — FAIL, history-component effect survives in degraded high-LR path

**Locked decision FAIL.** Seven of eight preassigned checkpoints are rank32-qualified, five have competent frozen broad nonanchor q≥91%, and none of the competent ones meets all fixed absolute rare/relative-retention criteria. Two degraded high-LR checkpoints have combined rare≥8% with ≥5 pp gain and ≤2 pp nonanchor loss; one is dominated by matched rivals, and neither is a competent source. No LR1 checkpoint reaches the registered 5 pp rare gain. No further tuning or GPU advancement.

Eight fixed source pre-updates 5/15/25/35 of original unanchored signed LR1× and LR3× paths, not selected pre13. Complete original 160 updates per worker exactly reproduce final weight arrays; all logged training competence and fixed checkpoints match 0.0, gradient norm maximum error ≤1.535e-12 (different norm implementation summation), actual update L2 ≤8.33e-17. Both histories share source/bank, not independent fresh training runs. Rank32×1.5 recipe fixed before new intervention outcomes. All condition hashes written pre-eval.

## All checkpoint results

Rare q / **broad nonanchor q** in percentage units. Broad nonanchor excludes basis roots and their entire shortest descendant closure as scored IDs. Source competence threshold ≥91 bold/yes; relative test requires rare gain≥5pp, final≥8%, broad drop≤2pp and new greedy.

| Checkpoint | Basis rank | Competent source? | Frozen | Actual coast | Historical positive alone | Combined fixed recipe | Full-direction projection |
|---|---:|:---:|---:|---:|---:|---:|---:|
| LR1 pre5 |124|yes|.001/98.336|.290/98.233|.901/98.215|.761/98.270|.363/98.245|
| LR1 pre15 |124|yes|.392/98.223|1.088/98.091|.963/97.269|.951/98.155|.984/98.080|
| LR1 pre25 |125|yes|2.694/97.834|5.290/97.045|6.177/96.576|5.248/97.410|5.938/97.258|
| LR1 pre35 |123|yes|7.633/96.782|7.695/96.105|7.700/95.955|7.722/96.126|7.710/96.118|
| LR3 pre5 |123|yes|.845/97.940|1.105/93.035|4.400/93.910|**6.556/96.035**|3.311/96.660|
| LR3 pre15 |122|no|2.830/75.876|10.565/41.465|10.005/74.244|**14.300/77.804**|9.984/72.737|
| LR3 pre25 |63|no|8.210/35.998|.026/15.880|14.292/51.331|13.920/35.400|8.736/31.274|
| LR3 pre35 |<32 (25 roots)|no|.205/16.961|1.110/13.777|14.188/49.695|unqualified|unqualified|

**Relative gate:** combined LR3 pre15 passes pointwise (+11.4699pp rare,+1.9286pp nonanchor,11 newly greedy); positive-only component also passes (+7.1747pp rare,−1.6318pp nonanchor), but combined is better on both than that and matched rivals. Combined LR3 pre25 also passes pointwise (+5.7097pp rare,−.5985pp nonanchor), but simple positive scaled/norm-matched/random-angle/shuffle rivals all pass and strongly dominate its competence (e.g. positive same norm rare14.541%, nonanchor54.405%). LR3 pre35 rank unavailable; positive-only passes strongly although no projection. No LR1 point qualifies, so registered cross-LR scientific gate FAIL. No competent-source checkpoint reaches rare≥8% and broad≥91%; selected pre13 result does not generalize as a fixed recipe.

## Meaningful competent-source witness (LR3 pre5)

This is the best new **competent** witness, not a pass. Combined rare +5.7108pp, broad nonanchor −1.9054pp (both meet relative gain/retention) but final rare6.5556% <8%. Nonanchor96.0351%, all-state96.2474%, separate unvisited-ID subset96.2385% (frozen98.5064%), training panel remains high. Actual inherited coast gains rare only .2605pp, loses4.9050pp nonanchor. Positive component alone improves rare3.5556pp but loses4.0301pp nonanchor. Matched positive same norm rare7.4052%/nonanchor88.2395%, random-angle0 7.1476/88.7020, layer-shuffle0 7.1127/88.8288; these are notably more destructive. Full-direction projection retains nonanchor96.6599 but rare3.3110, thus combining history and geometry buys useful partial separation beyond current controls.

Combined crosses q=.9 on four new rare roots [7723,7734,7706,7722]; actual coast only [7734]. Combined new greedy five [7723,7946,7706,7722,7947], none lost; actual coast no newly greedy. Positive alone three new greedy [7723,7706,7722]. These are exact root IDs, possibly correlated, not independent new discoveries.

## Degraded paths diagnose, do not establish retention in competent policy

LR3 pre15: positive-only separates useful tail from broad destruction; combined further improves both. New greedy [7946,7676,7693,7993,7947,9590,9591,12525,12526,14602,14603], none lost. Eight new q90 roots [7946,7693,7706,7993,7947,12525,14602,14603]. Actual coast loses broad35pp from already degraded state. Matched random/shuffle nonanchor near71.5%, rare~11.7%. All-state combined78.6494%, unvisited subset77.8932% (frozen75.6659%). Evidence of a recoverable directional component, not full competence or broadly valid policy.

LR3 pre25: positive-only preserves all original greedy rare and acquires five; projection acquires six but loses12526, and its broader competence is ~16pp worse than positive component alone. Actual coast destroys all eight baseline rare greedy. Thus fixed geometry can hurt when source has already collapsed, even though removing inherited negative component helps. LR3 pre35 positive-only recovers rare14.188% and nonanchor49.695% from .205%/16.961%; 13 newly greedy, no losses. Rank32 ineligible (25 candidate mastered roots), so report no projection. This is selected-history diagnosis of a badly degraded model, not a method result.

## Disjointness, provenance, and stopping rule

For each checkpoint exclude all basis roots/shortest-descendant closure from broad scored IDs: closure sizes 373–1327, nonanchor n18,833–19,787. Every exact result includes explicit nonanchor IDs and full raw all-state q/greedy. All eight additional fixed archive-unvisited subsets have 512 IDs (exclude raw proposal roots, archived bank rows, explicit train/easy/panel, rare/gold and anchor-closure scored IDs). **Strict path-disjoint subset of the sampled 512 is empty for all eight**, even after allowing shared terminal goal: shorter non-goal descendants overlap. Do not claim full gradient-descendant independence. No evaluation is a new universe; this is a direction-selection-disjoint scoring design on reused state space. All conditions in each checkpoint share exact scoring IDs.

Job3014740 completed 1m01s ×192 allocated CPUs =3.2533 CPU-hours, max RSS6,031,960 KiB, eight single-thread workers. 103 diagnostics (7×14+5), repeated original path authentication only, no new proposals/GPU. Source exact baseline scipy-stack/2026a Python3.11.5 NumPy2.4.2 used; user preferred uv, executable not in login PATH at launch, later tail agent verified full path ~/.local/bin/uv with pinned module Python, no rerun or environment change. All remote output hashes verified on local raw copies (~9.5MiB). Full original artifact paths unchanged.

**Decision:** FAIL fixed-checkpoint generality; selected pre13 near-miss does not promote a general method. Meaningful competent pre5 and degraded positive-component findings survive as qualified mechanistic opportunities. Stop selected trajectory tuning. Any next independent research would require genuinely prospective training paths/dataset and registered retention controls, not more optimization on these reused checkpoints.
