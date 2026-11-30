# Generalization of noise-trained computations: long ordinary RL and diverse domains

User requests further domains and asks whether ordinary RL could simply
learn 256-bit full addition directly. Registered before full remote
training. Four separate hypotheses:

1. Direct longer-word ordinary training may yield too few joint terminal
   rewards to change learned computation; an ordinary width curriculum
   might overcome this. Same selected exact checkpoint and optimizer,
   compare fair node-tick compute and 10x diagnostic. Frozen 256-bit
   screen estimated mean exact 5.61e-149 and effectively zero mixed
   groups even after historical Adam coasting; direct256 not launched
   unless remote screen changes. This is finite evidence, not a theorem.
2. Binary sorting requires global multiplicity and bidirectional
   distributed computation; all four ordinary learners competent on
   width5, weak at greater widths. Noise might select reusable sort.
3. Dyck-1 recognition (balanced parentheses) needs nesting and invalid
   prefix recognition; endpoint-controlled cases and identical-suffix
   matched positives/negatives rule out simple endpoint heuristics.
   Three of four ordinary learners qualified at native lengths; not
   proof of stack tracking.
4. NAND expression trees require nonlinear two-child composition.
   Ordinary learns all small trees; two seeds already near-perfect
   deep trees, others weak on large balanced branching. Ask whether
   noise improves existing headroom, keeping skew-depth control.

Three agents implemented independent panels and audited root sorting.
Failed noncommuting S3 and Boolean automata qualification is preserved,
not treated as noise comparisons. No prescribed algorithms, bit labels
or process rewards; exact terminal objective and matching compute within
each family. 66 training records, unless direct256 gate unexpectedly
qualifies. Four seeds per new domain, three suffix streams for selected
addition; not independent initializations. Trillium CPU base stack,
192 cores, def-zhijing. No additional scale to polish known significance.

Submission 2981028, def-zhijing/debug, 192 CPUs, 40-minute limit.
Snapshot 6ecb0eb, all 27 staged hashes verified, 17 local unit tests
passed. Remote /scratch/memoozd/rrl/noise-generalization-20261130-6ecb0eb.

## Results and recovery

Parent 2981028 completed 50 of 66 training runs; scheduler exit1 after
112s solely because Dyck startup locality test compared floats bitwise
across hosts (difference7.45e-9). No Dyck training in this job.
Recovered all 18 direct-long, 16 binary-sort, 16 NAND records and
SHA verified. Correction logged in DECISIONS.md and isolated retry
2981052 completed remaining 16 (67s, exit0). No duplicate training.

### Direct long ordinary training

Same exact selected full-adder base, preserved Adam. Expected whole-word
uniform correctness (%), three paired streams; 256 inference at512 ticks.

| Method | Native5 | 32 bits | 256 bits |
|---|---:|---:|---:|
| Direct 8, matched | 73.42 | 26.35 | ~0 |
| Direct 16, matched | 85.53 | 36.07 | 2.96 |
| Direct 32, matched | 96.79 | 0.386 | ~0 |
| Direct 32, 10x | 88.44 | 4.97 | ~0 |
| Ordinary width curriculum, matched | 80.43 | 61.14 | 7.47 |
| Ordinary width curriculum, 10x | 57.37 | 56.88 | 7.27 |
| Short hidden noise .3, matched reference | 98.96 | 99.88 | 99.04 |

Direct256 screen reproduced 5.61e-149 mean probability on finite bank;
estimated mixed groups ~2.16e-146 over 10x hypothetical optimizer coast,
so gate skipped direct256. Not a proof against all possible RL algorithms.
Direct32 matched gets only six mixed groups across 41,472 attempts
(330 correct words), 10x gets 102 mixed groups. Short noise30 17,263
mixed groups across 1.843M proposals. Ordinary uses one forward+backward
and noise three forwards+backward, so equal counted compute generously
allows ordinary more gradient-bearing node-ticks. Width curriculum
helps but does not close gap; additional compute does not guarantee
better generalization in this particular optimization schedule.
Independent 108 panels replayed, all integer counts match. Full details
[direct report](../noise_direct_long/RESULTS.md).

### NAND: new positive domain across four independent initializations

Train full binary depth1–3, six ticks, terminal root truth only. All
native depth3 512/512. At full depth8/18 ticks fixed337/512,
noise .1 320, noise .3 512, logit436. Frozen extension on independently
generated banks and irregular topologies, all 16 policies, no tuning.

| Frozen family, 4D+4 ticks | Ordinary | Noise .3 | Logit |
|---|---:|---:|---:|
| Full depth10 (2047 nodes) | 80/128 | 128/128 | 79/128 |
| Full depth12 (8191 nodes) | 80/128 | 128/128 | 64/128 |
| Irregular 64 leaves | 179/256 | 256/256 | 170/256 |
| Irregular 256 leaves | 171/256 | 256/256 | 169/256 |

Counts pool four models on shared independent banks (32 regular,
64 irregular). One high-noise seed needed more ticks at depth12;
irregular perfect at 2D+2 already. Ordinary and noise both succeed on
skew32, and one ordinary seed succeeds regular depth12 but not
irregular256. Thus nonlinear branching/shape composition matters.
Exact recursive verification and matched inference costs.
[Report](../noise_nand_tree/RESULTS.md).

### Binary sorting: negative but different partial skills

Native5 fixed96.85%, noise .1 99.96%, .3 99.87%, logit94.27%.
At width8/12 fixed62.07%, .1 25.72%, .3 15.08%, logit57.41%.
At width32 all <1% whole-vector success. At width32/64 greedy
ordinary monotone57.0%, exact count2.9%, mean absolute multiplicity error
9.128; high noise monotone1.46%, exact count9.96%, count error3.437.
Thus noise changes partial subskills toward multiplicity conservation
without learning a sort. [Report](../noise_binary_sort/RESULTS.md).
All 1,152 independent evaluation panels replayed.

### Dyck: partial finite-range improvement

Ordinary vs .3 noisy balanced length10 native 91.79→95.70%,
length64/130 72.26→75.39%. Identical-suffix paired both correct
length10/11 64→182/256, length12/26 68→136/256, length16/34 22→44/256;
length32 and64 all arms 0/256 pairs distinguished, and length64
output probabilities identical for pairs. Useful finite memory
improvement, not unbounded nesting recognizer. [Report](../noise_dyck/RESULTS.md).
Independent 1,296 panels replayed.

[Comparison figure](generalization_comparison.png). Frozen local
full-adder diagnostic separately shows ordinary 96.3% initial carry
only but20.55% internal generate and9.10% overwrite; high noise
98.13/99.68/99.68%. This suggests robust composition of simple local
rules rather than mere signal reach. See ../noise_full_adder_mechanism.
The new domains do not establish universal benefit, and S3/Boolean
automata qualifications failed, so no intervention comparisons there.
