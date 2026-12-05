# Paper 2 — prior work, controls and positioning

Read the [independent source audit](SOURCE_AUDIT.md) for primary-source metadata, qualifications and exact mathematical audit. This thematic index consolidates that existing research, not a fresh exhaustive literature search or novelty clearance.

| Established research | Closest primary sources | What they already establish / our narrower question |
|---|---|---|
| Stable recurrent automata | [Omlin & Giles 1996](https://doi.org/10.1162/neco.1996.8.4.675), [Jim, Giles & Horne 1996](https://doi.org/10.1109/72.548170), [Oliva & Lago-Fernández](https://arxiv.org/abs/2006.10828) | Stable encodings, noise and extended finite-state generalization are longstanding. P2-01/04/08 check actual learned continuous weights, not analytically designed stable automata; noise is not itself novelty. |
| Recurrent invariant inference | [Jacoby, Barrett & Katz 2020](https://arxiv.org/abs/2004.02462), [Weiss et al. 2018](https://proceedings.mlr.press/v80/weiss18a.html), [parameterized regular invariants](https://arxiv.org/abs/1709.07139) | Invariant inference, automata extraction and parameterized proof are established. Our test is direct local native execution over unbounded computational structures, exact history-sensitive proof obligations, automation and coverage. |
| Recursive neural execution | [Cai, Shin & Song 2017](https://arxiv.org/abs/1704.06611), [Rodionov & Prokhorenkova 2025](https://proceedings.mlr.press/v267/rodionov25a.html) | Recursion and discrete transition supervision already enable formal guarantees. Distinguish direct frozen continuous terminal-trained weights without assuming discrete extraction or supervised internal transitions. |
| Empirical recurrent extrapolation | [Bansal et al. 2022](https://arxiv.org/abs/2202.05826), [Van Rossem & Saxe 2025](https://proceedings.mlr.press/v267/van-rossem25a.html) | Progressive/recall and streaming automaton emergence predate us. P2-19 reproduces a strong progressive advantage, P2-09/10 provide direct persistence and native lower-bound proof on the studied architecture. |
| Exact neural computation and Transformers | [Ito et al. 2026](https://arxiv.org/abs/2608.31067), [Papazov, D'Angelo & Flammarion 2026](https://arxiv.org/abs/2611.21486) | As recorded in the source audit, structured Transformer computations and extracted learned discrete transducers already have unbounded correctness/equivalence results including arithmetic. P2-11/12 use continuous softmax/LN frozen weights on restricted families. Do not claim first trained Transformer proof or first arbitrary-length learned arithmetic. |
| Spatial local computation and limits | [learned graph cellular automata](https://papers.nips.cc/paper_files/paper/2021/hash/af87f7cdcda223c41c3f3ef05a3aaeea-Abstract.html), [bounded attention limitations](https://doi.org/10.1162/tacl_a_00306), [Toom stability exposition](https://arxiv.org/abs/2105.05968) | Locality, propagation, and limitations must be compared directly when expanding to interpreters, global attention and fault resilience. These are promising starting points, not claims of novelty clearance. |

## What we should not claim as original

Reachability versus invariance; multi-step versus one-step contraction; existence of wrong attractors; coordinate-sensitive norm bounds; inductive proof over arbitrary lengths; history-dependent abstraction; robustness from hidden-state noise; or automata extraction alone. All have broader established precedents. The meaningful claims are concrete scoped proofs and separations on frozen learned implementations, their method-agnostic combination, and future automatic discovery of useful abstractions if demonstrated.

## Strong internal comparison matrix

| Question | Already important comparison | Still missing |
|---|---|---|
| Is hidden noise unique? | P2-18 CE noise gains; P2-19 progressive beats noise; clean released recovery | No reason to defend noise as sole mechanism. |
| Is simple stability enough? | P2-04 wrong invariant regions, P2-18 stable wrong dataflow, P2-13 permanent failure | Distinguish performance/persistence, not blanket global contraction claim. |
| Is history needed? | P2-07 precise 13-mode impossibility vs 37-mode success, P2-08 semantically equivalent edit | Broader classes: weighted, polyhedral, zonotope, relational, automated phase choices. |
| Is large one-step norm fatal? | P2-09 12-step return; P2-10 weighted norm; P2-11 periodic return | Compare quadratic/weighted metrics rather than claim no contraction metric exists. |
| Do proofs help execution? | P2-14 dense vs depth vs certified freeze; classical faster | Verified end-to-end machine and real task advantage. |
| Is decoded correctness enough? | P2-16 raw vs soft/hard external transfer, native query/value split | Native same-age, site and suffix controls and exact reuse obligations. |

The original reviewer was right to demand a unified method, independent artifacts, alternative verification controls and broader native coverage. See [agenda](RESEARCH_AGENDA.md) for responses, and [findings](FINDINGS.md) for what is actually established. Future literature audits should be targeted to the specific new result, examine primary methods and theorem assumptions, and distinguish verified historical metadata from a new priority assertion.
