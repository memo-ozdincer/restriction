# JIT routing theorem refinement — research only
2026-12-05 | Parent proof 437600af. No manuscript edits.

## Complete theorem now human-checkable

The [full classification](../quantum_jit_characterization_20261205/CLASSIFICATION.md) remains unchanged: connected universal fixed-order unit-SWAP JIT iff complement components are cliques or C5, or G=P4. The three formerly computer-assisted obstruction lemmas now have elementary [human proofs](human_proof/PROOF.md). A one-swap correction must touch a vertex of every known adjacency mismatch, reducing the cases to a small hand-checkable table. [Positive P4/C5 base cases](human_proof/BASE_CASES.md) are two 12-row orbit tables; the same note proves all longer path/cycle exclusions using a circular-distance potential, with explicit arithmetic for C6/C7. No large search or executable enumeration is needed anywhere in the proof. Prior graph-census corroboration unaltered.

## Exact Lean verification

[Certificate](lean_certificate/LocalRepair.lean) independently reproduces 2 paw,2 P4,6 claw repair patterns via `by decide`; all three equalities and generic propagation conflict proof have no axioms. Lean4.9.0-rc1, cluster job3027444 (1m45), exit0. [Result/scope](lean_certificate/RESULTS.md). The arbitrary-size structural theorem is not fully formalized in Lean.

## Multi-pentagon boundary and prior art

| Hardware join | Radius-two layouts | Violated target-edge cases | Failures |
|---|---:|---:|---:|
|C5∨C5 (10)|641|3,290|0|
|3 pentagons (15)|3,986|24,735|0|
|4 pentagons (20)|14,056|94,380|0|

Separate arbitrary-layout orbit audit: 8,381 exact descending states,68,198 violated-edge queries, zero failures; proof audit includes full automorphism group permitting exchanges of equal blocks, including cross-block interactions. [Results](multi_join/RESULTS.md). [Prior art](multi_join/LITERATURE.md) identifies important antecedent De Meijer/Gijswijt/Sotirov arXiv:2401.08262: Cayley automorphism quotient for exact NNCP is established. Lazy synthesis and lazy SWAP insertion precede our terminology. No identical structural iff theorem found under targeted synonyms; priority not proven.

## Line ratio

See [line ratio report](line_ratio/RESULTS.md): nonmonotone-triple potential sharpens prior quadratic competitive bound to **2(n−2)** for arbitrary ordered streams. Exact moving-reference Bellman game certifies factor3 through n9; factor2 fails for the stronger adaptive game but this is not an offline counterexample. Disjoint ordered factor2 lower construction remains strongest verified general lower bound; no fixed-stream >2 established. Simple additive potential census fails by n6 ([report](potential_search/RESULTS.md)). No proof that factor3 is universal.

Existential JIT vs arbitrary greedy tie-breaking remains separate: latter universally optimal only on complete graphs. No submission or manuscript changes.
