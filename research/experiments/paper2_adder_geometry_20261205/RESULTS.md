# B+C — frozen adder geometry: exact permanent native failure, semantically equivalent repair

**Decision:** The proposed unrestricted arbitrary-width eventual-correctness theorem is false for the original frozen stream2 learned adder. This is an exact real-arithmetic native counterexample, not a numerical trajectory failure and not merely an unsuccessful verification abstraction. The second frozen model, stream1, remains a viable target, but its transformed K2 proposal below does not close a useful relation. No model retraining or weight changes. This time-boxed sprint stops.

## 1. Exact native failure theorem on frozen stream2

Let 1 denote operand pair 01 and 2 denote operand pair 10 (LSB first). Both propagate carry, so with initial carry 1 every sum bit must be 0 and final carry 1. Choose the 256-symbol word in [trapped-proof.json](trapped-proof.json) (source SHA256 a1e33e503553e823ed66ec87d9c11e33bb6ac58da747c8bad0543a6f452ed8d6). The exact trained recurrence has zero initial hidden state, source observation [0,0,1,1], and original independent self/predecessor update. There are no pre-entry disturbances.

**Theorem.** At native tick576, its exact real hidden state lies inside a serialized product box. Under every coordinatewise additive postactivation disturbance sequence of magnitude <=1e-5 from then on, this box is invariant. Every state in it decodes sum/carry correctly at positions0..245, but every state decodes both sum and carry incorrectly at positions246..255 (zero-indexed). Thus the word has incorrect final output at every t>=576. Strict causal dependence implies that its prefix through position246 (length247), followed by ANY suffix, also has an incorrect sum at that fixed original position for every t>=576. This yields an infinite family of exact native arithmetic counterexamples, not a single fixed-width finite-deadline anomaly. No claim that all words sharing only a short suffix fail.

| Quantity | Exact replay outcome |
|---|---:|
| Source model stream | 2 (noise30 continuation) |
| Full native word width | 256 |
| First wrong position | 246 (zero-indexed) |
| Correct prefix positions | 0..245 |
| Native exact entry checked | t576 (zero disturbances before entry) |
| Independent per-update disturbance after entry | <=1e-5 |
| Full-chain tail box max coordinate width | .000941288 |
| Minimum inward tail inclusion slack | >4.18e-10 |
| Minimum exact native entry slack | >1.99999e-5 |
| Signed sum at correct predecessor cell245 | [13.364548,13.367175] |
| Signed carry at correct predecessor cell245 | [11.812357,11.813412] |
| Signed sum at first wrong cell246 | [−9.820412,−9.818149] |
| Signed carry at first wrong cell246 | [−12.880030,−12.876722] |
| Final signed carry | [−14.180991,−14.180087] |

Displayed decimal endpoints conservatively rounded. Positive signed readout means correctness. The sharp distinction from the earlier arbitrary-state 914/4096 basin probe: this box is entered by **native zero initialization on a legal input**. It is not initialized with synthetic mixed hidden states. It proves permanent wrong arithmetic, although it does not establish attraction from an open neighborhood outside its certified box or uniqueness of a fixed point.

### Machine-checkable proof

trapped.py numerically replays the prespecified failure through4096 (residual zero in FP64 at576 and every later sampled tick, evidence for a fixed-point candidate only). trapped_proof.py constructs exact dyadic endpoints by numerically proposing an interval hull around the endpoint. With explicit slack, all full-chain transitions verify under Arb ball-enclosed affine map and monotone tanh plus independent disturbances. replay_trapped.py independently reads serialized endpoints, checks model hash, verifies inclusions at 384-bit Arb and reconstructs native entry at 768-bit Arb directly from zero and exact dyadic constants. Every output sign checked over the whole invariant box. No dependence on numerical endpoint samples in replay. The same recurrence restricted to a causal prefix has identical trajectories and inclusions; this mathematically extends the native failure to infinitely many widths. These are exact-real recurrence statements, not floating platform execution certification.

## 2. Exact paired input separating semantically equivalent histories

The original prefix247 (through the first failure) was paired with 16 single-tag switches in its final16 positions. Every switch preserves the entire mathematical specification (sum all zeros, final carry1). At t576 and t1024, 12/16 changed words are numerically correct and four remain wrong. Choose the farthest successful switch (zero-index232, 14 cells upstream from first wrong position246): 10→01. The final14 tags are unchanged (coded 22222111221221), including original input at the failing position and its predecessor. True incoming carry1 is unchanged everywhere. The causal prefix247 is encoded below:

    2112211221111211211111222211121212121222122112222221222112212211112121122111211222222122221111111112111211111211122212222221112212111221111211112221221221121222112222122122112211212121221211212221211112111222121122222111221122212112222222111221221

**Paired theorem.** The two width247 words differing only at position232 have opposite correct/wrong final sum/carry status forever after t576. For the edited prefix, the independently verified native trajectory enters its own product box at576 and every sum and carry sign is strictly correct throughout this invariant box under the same post-entry disturbance allowance. For the original prefix, the preceding wrong box theorem applies by causal restriction. Both prefixes have correct predecessor at position245. This proves that the learned implementation distinguishes a remote history change which is semantically invisible to ordinary addition and leaves the final14 input symbols identical; unlike the earlier (10)^25 01 box escape, the difference is actual permanent arithmetic behavior. It is a counterexample to unrestricted learned correctness, **not** a lower bound on all proof classes for a correct implementation.

| Final output signed logit | Original prefix247 | Single-switch prefix247 |
|---|---:|---:|
| Sum | [−9.820412,−9.818149] | [11.075571,11.076289] |
| Carry | [−12.880030,−12.876722] | [10.236440,10.237070] |
| Box minimum strict inward slack | >4.18e−10 (full-chain proof) | >4.19e−10 |
| Exact real native entry | tick576 | tick576 |

edit.py implements finite paired screen; repair_proof.py proposes and exactly checks edited box, replay_repair.py independently re-verifies serialized candidate at increased precision. repair-proof.json contains complete altered word and endpoints.

## 3. Prespecified numerical native screen and finite exact deadline witnesses

336 words per width/model, both incoming carries; random independently chosen tags, mixed-propagate-only, sparse reset exits, random switches, homogeneous, alternating, switch and reset deterministic controls. Same word bank both models. Full-word sum + final carry exact target; intermediate carry reported separately. Counts of wrong or tied full answers:

| Width | Stream1 at W+24 | Stream1 at 2W+64 | Stream1 at 4W+64 | Stream2 at W+24 | Stream2 at 2W+64 | Stream2 at 4W+64 |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 50 | 0 | 0 | 0 | 0 | 0 |
| 64 | 89 | 14 | 0 | 0 | 0 | 0 |
| 128 | 101 | 15 | 0 | 1 | 0 | 0 |
| 256 | 111 | 28 | 0 | 5 | 3 | 1 |

Native finite exact witness checks from serialized worst roots (only three, no general finite test theorem): stream1 W32 tick56 wrong sum29..31 and final carry, recovered by192; stream1 W64 tick192 wrong sums53..63 and final carry, recovered by320; stream2 W128 tick152 wrong sums100..127 and final carry, recovered by576. These are rigorous deadline failures/recoveries, not indefinite accuracy claims. exact-native.json has exact Arb margins over native paths. The original homogeneous W+24 theorem doesnot extend to those mixtures.

Stream1 additional stress screen: 0/512 late failures at W256, 0/256 at W512, both T=4W+64 (minimum margin9.000197 each). Combined with original bank, 0/2112 failures at tested final horizons. This does not prove all words correct, but no permanent failure found in this model's finite screen; unrestricted theorem remains open for stream1.

## 4. Geometry and coordinate transformation screen

For both streams, periodic pre-wave *ring* simulation from zero (source absent, legitimate pre-source interior for matching periodic words); periods1..3 over propagate alphabet and four explicit reset patterns. Full periodic local Jacobian includes self and predecessor blocks, not only self derivative. At tick128, 15/18 stream1 and 10/18 stream2 have numerical one-step residual <1e-8. Among these numerical stationary cases, 13/15 and 8/10 respectively have spectral radius <1 but induced infinity norm >1. Every such pointwise stationary case has Lyapunov transformed Euclidean norm <1; the same transforms rarely produce subunit infinity norm. Several patterns remain nonstationary with consecutive-iterate residual near2, so a stationary per-tag contraction assumption is invalid even as a proposal for all native periodic backgrounds. These numerical diagnostics do not prove stability of arbitrary switching or a common metric.

Novel coordinate transformation screen for stream1, fixed K2 (32 context modes, all128 legal edges including reset tags, no wider K): exact-model weight geometry represented as transformed boxes, each tanh coordinate relaxed into affine secant plus residual with extrema computed at endpoints/critical points, then output transformation applied before interval projection to retain affine correlations. Comparison identity, empirical PCA, representative local Lyapunov, random orthogonal transformations. All four have near-global prewave width by tick48; identity/Lyapunov/random fill their entire transformed global projection, PCA average ratio .999657. Closure returns trivially near the global range, not meaningful phase geometry. Numerical proposals only, no exact closure certificate initiated. This is evidence against these four constructions at fixed history budget, not mathematical impossibility of transformed or relational proof classes. A genuinely relational proof must track the unavailable history or geometric information, not merely change coordinate basis.

## 5. Consequences and stop

The reviewer’s coverage concern is valid, but **frozen stream2 cannot be repaired by a stronger verifier**: unrestricted correctness itself is false. Preserve earlier positive restricted-domain theorems and use the exact native failure/paired repair as a model-specific theoretical consequence. The result exposes direct dependence of eventual correctness on semantically equivalent histories. For stream1 a wider full proof remains logically possible; this screen found no witness and transformed independent boxes did not produce a useful proposal. No universal abstraction hierarchy follows from these observations. New training, different recurrent geometry and genuinely coupled proof methods remain separate research options; no more ad hoc suffix sweeps in this sprint.

All local CPU, no Trillium allocation or model changes. Python3.14 NumPy2.4.2 SciPy1.17.1 numerical environment; Arb Python3.13 python-flint0.9.0 in /tmp/paper2-proof-venv (existing uv-managed environment). Reproduce in directory, OPENBLAS_NUM_THREADS=1 python3 native.py, and similarly geometry.py, transformed.py, stream1_stress.py, trapped.py, edit.py; exact run /tmp/paper2-proof-venv/bin/python exact_native.py, trapped_proof.py, repair_proof.py, replay_trapped.py, replay_repair.py. Replays need only serialized proof endpoints and frozen JSON weights. Source hashes and compact artifacts listed in SHA256SUMS; native random banks reconstruct deterministically via scripts/seeds. Operational fix: initial Arb tail proposal used rounding-level padding1e-12 and failed containment; padding1e-8 closes with exact checker; initial negative-index Arb matrix access raised ValueError, corrected to explicit last row index.
