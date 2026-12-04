# W2 window theorem — learned Deep Thinking, width-independent conditional persistence

Actual archived progressive-trained width64 recall architecture (80,448 parameters, unchanged checkpoint). Two different conditional/native-local statements are proved, but **arbitrary-width native full execution is NOT proved**.

## Theorem 1: uniform solved-state persistence

For the all-zero input of any integer length L>=161, construct an exact dyadic center c_L by concatenating the first 64 and last 64 sites of the refined width512 state with copies of its homogeneous interior site 256. Let the native recall recurrence start anywhere in the infinity ball of radius r=1e-8 about c_L. At each recurrence tick allow arbitrary independent coordinatewise additive perturbations of magnitude <=1e-10 after the recurrence. All head logits have correct strict sign forever from that start (including intermediate ticks). The 12-step recurrence returns to the starting ball, with certified outer envelope R=1.6e-7.

| Quantity | Verified bound |
|---|---:|
| Nominal one-step residual | <=6.876e-16 |
| Nominal derivative 1-step infinity norm | <=9.936285 |
| Nominal derivative 12-step power infinity norm | <=0.428362643 |
| Worst intermediate deviation | <=9.946285e-8 |
| 12-step return deviation | <=7.532907e-9 |
| Strict nonambiguous mask margin across envelope | >=8.642713e-7 |
| Correct head margin across envelope | >=5.2354438 |

Initial checker returned a valid smaller r=1e-12, epsilon=0 certificate; the prespecified full radius grid strengthened it without changing the model or center. These are real-arithmetic guarantees with sparse checker rounding bounds conditional on ordinary binary64 multiply/add/fma semantics (not a guarantee for arbitrary nonstandard sparse implementations or original FP32 inference).

**Why it applies to arbitrary lengths:** the recurrence block has five radius-one convolutions, so radius5. Head has radius3. The center tile is the same exact left/right boundary bands (64 sites each) with any number of identical bulk positions. All center, preactivation-mask, and head checks depend on at most 64+5+3=72 boundary sites. Every nominal activation mask (including ambiguous set) is bulk-identical beyond boundary depth16; allow depth20. Consequently each row of A_L^k, k<=12, depends on at most 5k=60 sites to either side and on the corresponding local mask cone. For L>=161, any affected left/right-boundary row context and any homogeneous interior row context is represented on length161, with the same row coefficients up to translation and zero-padding. The nominal derivative power infinity norm, center residual, mask-sensitivity bounds and head-margin bounds established there transfer to every such L. This is exact structural locality, not extrapolation from sampled lengths.

**Return proof:** use exact binary32 weight dyadics and exact Python integer center convolution. Treat the fourth-convolution near-zero ReLU units as ambiguous (nominal map sets them to zero). For any deviation d within R, verify every nonambiguous activation sign; bound ambiguous contributions by their exact-center envelope and certified output gain. Write native deviation update as A d + e, with ||e||∞ <= u (includes center residual and ambiguity, plus perturbation). Check ||A^t||∞ r + u sum_{j<t}||A^j||∞ <= R for all t<=12 and <=r at t=12. Strict head margin holds throughout, establishing repeated return and indefinite persistence. No assumption of one-step contraction. Sparse nominal matrices carry exact rational induced-norm error bounds, with actual nnz row counts and binary64 gamma_{2n+2} product/add error bounds, conservative subnormal guard, upward rational rounding to 2^-80. Sequential power error is bounded by the telescoping recurrence e_k <= sum_{i=1}^k (||P_{k-i}||∞+e_{k-i})r_i, where P_i are computed powers and r_i bounds the local multiplication residual to exact A. Restricting final zero rows for efficacy is exact; active submatrix powers are bounded by unrestricted power norms. Enclosure uses no spectral-radius inference. Center calculation is exact; no numerical center rounding estimate is needed. Certificate bounds stored as exact rationals.

## Theorem 2: pre-boundary native unresolved state

For native homogeneous zero input on the infinite line (or any finite all-zero site whose entire causal cone stays away from padding), the translation-invariant 64D recurrence obtained by summing each convolution's taps enters the rigorously certified unresolved region by tick256. Thereafter it remains exactly tied in logits for all times under homogeneous exact recurrence with no disturbance. The first head convolution is strictly negative on all coordinates (margin >=0.0070821123); ReLU zeros all hidden head units and subsequent bias-free head layers are exactly zero.

Native bulk projection and 256 ticks are checked using exact dyadic summed weights with arbitrary-precision Python integers on lattice 2^-3299. Error recursion E_{t+1}=5772 E_t+1191 lattice units from E0=1. Entry distance+error <=7.105e-15, below r=1e-12. The local 32-step return proof has outer radius1.6e-11, worst intermediate deviation8.694e-12, return deviation1.8672e-13; all masks and strict negative first-head sign verified. This bulk proof was restricted to translation-invariant states, not independent spatial perturbations. 12-step return failed (power norm2.14); 32-step return succeeded (<=0.169144); failure retained.

For arbitrary finite L, at any tick t>=256 a site at distance >=5t+4 from both boundaries has exactly the infinite-line homogeneous native trajectory in its dependency cone (radius1 projection +5t recurrence +3 head), hence exactly ties in logits. This rules out a width-independent constant-tick strict positive-margin correctness theorem for this input. It is **not a wrong greedy output proof**, since class-zero tie-break is correct for zero input. It is a precise characterization of unresolved native-phase persistence before boundary influence.

## Native-entry barrier for Theorem 1

The all-zero homogeneous input has boundary-triggered computation. At width512, only 342 sites had *strictly correct* head sign at tick128; ties counted unresolved. All 512 eventually have strict margin at256. The wave front (first nonpositive margin) progresses from192 at t80 to348 at t144; best small-period shift match among registered q1..16 and shifted candidates around measured 2.67 speed was q6 shift15, yet max hidden residual0.3507028 across 24 adjacent time pairs on a 41-site window. No exact small-period traveling template was found. This suggests native entry abstraction must handle a varying phase/error envelope, rather than assume a single shift-locked recurrent wave. It is not proof that no other traveling-wave proof can work. No general full native entry theorem, no arbitrary mixed-word theorem, no all-periodic theorem.

The two proven regions are distinct: unresolved native homogeneous bulk (tie), and strictly correct stationary bulk plus exact boundary profile. The still-open obligation is the transition of the native trajectory between these regions for every finite width. This is a concrete mathematical gap rather than an extrapolation benchmark.

## Reproducibility and negatives

Source hash SHA256 53a5cfd5fa95c002e7d2b40b1354bcd42564beb4fb2166cbd3698ae5a1796aa5 (same as prior archived proof). No weights changed. Local CPU; torch2.15.0 /tmp/saunshi-cpu-venv, system scipy1.17.1. Preregistration in respective PLAN files. First broad-rounding checker encountered large denominator serialization and center error 1.057e-7, replaced by exact center/dyadic upper bounds; checker failure recorded in CENTER_PLAN and original script retained. All raw artifacts and source hashes in SHA256SUMS. Duplicate extracted weights and larger probe state arrays can stay local; compact proof and center files are sufficient to replay final checker given archived checkpoint. Main proof scripts certify.py and disturbance.py; bulk proof certify_bulk.py, bulk_entry.py. No remote jobs or GPU.
