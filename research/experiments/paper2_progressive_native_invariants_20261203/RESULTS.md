# W2 — exact learned progressive recurrence: finite native-entry and indefinite persistence

**Positive bounded certificate:** four fixed width8 strings of the actual 80,448-parameter width64 Deep Thinking recall/progressive-trained network have a rigorous native-entry certificate and correct greedy execution forever thereafter. This is the unmodified community architecture trained in the previous matched-compute experiment, not the original released width400 checkpoint and not an arbitrary-width theorem.

## Exact proof outcomes

| Input bits (left to right) | Native tick128 distance upper to certified center | Starting L∞ radius | Certified return period | Post-entry coordinatewise additive disturbance | Minimum head logit margin |
|---|---:|---:|---:|---:|---:|
| 00000000 | 1.023e−13 | 1e−9 | 32 | 0 | 5.0987 |
| 11111111 | 6.043e−16 | 1e−8 | 16 | 1e−10 | 6.5191 |
| 01010101 | 4.080e−10 | 1e−8 | 32 | 1e−10 | 6.9242 |
| 10011010 | 9.625e−16 | 1e−8 | 16 | 1e−10 | 7.4511 |

Native projection and first 128 iterations certified for exact real arithmetic with **no added disturbance before entry** (not FP32 platform certification). From the resulting ball on every return-period boundary, all intervening states stay in a larger envelope and the head has strict correct signs. Thus each listed output is exact forever after tick128, under the listed disturbance allowance after entry only. The tiny allowance is not a claim about actual binary32 implementation or practically strong robustness.

### Method

Each of four fixed patterns has a learned near-stationary state, with 8 ambiguous ReLU units (one per location) in fourth convolution, all other preactivations separable. Numerical fixed-mask Jacobian spectral radius .73–.84 and induced infinity norm 9.30–15.15 for one step, yet powers below .40 by 16 steps. We verify a **multistep return**, not single-step contraction or assume exact fixed point.

Use exact dyadic weights and matrix centers quantized to 2^54 grid, and conservative rational induced-infinity-norm errors for all matrix products, residual additions and masks. Products use base2^18 limbs: each dot product has absolute integer sum <2^53, hence exactly representable with ordinary IEEE binary64 multiply/add or FMA, and carries are exact integer arithmetic with overflow checks. Scalar arbitrary-integer spot checks each product; the original slower integer-only variant and a failed 2^40 enclosure are preserved. No reliance on measured Jacobian eigenvalues in proof. The certified recurrence is real arithmetic; accelerated checker integer-GEMM correctness conditional on standard binary64 dot arithmetic (not a guarantee of arbitrary BLAS implementation). Independent serialized candidate verification with safe arbitrary-integer fallback for row sums passed all4. All nonambiguous activation signs verified over envelope; contribution from ambiguous units bounded by exact norm of their weights and preactivation envelope, not ignored. Correct readout verified by exact rational margin.

For local center c and nominal affine derivative A, bound residual and ambiguity by u over envelope R. If prior state differs by at most r, at tick t the deviation is bounded by ||A^t||∞ r + u sum_{j<t} ||A^j||∞. Verify each bound ≤R and final bound ≤r at period16 or32. This proves indefinite recurrence correctness by periodic induction.

Native entry: GMP exact integer forward on 2^2067 lattice, exact binary32-weight dyadics, floor at each convolution, ReLU and residual exact. Global integer Lipschitz bound42048 and rounding recurrence E_{t+1}=42048 E_t+5256 grid units; E0=1. Precision chosen from E128 bit length +100 before evaluating entry; all four exact finite native paths fall in respective starting region at128. This bound covers mathematical approximation to real arithmetic, not original FP32 path. It does not need an empirical floating-point entrance test.

## Why arbitrary-length is still open

All256 width8 inputs empirically correct by tick8, fresh64 width128 by64, fresh16 width512 by237; no model updates. At width512, 16/16 still correct by768, late per-step RMS state change4.39e−8. Settled local state distributions are not simple two-symbol clusters: radius0 parity/bit-conditioned max coordinate span2.90, radius4 still .642 on width512, median .135. These sampled context spans are not exact box closure or evidence of no finite abstraction. The fixed input 512-coordinate proof exploits local correlations via matrix powers, not a width-independent transition language. Next step is find a sparse spatial representation whose correlated state verification is compositional. No larger empirical length sweep.

## Reproducibility

Source checkpoint SHA53a5cfd5fa95c002e7d2b40b1354bcd42564beb4fb2166cbd3698ae5a1796aa5, actual archived progressive final.pth from /scratch/memoozd/rrl/paper2-deep-thinking-w2-20261203/results/progressive/. Original vendor source in ../paper2_deep_thinking_w2_20261203/vendor. Mac CPU torch2.15.0 in /tmp/saunshi-cpu-venv, GMP C++ exact entry (~4.57s total kernel), NumPy. Probe ~370s on shared local CPU, no cluster/GPU allocations. No altered weights. All proof candidates, failed 2^40 results, verified 2^54 exact rational bounds, GMP input and exact integer output retained. Larger sampled states and duplicate checkpoint can remain local; hashes and source provenance in MANIFEST.sha256. Reproduce probe.py, local_masks.py, mask_geometry.py, local_proof_highprecision.py, verify_local.py, export_entry.py; compile exact_entry.cpp with GMP and run using entry_input.txt, context.py.
