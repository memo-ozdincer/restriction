# W1b mechanistic gate — genuine off-trajectory wrong basins, correct certified native prefixes

**Both hypotheses matter, but the arbitrary-parent entry theorem fails for a real mathematical reason.** For the two actually trained noise-.3 16-dimensional addition controllers, B000 (operands 00, true incoming carry 0) has stable, wrong greedy-output regions far from the target box, even when the predecessor remains in its correct L0 region. We independently certify those wrong regions under the same coordinatewise disturbance allowance 1e-5. The native all-zero path nevertheless enters the desired invariant region; an exact time-indexed proof covers every possible prefix up to three bits for both controllers. There is no arbitrary-width full-addition certificate here.

## Fixed predecessor diagnostics

Each row holds the predecessor at the exact representative midpoint of L0, with a fixed parent initial-state bank and 512 recurrent updates. All failed rows end at numerical fixed points (max residual 0 in the tested double arithmetic), never in the target interval. The K2/K3 variants of stream2 reuse the same trained weights and are not independent runs.

| Parent initial state bank (per controller) | n | Stream1 correct / target | Stream2 correct / target |
|---|---:|---:|---:|
| Zero | 1 | 1 | 1 |
| Global uniform [-R,R]^16 | 4096 | 3534 | 2367 |
| Distinct global box corners | 2048 | 1423 | 1079 |
| Certified zero-reach-envelope uniform | 4096 | 3524 | 2407 |
| Distinct reach-envelope corners | 2048 | 1423 | 1079 |
| Actual parent prefix states ticks 0–128 | 129 | 129 | 129 |

The envelope uniform/corner rows are **points in an interval outer enclosure**, not points known to be reachable jointly from zero. Their wrong outcomes cannot disprove the native theorem. For both controllers there is no evidence of native B000 failure: all original actual zero trajectory starts (independently replayed through historical base.forward, max discrepancy direct-loop vs original <=1.2e-7) again converge to correct target even with predecessor replaced by a fixed midpoint, randomized uniform permitted L0 states, or randomized permitted L0 corners each tick. Randomized predecessor trials across 256 members of other banks reproduce their original correct/wrong counts exactly; these are not exhaustive adaptive adversary claims.

## Exact wrong-region certificates

For each distinct stable empirical endpoint, propose a rational box and monotonically close its interval image. Exact dyadic archived weights and directed tanh bounds verify the following sound property: **for every parent state inside the wrong box, every time-varying predecessor inside certified L0, and every additive postactivation disturbance bounded by 1e-5 per coordinate, the next parent state remains in the wrong box**. Boxes are disjoint from the corresponding correct B000 region. Greedy sum/carry signs are strict throughout and at least one is wrong.

| Controller | Wrong (sum,carry) | Sum logit interval | Carry logit interval | Witness parent init bank / index |
|---|---|---|---|---|
| stream1 | (0,1) | [-10.92956,-10.92406] | [13.91876,13.92658] | global uniform / 509 |
| stream1 | (1,0) | [10.78385,10.78915] | [-10.26931,-10.26491] | reach-envelope uniform / 12 |
| stream2 | (1,0) | [10.43927,10.44344] | [-10.52608,-10.52291] | global uniform / 2 |

Exact rational endpoints, invariant images, all witness trajectories, and full sampled initial/terminal state arrays are preserved. The certificate proves wrong **invariant regions**, not contraction or mathematical existence/uniqueness of a point attractor; the empirical convergence is separate evidence. The wrong regions do not demonstrate native reachability or model-level algorithm failure. Rather they directly refute a stronger claim that every parent state in the global box will recover simply because the predecessor gets correct.

## Positive exact native theorem: all configurations for first three positions

An exact tube proof uses actual observation prefixes and the all-zero initial state rather than treating the parent as uninitialized arbitrarily when the predecessor settles. Every source and parent interval is propagated at the original synchronous ticks, with the same independent coordinatewise additive disturbance bound1e-5. Only once both predecessor and parent are inside their proven invariant regions may the checker replace that position's future tube by its certified region. It separately verifies local target readout and invariance for every prefix.

| Prefix length | Number of carry/operand configurations | Stream1 verified / max entry tick | Stream2 verified / max entry tick |
|---:|---:|---:|---:|
| 0 | 2 | 2 / 35 | 2 / 11 |
| 1 | 8 | 8 / 35 | 8 / 16 |
| 2 | 32 | 32 / 35 | 32 / 28 |
| 3 | 128 | 128 / 35 | 128 / 28 |

**Theorem (scope):** for each original controller, starting from all-zero states and allowing an arbitrary coordinatewise additive postactivation error up to1e-5 at every tick, every width1..3 binary addition with initial carry is greedily exact at all ticks >=35 (stream1) or >=28 (stream2). Moreover the first three sum bits of any longer word are correct thereafter, since the actual architecture is one-sided local: a position's update depends only on itself and its left predecessor, never any later position. The outgoing carry of those positions is also correctly decoded if probed, but only the final node has native carry readout. This theorem makes **no statement about positions four and later**. Minimum exact target logit margin across first-three-position classes: stream1 8.98267, stream2 9.10428. The earlier first-bit B000-specific proof enters by35 and10 ticks, respectively.

The scope is real arithmetic plus the stated bounded disturbance. No unconditional FP32 guarantee for these new adder weights is claimed. We used original binary32 coefficients as exact dyadic numbers. Native float32 diagnostic replay is empirical, separate.

## Implication for Paper 2

A learned computational procedure can have rigorously certified **correct and wrong representations** in the same recurrence, with task-correct execution determined by the initialization and actual path through state space. This directly rules out treating formal recurrent execution as global contraction or assuming a single robust target attracts arbitrary starts.

For deeper proof, the promising abstraction is a time-indexed finite disjunctive tube for the pre-arrival/default representation and the carry propagation wave, respecting reachability. The first-three-prefix experiment validates the technique for a bounded case; exponential enumeration of every longer prefix is not a solution. No further width tests launched.

## Reproducibility

Original sources and candidate hashes referenced in each report. `run.py`, `native_replay.py`, `prefix.py` implement three bounded CPU checks. Raw witness JSON compressed with gzip preserving exact decompressed content; NPZ files retain all sampled states and original native activation histories. Prefix check took 18.78s /10.59s on local Apple CPU, no GPU, no training or remote node. Full source replay path independently authenticated in native-replay reports.
