# Native mean-offset calibration: real partial recovery, strict gate FAIL

Authenticated released Kohli 28.52M model, original frozen FP32 local MPS; no training, no cluster, no further experiments. Fresh24 families (144 exact full queries disjoint from original train and all previous native/multistage panels). Native competence144/144. Full 16 loops, original 50-token padding, original causal context and all non-prefix hidden states unchanged. Same-age causal donor positive validates the assay: equivalent96/96, changed92/96, both suffixes46/48. Direct input restart positive96/96 changed and48/48 dual suffixes. Every no-op exact logits parity, entire native causal prefix block invariant to changed suffix (max0). Therefore this is a **qualified negative on the strict advancement gate**, not unqualified native transfer.

Training-only fit: 96 fixed original 8-relation train rows, no labels used, no fit/test query overlap. Per native prefix slot fit `delta_j=mean(h2[j]-h8[j])`, fixed recipient train norm; offset saved prior to heldout forward. Offset norms [1484.40,1405.96,1351.36,1286.04,1188.89]. Split-half fit cosine [0.9999965,0.9999872,0.9999071,0.9998738,0.9997029], showing highly reproducible direction on this train distribution; this is still not gauge invariance. Match fixed/random displacement per slot. Intervene only once after native loop2, replacing aligned actual causal prefix with age8 donor, unchanged recipient input and suffix/PAD states. Distinguish across-example role/age centroid offset from within-token scalar feature centering.

| Arm | Equivalent semantic donor /96 | Changed-semantic donor counterfactual /96 | Both changed suffixes /48 |
|---|---:|---:|---:|
| Native same-age donor | 96 | 92 | 46 |
| Direct input donor positive | — | 96 | 48 |
| Raw reverse age8→2 | 3 | 1 | 0 |
| **Fixed role/age centroid shift** | **66** | **67** | **32** |
| Centroid shift + fixed train norm | 63 | 56 | 26 |
| Norm only | 5 | 0 | 0 |
| Matched random shift | 1 | 1 | 0 |
| Matched random shift + norm | 0 | 0 | 0 |
| Wrong-sign shift | 2 | 1 | 0 |
| Per-token feature centering | 3 | 1 | 0 |
| Feature centering + fixed norm | 5 | 0 | 0 |

Real causal native recovery, not just external embedding interface alignment: changing donor semantics now selects appropriate recipient suffix outcomes in 67/96 vs1/96 raw and random, both suffixes32/48 vs0. For equal semantics it restores66/96 vs3/96 raw. Norm matching makes correction worse, and within-feature centering has no benefit, unlike role/age mean translation. However locked target required ≥95% equivalent preservation, ≥20pp changed and dual gain over controls, AND within5pp of strong same-age/direct restart. Fixed shift meets gain criterion (+68.75pp changed and+66.67pp dual) but fails retention (68.75%) and gap-to-positive (−30.2pp changed,−33.3pp dual). Norm arm also fails. **Strict gate FAIL**. This is evidence of a large, causally important age-specific common component, not an exact nuisance/gauge direction nor sufficient compensation; no unification or new training method follows solely from this.

Raw first family row0 target54, donor counterfactual99. Native/no-op sequence `[166,38,90,54,...54]`; raw reverse donor `[166,38,143,121,48,199,199,162,...162]`; fixed training centroid correction `[166,38,16,83,99,...99]`; same-age donor `[166,38,198,99,...99]`. Shift yields a valid changed-semantic native answer, not merely reconstructing recipient original. Conversely 30/96 equivalent paths and29/96 changed paths still fail after shift. All actual trajectories preserved to support alternative mechanisms.

Total173.7367s local MPS,10,752,000 padded token-layer operations across fit/qualification/controls, per arm native 3200 token-layer operations per path, no claim of compute savings over restart. No GPU cluster use and no parameter updates. `summary.json` reconstructed by offline `analyze.py`. Full original raw and fit vector in `result.json`. Model provenance and source hashes authenticated (see PLAN, SHA256SUMS; no new weights). No extra experiment beyond requested A.
