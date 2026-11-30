# Systematic noise extrapolation study — November 30, 2026

## Executive finding

The strongest result is not merely deeper NAND expressions. A frozen
two-channel, **22-parameter** recurrent network learned through terminal
reward on trees with at most eight leaves, then executed supplied 64-bit
multiplication, 1024-bit addition, 64-element sorting and 100,000-gate
DAGs with every tested output correct. No circuit-task training.
The larger original NAND models executed every gate in two separate
100,000-gate tests, and all 1024 output entries of a 163,841-gate graph
closure circuit. Exact greedy and stochastic correctness must be
distinguished: independent sampling of 100,000 output bits compounds
even very small per-bit uncertainty.

Across **109 distinct finite binary operations** (120 predetermined
draws, complete two-state census), the effect is statistically descriptive,
not universal: mean irregular-256 expected accuracy 43.8→47.7% for RL,
42.0→47.7% for terminal-label CE. Many large arbitrary tables are not
learned natively, and aggregate accuracy is below the mean constant-class
baseline of 48.5%. For the diagnostic subset of nine distinct operations
learned to >=95% expected native accuracy by both RL arms with OOD
majority <=80%, accuracy 78.7→92.3%. The equivalent CE subset (26 tables)
58.0→73.2%. Noise is not exclusive to reinforcement learning.

## A. Frozen large NAND scale

[All results](experiments/noise_frozen_scale/RESULTS.md) ·
[Figure](experiments/noise_frozen_scale/scale_results.png).

Four original paired seeds, no training, same exact per-circuit tick horizon.
Counts are policy/input pairs (shared input bank), not independent samples.

| Task | Circuit gates | Ordinary exact | Noise exact |
|---|---:|---:|---:|
| 64-bit prefix add | 2,887 | 0/32 | 32/32 |
| 256-bit prefix add | 15,111 | 0/32 | 29/32 |
| 1024-bit prefix add | 74,759 | 0/32 | 24/32 |
| 1024-bit ripple add | 15,360 | 0/8 | 8/8 |
| 16-bit carry-save multiply | 4,937 | 0/32 | 32/32 |
| 32-bit carry-save multiply | 18,944 | 0/32 | 32/32 |
| 64-bit carry-save multiply | 73,511 | 0/32 | 32/32 |
| 2048-bit popcount | 63,979 | 0/32 | 28/32 |
| 64-element sort (4-bit keys) | 56,448 | 0/32 | 32/32 |
| 256-bit modular add (mod 2^256−1) | 31,500 | 0/32 | 32/32 |
| 256-way conditional selector | 8,160 | 0/64 | 63/64 |
| 100,000 gates, all outputs, depth 10 | 100,000 | 4/16 | 16/16 |
| 100,000 gates, all outputs, depth 100 | 100,000 | 3/16 | 16/16 |
| 16×16 relational composition | 19,712 | 8/32 | 32/32 |
| 32×32 reflexive transitive closure | 163,841 | 0/16 | 16/16 |

The 1024-bit ripple case has depth 4099, much deeper than the imperfect
prefix adder depth44. Therefore the first observable failure boundary
does not track depth monotonically. Exact graph relabeling, redundant
double-negation and additional disconnected gates preserve noisy
accuracy. Both schoolbook and carry-save 16-bit multiplication are
perfect. Random graph size, depth, output count and fan-out were varied
with measured graph properties. Reconvergence is not independently
controlled from topology. The largest all-output tests remain small
input banks; no asymptotic guarantee.

## B. Arbitrary nonlinear table study and capacity discrimination

[Full table report](experiments/noise_finite_operation_tables/RESULTS.md)
· [complete table summary with values, properties, FLOP estimates and all
evaluated sizes](experiments/noise_finite_operation_tables/table_summary.json).

120 draws, 109 distinct operations, two paired seeds, four objectives,
six cardinalities, native <=8 leaves, held-out up to 4096 leaves and
shared DAGs. 960 width16 training records, then 192 high-cardinality
width32/64 discriminating follow-ups. All outputs are included.
Natural uniform leaf sampling means output imbalance is explicitly
reported, unlike the balanced named-domain tests.

| Cardinality | Distinct tables | Ordinary RL OOD | Noise RL OOD | Ordinary CE OOD | Noise CE OOD |
|---|---:|---:|---:|---:|---:|
| 2 | 16 | 87.0 | 92.8 | 89.0 | 95.9 |
| 3 | 19 | 67.7 | 73.9 | 66.1 | 78.4 |
| 4 | 20 | 52.4 | 58.0 | 48.8 | 59.2 |
| 8 | 18 | 26.6 | 30.2 | 21.4 | 24.5 |
| 16 | 18 | 17.8 | 19.2 | 17.2 | 17.8 |
| 32 | 18 | 13.9 | 14.9 | 12.9 | 12.6 |

Across all tables RL gain >5pp for 29 and loss >5pp for 5; CE noise
gain >5pp for 33 and loss >5pp for 4. No strong simple association with
associativity/idempotence/commutativity established. Width64 improves
native supervised performance on selected C8 tables from 17.6→84.2%
but not OOD (14.1%), so capacity alone does not solve arbitrary
operation-table generalization. C16 and C32 remain largely unlearned.

## C. Parameter efficiency and supervised controls

[Capacity report](experiments/noise_capacity_comparison/RESULTS.md) ·
[Width figure](experiments/noise_capacity_comparison/capacity_width.png).

399 new runs, width 2/4/8/16/32, tied/untied, four objectives, .1/.3
noise, and five extended domains. All three seeds jointly >=99%
native and held-out expected accuracy: noise RL NAND width2/22
parameters, minimax width8/203 parameters. Ordinary RL never meets
the criterion at any tested width (up to 2242 NAND/2339 minimax
parameters). Noise CE meets it at NAND width2, minimax width4, sets
width4; ordinary CE never reaches it in these sweeps. This is empirical
parameter efficiency, not a proof of the minimal representation.

Frozen 22-parameter NAND noise-RL and noise-CE each attain 12/12 on
64-bit multiplication, 64-element sorting, 1024-bit prefix add,
256-bit ripple add, 256 outputs of a 100,000-gate DAG. Ordinary RL
scores 4/12, 4/12, 2/12, 4/12, 0/12 respectively. The tiny model has
256 times lower H² core matrix compute than width32, ignoring other
costs, at identical node-tick count.

Untied six-layer comparison largely fails when the last layer is
repeated beyond six ticks. This is a heuristic extrapolation comparator,
not a parameter-matched nonrecurrent architecture. Larger payoff
alphabets are much harder (8-valued min/max 24.5→47.8% OOD RL,
16-valued 17.9→26.0%). Extended two-element set operations fail in
RL but CE 46.4→87.0% OOD with noise. Four-element full set algebra
and 2x2 relational composition are far from satisfactory.

[Negative-domain supervised controls](experiments/noise_supervised_negative_controls/RESULTS.md):
26 new CE/noisy-CE runs reproduce the prior task generators and counted
budgets. Ordinary CE does not rescue binary sorting, graph reachability
or nearest-source extrapolation. Distance mod3 on random 32-node
graphs improves under both objectives, but fails on long paths. These
are matched architecture supervision comparisons, not a reproduction
of an external paper's stronger algorithmic reasoning architecture.

## D. Minimax, quantified logic and fixed points

[All semantic transfer outcomes](experiments/noise_semantic_extensions/RESULTS.md).

- Matched 16-variable QBF: 24/48 ordinary vs 48/48 noise. These true/
  false pairs have identical quantifier prefix, identical number of
  satisfying assignments and same type/number of equality constraints;
  only dependency ordering changes. Complete truth-value tree is
  supplied; this is not efficient raw-formula QBF solving.
- Transposition DAGs: optimal Connect Three moves 48/96→88/96,
  tic-tac-toe 57/96→71/96. All legal move values are read out, and each
  position has a meaningful choice between different optimal values.
- Direct higher arity fails (eight-way noise 0/96), while binary folding
  gives 96/96 in both arms. Structural generalization has limits.
- 64-variable monotone dataflow closure, predetermined 64 rounds,
  correct final and penultimate vectors 0/48→43/48. Ordinary predictions
  stabilize in 47/48 despite being wrong, so stability is not correctness.
  Initial dataflow bank used oracle stopping; fixed-horizon control
  removes this dependency. All computations use supplied unrolled graphs.
- Relational composition, Cartesian product and closure supplied as NAND
  programs are exact in the tested noisy policies; native direct
  16-state relation learning is substantially harder.

## E. Direct larger-task learning versus transfer

[Direct circuit control](experiments/noise_direct_circuit_learning/RESULTS.md).

Exact original NAND initializations, direct terminal whole-output
RL, same counted node-tick budget as original training (including its
calibration passes), then fivefold budget. Same fresh evaluation banks.

| Task | Ordinary direct at 1× | Ordinary direct at 5× | Frozen ordinary tiny training | Frozen noise tiny training |
|---|---:|---:|---:|---:|
| 4-bit multiply | 1.44% | 9.07% | ~0% | 99.96% |
| 16-bit popcount | 3.76% | 3.81% | 17.18% | 99.59% |

This is learning to execute a supplied circuit, not discovering its
design. Direct training has nonzero mixed groups (e.g. multiply 348 at
5×) but does not become competent. Compute is matched, not rollout count:
a large direct rollout is much more expensive. Prior full-word addition
direct-long study provides a complementary task where the algorithm
itself is not supplied (see noise_direct_long).

## Provenance and operational completion

Seven Slurm jobs 2981625 / 2981636 / 2981645 / 2981658 / 2981667 /
2981674 / 2981685, all COMPLETED exit 0, def-zhijing, 192 CPU nodes.
Total 1585 new training records (1152 table, 399 capacity, 26 negative
control, 8 direct) and 508 separate frozen evaluation records. All
remote result manifests and source hashes matched; paired initial/fork
hashes, training budgets and bank identities audited. See
[accounting](experiments/noise_finite_operation_tables/slurm_accounting.txt)
and [audit script](experiments/noise_finite_operation_tables/audit_all.py).
The bulk training record archives are tracked in compressed form with
per-record SHA-256 manifests and restoration instructions; smaller results
are individual JSON files. All raw records retained locally.
No pending jobs from this panel. No claim about prior-art novelty beyond
the tested comparisons; supplied literature notes were hypotheses/context,
not independently reproduced or verified in this experiment.
