# Paper 2 — Selected Evidence Packet (Curated, Zero Bloat)

For the current consolidated inventory (including superseding findings), start with [FINDINGS.md](FINDINGS.md). This chronological packet retains the original evidence and historical scope statements.

Only the **high-signal, exhaustively verified** results that anchor [NARRATIVE_AND_DRAFT.md](NARRATIVE_AND_DRAFT.md). Do not dump the full 1,585-run sweep tables into the main paper—keep only these sharp witnesses and put raw manifests in the Appendix/supplementary archive.

---

## Evidence 1 — The $15 + 5D$ Rational-Interval Certificate (Main Theorem & Table 1)
* **Source:** [CERTIFICATE.md](../../experiments/noise_nand_timing_certificate/CERTIFICATE.md) (exact rational checker `certificate.py`, machine-readable `certificate.json` with SHA-256).
* **Model:** Unmodified archived 2-channel, **22-parameter** terminal-RL NAND checkpoint (`noise seed42`), trained only on trees with ≤8 leaves.
* **Theorem Statement:** Under $h_v(t+1) = \tanh(h_v(t)S + (h_a(t)+h_b(t))L + o_v) + e_v(t)$ with $\|e_v(t)\|_\infty \le 10^{-5}$ and initialization anywhere in $[-1.00002, 1.00002]^2$, for *every* finite acyclic NAND DAG (arbitrary size, fanout, repeated operands, numbering), every node at depth $d$ enters a certified correct-readout invariant box by tick **$15 + 5d$** and retains strictly correct greedy logits forever.

| Certified Region | Lower Bound | Upper Bound | Entry Ticks (from Global Box) | Correct Bit |
| :--- | :--- | :--- | ---: | ---: |
| `L0` (leaf 0) | `(0.938, -0.921)` | `(0.940, -0.919)` | ≤ 5 | 0 |
| `L1` (leaf 1) | `(-0.980, -0.144)` | `(-0.978, -0.138)` | ≤ 15 | 1 |
| `G00` (both children 0) | `(-1.00002, -1.00002)` | `(-0.9999, -0.99)` | ≤ 3 | 1 |
| `G01` (children 0 & 1) | `(-0.998, -0.995)` | `(-0.970, -0.825)` | ≤ 5 | 1 |
| `G11` (both children 1) | `(0.984, 0.967)` | `(0.998, 0.996)` | ≤ 4 | 0 |

* **Verification Rigor:** All **25 ordered predecessor-region pairs** verified in exact dyadic rational arithmetic (`Fraction` + directed-rounding `Decimal.exp`). Minimum real logit margin = **0.1782021167**. Machine-arithmetic corollary: worst-case float32 affine rounding error $\le 2.299 \times 10^{-6}$, leaving $7.701 \times 10^{-6}$ headroom for platform `tanh` error inside the $10^{-5}$ allowance.
* **Explicit Scope Limit:** Proved for this specific trained checkpoint, greedy decoding, and supplied acyclic NAND DAGs; does *not* prove global Jacobian contraction or cover cyclic graphs.

---

## Evidence 2 — Extreme Frozen Circuit Execution & Parameter Efficiency (Main Table 2)
* **Source:** [NOISE_SYSTEMATIC_STUDY_2026-11-30.md](../../NOISE_SYSTEMATIC_STUDY_2026-11-30.md) · [noise_frozen_scale/RESULTS.md](../../experiments/noise_frozen_scale/RESULTS.md) · [noise_capacity_comparison/RESULTS.md](../../experiments/noise_capacity_comparison/RESULTS.md)
* **Headline (curated 6-row subset for Main Table 2 — four paired seeds, zero circuit-task training):**

| Frozen Target Circuit | Total Gates | Ordinary RL Exact | Noise RL Exact |
| :--- | ---: | ---: | ---: |
| 64-bit carry-save multiply | 73,511 | 0/32 | **32/32** |
| 1024-bit ripple add (depth 4,099) | 15,360 | 0/8 | **8/8** |
| 64-element sort (4-bit keys) | 56,448 | 0/32 | **32/32** |
| 100,000-gate DAG (all outputs, depth 100) | 100,000 | 3/16 | **16/16** |
| 32×32 reflexive transitive closure | 163,841 | 0/16 | **16/16** |
| **22-param model** on 100k-gate DAG (256 outputs) | 100,000 | 0/12 | **12/12** |

* **Parameter Efficiency (399 runs, widths 2–32):** Both Noise RL and Noise CE hit ≥99% joint native+OOD across all 3 seeds at **width 2 (22 params)**; Ordinary RL and Ordinary CE **never** meet this criterion even at **2,242 parameters** (width 32).
* **Direct-Large-Task Control:** Training directly on 4-bit multiply / 16-bit popcount at matched (1×) and 5× compute reaches only **9.07% / 3.81%** vs. **99.96% / 99.59%** for frozen tiny-trained noise transfer ([noise_direct_circuit_learning/RESULTS.md](../../experiments/noise_direct_circuit_learning/RESULTS.md)).
* **Emergent Short-Circuiting Witness (F03):** A known-0 child forces a NAND parent to output 1 within 2 ticks regardless of the other subtree; an actual depth-120 gate settles at tick 3 ([historical_arithmetic.md](../../experiments/original_method_council/historical_arithmetic.md)).

---

## Evidence 3 — Non-Supplied-Graph Extrapolation: 5-Bit → 256-Bit Full-Word Addition (Main Figure 2)
* **Source:** [NOISE_EXTRAPOLATION_RESULTS_2026-11-30.md](../../NOISE_EXTRAPOLATION_RESULTS_2026-11-30.md) · [noise_addition_selected/RESULTS.md](../../experiments/noise_addition_selected/RESULTS.md)
* **Why essential:** Unlike NAND circuits, the addition algorithm/carry chain is *not* handed to the network as a DAG. Trained strictly on widths 1–5 (6 ticks) with exact whole-word terminal reward from one curriculum-qualified seed43 across 3 continuation streams:

| Test Width ($2w$ ticks) | Ordinary | Noise 0.1 | **Noise 0.3** | Calibrated Logit Noise |
| :--- | ---: | ---: | ---: | ---: |
| 64-bit | ~0% | ~0% | **99.76%** | 70.31% |
| 128-bit | ~0% | ~0% | **99.52%** | 50.52% |
| **256-bit** | ~0% | ~0% | **99.04%** *(192/192 exact)* | 29.69% |

* **Honest Caveat:** Starts from 1 curriculum-qualified base seed (the other 3 base seeds failed to learn 5-bit addition); logit noise also helps substantially (87.57% at 32-bit), so hidden noise is not the *only* stabilizing perturbation.

---

## Evidence 4 — The Systematic Boundary: 109-Operation Census & Negative Controls (Figure 3 & Table 3)
* **Source:** [NOISE_SYSTEMATIC_STUDY_2026-11-30.md](../../NOISE_SYSTEMATIC_STUDY_2026-11-30.md) · [noise_finite_operation_tables/RESULTS.md](../../experiments/noise_finite_operation_tables/RESULTS.md) · [noise_supervised_negative_controls/RESULTS.md](../../experiments/noise_supervised_negative_controls/RESULTS.md)
* **109-Operation Census (1,152 runs, cardinalities 2–32, irregular-256 OOD):**

| Cardinality | Distinct Tables | Ord RL | Noise RL | Ord CE | Noise CE |
| :---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 16 | 87.0% | **92.8%** | 89.0% | **95.9%** |
| 3 | 19 | 67.7% | **73.9%** | 66.1% | **78.4%** |
| 4 | 20 | 52.4% | **58.0%** | 48.8% | **59.2%** |
| 8 | 18 | 26.6% | 30.2% | 21.4% | 24.5% |
| 16 | 18 | 17.8% | 19.2% | 17.2% | 17.8% |
| 32 | 18 | 13.9% | 14.9% | 12.9% | 12.6% |

* **Three Sharp Boundary Lessons:**
  1. **Not RL-exclusive:** On the diagnostic subset natively learned to ≥95%, Noise RL gains **78.7% → 92.3%** and Noise CE gains **58.0% → 73.2%**.
  2. **Not universal for arbitrary tables or capacity:** Width 64 lifts native C8 CE from 17.6% → 84.2% yet OOD remains **14.1%**.
  3. **Fails on multi-object planning & higher arity:** Negative/mixed on sliding-tile, Lights Out, push-Sokoban, and direct 8-way arity (0/96 vs. 96/96 with binary folding). Stability $\neq$ correctness (ordinary dataflow stabilizes in 47/48 cases while being wrong in 48/48).

## New evidence — Automated certification beyond 2D [VERIFIED]

[Full certificate census](../../experiments/paper2_automated_certification_20261203/RESULTS.md): 11/63 archived NAND policies certified (11/26 empirically qualified), widths2/4/8/32. Nine full arbitrary bounded initialization, two native-zero source variants. Five terminal RL, six terminal-label CE; H32 is CE and certifies 32+8D with 1e−4 coordinatewise disturbance (conditional binary32 tanh error budget4.67e−5; no unconditional libm claim). Original 15+5D bound remains tighter for its exact checkpoint. All candidate failures retained, serialized proof recheck and reversed-readout controls. [Census figure](../../experiments/paper2_automated_certification_20261203/figure_certification_census.pdf)

W1b remains unresolved: no arbitrary-width adder proof. Context-refined K2/K3 changes readout separation from ~−18 to +9 on several candidates but finite-time entry at first bit still fails. This is an abstraction limitation, not an observed arithmetic failure.

[Actual released Deep Thinking width400 frozen recovery](../../experiments/paper2_deep_thinking_w2_20261203/frozen_recovery/RESULTS.md): common competent 32/32 at width512 and tick237; clean continuation is exactly correct at every one of 65 ticks even after relative L2 perturbation 2×. Released and noise have transient errors. Noise is not uniquely required for post-settlement recovery, nor can samples certify a uniform region. The previous observed inference settling-speed gain remains separate.

[Public standard benchmark matched active-work study](../../experiments/paper2_deep_thinking_w2_20261203/RESULTS.md): ordinary 0/64, noise2/64, progressive64/64 exact 512-bit at237 ticks; all completed arms eventually exact 64/64 and16/16 on 512/1024. Progressive beats noisy model on all80 paired long roots; combined diverges. Include this strong baseline in main text, not a hidden negative. [Figure](../../experiments/paper2_deep_thinking_w2_20261203/factorial_curves.pdf)

[Native transient theorem and wrong invariant sets](../../experiments/paper2_automated_certification_20261203/adder_entry_diagnostic/RESULTS.md): two actually trained 16D noise-.3 adders contain exact wrong invariant regions even when the preceding carry is correct and bounded disturbance is permitted. Actual native prefix states 129/129 recover; exact all-zero time-indexed tube proof covers every source/one-/two-/three-bit configuration (2+8+32+128 each) and proves indefinite correctness after35/28 ticks, respectively, and first three sum positions at arbitrary word width by one-sided causality. This refutes arbitrary-parent global attraction as a necessary condition while demonstrating bounded native correctness. No full arbitrary-width guarantee.

## Second-cycle consequence upgrades [VERIFIED]

[Native slanted-wave arbitrary-width theorem](../../experiments/paper2_native_transient_induction_20261203/RESULTS.md) certifies five of eight homogeneous propagate/carry families. For actual stream2 repeated10 carry1, all finite widths execute exactly forever after max(49,W+24) ticks with coordinatewise disturbance1e−5. The identical local tag and correct predecessor terminal region admit two exact wrong invariant regions; 914/4096 arbitrary starts end incorrect in a numerical fixed-predecessor probe. Native transient proof does not need global attraction. Full mixed operand proof remains open; finite exhaustive38,224 numerical words no wrong output, not theorem. [Hero figure](../../experiments/paper2_native_transient_induction_20261203/native_wave.pdf).

[Actual width64 progressive Deep Thinking](../../experiments/paper2_progressive_native_invariants_20261203/RESULTS.md) exact finite native-entry and indefinite persistence for four fixed width8 inputs, no weight changes. Dyadic 2^54 multistep contraction enclosure of fixed masks plus explicit near-zero ReLU ambiguity and GMP 2^2067 finite native entry. Real recurrence exact after128, three inputs tolerate 1e−10 perturbations post-entry only. Full arbitrary-length certificate remains open; local context radius4 still broad and stationary state geometry varies.

## Third-cycle consequence upgrades [VERIFIED]

- [Mixed operand trace-language induction](../../experiments/paper2_relational_trace_20261203/RESULTS.md): both actual 16D adders, both source carries, every finite prefix of any concatenation of A=(00,11) and B=(00,10,11,01), exact native sum and carry at every tick ≥48, independent coordinatewise per-step disturbances ≤1e−5. Three predecessor whole-trace modes and six grammar edges; exponentially many nonperiodic mixed words (at least 2^n at width 4n), all four pair tags. Also arbitrary words over {00,11} on both models and both carries. The finite exact checker establishes the stated language, not unrestricted words.
- [Arbitrary-length Deep Thinking stationary certificate](../../experiments/paper2_dt_window_20261203/RESULTS.md): on actual learned 80,448-parameter Progressive width64 model, all-zero words of any length L≥161 have an exactly certified tiled solved-state neighborhood: radius 1e−8 and per-step additive disturbances ≤1e−10, twelve-step return bound 7.533e−9, correct head margin ≥5.23544, despite one-step infinity norm ~9.94 and twelve-step nominal power norm ≤.428363. Transfer from the 161-site representative is by explicit locality of the convolution/mask cones, not statistical extrapolation. **Conditional on entry**, not arbitrary-width native entry.
- [Native bulk obstruction](../../experiments/paper2_dt_window_20261203/RESULTS.md#theorem-2-pre-boundary-native-unresolved-state): exact infinite homogeneous zero-input native entry at tick256 into 64D translation-invariant unresolved region, 32-step return and strict head preactivation negativity; both logits exactly zero forever in that subspace. By finite causal cone, all sufficiently interior sites at tick t≥256 tie until boundary influence arrives. This is a strict-margin obstruction, not a wrong greedy classification (class-zero tie-break is correct). Arbitrary-width native boundary-wave transition to the solved tiled region is still unproved.
- **Stronger mixed-input theorem:** same two models and both initial carries, **every finite word over {00,01,10,11} with at most two consecutive propagate tags (01/10)**. All four exact panel certificates pass using 133 modes and 492 edges each, from native zero at uniform tick48 and correct forever under the same disturbance budget 1e−5. This is a much broader exponentially growing language, with independently variable reset positions, choices of reset value, and arbitrary mixtures of both propagates within each run. It subsumes the earlier A/B and reset grammar results. Full arbitrary mixed-input addition (unbounded propagation) is not certified.

## Fourth-cycle closing sprint [VERIFIED]

[Hybrid proof obstruction](../../experiments/paper2_hybrid_wave_20261203/RESULTS.md): the sole panel with both homogeneous proofs (stream2 carry0) fails all54 direct exact interface inclusions; actual width26 native states after24 ticks for (01)^25 10 and (10)^25 01 lie outside the intended homogeneous pre-wave box in15/16 and16/16 coordinates, respectively (largest exact gap1.7177755). All12 numerical mixed slanted suffix screens fail, including 32,768 modes. This proves a route-specific native reachable-state counterexample, not arithmetic error or impossibility of another abstraction. The full mixed-word theorem is unproved. Stop the sprint.
- [Learned continuous looped Transformer, bounded fallback](../../experiments/paper2_looped_transformer_cert_20261203/RESULTS.md): two ordinary terminal-label CE trained shared-layer radius-one attention/post-LN models (189 & 633 parameters) fail the predeclared width5 competence gate (27/32 and28/32 at12 ticks, 27/32 and20/32 at48). The predeclared width2 fallback on width8 model passes exact native entry and indefinite persistence for all four words, return periods2/4/8/8, entry24/48/64/48, independent disturbance≤1e−10 post-entry. Exact Arb 4096-bit native recurrence and interval-AD varying Jacobian product enclosures of softmax, LayerNorm, ReLU and residual paths on frozen dyadic weights. Strict center/outer ReLU masks; actual one-step derivative norms lower bounded1.496/2.171/4.661/2.705, return norm upper bounds .9955/.7190/.9075/.5032, all4 serialized replay passes, invalid K=1 control rejected. No arbitrary-length or broader competence claim, no wrong attractor/unresolved-regime theorem for this model. [Exact replay](../../experiments/paper2_looped_transformer_cert_20261203/replay.json).

## Targeted sprint (2026-12-05)

- [Strict abstraction-class separation](../../experiments/paper2_abstraction_separation_20261205/RESULTS.md) [VERIFIED]: both models × both carries, identical bounded M2 grammar, native zero, eps1e-5, deadline48. Coarse semantic/run-counter graph13 modes/44 edges admits no certificate of the defined edge-tube/axis-box class; fine133/492 succeeds. Exact forced wrong corner margins −18.0257 on stream1 at48; stream2 forced entry +8.9302 but six mandatory stationary closures force margin−6.9279. Independent replay4/4. Not a universal hierarchy or native failure.
- [Permanent native arithmetic failure and paired repair](../../experiments/paper2_adder_geometry_20261205/RESULTS.md) [VERIFIED]: stream2 width256, carry1, all-propagate mixed word exact native tick576 entry into permanent wrong box; last10 sums and final carry wrong under1e-5 post-entry, no pre-entry disturbance. Prefix247 extends wrong bit to every appended suffix. On the width247 prefix, single change 10→01 at zero-index232 preserving entire arithmetic specification and final14 tags gives exact fully correct native entry to separate invariant at576. Both independent higher-precision replay. Stream1 2112/2112 numerical stress at final tested horizons, not universal proof. Fixed-budget transformed boxes wrap for all four bases; unrestricted theorem false on stream2 alone.
- [Learned attention upgraded](../../experiments/paper2_attention_upgrade_20261205/RESULTS.md) [VERIFIED]: 2289-param H16 ordinary terminal BCE, width2–8 train, exact256/256 native width8 and numerical136/136 width16 qualification. Arbitrary nonempty prefixes of (0011)^∞ certified native entry48, indefinite strict correctness under1e-10 post-entry, 8-step return, nominal product≤.212269, actual one-step derivative norm>4.17277. 15/16 fixed length16 proof targets replay (8 eps1e-10,7 eps1e-12; one unknown). Ten heterogeneous words prove indefinite even/odd neighborhood separation >.39109174, correct without convergence to a point. Old fallback supplement. No all-words claim; periodic language has small probability mass.
- [Certified NAND scheduling](../../experiments/paper2_certified_scheduling_20261205/RESULTS.md) [VERIFIED theorem + empirical]: freeze in standard correct region after both certified parents or certified zero; proof preserves depth deadline. Four frozen banks,52 inputs127108 output values exact all arms,6.79–39.32x fewer actual local updates vs conservative dense deadline,3.96–9.84x vs static depth freeze; real wall ratios .84–2.41, classical much faster. No practical universal speedup or machine-certification claim.
- [Shortened exact history certificate](../../experiments/paper2_abstraction_separation_20261205/RESULTS.md): K2 mandatory test UNKNOWN all4, then actual outer candidate/exact checker PASS all4 with37 modes/132 edges, same M2 theorem. Independent serialized replay on Trillium CPU (job3027693, def-zhijing, uv) completes 4/4 exact margin matches. No claim of K3 necessity.
- [Deep Thinking directional native lower bound](../../experiments/paper2_dt_front_20261205/RESULTS.md) [VERIFIED]: actual 80,448-param progressive weights, exact localized right-halfline wrong return in exponential weighted norm (3/2)^distance. Same nominal four-step operator ordinary norm lower17.37448 vs weighted upper.376308. Exact native t224 entry into weighted wrong region with both rightmost greedy incorrect forever (no disturbances), transfers to all finite L≥5t+9, so persistent whole-word completion >floor((L−9)/5) for L≥1129. Exact finite t64/128/256 wrong margins and exact all-zero L161 native entry128 to previous tiled correct region, post-entry eps1e-10. Full arbitrary-L upper bound remains open; periodic front and PCA screens negative.

## Received from Paper 1 (2026-12-05) — now Paper 2-owned

[Handoff and artifact crosswalk](HANDOFF_FROM_PAPER1_20261205.md). Both original checksum manifests verified from their respective path roots; no new computation.

- **Result 4 — native learned attention, complementary to the H16 periodic result:** [633-parameter reset-progressive H8 Transformer](../../experiments/paper2_progressive_transformer_20261205/RESULTS.md), trained on widths2–8 with terminal bitwise BCE. Exact native correctness for every all-zero finite length L≥1 with initial reset flag1 and all others zero, from max(104,L+40) indefinitely. Exact pre-boundary wrong unreset interior, native bulk entry63, strict wrong margin>9.29093; unlike periodic H16's uniform tick48 claim, this proof establishes actual boundary-dependent native propagation. No general mixed words or disturbance allowance for entire theorem. Preserve H16 longer leading-one failure, conditional-only nonzero-prefix tail attempts and all other controls. This is a distinct checkpoint and experiment, not a replacement of our verified H16 theorem.
- **Program D / model-level negative, distinct from class impossibility:** on separate failed pure-progressive H8, native prefix011 enters a permanent wrong invariant at tick12; every finite causal right extension inherits that wrong third output, under post-entry eps1e-10. Two-step norm<.438; wrong margin>1.363. Corrupted K1 rejected. Failed CEGAR controls remain negative. Do not conflate with reset-progressive positive checkpoint or infer failure of every abstraction or model.
- **Native revision / empirical latent computation:** [selective seven-site reset](../../experiments/paper2_stuck_local_reset_20261205/RESULTS.md) improves fresh prospective endpoints213/216→216/216, four fixed-rule triggers, three rescues, one unnecessary trigger with three transient unchanged-prefix errors. Strict prefix preservation gate fails. Original selected witness width128 stale129 ticks, reset clears in21 further ticks vs38 cold; historical panel191/192→192/192 not a fresh rerun. Width512 late edits median23 carry loops vs156 cold, no triggers; not wall/FLOP speedup. No exact wrong-region theorem for this witness, no general LLM claim. Retain as a separate empirical result linked to the latent track; avoid duplicate counting.

## Portfolio handoff F12/F13 (2026-12-05)

[Original handoff](../../handoffs/portfolio_20261205/PAPER_2.md), accepted as complementary empirical Paper 2 evidence, not additional formal certificates.

- **F13 — wrong readout, usable computation:** [frozen native permutation-map trace](../../experiments/consequence_council_20261203/latent/RESULTS.md). At age4 one decoded destination is wrong, while its attention query selects the correct address (margin13.1293). At age5 the native head selects address1 despite prior decoded2 and next readout recovers correct10 (margin.08364). In42 eligible length4 n64 maps, raw query addresses all correct32/42 vs fresh query42/42, yet raw values produce exact output maps on only5/42. Query/address and value/readout are distinct interfaces; an incorrect readout does not necessarily destroy next-step computation.
- **F12 — correct readout, unusable transfer:** [frozen Kohli](../../experiments/moonshot_council_20261203/reuse_llm_pilot/RESULTS.md), [atomic control](../../experiments/moonshot_council_20261203/reuse_llm_pilot/atomic_transfer/RESULTS.md), [native cross-age control](../../experiments/frontier_kohli_native_stability_20261203/RESULTS.md). Atomic competence2000/2000; externally segmented continuations hard and soft token carry192/192, raw latent87/192. Same decoded entity195 from two histories yields correct targets14/152 from one, incorrect105/111 from another. Hidden norms901.94/614.69 vs mean embedding9.42. This is a transfer-interface failure, not proof native latent recurrence cannot compose; retain native control evidence.
- Joint interpretation: decoded correctness is neither sufficient nor necessary for the state to support a particular subsequent computation. These are empirical counterexamples to identifying readout and reuse; link to formal native/transient/persistent region distinction without claiming the attention states have been formally certified. Preserve source ownership and avoid duplicate counting with latent-reasoning work.
