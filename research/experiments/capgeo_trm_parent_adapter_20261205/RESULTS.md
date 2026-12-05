# Learned parent-state transport fails against decoded and cold controls

Hypothesis: frozen aligned z helps over shuffled z under full y reset; a learned edit-conditioned transport might preserve useful puzzle-specific computational state across unique children. We trained matched 656,770-parameter state adapters on 356 nonisomorphic sibling families (712 unique child targets) from official train.csv; validation 103 families from disjoint train rows, fixed test87 families from generated public-root mutation bank. Independent exact uniqueness for each generated child; no normalized digit-token pattern overlaps among train/validation/test including parent boards and child boards. Final child labels only, 400 updates ×16 children per arm, actual frozen 5.03M TRM. True latent, decoded-only, and cold-source adapters share all architecture, optimizer, initialization and schedule. No test-driven checkpoint selection or tuning. One native supervision tick differentiated end-to-end through all42 recurrent block applications per child; no base weights receive gradients.

| Method | Test solved both /87 | Solve-all ≤8 total ticks | ≤12 total ticks | Median solved-family total ticks | Raw child exact at first step /174 |
|---|---:|---:|---:|---:|---:|
| Native independent cold |74|60|66|4|39|
| Native decoded parent + cold unresolved |74|51|63|6|39|
| True latent learned parent |69|45|56|7|33|
| True learned, shuffled z |69|44|54|8|29|
| True learned, both y,z shuffled |69|46|56|7|5|
| Decoded-only learned parent |71|56|61|6|56|
| Cold-trained adapter, same parent autoaccept |71|49|65|6|49|
| Cold-trained adapter, independent zero parent cost |71|58|65|4|49|

Every parent-aware family charges parent2 model supervision ticks once and both child first-hit costs. Already valid decoded parent output is accepted free by same exact verifier across all parent-aware arms. Model-side adapter overhead (two dense maps, input normalization and gates) is additional uncharged compute; use actual wall/FLOP estimates before any performance claim. Even without charging that overhead, true latent transport loses. Accuracy first step true33 vs shuffled both5 confirms causal contribution of aligned source to the adapter, but not retained-state benefit at total family budget or final coverage. Shuffling z alone gives29, similar. Direct skip gates for true state shrink almost to zero at update400 (mean y .00128,z .000735), so transporter primarily learns a source-conditioned reconstructed start rather than carrying source. Decoded-only gate means .00657/.04302. Qualitative gate observation not proof of reason for failure.

Validation103 families: true86 solved, median8, B8=45; decoded91, median6,B8=60; cold-independent92, median5,B8=72. Thus the practical gate fails on both validation and test and decoded-only has stronger early results. This specific adapter is closed; no post-hoc wider network/tuning. Do not infer all latent composition impossible; aligned z causal usefulness in frozen reset-y assay remains evidence, but no practical shared-state advantage established here.

Data provenance: public source pinned [sapientinc/sudoku-extreme](https://huggingface.co/datasets/sapientinc/sudoku-extreme/tree/58942f96baeb572ca3127e2a9e9c70f330783d6b); exact HTTP range SHA and source rows, generation source/hashes, independent C++ and Python uniqueness checks, split roots and pairs included. Raw grid and Q traces compressed losslessly, original output SHA verified; analyze.py regenerates costs. H100 def-zhijing job1488949 COMPLETE 75s, model62.18s. Adapter .pt files remain in remote /scratch/memoozd/rrl/capgeo-trm-parent-adapter-20261205/adapter_weights/{true,decoded,cold}.pt with SHA256 in outputs.sha256 (not committed); experiment does not alter original TRM. Training work and each diagnostic actual tick count saved.
