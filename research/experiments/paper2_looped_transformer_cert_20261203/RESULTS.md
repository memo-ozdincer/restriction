# Bounded learned looped Transformer theorem: completed, broad qualification failed

**Decision:** Preserve as a geometrically discriminating **fixed-length** attention witness, not general learned algorithm extrapolation. The preregistered broad native width-five qualification FAILED for both trained models. The predeclared width-two fallback passed all four exact native entries and all four multistep persistence certificates in the same actually trained, frozen 633-parameter model. No additional training or wider architecture search.

## Architecture, training, and qualification

A single ordinary post-normalization Transformer block (one scaled-dot-product softmax attention head, local causal mask containing current/previous token, post-residual LayerNorm, ReLU feed-forward hidden dimension 2H, second residual LayerNorm) is repeated with shared weights. The input embedding of bit + first-position flag is added to the loop input each tick. Native initialization is that embedding. Output is a linear bit readout from the recurrent state. The two-way attention probability is algebraically written sigmoid(prior score − self score); first token attends to itself only. There is no verification-aware training, hand construction, noise, special proof labels, or intermediate labels. It is a custom small looped architecture with input recall, not a checkpoint from a published scaled Transformer.

Both H=4 (189 parameters) and H=8 (633 parameters) were normally trained from scratch, seed42, AdamW (learning rate .003, PyTorch defaults otherwise, gradient norm clipping1), 2,000 updates ×64 independently generated binary words of width2–5, varied recurrence horizon6–12 uniformly. Training objective is terminal-label BCE averaged over output bits (not terminal binary reward / RL). Exact reference is running binary parity (cumulative sum mod2). Both ran for ~6.4–6.6 seconds on local Apple M1 CPU (Torch2.15.0, numpy2.5.5), each 128,000 words and 4,058,304 token-loop updates; no cluster or GPU usage. No architecture/seed/weight changes after selecting the preregistered fallback H8. Source model JSONs preserve outputs and every actual binary32 learned parameter. The width8 heldout evaluations used random banks at different ticks, not a paired comparison; widths2–5 are exhaustive.

| H | Width | Tick12 exact | Tick24 exact | Tick48 exact |
|---:|---:|---:|---:|---:|
| 4 | 2 | 4/4 | 4/4 | 4/4 |
| 4 | 3 | 8/8 | 8/8 | 8/8 |
| 4 | 4 | 15/16 | 15/16 | 15/16 |
| 4 | 5 | 27/32 | 27/32 | 27/32 |
| 4 | 8 | 49/128 | 56/128 | 57/128 |
| 8 | 2 | 4/4 | 4/4 | 4/4 |
| 8 | 3 | 8/8 | 7/8 | 7/8 |
| 8 | 4 | 15/16 | 12/16 | 12/16 |
| 8 | 5 | 28/32 | 20/32 | 20/32 |
| 8 | 8 | 80/128 | 54/128 | 53/128 |

Neither passes the predeclared requirement of 32/32 width5 at tick12 and >=95% width5 retaining exactness at tick48. H4 has large late residual across width2/3 despite correct outputs; H8 settles at width2 but drifts to incorrect on longer inputs. Hence the proof sprint invokes only the fixed width-two fallback. H8 is **fully competent over the certified input domain, not generally competent for the training task family**; all negatives retained.

## Exact theorem at every two-bit word

Fix the archived H8 weights and each input word in {00,01,10,11}. In the exact real map using the frozen dyadic weights, Python's binary64 scale divisor sqrt(H) and LayerNorm epsilon as fixed dyadic constants, exact softmax/LayerNorm, and no perturbations before native entry, the actual native hidden trajectory enters an input-specific certified correct return region by tick shown below. It thereafter stays within the corresponding outer envelope and outputs both correct prefix bits **at every tick indefinitely**, including under arbitrary independent coordinatewise disturbance <=1e-10 each tick after entry. Native correctness for every word thus holds indefinitely from uniform tick64 onward. This does not certify width3+, arbitrary length, arbitrary initialization, nor arbitrary FP32 implementation roundoff.

| Word | Native entry tick | Return period K | Inner radius r | Outer radius R | Certified lower bound one-step Jacobian inf-norm at center | Certified upper bound K-step derivative-product inf-norm | Certified upper bound return distance, eps1e-10 | Certified lower bound signed head margin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 00 | 24 | 2 | 2.5e-6 | 1e-5 | 1.49605 | .995473 | 2.488947e-6 | 8.41387 |
| 01 | 48 | 4 | 2.5e-5 | 1e-4 | 2.17127 | .718903 | 1.797310e-5 | 1.14099 |
| 10 | 64 | 8 | 1e-7 | 1e-6 | 4.66172 | .907436 | 9.291668e-8 | 7.79229 |
| 11 | 48 | 8 | 2.5e-6 | 1e-5 | 2.70546 | .503168 | 1.258944e-6 | 7.66813 |

All values in the table are conservatively rounded from the precise outward Arb replay enclosures. Each exact center has **no ambiguous ReLU** (all preactivation intervals have strict sign); indeed each outer ball also has no ambiguous ReLU. The lower norm bound is therefore for the actual classical derivative, not an artifact of bounding a generalized derivative at a kink. All four cases are expansive in the one-step induced infinity norm at center, yet have certified multistep return. This witnesses the nonnecessity of one-step contraction in this specific norm, not impossibility of contraction in another norm.

## Soundness argument and implementation

For fixed input x, denote the exact real shared Transformer map F_x. For each proposed center c, a dyadic midpoint obtained from a 512-tick numerical native trajectory, certify:
- the center residual delta >= ||F_x(c)-c||_infty;
- the interval Jacobian J containing every derivative matrix for the whole coordinate box B_R(c), by automatic differentiation of each exact algebraic operation via directed Arb ball arithmetic, including exp, reciprocal, sqrt, LayerNorm variance+epsilon, and strict ReLU signs;
- norm bounds M_t >= max ||A_t ... A_1||_infty for arbitrary A_i in J by interval matrix products, M_0=1. This encloses every product of differing Jacobians, not merely the nominal Jacobian power;
- output sign margin over the entire outer box is strictly correct.
For any h_0 in B_r(c), integrate the derivative along the segment from c to h_t (in B_R(c)) to write h_(t+1)-c = E_t + A_t(h_t-c), where ||E_t||_infty <= delta+epsilon and A_t lies in J. Inductively bound ||h_t-c||_infty <= M_t*r + (delta+epsilon)*sum_{j<t} M_j for t<=K. The checker establishes strict inequality <R at every intermediate t and <r at t=K. This yields repeated K-step return and correctness at **all** intermediate times, including independent injected disturbance bounded by epsilon. For native entry, separately evaluate the full exact-real trajectory starting from the encoded input using 4096-bit outward Arb balls and compare its distance to the same center; no disturbances allowed in this finite entry prefix. This certifies the reachability obligation separately, without substituting the numerical center for the actual native start.

Proof acceptance rests on Arb's validated arbitrary-precision ball arithmetic (python-flint 0.9.0), exact dyadic model values as integer ratios and strict interval comparisons; no numerical Jacobian norm estimates, no tolerance acceptance, no random sampling in proof. The certificate is machine-checked real arithmetic with Arb in the trusted numerical base, **not** a Lean/Coq formalization or an IEEE32 roundoff budget. Arbitrary-precision exact-real proof does not imply ordinary inference actually satisfies the tiny disturbance budget.

## Replay, independent implementation audit, negatives

All four exact certificates recomputed from serialized centers/radii/periods at 256-bit Arb Jacobian precision and 4096-bit native-entry precision (candidate discovery used 160-bit precision). All four additionally tolerate the prespecified 1e-10 after-entry disturbance bound; a deliberately shortened K=1 certificate is rejected. No retraining, no center or radius changes during replay. The model checkpoint hash is asserted on proof load. A PyTorch float64 independent reconstruction using standard native masked scaled-dot-product attention agrees with the training implementation's logits (maximum 1.78e-15) and Arb singleton exact-real midpoint logits (maximum 3.56e-15) on all four width2 words at 12 ticks. This numerical implementation audit is separate from the rigorous arithmetic proof.

No certified wrong attractor or unresolved-interior statement is established for this attention network. No claim of literature priority or universal Transformer stability. This completes the requested bounded transformer sprint; broad scaling is killed by the qualification gate. The useful result is extension of the *mathematical geometry witness* to actual learned attention maps with softmax and LayerNorm, not a demonstration of powerful arithmetic.

## Reproduction

Local arm64 Apple M1 Darwin25.6.0. Registration prepared at HEAD 1deec3ae (shared dirty workspace; initial inspection observed 92 status entries from unrelated teams; no historical files touched). Python3.13, torch2.15.0 and numpy2.5.5 (local /tmp/saunshi-cpu-venv), proof environment /tmp/paper2-proof-venv created with uv; python-flint==0.9.0, numpy==2.5.5. gmpy2 was also installed but not used. For reproduction in suitable local environments:
```
python train.py 4  # optional independent training replay; not needed for proof
python train.py 8
python certify.py # candidate synthesis and finite entry using archived model-8.json
python replay.py  # exact fixed-certificate check, negative control and singleton integration audit
python torch_audit.py 8  # terminal frozen implementation check in torch environment
shasum -a 256 -c SHA256SUMS
```
Train logs and all qualification denominators are stored with model JSONs, exact certificate endpoints/replay summaries, source code, and checksum manifest. No heavyweight artifacts. Time-box ended immediately after proof and replay; no jobs remain.
