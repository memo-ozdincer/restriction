# W2b frozen recovery — no distinctive noise advantage

**NO_ADVANCE on the registered robustness criterion; all shared-competence checks qualify.** The released Deep Thinking progressive width400 model and both archived 48-update continuations solve all 32 new disjoint official 512-bit rows exactly at the fixed tick237 boundary. The earlier speed advantage remains a genuine empirical observation, but **already competent clean progressive computation is itself extremely robust** to these random-direction perturbations. This directly blocks the proposed claim that noise must create a qualitatively different settled basin in this model family.

## All 32 common-correct roots, exact persistent from ticks16 through64

| Perturbation of boundary state | Released progressive | Clean continuation | Noise continuation |
|---|---:|---:|---:|
| 0 | 32 | 32 | 32 |
| Relative state L2 .05 | 32 | 32 | 32 |
| Relative state L2 .2 | 32 | 32 | 32 |
| Relative state L2 .5 | 32 | 32 | 32 |
| Relative state L2 1.0 | 32 | 32 | 32 |
| Relative state L2 2.0 | 32 | 32 | 31 |
| Absolute RMS .025 | 32 | 32 | 32 |
| Absolute RMS .05 | 32 | 32 | 32 |

Not merely an eventual-accuracy tie: at relative .05–.5 and absolute RMS .025, all models have 32/32 exact at the direct perturbed readout (tick0) and **all 65 measured ticks**. At relative 1.0 and absolute RMS .05, frozen and clean remain exact throughout, while noise transiently loses one root at ticks7–8 (relative) and tick8 (absolute), then recovers. The relative 2× stress is more discriminating, but not in favor of noise:

| Recovery tick at 2× relative state norm | Released | Clean | Noise |
|---|---:|---:|---:|
| Immediate readout, 0 | 32 | 32 | 32 |
| 1 | 28 | 32 | 32 |
| 4 | 28 | 32 | 24 |
| 16 | 32 | 32 | 32 |
| 64 | 32 | 32 | 32 |
| Exact at every tick16–64 | 32 | 32 | 31 |

The raw full curves confirm clean has all 32 correct at every one of the 65 ticks even at relative 2.0; frozen minimum21/32 across 11 affected ticks, noisy minimum22/32 across 14 affected ticks. The perturbed states are re-read by the native input-recall architecture. This is random-direction recovery, **not worst-case robustness or a formal invariant certificate**. The earlier noise-continuation speed gain cannot be identified with improved post-settlement robustness from this experiment. Mean activation RMS differs (released .0863, clean .0541, noisy .0515), so the two absolute RMS controls are essential; both are tied.

**Decision:** preserve noise-as-inference-speed lead, remove unsupported wording that noise uniquely creates recoverable invariants. If other domains reveal a stronger mechanism, a targeted adversarial or spatially localized fault experiment could discriminate more sharply. Do not expand perturb magnitudes or choose a new boundary posthoc on this bank just to force an advantage.

## Provenance and audit

Actual published and both continuation weights hash-verified against the source archive, same vendor architecture. Fresh official data IDs sampled disjoint from the earlier used 32 rows; all official labels independently checked via cumulative XOR. All 32 shared eligible, exact paired bank identity and identical random-direction hashes. Measured per-example perturb norms equal nominal relative/absolute targets within 1e-5. All outputs hash-verified, summary rederived locally from raw per-case 65-tick error vectors and margins at 0/1/4/16/64. No model weights or states modified.

CPU job 3014455, def-zhijing compute, 192 allocated CPUs, node tri0057, completed 70s =3.733 allocated CPU-hours, no GPU. Three parallel arm workers (wall 33.51s,56.40s,44.79s). Per model: 12,271,616 recurrent node-ticks + 8,536,064 head node-ticks. First 12min submission rejected before allocation (site min15m); no wasted compute. Source and exact run/summary/checksum/log files retained. Identical pre-boundary trajectory recomputed separately for each model; no selected hidden-state initialization.

Paper2 W2b; no frontier-track expansion.
