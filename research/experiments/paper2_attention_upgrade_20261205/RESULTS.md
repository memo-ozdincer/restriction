# F upgrade — learned continuous attention at OOD length and arbitrarily long periodic input

**Gate: PASS.** The actual shared-loop Transformer trained on lengths 2–8 is exactly certified at length16 on 15/16 predeclared proof cases, and on every nonempty finite prefix of `(0011)^infinity` (arbitrary width). The latter is a restricted periodic input family, not all length-L binary words. This is an original real-valued continuous-softmax/LayerNorm model, with no installed computational weights or posttraining quantization. The former two-token fallback is superseded for the main paper. No H100 allocation.

## 1. Frozen training results and competence

Architecture identical in kind to earlier pilot: one tied post-LN Transformer block with single-head scaled dot-product attention over current/previous token, 2H ReLU FF, residual paths, post-LN on both, exact left-boundary indicator, linear input embedding with input recall each recurrent tick. H16, 2,289 actual parameters. Seed42, AdamW .003, grad clip1, batch64; train uniformly sampled binary input words with width2..8 and varied horizons8..(2W+16); BCE on *terminal output bits*, not RL or intermediate state supervision. Both arms start from same seed, fixed native recurrence at frozen evaluation. Data/horizon streams are matched. Qualification/early-exit checkpoints predeclared, including the OOD panel; no model updates based on OOD examples. This is a frozen qualification/selection panel, not an unbiased held-out accuracy estimate across model selection.

| Arm | Update checkpoint | Width8 t64/t128 | Width16 t64/t128/t256 | Minimum margin |
|---|---:|---|---|---:|
| Ordinary H16 | 2000 | 256/256 all | 136/136 all | 5.1495199 |
| Noise-.1 H16 | 2000 | 33/256 both | 4/136 all | -4.60628 |
| Noise-.1 H16 | 6000 | 256/256 all | 136/136 all | 8.11335 |

Ordinary reached gate first, in 48.717 s, 128,000 samples and 11,326,080 token-ticks; noise at matched 2,000 steps did not qualify (54.657 s, same work) and qualified by 6,000 (137.558 s, 384,000 samples, 34,411,008 token-ticks). Both runs local CPU, not a broad multi-seed learning comparison. Width16 panel is 8 deterministic stress patterns plus 128 seeded random words; only first16 were predeclared as first exact verification candidates, all attempted. Representative periodic motif exploration was a separately registered follow-up and explicitly limited to its proven family. The proof target below is fixed ordinary checkpoint; no hidden checkpoint tuning or retraining.

## 2. Exact-real certificate for arbitrary width (0011 repeated)

**Theorem.** For the actual archived ordinary H16 trained weights, let the input be any nonempty finite prefix of the infinite binary word `001100110011...`. From native initialization (bit/left-boundary embedding), after 48 exact-real clean iterations, every output bit is strictly correct and remains so at every later iteration, with arbitrary independent post-block additive perturbations of absolute magnitude at most 1e-10 per hidden coordinate per tick after tick48. No disturbances before native entry. This does not prove all words or ordinary machine-precision inference.

The periodic dyadic template consists of the first B=40 cells and an exactly repeated four-cell interior tile. There are two phase centers (near-identical, max center gap 1.56e-15 on this motif, so not itself a large oscillation witness). Exact outward Arb interval-AD on the 77-cell representative length verifies the return with a finite 8-step period. The separate replay recomputes all obligations at 256-bit proof precision and checks native entry using direct full-width 8192-bit ball arithmetic on 53 cells, no periodic-tail acceleration. Exact witness checks:

| Quantity | Verified result (rounded conservatively) |
|---|---:|
| Native exact entry time | 48 |
| Max native entry distance from phase-0 center | <2.182973e-9 |
| Start radius r | 1.19824406318934e-8 |
| Outer radius R | 1e-7 |
| Max intermediate deviation upper | 5.022557e-8 |
| 8-step return deviation upper | 8.674702e-9 |
| Minimum strict signed logit margin | >6.03809 |
| Nominal point Jacobian infinity norm, lower | >4.17277260418 (both phases) |
| Nominal 8-step product norm, upper | <0.212269 (both starts) |
| Post-entry perturbation epsilon | 1e-10 |

Negative control requiring the opposite final target label fails strict readout check. Each exact local derivative at both centers has zero ambiguous ReLU masks. The original-coordinate Jacobian has a classical induced infinity norm >1; no claim about impossibility of weighted/quadratic contraction in another metric.

### Soundness argument

With phase centers c0,c1, exact learned update F (including native input recall), let delta_s bound ||F(c_s)-c_(1-s)||∞ and E_s bound ||DF(h)-J_s||∞ over outer ball radius R, where J_s is the exact nominal derivative at c_s. Arb interval AD encloses the derivative of exp, division, sqrt, LayerNorm and ReLU, including full interval slope [0,1] if needed. For consecutive phase matrices, a_{s,t} bounds the norm of J_(s+t-1)...J_s; a_{s,0}=1. Exact sparse block products are enclosed using ball arithmetic (both start phases). Variation-of-constants/mean-value expansion of the nonlinear local deviation, while previous states lie in their outer balls, yields

    B_0 = r
    B_t = a_{0,t} r + sum_{j=0}^{t-1} a_{(j+1)%2,t-j-1}
                                  (delta_{j%2} + epsilon + E_{j%2} B_j).

Every B_t<R and B_8<r is independently verified. Induction yields indefinite return and correct readout at *every* tick, not only each return.

Why 77 cells suffice for persistence on arbitrary width: the update and its AD Jacobian block row depend only on self and *previous* cell (site0 boundary omits predecessor). Point and interval Jacobian rows, phase residuals and output readouts are exactly period4 for i>=B+1 because the center, input and parity labels tile. The exact t-product block row for t<=8 involves only indices i-t..i. For i>=B+t+1 this entire context is periodic; translating i by a multiple of4 gives an equal row context in [B+t+1,B+t+4], within the verified 77-cell prefix. Widths below77 are exact prefix projections of longer sequences because there is no right dependence or right boundary feature. Thus every local residual, derivative-error norm, nominal product norm and head sign required by the proof transfers uniformly. This is a finite structural argument for all widths, not sampling longer words.

Why 53 cells suffice for native entry: after 48 ticks, any position j>=49 has a radius48 one-sided dependency cone not containing boundary-flag site0. Its exact native state is a periodic translation of a representative j in [49,52]. As B=40<48, phase center tiling is periodic there too. Replay full 53-cell native recurrence and check every coordinate's ball distance to corresponding tiled center. All shorter widths follow prefix projection. All longer native positions follow exact translation of the input+initialization dependency cone. Therefore native entry bound holds for every width.

All real-input coefficients in serialized model are interpreted as exact dyadics; the real calculation uses the exact represented scalar constants for softmax scaling and LN epsilon. Arb validated exp/sqrt/AD is in the numerical trusted base; this is not a proof assistant formalization or an unconditional FP32 implementation guarantee.

## 3. Exact width16 native-entry and persistence panel, including certified nonconvergent representations

All 16 predeclared initial proof candidates attempted. **15/16 exact native-entry+persistence certificates independently replayed**, 8 with epsilon1e-10, 7 with epsilon1e-12. One word `1000000000000000` failed finite-precision nominal long-product closure; numerical Jacobian powers suggest eventual contraction after severe transient amplification (max~434), but exact Arb enclosure wrapped. No proof that this learned trajectory is wrong or that no certificate exists.

| Index | Word | Entry | Return period | epsilon | Min consecutive-state separation (rigorous; >0 means nonconvergence) |
|---:|---|---:|---:|---:|---:|
| 0 | 0000000000000000 | 64 | 6 | 1e-10 | 0 |
| 1 | 1111111111111111 | 128 | 14 | 1e-10 | 0 |
| 2 | 0101010101010101 | 192 | 10 | 1e-10 | >.414486 |
| 3 | 1010101010101010 | 128 | 18 | 1e-12 | >.400879 |
| 4 | 1000000000000000 | UNKNOWN | — | — | — |
| 5 | 0000000000000001 | 64 | 6 | 1e-10 | 0 |
| 6 | 0000000011111111 | 64 | 6 | 1e-10 | 0 |
| 7 | 1111111100000000 | 128 | 12 | 1e-12 | 0 |
| 8 | 1110001001010101 | 256 | 12 | 1e-12 | >.411378 |
| 9 | 0100000101011001 | 256 | 42 | 1e-12 | >.414487 |
| 10 | 0110010110010010 | 384 | 12 | 1e-12 | >.412340 |
| 11 | 0000000101101000 | 384 | 10 | 1e-10 | >.403255 |
| 12 | 0111010101000001 | 384 | 10 | 1e-10 | >.400605 |
| 13 | 1101001111001110 | 128 | 14 | 1e-12 | >.410415 |
| 14 | 0001111011111010 | 64 | 10 | 1e-10 | >.391091 |
| 15 | 1111010110011011 | 192 | 12 | 1e-12 | >.414064 |

**New exact nonconvergence consequence.** For 10 of the 15 successfully replayed words, phase centers differ by >.391 hidden-coordinate infinity distance. For all subsequent iterations, the states lie in alternating phase-specific R-balls, by even-K return induction and intermediate bounds. The exact rational center gap minus 2R is >.39109 for every one of these ten words (minimum >.39109174). Thus adjacent states remain uniformly separated while all outputs remain strictly correct, even with permitted perturbations. In particular the clean native recurrent hidden state cannot converge to a single fixed state. This statement does not require an exact period-two orbit or global contraction. It strengthens the paper's scientific thesis: correct output persistence can coexist with genuine indefinite internal oscillation, not merely nominal one-step expansiveness.

For all proof candidates, native entry is independent from conditional recurrence, exact-real from input embeddings at 8192-bit ball precision. Fixed-certificate replay recalculates all return inequalities at 256 bits. Entry horizon varies by word, beyond empirical competence gate in some cases. We do not assert exact entry by tick64 uniformly for all 16 words, nor all 65,536 width16 inputs. These results are exact case certificates over the fixed registered panel plus one infinite periodic-input theorem.

## 4. Other observations, scope boundaries and audit

Numerical exploratory periodic motifs on width512: six of seven selected even-parity motifs yield correct all-position outputs by tick64 and show long stationary periodic tails; `1001` needs a much slower wave, only 53/512 correct at64, 411/512 at512, all512/512 at1024. These are numerical observations only, no universal theorem for them. The exact `0011` theorem was chosen as first genuine mixed motif; no further grammar experiments after success.

Independent implementation audit over all16 frozen length16 proof-bank words at 12 ticks, float64 archive training forward vs standard PyTorch masked SDPA and exact-real Arb singleton midpoint logits: maximum logit difference 4.158e-13 (SDPA) and 1.665e-13 (Arb); not a machine-error theorem. Training terminal BCE and architecture are distinct from prior two-token model but are actual learned parameters. No hand-set weights. Robust budgets small; explicit formal scope exact-real with stated disturbances only.

No claim of first-ever learned Transformer proof, arbitrary-word execution, a general impossibility of contraction metrics, or fixed-point inexistence. The periodic family has one word per width. This is a genuine unbounded-length nontrivial learned computation result and an OOD fixed-panel result. The gate is satisfied; stop F lane rather than chase more certificates at current scope.

## Reproduction

Local CPU (Apple arm64), torch2.15.0 (/tmp/saunshi-cpu-venv), numpy and python-flint0.9.0 (/tmp/paper2-proof-venv). Artifacts paths/hashes in SHA256SUMS. Original proof arithmetic reused from previous exact interval-AD checker, generalized to local Jacobian blocks and periodic variation-of-constants bounds. No remote scheduler or GPU jobs.

- Reproduce training if desired: `python train.py 16 0`, `python train.py 16 .1` using torch env.
- Numerical diagnostic/proposal: `python diagnostics.py model-16-0.0-2000.json`, `python jacdiag.py model-16-0.0-2000.json`, `python periodic_scan.py model-16-0.0-2000.json`.
- Exact candidate synthesis: `python cert_periodic.py model-16-0.0-2000.json {i}` for i=0..15; `python cert_tiled.py model-16-0.0-2000.json 0011`.
- Exact independent fixed-proof verification (no retraining or proposal search): `python replay.py model-16-0.0-2000.json`; recreates replay-{proof/tiled} files. `python expansion_audit.py model-16-0.0-2000.json`; `python phase_audit.py`.
- Independent SDPA audit: `python singleton_audit.py model-16-0.0-2000.json` in proof env and `python torch_audit.py 16 0.0` in torch env.

Set OPENBLAS_NUM_THREADS=1. Training logs, all model files, exact candidate and replay results, rejected proof, proof logs, manifest and source scripts archived. No active compute.
