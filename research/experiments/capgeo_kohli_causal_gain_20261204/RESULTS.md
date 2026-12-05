# Causal changed-context gain does not unlock Kohli PAD commitment
Motivated by successful DT transient input-delta gain, this registered experiment amplifies specifically the difference between native PAD updates driven by changed vs original context. Frozen original model. Each PAD transition is computed twice under identical current PAD state, donor age-matched context vs original, and combined as u_old + lambda*(u_new-u_old). For first8 post-edit loops at age8 use lambda=2 or4, then exactly native changed-context transition for8 more loops. Two fixed 144-row panels, both original and previously fresh common-mode banks, all rows. Exact stock final-logit and same-context no-op checks met (tolerance1e-3).

| Arm | Donor exact original qualified /88 | Donor exact second qualified /92 | Old factual exact among all180 qualified |
|---|---:|---:|---:|
| lambda1 |0|0|180|
| lambda2 overdrive |0|0|180|
| lambda4 overdrive |0|0|180|
| Opposite initial gain |0|0|180|
| Incremental displacement-matched random (2×) |0|0|180|
| Incremental displacement-matched random (4×) |0|0|180|
| Same-meaning donor (2×) |0|0|180|
| No-op |0|0|180|

Strict qualification: original factual correct at age8 and24, donor native final24 correct, changed-semantic original groups A/C. All correction arms fail to produce any donor output, while preserving original output throughout final horizon. Selected DT rescue does not carry to this Kohli experiment; the changed-evidence update alone at modest gains is insufficient. No proof that stronger or different gain cannot work, no further tuning. Plan mentioned early age2 λ1 control, not separately rerun here (authenticated prior same-age early single donor test already yielded90/94); this is an explicit omitted diagnostic, no bearing on primary late gate. Compute: 285.49s local MPS, 17,510,400 total token-layer applications including original stock parity. Work is expensive assisted context replacement; no efficiency claim. All raw outputs/work and source hashes preserved.
