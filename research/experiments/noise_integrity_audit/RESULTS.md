# Integrity audit results

## 1. Exact replay and random noise

On Trillium, original width16 and new categorical width2 NAND, paired
ordinary/noise seed42, were independently replayed with an instrumented
forward wrapper. All four archived fork hashes, final weights, rollout
counts and evaluation dictionaries match **bit for bit**. Each noisy
run has exactly 1200 noisy gradient-bearing calls, no noisy evaluation
calls; ordinary runs have zero noisy gradient-bearing calls. The
original trainer's two calibration forwards are separate and counted.

Reconstructed every effective noise tensor on the original cluster
environment; all 10 sampled actual-call hashes matched. 1200 distinct
tensors per noisy run. The local Mac reconstruction differed in some
float-level tensor hashes even with matching first 24 values and shape;
this is why the strict reconstruction used original cluster hardware.

| Statistic | Original 16-channel | Tiny 2-channel |
|---|---:|---:|
| Scalar draws | 186,163,200 | 22,487,040 |
| Mean | -0.00001061 | -0.00001693 |
| Standard deviation | 0.29999465 | 0.30000233 |
| Tick correlation | -0.000228 | 0.000099 |
| Within-group adjacent replica correlation | -0.000377 | -0.001711 |
| Adjacent node correlation | -0.000283 | -0.000075 |
| Channel correlation | -0.000210 | -0.000095 |
| Root target correlation | -0.001088 | -0.003800 |
| Internal gate truth correlation | 0.001504 | -0.000807 |
| Leaf truth correlation | 0.001729 | 0.001265 |
| Identical adjacent replica tensors | 0 | 0 |

PRNG is reproducibly seeded, not a label-dependent draw; task, action
and noise use independently initialized generator objects. Correlations
are empirical checks, not mathematical proof of PRNG independence.
All inputs are one-hot observed leaf values or the same NAND tag
[0,0,1] at internal gates. The root target is used for balanced sampling
and terminal reward; it is not an input or a gradient label in RL.
The CE control deliberately receives terminal labels, separately.
Frozen evaluation receives no noise and no target value. The original
circuit bank computes reference values, but only copies the external
leaf values into observations.

The instrumented second tiny run captures actual sampled actions,
uniform action draws, all hidden state vectors and noise arrays from
the first three rollout groups at updates 1800,1801,2000,3000. At
update 2000, third group, target 1, probabilities of sampled class 1
are .99942,.99556,.99870,.12385,.99933,.99980,.99967,.99907.
Actual sampled actions = [1,1,1,0,1,1,1,1], rewards = [1,1,1,0,1,1,1,1].
Noisy training is not simply achieving more terminal wins:

| Model | Ordinary wins | Noise wins |
|---|---:|---:|
| Original seed42 | 572411 / 576000 | 572343 / 576000 |
| Tiny seed42 | 557910 / 576000 | 554365 / 576000 |

Original raw capture: captured/tiny-noise30.json, with complete actual
per-tick noisy states; its endpoint again matches archived weights exactly.

## 2. Independent oracle and actual internal trajectories

Independent tracer (trace.py) imports neither the training generator
nor the circuit generator. It creates arbitrary DAGs, hand-wires
parity/XOR, builds leaf-only input arrays, and separately evaluates
truth with recursive memoization. The model uses only its trained
local update and existing final readout at **every** node. Exhaustive
8-bit input enumeration on 12 independent 100-gate graphs, 1197 of
1200 gates vary output across inputs. 307200 internal gate predictions
per policy. No balanced target generation.

| Policy | Correct internal gates | Correct all-gate programs |
|---|---:|---:|
| Tiny ordinary 42 | 262831 / 307200 | see raw per-graph |
| Tiny noise 42 | 307200 / 307200 | 3072 / 3072 |
| Tiny noise 43 | 307200 / 307200 | 3072 / 3072 |
| Tiny noise 44 | 307200 / 307200 | 3072 / 3072 |
| Original ordinary 42 | 281877 / 307200 | see raw per-graph |
| Original noise 42 | 307200 / 307200 | 3072 / 3072 |

All four noisy policies also got every internal gate on 256 exhaustive
inputs to hand-wired 8-bit parity correct, while both ordinary policies
got the root right only 128/256. Arbitrary vertex renumbering preserves
outputs. A scalar, per-node evaluation agrees with the vectorized
forward on the hand-wired graph.

### Concrete trace

The chosen illustrative failure input is a=0,b=0,c=1 for
(a XOR b) AND c. Six gates in order are NAND(a,b), NAND(a,g3),
NAND(b,g3), XOR(a,b), NAND(XOR,c), final inverter. True vector:
[1,1,1,0,1,0].

| Tick | Ordinary decoded gates | Tiny noise decoded gates |
|---|---|---|
| 1 | 111111 | 111111 |
| 2 | 111101 | 111000 |
| 3 | 111001 | 111011 |
| 4 | 111001 | 111011 |
| 5 | 111001 | 111010 |
| 6 | 111001 | 111010 |
| 7 | 111001 | 111010 |

The ordinary policy becomes very confident in a wrong output; the
noise-trained policy converges to the correct entire vector. The
complete 8-input table, all hidden coordinates and output probabilities
are in trace.json. The chosen failure illustration is explicitly
selected, while the exhaustive banks above are not.

### Causal counterfactual

A 64-NOT chain, two inputs differing in one external bit: in all
three tiny noisy policies, the first hidden and decoded difference at
depth64 occurs at tick65, exactly the causal minimum. Both outputs
are then persistently correct. Ordinary too can succeed on this
linear chain, so it is not a sufficient explanation of broad transfer.

### Clamped-parent intervention

Take hidden child states from the independently evaluated random DAGs,
classified by their true Boolean value, and initialize each parent
independently at a random hidden vector in [-1,1]. Clamp children, use
the learned recurrent update, test all 4 input pairs (4096 per pair).
At tick16 all three tiny noisy policies give 16384/16384 correct per
policy. The original width16 noisy seed42 has 8/16384 failures; ordinary
tiny seed42 13211/16384. This is empirical local computation, not a
formal stability certificate. No universal correctness claim.

## 3. Investigate previously observed failure, not hide it

The original noisy seed45 was wrong on all eight registered 1024-bit
prefix addition examples. Exact bank re-evaluation reproduces 16 wrong
output bits at tick90, all 8 whole outputs incorrect. At tick180 all
eight are correct; internal gate values are all correct, but the final
root readout still misdecodes 8164 leaf values. The leaf representation
need not share the internal gate decoder. The width2 noise seed42
correctly decodes every node and every output by tick45.

| Tick | Original seed45 wrong output bits | Tiny seed42 wrong output bits |
|---:|---:|---:|
| 1 | 4111 | 4111 |
| 32 | 2096 | 32 |
| 45 | 1952 | 0 |
| 90 (registered) | 16 | 0 |
| 180 | 0 | 0 |
| 270 | 0 | 0 |

The independent first pass used different float32 addition association,
giving 23 rather than 16 wrong bits at tick90; grouping observation +
bias exactly as the original code and using the original 2-example
batch shape reproduces the recorded 16. The longer-horizon outcome is
not a replacement for the registered results. This is a real sensitivity
of the larger policy, not a scoring bug.

## 4. Other domains, same audit

Independent DAG generator and scalar min/max, set union/intersection
and explicit cyclic tournament truth tables. Eight 100-gate DAGs x
128 inputs per policy, 3 paired seeds. Assess all internal values
with original root readout.

| Domain | Ordinary correct internal gates | Noise correct internal gates | Ordinary all-gate exact | Noise all-gate exact |
|---|---:|---:|---:|---:|
| Minimax | 155552 / 307200 | 305925 / 307200 | 38 / 3072 | 2691 / 3072 |
| Sets | 242604 / 307200 | 306762 / 307200 | 616 / 3072 | 2835 / 3072 |
| Cyclic tournaments | 283945 / 307200 | 304680 / 307200 | 1180 / 3072 | 2580 / 3072 |

Not all internal node predictions are perfect. This argues against a
scoring shortcut, while exposing nontrivial residual errors.

## Conclusion

The tested NAND results survive source inspection, exact reproduced
training, full noise-stream checks, independent exhaustive evaluation,
internal node trajectories, and a causal counterfactual. We found no
label leakage, deterministic broadcast artifact, or final-output
scoring error in these tests. The models really execute the supplied
local computational graphs, not invent them. The architecture explicitly
supplies graph connectivity and the same local operation at each gate;
this is an important inductive bias. Perfect finite greedy evaluation
does not establish universal correctness, nor does the audit explain
why noise induces the observed representations, prove generalization
to arbitrary programs, or verify all prior experiments exhaustively.

Three additional diagnostic jobs (2981773, 2981818, 2981828) complete,
all exit 0, def-zhijing. Exact source manifests and results checked.
