# Native transient width-independent theorem with same-context wrong invariants

**Partial, strong new result:** the original learned stream2 16D controller admits a formal arbitrary-width certificate for the homogeneous propagate family (operand pair 10 at every bit, initial carry 1), while the **identical local update and input context** admit two separately certified wrong invariant regions. This is a width-independent native computation theorem / counterexample pair, not a universal adder theorem. The full alphabet of arbitrary input pairs remains unresolved. No weight change, new training, or cluster computation.

## Exact theorem for five homogeneous families

For each passing row below, let width W >= 1, observe the indicated constant operand pair at every bit, and initialize every hidden coordinate and the source node at exactly zero. Let the source tag supply the indicated incoming carry. Use the archived original synchronous recurrence

    h_j(t+1) = tanh(h_j(t) S + h_{j-1}(t) N + o_j) + e_j(t),

with zero predecessor term at source, and arbitrary per-coordinate additive disturbance |e_j(t)| <= 1e-5 at every tick. Then **all sum bits and the final carry have the correct greedy signs at every tick t >= max(49,W+24)**. For arbitrary width, exact real arithmetic plus the stated disturbance model; no unconditional GPU/libm guarantee. Both (10) and (01) are carry-propagating symbols, so correct carry remains the original incoming carry and each sum bit is its complement. The proof covers an actually learned recurrence, not supplied gates.

| Stream | Operand pair | Initial carry | Exact proof | Min correct logit margin |
|---|---|---:|---|---:|
| 1 | 10 | 0 | FAIL — boundary tube wraps | — |
| 1 | 10 | 1 | PASS | 12.3794 |
| 1 | 01 | 0 | PASS | 12.2729 |
| 1 | 01 | 1 | FAIL — boundary tube wraps | — |
| 2 | 10 | 0 | PASS | 10.4923 |
| **2** | **10** | **1** | **PASS — actual delayed carry wave** | **11.9419** |
| 2 | 01 | 0 | PASS | 12.0956 |
| 2 | 01 | 1 | FAIL — phase tube readout | — |

The stream2/10/carry1 case is nontrivial: empirically its pre-wave interior represents carry0 and sum1; the source carry1 propagates across arbitrarily far nodes. The finite proof does not depend on observing a particular width or on selecting a lucky trajectory. [Figure](native_wave.pdf) shows actual width64 native wave, rigorous phase tube logit projection, and separately certified wrong regions.

### Why the slanted induction is sound

Use exact dyadic stored weights and outward-rounded rational tanh bounds from the original audited checker, with epsilon expansion each update. Let J=24, P=24. First construct a pre-wave box W0, entered after 24 homogeneous updates from zero and invariant under F(W0,W0). If position j>t, finite-speed causality means neither the cell nor any predecessor in its depth-t dependency cone has seen the source; its hidden state lies in the corresponding homogeneous time-indexed box, hence in W0 once t>=24. This remains true under independent adversarial disturbances; no identical hidden-state assumption.

Next propagate the actual finite boundary prefix positions 0..24 from zero through tick49, exactly, and verify each position's stationary tail invariant plus correct readout at each bit. Build B_p for positions j>=24, phase p=t-j, p=0..24, with B_24 representing all p>=24. Boundary position24 at tick24+p is included in B_p; its verified stationary invariant is included in B_24. For any j>24 at phase p>=0, prior self (j,t-1) has phase p-1, and predecessor (j-1,t-1) has phase p. Exact inclusions

    F(W0,B_0) subset B_0,
    F(B_{p-1},B_p) subset B_p, p=1..24,
    F(B_24,B_24) subset B_24

are checked against the archived weights over all possible states in those boxes, with independent disturbances. Induct over ordinary time t simultaneously at all positions; at p=0, prior self is already in W0. Tail phases preserve B_24. Every bit position j>24 has phase>=24 by t>=W+24, and finite boundary positions have settled by tick49. Strict interval readout signs prove the stated theorem for any finite width (for widths<24, prefix causality gives the checked subset). There is no induction over sampled examples or assumption of equality of neighbor perturbations.

All five successful serialized candidate certificates were replayed exactly, using independent checker rather than rerunning numerical proposal. Source SHA-256 authenticated. A corrupted pre-wave singleton box is rejected. Complete serialized endpoints are in wave-*.json; replay.json records all results.

## Same grammar, actual wrong invariant regions (stream2, 10, carry1)

Hold the predecessor at the midpoint of the *certified correct terminal phase B_24*. Of 4,096 prespecified uniform arbitrary parent hidden starts, 914 yield incorrect output at tick512, all numerically fixed points (double residual 0). The two distinct incorrect endpoints yield exact rational boxes checked under **every** time-varying predecessor state in B_24 and all additive disturbances |epsilon|<=1e-5. In both, the local input tag is the same 10, the correct sum is 0, and the correct carry is 1.

| Exact wrong region | Sum logit interval | Carry logit interval |
|---|---|---|
| witness start5 | [8.49510,8.49883] | [10.60879,10.61142] |
| witness start133 | [10.61651,10.62023] | [-14.19632,-14.19243] |

Each exact box satisfies F(wrong,B_24) subset wrong. The boxes are disjoint from the correct terminal region. So, **for the same input, predecessor condition and weights, some states provably never compute correctly, yet the native-zero computation is universally correct on this infinite family**. The result is stronger than linking a native theorem to a wrong invariant region from a different tag. Formal property is invariant region, not contraction or uniqueness of a fixed point. Numerical basin-frequency estimate pertains to the fixed representative predecessor only; no native accessibility claim. Raw fixed-start endpoints: same_context.npz, exact boxes and witnesses same_context.json. Independent replay verifies both, including exact invariant image, readout and disjointness.

## Why the all-word theorem remains open

A K3 synchronous-time abstraction with one box per semantic context broadens 36/170 and 30/170 classes at tick4 (streams1/2) and all 128 interior K3 classes remain uncontained in their correct boxes at tick64. Center-binned disjunctive proposal (bin width .1; cap128 per class) stays narrow at tick5, but reaches 418/237 classes of candidate boxes in the same local `B010_010_010` context at tick6; exact check not initiated because budget gate failed. This is combinatorial mixing of different upstream transients, not proof of native failure. Longer K6,8,10,12 context proposal for stream2 arbitrary mixed-propagate (01/10) initial carry0 fails immediately after truncation; at K12, t13 has 2048/8191 broad classes, t14 has 4096 broad, all long contexts remain incorrect/ambiguous by t64. A generic disjunctive partition must preserve correlations among neighboring histories, not only split individual local states.

A fixed zero-disturbance numerical search exhaustively covers all general widths1..6 and all mixed-propagate tag patterns at width12, both initial carries, both models: 19,112 words per model, **38,224 total**, 0 wrong at tick256. Minimum observed margin positive. This is finite evidence only; no counterexample to full adder found, nor universal proof. The abstract failures do not imply actual wrong trajectories. No posthoc wider test. Detailed per-width work and raw summary in counterexample-*.json.

## Research decision

The highest-value next mathematical question is to generalize this slanted/phase method to a finite **correlated local transition language** of native wave states and variable speeds. The present strict advance is an infinite-width delayed-carry theorem in the explicit presence of wrong invariant regions for the exact same local task. It does not certify all operand sequences, does not justify a global stability interpretation, and should not be advertised as arbitrary-width full binary addition. The proof technique is algorithm-specific so far, not a complete verifier for general recurrent architectures.

## Reproduction and accounting

Run warmup.py, disjunction.py, homogeneous.py, wave.py, mixed.py, counterexample.py, same_context.py, replay.py, plot.py with existing archived noise30-1/-2 source and prior exact checker. All results on local CPU, no Trillium/GPU allocations. Pre-registered checks in PLAN.md, WAVE_PLAN.md, MIXED_PLAN.md, COUNTEREXAMPLE_PLAN.md, SAME_CONTEXT_PLAN.md. Source and artifact SHA256 manifest retained. Numerical tube NPZs are compact diagnostic data; formal proof requires only source, wave JSONs, wrong region JSON, checker and replay. Full per-case proof proposals in wave JSON; failed numerical candidate bounds logged. No training episodes, inference rollout optimization, model changes or platform FP claims.
