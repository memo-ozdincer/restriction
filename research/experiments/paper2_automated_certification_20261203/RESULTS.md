# Paper 2 W1 first experiments — automated learned invariants (2026-12-03)

**Positive result:** automated inductive certification scales beyond the original hand-proposed 2D witness. Eleven archived NAND policies across four hidden widths now have exact real-arithmetic perturbation-robust certificates; nine certify from arbitrary initial states and two more from native-zero source initialization. The latter include **H=32, 2,242 parameters, 19+8D steps with 1e-5 coordinatewise disturbance**, and a separately registered larger-disturbance proof **32+8D at 1e-4** yielding a positive conservative conditional binary32 budget. The higher-dimensional H32 success is a terminal-label CE-noise model, not RL; five certified policies use terminal-reward RL, six use CE. This is a significant generality extension, not proof of universal effectiveness or novel training.

**Boundary:** formal arbitrary-width native adder entry remains unproven. Refining the semantic abstraction recovers strong positive readout/invariance candidates but the sufficient entry test fails; this separates a theorem-synthesis limitation from an observed execution failure.

## Locked panel and all outcomes

Original archived greedy empirical qualification: NAND native full-depth3 128/128 AND irregular-256 64/64. For adders width32 native 64 ticks exact all512. These are previously available panels, not fresh empirical re-estimation or proof inputs. Every tied fixed-width final record in the four paired objectives was admitted, plus three width16 noise-dose controls; all twelve adder continuations plus common pre-continuation checkpoint (secondary).

| Hidden width | Ordinary RL (qualified / certified) | Ordinary CE | Noise-.3 RL | Noise-.3 CE |
|---:|---:|---:|---:|---:|
| 2 | 0/3 / 0 | 0/3 / 0 | 3/3 / 2 | 3/3 / 2 |
| 4 | 0/3 / 0 | 0/3 / 0 | 2/3 / 1 | 2/3 / 1 |
| 8 | 0/3 / 0 | 0/3 / 0 | 3/3 / 2 | 3/3 / 2 |
| 16 | 0/3 / 0 | 0/3 / 0 | 3/3 / 0 | 3/3 / 0 |
| 32 | 0/3 / 0 | 0/3 / 0 | 2/3 / 0 | 2/3 / 1 |

Three additional width16 noise-.1 RL models: 0/3 empirically qualified, 0/3 certified. Across the 63 NAND policies, 26 qualify (13 each from noise RL and CE), 11 certify (5 RL, 6 CE), or 42.31% *of empirically qualified policies*, 17.46% of entire NAND census. Initial arbitrary-state proof: 9/63; after separately registered native-zero entry relaxation: 11/63. No ordinary model met the strict empirical qualification, so this is **not** a competent-checkpoint comparison establishing that noise causes greater certifiability conditional on matched performance. All failure candidates preserved.

| Actual source checkpoint | Start scope | Postactivation error allowance | Certified entry bound | Minimum exact logit margin | Remaining tanh error budget after conservative scalar FP32 |
|---|---|---:|---:|---:|---:|
| nand-42-ce_noise-h2-u0 | arbitrary | 1e-5 | 17+6D | .08499 | 6.34e-6 |
| nand-42-ce_noise-h32-u0 | zero sources | 1e-4 | 32+8D | 8.73453 | 4.67e-5 |
| nand-42-ce_noise-h8-u0 | arbitrary | 1e-5 | 27+10D | 8.52187 | 1.06e-6 |
| nand-42-noise30-h2-u0 | arbitrary | 1e-5 | 21+6D | .18568 | 6.45e-6 |
| nand-42-noise30-h8-u0 | arbitrary | 1e-5 | 38+19D | 8.48024 | 1.06e-6 |
| nand-43-ce_noise-h4-u0 | arbitrary | 1e-5 | 15+14D | 5.86713 | 4.59e-6 |
| nand-43-ce_noise-h8-u0 | arbitrary | 1e-5 | 26+8D | .23626 | 2.66e-8 |
| nand-43-noise30-h4-u0 | arbitrary | 1e-5 | 18+11D | 5.70824 | 4.83e-6 |
| nand-43-noise30-h8-u0 | zero sources | 1e-4 | 17+11D | 1.19587 | 8.90e-5 |
| nand-44-ce_noise-h2-u0 | arbitrary | 1e-5 | 16+6D | 1.25798 | 6.31e-6 |
| nand-44-noise30-h2-u0 | arbitrary | 1e-5 | 17+5D | .59374 | 6.52e-6 |

Here D is gate depth and correctness holds forever after the bound, for greedy real logits. The original manual seed42 RL theorem's tighter 15+5D remains verified by the new exact checker; it is not replaced by the looser automatic 21+6D bound. The two zero-source certificates also have smaller-disturbance 1e-5 versions, H8 12+11D and H32 19+8D. For arbitrary start, *every* node may start in [-1.00002,1.00002]^H; native-zero variant requires source nodes initialize at zero, internal nodes can still start arbitrarily in the full domain. Enlarged disturbance variants use +/-1.0002 global radius.

## Proof construction: what is actually certified

Each model has five axis-aligned boxes, with classes L0/L1 for the supplied leaves and G00/G01/G11 for the three unordered pairs of correct predecessor values. There is a deterministic proposal algorithm: run the model's actual synchronous recurrence on small sampled DAGs, collect final states by known semantics (annotations only), hull each coordinate, pad, and perform monotone finite interval widening over *all* grammar productions. This is not supervised model training, not hand-authored boxes, and sampled trajectories give **no** correctness guarantee.

The separate exact checker converts every serialized float32 weight to its exact dyadic rational and every box endpoint to its exact decimal rational. Affine propagation uses Fraction sign-split bounds. Tanh endpoint bounds use directed Decimal conversion, correctly-rounded Decimal.exp enlarged by one adjacent Decimal in each direction, evaluating the rational tanh ratio then outward rounding to denominator 10^16. It verifies global radius (analytic tanh saturation), every reachable class's bit readout sign, all 25 ordered gate class combinations plus two leaves, interval invariance, entry from the full global box within <=200 updates under adversarial time-varying child states in their correct class boxes. A standard depth induction proves the claimed theorem, including repeated arguments and arbitrary fanout. The native-zero variant changes only leaf entry start (known initialization), not gate entry: once children settle, the parent may have any state in the global box. No topological execution shortcut is assumed.

A conservative conditional machine bound is derived from binary32 round-to-nearest scalar arithmetic with gradual underflow and no overflow, dot-product error gamma(2H) times absolute sum plus subnormal allowances, input/neighbor addition and projection errors, and exact tanh 1-Lipschitz. If the implementation's tanh approximation error throughout the permitted preactivation range is no greater than the remaining budget, the per-step perturbation theorem applies. Direct machine-logit argmax similarly requires positive certified machine logit difference, all listed variants pass. **Platform libm or arbitrary BLAS arithmetic is not formally certified.** Original categorical probability argmax has the same exact arithmetic decision, but binary32 exp/sum/division would need a further bounded error assumption (as in the original manual certificate). Do not claim unconditional IEEE/GPU equivalence or sampled-action correctness. Especially the 2.66e-8 budget is restrictive and may not be met by a particular tanh implementation.

## Adder: useful failure boundary (W1b)

The original native network uses a 1D local recurrent chain over bit positions and a source carry tag, with separate sum and carry readouts. It is not handed a NAND DAG. For each bit class Babc (two operand bits, incoming true carry), the mathematical class's outgoing carry and sum are determined exactly. The proposed proof has 2 source + 8 bit boxes, checks every predecessor class of the required incoming carry, and would imply exact full-word execution for arbitrary widths after a+bW ticks if all entry, invariance and readout inequalities passed.

All 12 final continuations and common initial checkpoint fail this first abstraction. The three noise-.3 models that empirically solve all512 width32 words have initial box readout margins 8.78–8.97, but class-wise invariant closure expands the boxes until margins reach approximately -18. The common source prior to continuation has negative initial margin -10.84. The 12 final models' failed candidates and source checkpoint diagnostic are retained.

A priori follow-up from this concrete wrapping failure: separate the state regions by the previous 1 or 2 local operand/carry triples while preserving all legal predecessors. K2 has 42 classes, K3 has 170 classes. These are proof annotations only; input and weights are unchanged. All 12 models tested at both K, all 24 failed full proof. But the high-performing models' closure behavior improves substantially:

| Noise-.3 stream | K1 final proposal margin | K2 stage / margin | K3 stage / margin |
|---:|---:|---|---|
| 0 | -17.928 | readout / -17.928 | closure cap / +8.819 |
| 1 | -18.026 | closure cap / +8.948 | entry / +8.983 |
| 2 | -17.791 | entry / +9.067 | entry / +9.104 |

Three completed positive-margin candidates still fail exact finite-time entry at the **very first actual addition bit B000 after source L0** after accounting for native source initialization. A third independently registered attempt builds grammar-conditioned reachable envelopes from all-zero initial states, verifying a wider zero-containing invariant enclosure with exact rational operations. These three also fail parent entry at B000. No claim of an arbitrary-size adder proof. The resulting failure is not a witnessed wrong predicted arithmetic output, only a reachability abstraction that overapproximates even the first-bit transient. Other candidate classes were not necessarily reached by checker after this first failure. A better next test is time-indexed/disjunctive reachability: certify a small finite transition system of wrong-but-recoverable transient representations, as distinguished from arbitrary states, then prove correction when the true carry wave arrives. Do not run larger-width arbitrary examples or keep changing K until claiming success.

## Audit and artifacts

All 75 final record SHA256 hashes match the original archives' registered manifests; common checkpoint NPZ hash and full parameter+Adam fork hash verified. Reserialized box data was replayed by exact rational checker for all 11 proofs, plus both larger-radius variants, and reversing trained readout columns is rejected by all 11 controls. Manual 5-box seed42 positive checker calibration passed. No new training, no GPU jobs, no remote scheduler allocation. Local Apple CPU, Python3.14.6, NumPy2.4.2, six worker processes and one BLAS thread each. Raw per-model runtime, all failure boxes, exact proof images, source hashes and result manifest retained. One context-enumerator operational bug before synthesis was recorded, fixed without changing scope, and retried; one audit JSON tuple/list mismatch was similarly corrected.

Reproduce: restore historical archives described in ../noise_capacity_comparison/ARCHIVES.md and ../noise_addition_selected/README.md, run `python3 synthesize_original.py`, `python3 native_zero.py`, `python3 adder_context.py`, `python3 adder_reach.py`, `python3 machine_radius.py`, `python3 common_baseline.py`, and `python3 audit.py` with BLAS threads limited. Original and follow-up registrations are separate. The compiled proof is independent of numerical proposal outcomes except candidate box endpoints.

## Figures and decision

[Figure 1: actual 2D seed42 phase portraits](figure1_phase_portrait.png) ([vector PDF](figure1_phase_portrait.pdf)) uses discrete F(h)-h arrows and trajectories from displayed starts, with fixed certified predecessor centers for gate panels. The proof covers every predecessor variation inside the boxes, not just the plotted centers.

[Certification census](figure_certification_census.png) ([vector PDF](figure_certification_census.pdf)) shows full denominator and empirical qualification, with separate hatch for native-zero-only results.

Paper 2 W1a advances: multi-seed, higher-dimensional exact certification is demonstrated, with explicit finite-radius machine conditions and scope. W1b remains incomplete, so do not describe the framework as a general certified algorithm paradigm yet. Register a stronger proof abstraction as the next consequence test. No looped architecture scale escalation follows from the NAND result alone.

### Mechanistic follow-up after initial gate

[W1b first-bit reachability diagnostic and finite-prefix theorem](adder_entry_diagnostic/RESULTS.md) distinguishes genuine off-trajectory wrong invariant regions from interval wrapping. Both high-performing archived 16D adder controllers exhibit formally certified wrong regions for B000 even when the predecessor is correct. Native all-zero execution avoids those regions; exact time-indexed tubes certify every carry/operand prefix of lengths1–3 for both controllers, including the first three sum positions in arbitrary longer words. It is not an arbitrary-width full-addition proof. No further scale run.
