# Lean-kernel checked finite local repair certificate

**PASS.** All three survivor-list equalities are proved by kernel reduction (`by decide`, no `native_decide`, no `sorry`). A generic edge-orbit propagation and conflict lemma is also proved.

| Theorem | Exact result | Lean print axioms |
|---|---|---|
| paw_exact | exactly 2 repair patterns | none |
| p4_exact | exactly 2 repair patterns | none |
| claw_exact | exactly 6 repair patterns | none |
| propagated_conflict | edge/nonedge collision under repeated automorphism impossible for arbitrary symmetric Boolean adjacency | none |

The Lean program independently constructs candidate supports n4..7, first swaps that must resolve the operands, optional second swaps, positive/negative edge orbit sets, and forbidden triangle/C5 predicates. The 21-iteration bound covers every unordered-pair orbit on ≤7 vertices. It asserts the exact lists (including permutation, first and second swaps), not merely their lengths. `iter_eval` proves any finite repeated image preserves adjacency assuming the automorphism; `propagated_conflict` proves contradiction. The arbitrary graph reduction, support normalization, checker completeness argument and subsequent graph-theoretic deductions remain human proofs: this is **not** a full Lean formalization of the structural theorem. The new human proof avoids reliance on the enumeration entirely and Lean is an independent corroborating certificate.

## Execution and scope

Pinned Lean4 v4.9.0-rc1 (commit be6c4894e0a6), existing toolchain unchanged; no Mathlib, no imported project verifier modification. Initial local preflight lacked Lean; remote direct toolchain found. Initial syntax check used newer List.flatMap unavailable in 4.9; replaced with List.bind. Subsequent login compile stopped after 27s when it became heavy, and unchanged source was submitted to Trillium CPU job3027444 (def-zhijing). Completed elapsed1m45, Lean process1m39.43, peak RSS 5,091,092 KiB, exit0; all four printed axiom lists empty. `scheduler-3027444.txt` includes source digest, exact version and measurements. Reproduce with `lean LocalRepair.lean` using pinned toolchain or `verify.sbatch`. No GPU, no live job.
