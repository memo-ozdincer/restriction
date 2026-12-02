# Positive incremental result on an actual published extrapolating model

**Result: noise improves the inference speed of the authors' released
Deep Thinking recall/progressive model, even relative to a matched clean
continuation, on the small fixed pilot banks.** It does not improve eventual
512-bit accuracy on this subset because accuracy was already 100%.

Published baseline: [Bansal et al., NeurIPS 2022](https://arxiv.org/abs/2202.05826),
official `training-roupy-Ambr` checkpoint, 3,123,600 parameters, saved
epoch5, actual loaded LR0.0005034146962085904. Exact original architecture
and progressive loss routine, official 32-bit training data and original
Adam state. The paper reports mean peak 97.12±1.88% on 512-bit problems
at237 iterations. Ours tests a deterministic subset of that official data
and one published checkpoint, so **this is not a statistically matched
reproduction of the paper mean**.

## First persistent exactness on all tested inputs

All three arms remain completely correct from the listed tick through
the fixed evaluation horizon. That is empirical persistence over the
observed window, not a certificate.

| Width | Test cases | Frozen released | Clean continuation | Noise continuation | Noise speed gain vs clean (ticks) |
|---:|---:|---:|---:|---:|---:|
|32 (native)|128|13|13|13|0%|
|128 (official)|32|56|48|46|4.2%|
|512 (official)|32|218|191|**169**|11.5%|
|1024 (fresh)|4|425|377|**301**|20.2%|

Speed gain is reduction in loop count, not measured wall-clock ratio.
All cases are correct at each arm's final horizon, 30/120/320/500 loops
respectively. Thus the gain is faster exact computation, not stronger
eventual exactness on these banks.

## Official 512-bit test: matched inference budgets

Exact complete output words, out of the same 32 official test rows:

| Tick | Frozen | Clean | Noise |
|---:|---:|---:|---:|
|120|0|3|5|
|150|2|8|11|
|169|4|17|32|
|180|5|23|32|
|200|15|32|32|
|237 (paper peak)|32|32|32|
|320 (extended)|32|32|32|

Total residual wrong bits across 16,384 outputs at tick150:
2299/1223/621 for frozen/clean/noise. At tick169:1624/517/0;
tick180:1221/166/0. Median first persistent correct tick per case:
201.5/163/156. This is not solely a lucky first-all-correct tick;
the noise arm improves the aggregate residual-bit and whole-word curves.

## Fresh 1024-bit test (small four-case exploratory bank)

| Tick | Frozen | Clean | Noise |
|---:|---:|---:|---:|
|300|0|0|3|
|350|1|1|4|
|400|2|4|4|
|500|4|4|4|

At tick300 total wrong bits 281/457/3 across 4096 outputs. Median
persistent-correct ticks391/365/287.5. N=4 is insufficient for population
accuracy inference. Larger-budget fixed 2048-bit follow-up was registered
after observing this speed result, [separate plan](followup/PLAN.md).

## Training and audit

One short continuation stream per condition. 48 updates, batch16,
768 official training strings, 1,285,120 forward node-ticks and
178,176 backward node-ticks in each arm, identical data/schedule/noise RNG
streams, source weights and loaded Adam moments. Original alpha=1
prog-loss function and 30-step max-forward accuracy pass.
At every max-depth training pass both arms are correct on all sampled
768 training words (the noise pass remains perturbed during training).
Mean prog CE loss .04057 clean vs .04108 noisy.
Hidden activation RMS mean .04831 and .04892, so relative sigma0.20
corresponds roughly to std0.0098 in this unbounded ReLU model.
The intervention is dimensionless multiplicative scaling of *additive*
Gaussian perturbation, not tuned from held-out data.

[Independent audit](audit.py) confirms exact source net and optimizer
tensor digest by restricted NumPy checkpoint reader; verifies all 30,000
official dataset labels for 32/128/512, all nine bank identities,
12 evaluation records' metric arithmetic from per-case errors,
matched training stream hashes, compute and initial state. It does not
independently re-evaluate every neural forward pass on a separate numerical
backend; [audit output](audit.txt). Primary evaluation uses the exact
published model code and same whole-word correctness metric.

The frozen checkpoint reproduces strong published 512-bit generalization
on this subset (32/32 at paper237). The paired clean short continuation
also improves speed, so noise must be compared to that arm, not merely
the frozen model. We do not claim exceeding the paper's published
population accuracy (already ceiling here), universal noise benefit,
or an RL-specific mechanism; this is terminal-label supervision.
The relevant novel diagnostic is marginal computation efficiency
beyond a strong progressive architecture rather than replacing it.

Job3000434, def-zhijing/compute, tri0394, 192 allocated CPUs,
COMPLETED in68s, exit0. [Scheduler evidence](scheduler_evidence.txt).
Source and official input hashes match local/remote.
Compact metric and stdout archive accompanies report; full original
37.5MB checkpoint, official 14.6MB input archive and two 12.5MB
continuation weight files are intentionally not committed. Checkpoints
and data retained remotely at
`/scratch/memoozd/rrl/ut-published-progressive-20261202/`;
original exact download links and hashes in [README](README.md),
continuation file checksums in [weight inventory](weight_inventory.txt).

## Fixed-budget follow-up: observed extrapolation limit

All three models fail all eight fresh 2048-bit prefix-parity
problems at exactly500 loops (0/8 at every tick). Aggregate wrong bits
2859/2334/2365; the noisy arm has no meaningful advantage over the
ordinary continuation here. This directly tests whether the moderate
speed gains imply substantially greater exactness at the next doubled
width and budget; they do not on this bank. See
[registered follow-up](followup/PLAN.md) and
[results](followup/RESULTS.md). No further jobs were launched.

Per-case actual first persistent correct ticks for the 1024-bit
cases in shared bank order:
- Published: 346,406,376,425.
- Clean: 374,377,356,334.
- Noise: 301,279,137,296.
All per-case persistent ticks and full correct/incorrect-bit curves for
every tested width are present in the compact archived JSON.
The 512-bit registered bank's eval loop elapsed times depend on process
parallelism; only loop counts are used for comparative speed claims.
