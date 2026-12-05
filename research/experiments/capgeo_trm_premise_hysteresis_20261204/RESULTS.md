# Real Sudoku-Extreme recursive constraint revision: broad native hysteresis, partial activation-gain rescue

**Strong direct phenomenon, not yet a better solver.** 128 official public hard Sudoku puzzles from authenticated prior benchmark, released 5,029,378-parameter TRM jgalego checkpoint. Each original independently certified unique by exact solver; edited clue grid formed by digit-label transposition minimizing number of affected clues (median2, range1–6), hence same uniqueness and different solution. Native cold original109/128 (reproduces archived baseline), edited112/128. Same-answer controls add one logically implied clue from the unique exact solution before model inference; this is an oracle-constructed diagnostic input, not supplied hidden answer. Native model does not receive original solution or external repair.

Stock forward and explicit native recursive update / readout bit-equal for all batches. Original input explicitly enters every z update through native embedding; switched edited x persists throughout all warm arms except specified initial gain pulse. Qualification age8 or16: original complete grid exact at switch and stable through matched no-op horizon; edited cold exact by16. Every old-input no-op output exactly matches archived same-trajectory predictions. No weight changes, no training.

| Post-edit intervention | Age8 exact /94 | Age16 exact /105 | Age16 median tick of persistent correctness |
|---|---:|---:|---:|
| Cold edited |94|105|2|
| Warm, retain both y/z |**0**|**0**|>16|
| Reset z, retain y |0|0|>16|
| Reset y, retain z (deterministic GAR-like control) |41|49|>16|
| 2× edited embedding delta first2 supervision ticks |3|4|>16|
| 4× edited embedding delta first2 supervision ticks |**70**|**73**|6|
| Opposite delta first2 ticks |0|0|>16|
| Old recall, unchanged latent |0|0|>16|
| Same-answer added clue (different input) |94|105|1|
| Same-answer added clue, 2× gain |94|105|1|

Every one of16 warm post-edit steps fails on every qualified changed case at both ages, not only final. Both same-answer arms remain exact on all qualified examples at every tick. Overdrive4 can recover while internal state remains otherwise intact (age16 76/105 ever exact, 73 persistent final; age8 71 ever,70 final); modest gain and wrong direction are far weaker. Input amplitudes outside the training distribution during the pulse; inference then returns to exactly native changed puzzle embedding. One supervision tick = 3 recursions × 7 two-layer network calls. All arms counted; no claim of cheaper total inference, because cold restart clearly wins on this benchmark. 2× gain on unchanged semantics is tested; 4× same-answer safety not yet measured. Two ages reuse roots and are not independent trials. 

**Mechanistic distinction:** Native persistent input recall is not sufficient to guarantee revision on a competent recursive solver. Answer-state commitment is stronger than latent z alone (resetting z has zero benefit while resetting y partially rescues), consistent with GAR's answer-state focus but distinct changed-input task. Causal gain transiently reopens many cases that native recall cannot revise, without a fitted transformation or weight update. The finite observations do not prove mathematically absorbing states or novelty of basin perturbations. Edits are isomorphic digit permutations: external symbolic relabeling of old solved grid would solve instantly. The aim is here solely native internal revision, not competing with classical Sudoku or asserting general non-isomorphic constraint-change solvability. Next substantive question is whether same phenomenon/gain transfers to genuinely non-isomorphic single-premise edits; test with exact solver independently generating valid edited inputs, no selection based on neural outcomes.

Job1488889 H100, def-zhijing,57s allocation, exact source/model/raw hashes. Raw JSON compressed losslessly and uncompressed SHA retained; `python3 analyze.py` regenerates summary from either raw or gzipped JSON. No model weights committed (prior remote checkpoint path recorded). Full grids and verifier outcomes/latent RMS and matched-cold distance per step retained. No more post-hoc gain tuning.
