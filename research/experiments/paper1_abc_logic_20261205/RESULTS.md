# EPFL actual logic synthesis: bounded pilot final
The registered experiment (PLAN.md) tested whether actual subsequent logic synthesis and LUT mapping invert cheap intermediate AND ranking. ABC 1.01 / EPFL source commit are pinned; the initial serialization failure is archived separately. Corrected candidate generation and common deterministic resyn2 + if -K6 finishing used the same original script banks. LUT counts and levels are not physically measured area/delay.

**Result:** 9/11 circuit panels completed before user-directed local compute stop, 238/243 candidates pass default ABC combinational equivalence checking, 5 timed out (all sqrt), zero other failures on completed panels. log2 and voter (54 planned candidates total) were censored at whole-panel granularity; the unfinished workers' internal partial results were not released and are not counted as verified or failed. Stop and active commands documented in censor.log. No additional local compute was undertaken after stop.

| EPFL circuit | Verified / attempted | Full portfolio best count,depth (may differ) | Raw top4 Pareto recall | Raw top8 recall | Fixed 3 classical recall |
|---|---:|---:|---:|---:|---:|
|adder|27/27|257,51|100%|100%|100%|
|max|27/27|776,32|0%|33.3%|33.3%|
|bar|27/27|512,4|100%|100%|100%|
|sin|27/27|1452,35|0%|0%|50%|
|multiplier|27/27|5895,53|0%|100%|0%|
|square|27/27|3920,50|100%|100%|0%|
|priority|27/27|151,16|100%|100%|0%|
|int2float|27/27|45,3|0%|0%|0%|
|sqrt|22/27|3315,1004|0%|33.3%|0%|

Macro mean exact vector recall is 44.44% (top4), 62.96% (top8) and 31.48% (fixed 3). Full recall on 4/9, 5/9 and 2/9 respectively. For the eight fully verified panels all-reference means 100% of observed feasible vectors; sqrt's reference is only the 22 verified candidates, so not a certificate of entire portfolio coverage. No global optimum claim. The respective accumulated serial process times (generation, finishing, CEC, including invalid selected attempts) are 236.07s, 344.07s, 135.29s, and 979.58s all; these are sums of process wall times from a shared-host run, not isolated end-to-end timing or throughput.
 
Independent SAT-only CEC rechecks of 14 archived distinct-vector witnesses from six completed roots pass 9/14, remaining five timeouts/inconclusive. This is not a contradictory result: every original candidate counted verified had successful default by-name CEC (FRAIG+SAT); see audit.json. Other panels not independently SAT-only rechecked due cap. Archive includes verified nondominated BLIF outputs, candidate raw/finished stats, CEC logs, timings, exact scripts, source and executable hashes. Corrected summarize.py makes raw top-k selections before observing verification and charges invalid attempts. Initial failed serialization run retained separately; never counted.
 
Interpretation: rank inversion survives actual non-CNOT compiler optimization. For max and sin the fixed scripts already obtain best LUT count while missing alternative tradeoffs; do not infer a practical benefit from recall alone. A stronger next step might train generation to exploit this finishing process, then compare against tuned classical script portfolios and charge all cost; nothing here establishes such learned superiority. No scheduling proof for ABC and no hardware-delay claim. See RESULTS_PARTIAL.md for witness examples and setup.
