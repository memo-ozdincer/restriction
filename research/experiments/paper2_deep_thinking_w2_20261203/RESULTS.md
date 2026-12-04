# W2: From-scratch public Deep Thinking benchmark — progressive dominates; naive combination fails

**Registered outcome: NO_ADVANCE_RECIPE_NONFINITE for the tested progressive+noise combination.** Four arms trained to the fixed matched-active-compute cap and all qualified native competence. The fifth (combined) encountered a nonfinite terminal loss during early training. The standard progressive loss is a **very strong comparator**, not displaced by simple hidden noise. These outcomes are useful evidence for narrowing Paper 2 from a universal noise-superiority hypothesis to the specific contribution of verifying learned recurrent computation.

## Matched active work, identical initial weights

All trained width64 recall architecture (80,448 parameters), terminal-label CE only, official 32-bit prefix-parity data and heldout split, one paired initialization. Native exact at30 loops on128 fresh deterministic validation examples. Exact whole-word success on same 64 official held-out 512-bit rows; 16 fresh 1024-bit strings. Work proxy uses counted convolution MACs and 2× weight for backward compute, not measured hardware FLOPs. No evaluation-driven training changes.

| Method | Updates | Active work fraction | Native exact @30 /128 | 512-bit @237 /64 | 512-bit @512 /64 | 1024-bit @1024 /16 |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary fixed terminal | 1200 | 100% | 128 | 0 | 64 | 16 |
| Progressive | 2746 | 99.97% | 128 | **64** | 64 | 16 |
| Noise | 1200 | 100% | 124 | 2 | 64 | 16 |
| Progressive + noise | failed after 900, before1000 | ≥32.96% (last log) | — | — | — | — |
| Local finite-difference gain penalty | 1125 | 99.94% | 128 | 0 | 64 | 16 |

The gain comparator's magnitude is zero at every recorded training interval through update1100. Its sampled directional nonexpansiveness hinge is already satisfied along the tested directions; it is not evidence against all explicit Jacobian regularization. The last 25 updates lack an interval summary; no stronger claim that every step had exactly zero penalty. The underlying optimizer schedule differs slightly owing to the shared work budget; do not attribute its slower tail to an active penalty that was not observed.

## Exact speed and persistence, not just eventual success

First persistent correct tick through fixed width-dependent horizon. Medians include final failures assigned horizon+1; all 512/1024 arms except failed combined complete all rows by their horizon.

| Method | 128-bit median | 512-bit median | 512-bit first-persistent range | 1024-bit median | 1024-bit range |
|---|---:|---:|---:|---:|---:|
| Ordinary | 106 | 447 | 266–472 | 888.5 | 707–940 |
| Progressive | **38** | **156** | **149–163** | **312.5** | **308–318** |
| Noise | 97.5 | 436.5 | 189–490 | 853 | 510–969 |
| Gain penalty | 116 | 479 | 414–491 | 963.5 | 856–982 |

Progressive training reduces the median persistent tick by 65.1% versus ordinary at512 and 64.8% at1024. Its speed advantage is not solely due to more updates: the **equal-update progressive checkpoint at1200**, which uses only part of the matched active work budget, already reaches native128/128, exact64/64 by237 on512, median persistent169.5 and340.5 at512/1024 respectively.

Noise alone yields small median gains (2.35% and4.00%) but is not uniformly improving. It is faster than ordinary on34/64 roots and slower on30/64 at512, 9/16 vs7/16 at1024. Actual official root6406: ordinary452, noise189, progressive157 persistent ticks; root7895: ordinary331, noise482, progressive158. Fresh1024 row7: ordinary784, noise510, progressive318; row15: ordinary707, noise753, progressive318. Progressive beats the noisy model on **all 64+16** paired long roots. The narrow range of progressive first-persistent ticks suggests a more consistent length-proportional procedure on this limited problem family; not a proof of mechanism or universal trainability. The noise-only model also loses four native samples at the 30-loop endpoint and one 128-bit case at the final horizon. All raw case error arrays preserved.

## Failure of the naive combination

Progressive+noise at initial paired weights and the same .2 relative RMS used in the earlier released-model continuation first reports loss ~.693 and near-zero exact. Between updates701–800, mean loss rises to16.87 and observed max gradient norm135,809.59. It partly recovers by logged update900 (mean loss .557), then nonfinite loss assertion triggers before the next 100-step report (exact failure update unavailable). No corrupt update was applied or checkpoint claimed. This is an actual numerical failure of the registered combined recipe, not a missing data point to replace with a handpicked seed. Earlier **continuation** of already trained progressive width400 model with the same relative-noise amplitude succeeded; the contrast shows that acquisition stability and post-competence continuation are distinct questions.

## Empirical perturbation recovery boundary

Single fixed perturbation relative .2 injected at floor(.75W), then clean continuation. Since models settle at different rates, the pre-correct denominator differs. Do not compare recovery fractions without that denominator; a stronger shared-competence test on actual published model and both archived continuations is the separate [W2b frozen recovery](frozen_recovery/RESULTS.md). W2b qualifies all32/32 and shows that clean progressive is itself extremely robust: clean retains32/32 continuously even at 2× hidden-state norm, while noisy can temporarily degrade. Thus neither W2a nor W2b establishes that hidden noise uniquely creates invariant basins.

## Source, audit and actual resource accounting

- Pinned upstream code and data identical to the prior published continuation. All source and official archive SHA256 rows passed; CPU native full-forward and progressive suffix parity smoke bit-identical. Labels independently checked by cumulative XOR. Recall ON in every arm isolates the progressive loss, **not entire recall+progressive package versus non-recall**. Smaller width64, fixed learning rate warmup, one paired seed and shorter schedule are intentional; no claim of reproducing published width400 population means.
- All four completed arm source weight hashes identical at initialisation. Final weight hashes and full per-case curves, perturbation prefixes, exact persistent computation independently rederived by summarize.py from raw arrays. No test checkpoint selection. Model final and equal-update checkpoints retained only on scratch, original SHA256 in outputs.sha256; compact per-case eval files tracked. Work =13.7707389e12 MAC proxy units per ordinary arm; other arms within .063% cap. Actual elapsed throughput differs (see train reports). Training and all evaluations strict FP32, TF32 disabled, deterministic cuDNN.
- H100 job1481279 (node trig0041), allocated5m25s, failed at combined. Operational completion job1481347 (trig0038), allocated1m51s, completed gain-only with exactly unchanged design. Total allocated 7m16s H100 =0.121 GPU-hours; CPU recovery separate. No additional training or tuning. SHA256 identities of prior completed outputs verified before and after gain-only completion.
- Raw artifact and model source path: `/scratch/memoozd/rrl/paper2-deep-thinking-w2-20261203`; original official vendor/source path `/scratch/memoozd/rrl/ut-published-progressive-20261202`. Local compact run reports, raw gzip per-case arrays, pre/post retry hashes and scheduler evidence provide reproducible audit. Final weights and checkpoint blobs not copied locally/pushed. Run `python3 summarize.py` to regenerate metrics and `python3 plot.py`, `python3 plot_pair.py` for figures. The older published continuation data figure is separate: `published_curves` generated with `plot_published.py`, not mixed with this from-scratch experiment.

## Decision for the manuscript

Do **not** claim outperforming Deep Thinking or that noise reliably generalizes better. W2 benchmark now has a valid positive control learned from scratch, qualitative evidence that standard progressive loss provides substantially faster and more consistent execution, a meaningful numerical failure, and the independent frozen shared-competence robustness counterexample. Paper 2 can still be strong if it proves formal guarantees that empirical progressive/noise performance alone does not entail. Certifying the released standard progressive network or differentiating certifiability independent of raw accuracy would be a consequential new result; repeating this pilot at larger width merely to seek a favorable noise win is not justified.
