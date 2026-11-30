# Fragility and alternate exploration: first wave

User requests direct comparison with full-task ordinary training,
preservation/conversion of noise-discovered computation and unlikely
behavior exploration; later supplies exact acquisition/destruction and
selectivity-loss findings from snapshot reproduction. Do not duplicate
concurrent direct-long arithmetic work; investigate distinct corridor
direct-long case. No desire to suppress all momentum: same optimizer
motion can create and destroy useful regimes.

32 training endpoints (20 corridor, 12 full-addition alternate
exploration), plus the registered per-endpoint corridor retained/reset
Adam and zero-gradient continuations. Exact terminal verification,
fixed independent held-out banks, compare actual compute and proposals.
No claim that shaped entropy/rarity weighting preserves the same
objective; these are explicit alternative interventions. Archived
fixed/noise/logit arms reused only with verified matching metadata.
Separate frozen weight geometry, transplant and checkpoint-selection
audits, and preservation/specialization training in progress.

Expanded shared node before submission (all source ready): 21 additional
training arms + three frozen controls for full-adder depth specialization,
including mixed thinking depth, optimizer and displacement controls.
Total 53 training endpoints plus three frozen and corridor continuations.

Added 9 hybrid transplant specialization runs + three frozen hybrids
(readout-only, full, random coordinate mask; all same terminal reward).
Final total 62 training endpoints + six frozen controls plus corridor
continuations, source hashes fixed before submission.

Submission 2981079 on def-zhijing/debug, one 192-CPU node,
25 minutes. Source 5c6529e, all 39 staged hashes checked.
Remote /scratch/memoozd/rrl/fragility-panel-20261130-5c6529e.
16 local tests passed across all four families.

## Completed first wave

Job 2981079 completed exit0 in 101s on tri0001. All 68 individual
records (62 training endpoints, six frozen controls; corridor each
also has three continuation arms) and three optimizer checkpoints
retrieved and SHA256 verified. All remote audits passed.

### A. Direct-long ordinary corridor vs short-noise

Four paired seeds; direct long training gets 18 ticks, same short
noise model six ticks. Actual counted node work matched or deliberately
5.11x larger for same-attempt arm.

| Training | Native short6 | Long18 | Giant64 | Long18 after retained Adam100 |
|---|---:|---:|---:|---:|
| Short fixed | 99.9 | 36.0 | 25.0 | 33.5 |
| Short noise .1 | 99.9 | 59.5 | 45.5 | 53.2 |
| Direct long, compute matched | 57.5 | 50.2 | 36.7 | 33.4 |
| Full lengths, compute matched | 72.3 | 53.7 | 45.0 | 36.3 |
| Direct long, equal attempts (5.11x work) | 55.0 | 50.9 | 28.6 | 36.6 |

Only short-noise seed42 and compute-matched direct-long seed44
reach registered joint native/long qualification. Direct-long
seed44 long18 81.8→27.1% after retained ordinary100; noise42
95.9→79.3%, reset 26.0%, coast25.0%. Insufficient matched qualified
endpoints to generalize comparative stability; ordinary direct-long
also fragile. Remote replay240 panels max diff0.
Separate concurrent [direct long arithmetic](../noise_direct_long/RESULTS.md)
found ordinary width curriculum (even 10x budget) far below short noise
on 256-bit output; direct256 reward-access screen near zero, not
proof of universal impossibility.

### B. Alternate exploration / rarity weighting

All arms from exact selected full-adder checkpoint, three paired
streams. Archived ordinary/noise/logit anchors verified with same
task/compute streams; no rerun. Exact whole-word uniform width32/64:

| Mechanism | Native5/6 | Long32/64 |
|---|---:|---:|
| Ordinary | 98.87 | .06 |
| High hidden noise .3 | 98.96 | 99.88 |
| Calibrated logit | 98.19 | 87.57 |
| Rare successful word weighting | 99.32 | 3.24 |
| Shuffled rarity weights | 99.51 | .26 |
| Temperature2 | 98.41 | 25.91 |
| Entropy | 99.08 | .32 |

Temperature has one 77.73% continuation and two near0; rarity one
8.36%, other near0. No consistent alternative to .3 internal noise.
Rarity and entropy modify optimizer credit/objective; unique correct
arithmetic output means dominant-output exclusion is degenerate.
Remote replay and exact historical provenance matched.

### C. Preserve while learning faster (full addition)

All three archived high-noise policies restored bit-for-bit on
Trillium, including historical Adam and RNG, no fallback required.
Four-tick native specialization has real headroom, but locality
imposes theoretical width5 ceiling <=93.75%. All arms identical
padded32 recurrent forward/backward and 307,200 reward proposals
per trained run; mix32 activates 4.5x more node ticks than all4
(22.08M vs4.91M stream0), so not equal economical active work.

| Arm | Native5/4 expected | Uniform256/512 expected |
|---|---:|---:|
| Frozen | 85.58 | 99.03 |
| Ordinary fixed4 | 91.31 | 32.29 |
| Skip exact zero gradient | 89.70 | 64.96 |
| Adaptive current-only (beta1=0) | 89.45 | 32.72 |
| Anchor | 85.72 | 98.91 |
| Matched displacement | 89.48 | ~0 |
| Mix4/6 | 90.14 | ~0 |
| Mix4/32 | 91.01 | 96.48 |

Mix4/32 improves every stream at native4 while preserving most
long capability (189/192 greedy). Mix4/6 fails despite same terminal
goals; anchor preserves but does not materially improve. Importance
of actually executing the longer computational procedure during
continued training, with same short input distribution. Stress
256-balanced/full-propagate still weaker than frozen (at512
72.65/59.86 vs94.23/77.45; at1024 78.34/66.63 vs96.83/94.09).
Not cost-free or full preservation. Frozen control no learning
budget. All 48 local replay sampled/greedy counts exactly match;
three floating exact probabilities exceed 1e-6 tolerance (maximum
2.294e-6), recorded rather than silently relaxing. Exhaustive all
2048 width5 uniform input words: mix32 native4 .90209 vs frozen
.85856, fixed .90529. See preservation diagnostics.

### D. Frozen recurrent core transplant and readout-only specialization

All arms exact same hybrid noise30 backbone + paired ordinary readout,
fresh Adam, terminal-only four-tick training. Coordinate mask controls
match number of trainable parameters but not their functional role.
Native uniform5/4 expected / long full32/64 expected:

| Arm | Native | Long |
|---|---:|---:|
| Frozen hybrid | 82.82 | 99.18 |
| Full ordinary | 90.39 | ~0 |
| Readout only | 88.65 | 98.36 |
| Random 34 coordinates | 86.09 | 22.19 |

Training readout-only learns faster execution while preserving acquired
computation; full ordinary changes destroy it, random equal-count
mask not sufficient. Remote replay48 panels max diff0. This uses
architecture's existing separation between backbone/readout, not
a human-chosen desirable mathematical skill. Still frozen backbone
limits learning capacity; mix32 shows a complementary all-parameter
generic preservation mechanism.
