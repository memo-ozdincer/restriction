# Native stability: semantic transport exists; completed-answer state is sticky

All frozen FP32 local Apple MPS, published Kohli 28,519,680-parameter checkpoint. Authenticated checkpoint/train/vocab/upstream source; author native 50-token padded prompt, final PAD-position output, 4 shared GPT2 blocks per recurrence, no input reinjection. No GPU cluster, no training. Registered fresh native bank of 24 families each 4+4 and 8+8 relations, 3 prefix histories (A/B equal midpoint, C different), 2 distinct suffixes; all full queries unseen in original train or prior external panel. Native official gate 49/50, 4+4 142/144 (qualified), 8+8 126/144 (not qualified; no causal patches). Original native probe 299.35s local MPS, 12,291,200 token-layer operations excluding readout head. Exact no-op parity, causal prefix positions invariant (max absolute 0).

## Native answer-register intervention

| Arm | Loop2 factual /144 | Loop8 factual /144 | Loop2 donor counterfactual /94 originally correct A/C | Loop8 donor counterfactual /94 |
|---|---:|---:|---:|---:|
| No-op | 142 | 142 | 0 | 0 |
| Same midpoint + same suffix | 142 | 142 | 0 | 0 |
| Norm-matched same | 142 | 142 | 0 | 0 |
| Different midpoint + same suffix | 142 | 0 | 0 | 92 |
| Norm-matched different | 142 | 0 | 0 | 92 |
| Same history + changed suffix donor | 142 | 0 | 0 | 94 |
| Random same displacement | 142 | 141 | 0 | 0 |
| Random different displacement | 142 | 140 | 0 | 0 |
| Standalone prefix, same midpoint (raw) | 69 | 3 | 0 | 1 |
| Standalone prefix, differing midpoint (raw) | 78 | 2 | 0 | 2 |

The PAD vector is not a causal prefix marker: it sees all prompt tokens and is masked as a key, so it can retain answer content or reread earlier context without supplying information to those earlier positions. At loop2, changing it to another native state is corrected by native context. At loop8, changing it to another completed answer is **not** corrected; native model retains the donor answer despite the untouched original context. It also resists comparable random perturbations. Same-semantic swaps remain almost perfect (92/94 previously correct vs 94/94 no-op), disproving the registered selective-stability deficiency gate. No training.

Stronger raw witness: late standalone-prefix native PAD vector inserted into native full-query PAD predicts the **exact donor midpoint at final loop16 on all 144/144 rows in both same and differing midpoint donor arms**. Both suffixes yield the same donor midpoint on all72 histories even though desired suffix results differ. Norm-matching destroys some exact retained donor midpoints (125/144 same, 121/144 differing), not improves continuation. Early standalone prefix state insertion produces exact donor midpoint 65/144 same, 59/144 differing. This is compatible with completed-answer commitment, not a generic lack of semantic information or claim of manifold misalignment. Example first family, recipient full target152, donor full target156, changed suffix target75, prefix midpoint83: native loop1..16 predictions [191,16,15,152,152,...]; early different donor patch [191,198,164,152,152,...] recovers. Late full donor patch keeps 152 through loop7 then 156 through loop16; late cross-suffix donor keeps75; late standalone prefix keeps83. All masks and actual full recipient context unchanged.

Genuine wrong standalone 8-loop prefix answer with both native suffix outcomes right: only one history in qualified short panel (71/72 prefix correct). Thus no L0c comparative projection gate; zero eligible long because all prefix predictions right, native long unqualified. No superposition claim.

## Whole native causal prefix block, early loop2

Motivated by early PAD invariance, registered follow-up replacing all 5 actual causal prefix-token states (initial entity +4 relations) from same-age native donor, not PAD. The entire prefix block is bit-identical across the two suffix variants; input-replacement positive control and no-op exact parity. Other suffix and PAD states unaltered. Local MPS 129.82s, 4,147,200 token-layer operations.

| Arm | Original-correct same-semantic A/B factual /94 | Original-correct differing-semantic A/C donor counterfactual /94 | Both differing-semantic donor suffixes exact /48 |
|---|---:|---:|---:|
| No-op | 94 | 0 | 0 |
| Same-semantic donor | 93 | 0 | 0 |
| Same-semantic norm matched | 92 | 0 | 0 |
| Different-semantic donor | 0* | 90 | 46 |
| Different-semantic norm matched | 0* | 90 | 46 |
| Random same displacement | 78 | 0 | 0 |
| Random different displacement | 77 | 0 | 0 |

\* Different-semantic arm changes A/B's answer semantics too; factual accuracy is not expected there. The core causal transport result is robust: exact donor-conditioned outcomes on 90/94 and 46/48 paired suffixes, under changed prefix state in native full context, while same-semantic transplant is better than matched random. This is evidence of functional native causal state usability, not proof of a compressed state abstraction (entire block retains original token history and can recompute). Together with PAD findings, the representation-specific computational role/commitment is more informative than a blanket contraction or alignment prescription. **Causal gate PASS; selective-stability deficiency FAIL.** No training.

## Reopen an already committed answer by rewinding its own state — emphatic negative

After the early prefix causal transport gate passed, one final prospectively registered conditional intervention changed the same prefix block **late at loop8** and optionally reset only the recipient PAD to its own saved loop2 state. No donor answer or gold state was injected into PAD and no suffix states changed. Every arm completed the same 16 loops. Exact prefix invariance, no-op and input replacement parity held. 169.86s local MPS, 5,529,600 token-layer operations.

| Arm | All factual /144 | Differing-state originally-correct donor /94 | Both donor suffixes /48 |
|---|---:|---:|---:|
| No-op | 142 | 0 | 0 |
| Same late prefix block | 142 | 0 | 0 |
| Different late prefix block | 142 | 0 | 0 |
| Own PAD rewind only | 0 | 0 | 0 |
| Matched random PAD displacement only | 139 | 0 | 0 |
| Same late prefix + own rewind | 0 | 0 | 0 |
| Different late prefix + own rewind | 0 | 0 | 0 |
| Different late prefix + norm-matched own rewind | 0 | 0 | 0 |
| Different late prefix + matched random reset | 139 | 0 | 0 |
| Different late prefix + matched random norm-control | 141 | 0 | 0 |
| Donor prefix input-ID positive (age0) | 0* | 92 | 47 |

\* Original target not expected in changed-semantic input control.

There is a real temporal commitment effect: unlike an early prefix swap, a late prefix swap has exactly no effect on final answers. But simple own-state rewind is **worse than doing nothing**: every factual answer disappears even without changing the prefix, and zero donor-conditioned answers emerge. Norm matching does not help. Same magnitude random displacement preserves 139/144 factual, so rewind is direction/age-specific disruption, not generic amplitude. Raw first family: target152; late prefix change stays152; rewind-only sequence after loop8 is `[16,16,175,197,98,98,98,98,98]`, changed-prefix + rewind `[16,97,175,197,98,98,98,98,98]`, both stabilize wrong entity98; random reset keeps152. Recipient suffix states may already encode prior conclusions, and resetting just the final PAD breaks a role/age-aligned computation. This does not prove whether a properly designed distributed reopening could work; no such intervention was launched, and adding more reset locations post hoc would violate the registered gate.

**Reopening gate FAIL; stop.** Selective-stability deficiency FAIL (native prefix state already robust to equivalent histories); causal prefix transport PASS; late answer-state commitment witnessed; new method not established. No training, no GPU cluster, no further experiment. The strongest finding is the separation of native role and iteration age: early causal prefix is reusable, late completed answer is internally persistent under valid state transplantation and insensitive to changed premises, and early-state rewind cannot itself reopen the late computation.

Prior art caveat: homomorphism regularization (An & Du, arXiv:2601.18858), consistency regularization, and semantic equivalence/distinction/stability losses (Polyformer working paper) already cover generic selective invariance ideas. Prior DiscoLoop directly precedents mixed discrete/continuous interfaces. Here the new empirical question is whether *native role-specific* state reopening works on the authenticated frozen model, not novelty of generic contrastive losses.
