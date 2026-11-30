# Direct long-word ordinary RL results

All 18 registered long-training records completed. Direct256 gate again
rejected: remote frozen screen estimates 2.1577e-146 total mixed groups
across five hypothetical zero-gradient Adam update states. No direct256
training was launched. The input-bank estimate does not prove the task
has no positive reward anywhere in its exponentially large support.

The independent local `summarize.py` audit checks retrieved SHA256
manifests, common selected checkpoint identity, each actual node-tick
count and registered update schedule, and independently replays all
18×6 primary evaluation panels from saved weights. All 108 sampled
and greedy counts matched; max exact-probability discrepancy 2.14e-7.
Source historical short-noise record hashes and frozen-bank policy
provenance matched. See `result_summary.json`.

## Exact whole-word expected success (%)

Mean across three continuation streams of **one selected competent base
checkpoint**. Same uniform independent operand banks and inference ticks
(width5:6, width8:12, width16:32, width32:64, width64:128,
width256:512). Width256 uses 64 fresh words shared across each policy;
smaller widths through32 use 512 words shared likewise. All evaluate
without perturbation. Ordinary long training was given 2w ticks during
training itself (not artificially limited to six).

| Training | 5-bit | 8-bit | 16-bit | 32-bit | 64-bit | 256-bit |
|---|---:|---:|---:|---:|---:|---:|
| Direct8 matched cap | 73.42 | 62.54 | 43.30 | 26.35 | 17.51 | 0.00036 |
| Direct16 matched cap | 85.53 | 71.07 | 52.35 | 36.07 | 17.45 | 2.96 |
| Direct32 matched cap | 96.79 | 52.04 | 9.64 | 0.386 | ~0 | ~0 |
| Direct32 10× cap | 88.43 | 60.09 | 22.43 | 4.97 | 1.02 | ~0 |
| Size curriculum matched cap | 80.43 | 83.78 | 74.93 | 61.14 | 39.67 | 7.47 |
| Size curriculum 10× cap | 57.37 | 83.45 | 75.31 | 56.88 | 31.75 | 7.27 |
| Historical short noise .3 | **98.96** | **99.97** | **99.94** | **99.88** | **99.76** | **99.04** |

Sampled full correct words at width32: 405,553,6,77,940,874,1536 out
of1536 respectively. At width256: 0,6,0,0,13,14,192 out of192.
The same width256 ordinary averages hold even at 1024 thinking ticks.
One ordinary 10× curriculum stream reaches 86.88% width32 and 21.81%
width256 (14/64 sampled), while native width5 declines to 58.58%.
So ordinary wider curricula can learn genuine partial length
generalization. They do not reach the tested short-noise frontier.

## Learning opportunity and compute

Aggregated across three continuations. Mixed groups are the number of
16-proposal groups with at least one success and one failure, required
for nonzero group-centered advantage. Raw rewarded examples can all be
in homogeneous success groups and give zero contrastive signal.

| Training | Total updates | Attempts | Rewarded words | Mixed groups | Nonzero gradient updates | Node-tick ratio |
|---|---:|---:|---:|---:|---:|---:|
| Direct8 | 1601 | 614784 | 280756 | 600 | 494 | 0.999 |
| Direct16 | 423 | 162432 | 65520 | 279 | 188 | 0.997 |
| Direct32 | 108 | 41472 | 330 | 6 | 6 | 0.988 |
| Direct32 10× | 1092 | 419328 | 10183 | 102 | 94 | 9.993 |
| Size curriculum |1121 |430464 |356904 |751 |531 |0.989 |
| Size curriculum 10× |11243 |4317312 |3824836 |2347 |1995 |9.983 |
| Short noise .3 |4800 |1843200 |1808258 |17263 |not recorded |1.0 |

The comparison uses actual counted forward+backward node ticks, not
wall-clock or FLOPs; each backward tick is generally more expensive.
Ordinary was given one forward and one backward per task/tick, versus
the historical noise trainer's three forwards plus one backward (two
calibration forwards), so ordinary was permitted roughly twice the
number of gradient-bearing node ticks at the matched aggregate cap.
This deliberately advantages ordinary. Adam updates are committed even
when the fresh gradient is zero, just as in the native baseline.

The direct32 frozen screen (1.28e-6 expected exact on one 128-input bank)
underpredicted actual rewarded words because successful groups remain
very rare but highly concentrated by task, and weights evolve. At
matched direct32 cap there were only six mixed groups among 2,592
groups, despite 330 total successful proposals. The tenfold budget
improves learning but remains far below short noise. Shorter widths
supply more reward-bearing groups and permit partial transfer.

## Inference

The result is more than simply a held-out test win at equal training
length. In this specific architecture, objective, checkpoint and
finite compute range, training with short noisy computations is also
far more efficient than granting ordinary RL explicit longer training
words and adequate recurrent ticks. The direct256 screen points to a
terminal-reward access barrier, while intermediate-size curricula
successfully bypass part of that barrier without reaching the noise
performance.

Do not claim impossibility of learning by ordinary RL: different
curriculum schedules, optimization budgets, exploration policy,
architectures, or objective semantics might catch up. These three
streams share one selected historical competent seed; not a population
estimate. No new training was run for this analysis.
