# TAC pre13 gradient projection and confound audit — partial separation, locked gate FAIL

**0/162 conditions reach rare q≥8% AND broad q≥91%.** The stricter 10%/92% region is also empty. But the training-gradient subspace produces a substantial genuine partial separation: rank32, scale1.5 retains **rare9.2802%, broad89.0823%**, compared with the actual zero-gradient coast rare10.0990%, broad63.5621%. No shrink-only/random-angle/layer-shuffle rival comes close on this tradeoff. The gate remains failed; do not claim complete disentanglement or select a new trained policy from reused test outcomes.

## Authenticated source and locked gradient basis

Post-step12 signed weights/first/second moments match prior authenticated replay hashes exactly. Original first-moment contribution is reconstructed on the actual signed training states, not along hypothetical positive/negative training paths. No new proposals or nonzero-gradient training. All 162 directions' hashes, norms and training-basis metadata written to `directions_pre_eval.json` **before scoring candidate held-out outcomes**. Input and output SHA256 checked.

Projection basis: 128 fixed training-panel roots with q≥.9 and shortest-descendant closure excluding forbidden, rare and gold held-out roots; all selected by sorted training IDs only. Gradient of exact DP shortest-hit q with respect to model parameters; normalized each per-example row to unit norm; uncentered normalized gradient second-moment matrix. Numerical rank111, hence requested k128 skipped; k1,4,16,32,64 and all registered scales evaluated. Original finite-difference check first eligible root gave 6.767e-8 versus analytic norm6.586e-8; this is weak as both near saturated, so not a full gradient audit. Gradient norms vary extremely widely (min5.52e-20, median3.24e-6, max60.28); unit normalization intentionally amplifies some saturated-root directions and may expose numerical instability. This design is not an unnormalized covariance result.

## 1. Equal magnitude confound — direction matters

Percent native exact shortest-hit probability.

| Arm | Immediate rare | Immediate broad | 11-step rare | 11-step broad | 11-step displacement L2 |
|---|---:|---:|---:|---:|---:|
| Signed inherited |1.2290|79.9340|9.8913|61.3400|.22700|
| Signed m cleared |1.1012|92.3091|1.1010|91.9522|.06704|
| Signed m clear, rescaled to exactly inherited norm |1.1010|92.3180|1.1047|89.6823|.22700|
| Positive inherited |1.2236|80.7387|9.8782|65.1164|.22356|
| Positive m clear, norm matched |1.1007|93.5638|1.0999|95.6897|.22356|
| Negative inherited |1.2316|79.3975|10.0331|59.1493|.22703|
| Negative m clear, norm matched |1.1020|87.7576|1.1194|66.9007|.22703|

At identical signed immediate norm (.03185), removing m preserves broad92.318% versus inherited79.934%. At identical 11-step norm, cleared signed still loses some broad competence but never discovers the rare roots. Therefore the prior result is **not explained merely by displacement size**. Negative-only cleared m still harmful, especially when scaled; positive-only cleared m can even improve broad at same norm. The current signal and inherited optimizer direction are both consequential but distinct.

## 2. Where the direction acts, and where it originated

| Zero-current-gradient 11-step displacement | Rare q% | Broad q% | L2 |
|---|---:|---:|---:|
| Actual |10.0990|63.5621|.22005|
| Core parameters only |9.6900|64.3194|.21937|
| Core only, norm matched |9.7247|64.2548|.22005|
| Readout only |1.1035|88.2906|.01719|
| Readout only, norm matched |4.5536|70.7387|.22005|
| Opposite actual |.0491|95.2639|.22005|
| Per-tensor norm random1 |1.1015|92.3595|.22005|
| Per-tensor norm random2 |1.1015|92.7335|.22005|
| Decay only |1.1016|92.2802|.00056|
| Historical positive moment component only |10.0099|82.9024|.21005|
| Historical negative moment component only |1.1019|63.0763|.18259|

The actual inherited useful and harmful direction largely acts through the trunk (not just readout). The decomposition is even more revealing: along actual past signed updates1–12, linear Adam first-moment accumulation gives positive component norm7.66303 and negative5.75411, dot−7.81964, sum actual m norm8.72884, reconstruction error1.20e-6 L2. Coasting at the actual frozen state with the **positive component** and same actual second moment/time produces rare10.0099%, broad82.9024%, versus negative component rare1.1019%, broad63.0763%. Positive alone crosses q=.9 on the same seven original rare roots plus 7993; all eight new greedy roots retained. Negative alone crosses none. These are moment-component interventions at one actual history, not an alternate training trajectory or proof that negative credit was useless during earlier learning.

## 3. Solution A: rank and scale sweep, exact raw results

Each cell rare/broad q in %. Gate requires ≥8/≥91, none qualify.

| k | 0.25× | 0.5× | 1× | 1.5× | 2× |
|---:|---:|---:|---:|---:|---:|
|1|2.28/90.01|3.32/88.51|8.92/78.47|9.48/65.73|10.28/51.49|
|4|2.06/91.24|3.31/89.12|8.66/84.33|10.65/74.59|13.00/61.97|
|16|1.25/91.88|3.16/91.32|6.05/89.68|10.22/86.95|11.67/83.31|
|32|1.20/92.01|2.97/91.65|5.47/90.71|**9.28/89.08**|11.72/87.10|
|64|1.18/91.87|2.85/91.36|3.84/90.10|7.75/88.42|10.91/86.32|

Comparison at rare≥8% (best broad point in each finite registered family):

| Family | Rare % | Broad % |
|---|---:|---:|
| Actual scale only |10.099|63.562|
| Shrink to exact projected norm |8.816|65.609|
| Random same angle and norm projection |8.033|66.598|
| Layerwise shuffled correction, final norm matched |8.207|66.411|
| Historical positive component |10.010|82.902|
| Actual train-gradient projection |9.280|89.082|

At broad≥91%, best projection rare3.1584% at k16 scale0.5; none of the *nonzero* registered actual-scale/shrink/random-angle/layer-shuffle conditions have broad≥91. Frozen broad92.2796%, rare1.1016%. Selected k32 scale1.5 nontraining-index subset broad89.2678% (all except explicit train/easy/panel), training90.6197%; the projection effect is not purely training-panel recovery. Subset is descriptive, not independently held-out from all trajectory exposure.

At k32 scale1.5 six of the original seven q90 crossings remain (7723,7946,7706,7947,14602,14603; absent7693). New greedy rare: same six plus **12525,12526** (eight new, none lost; original 7734 retained). Broad greedy losses817/gains160 vs actual zero coast losses6133/gains78. At k16 scale0.5 retains two high-q rare roots 7723,7706 and broad greedy losses184/gains37. At k64 scale2 eight new q90 roots, including same new pair12525/12526, but broad86.32% below gate. Root identities correlated, not independent discoveries.

Projection removed fraction of actual displacement norm: k1 .1977, k4 .2565, k16 .3816, k32 .4041, k64 .4455. Normalized training-gradient response L2 falls from .25333 unprojected to .15186/.11903/.05490/.04344/.02295. Yet even at rank64, larger scales substantially degrade broad and training q. This supports local first-order mitigation, **not proof that remaining directions are nonlinearly inseparable**. Finite displacement and saturation, richer gradient metric, differing root gradients or basis rank, and nonlinear interactions remain alternatives. Neither dimension of a causal subspace nor a universal optimizer solution established. The gate failure is real; the unusually large tradeoff separation is also real.

## Compute and artifacts

Job3014538 completed 1m36s ×192 allocated CPUs =5.12 CPU-hours (single-thread executed), max RSS2,073,588 KiB. No GPU. 162 full native 20,160-state diagnostics; exact source prestate reconstruction; no new proposals. Raw q and greedy exact indicators for all roots, condition direction hashes pre-eval, basis eigenvalues and responses, historical moment norms, all conditions and output hashes retained. `root_trajectories.npz` ~16MiB compact raw. No bulk weight backup.

**Decision:** locked gate FAIL; no general advance. The selected witness nevertheless suggests distinct inherited positive/negative histories and a nontrivial retention-aware directional modification. Further work (if separately authorized) should be motivated by the remaining 1.92pp retention shortfall or by a truly prospective projection protocol, not posthoc scale tuning on this same reused test panel.
