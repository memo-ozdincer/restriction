# Historical proof trajectories: terminal failure is not computational failure

2026-12-02, frozen retrospective research only. No model calls, parameter updates, training corpus or inferred reward. See [registered hypotheses](historical_proofs/PLAN.md) and [full exact witnesses](historical_proofs/results.json).

## 1. Actual two-failure composition, independently kernel-checked

The earlier one-edit near-miss audit showed that one wrong choice could separate an accepted and rejected proof. It did **not** show that two independently rejected complete trajectories could hold jointly executable components. We tested that stronger question directly.

From each C0 base, C1 ordinary GRPO, C2 RTU, C3 RRL historical held-out bank, use first64 source draws per theorem (resolved Lean rejects only). Deduplicate exact text after removing completion fence and dedenting. Find complete accepted bodies observed anywhere in the frozen four-arm 128-draw banks for which a top-level tactic boundary divides the exact body into a prefix from one rejected source and suffix from another. Require two top-level lines per side, no identifier substitutions, no generated lines, no proof editing. Discard contradictory duplicate outcomes. Full paths and SHA-256 hashes saved. Exact historical positive label is independent of either rejected source, but selection uses known positive lookup, so this is an existence screen, not an unbiased prevalence estimate.

| Source | Distinct resolved failed bodies | Cross-composable accepted bodies | Not native arm's first64 | Not native arm's 128 | Theorems |
|---|---:|---:|---:|---:|---:|
| C0 | 16,642 | 20 | 15 | 13 | 12 |
| C1 | 12,817 | 9 | 5 | 4 | 8 |
| C2 RTU | 15,569 | 16 | 9 | 6 | 11 |
| C3 RRL | 15,073 | 17 | 14 | 10 | 9 |

62 arm/body witnesses total; note all roots already had a native success among their arm's 128 draws, and bodies may occur in multiple arms. C3 vs C2 counts are not a causal comparison (different training treatments; finite draws and distinct numbers of failed bodies). Every candidate is historical evaluation, not training material.

For a deterministic distinct-theorem panel of 12 cases, replayed both original failures, their crossed accepted proof and reciprocal combination in local Lean 4.9.0-rc1, pre-existing Mathlib subset, with closed theorem and `#print axioms` audit. All 12 matrices were exactly

```
                suffix A    suffix B
prefix A           0           1
prefix B           0           0
```

No timeouts. 48 individual kernel invocations. Standard subset header is not identical to original full Mathlib header, so these replays support but do not replace historical original verifier outcomes. All accepted crosses depend only on allowed Lean axioms. [Complete matrix results](historical_proofs/local_results.json); checker messages and exact scripts in `local_checks/`.

### Case A — witness selection is separable from downstream mathematical execution

C0 `amc12b_2020_p6`, source indices 48 and 0, original theorem:

```lean
theorem amc12b_2020_p6 (n : ℕ) (h₀ : 9 ≤ n) :
    ∃ x : ℕ, (x : ℝ) ^ 2 = ((n + 2)! - (n + 1)!) / n ! := by
```

Actual rejected A:

```lean
use (n + 1)
norm_num
ring_nf
norm_num [Nat.factorial]
ring_nf
norm_num [Nat.factorial]
linarith
```

Actual rejected B:

```lean
norm_num at h₀
use (n + 2 - 1) * (n + 1 - 1)
norm_num
field_simp [Nat.factorial]
ring_nf
<;> norm_num
<;> linarith
```

Actual accepted cross, witnessed in C3 but absent in C0's full128 bank:

```lean
use (n + 1)
norm_num
field_simp [Nat.factorial]
ring_nf
<;> norm_num
<;> linarith
```

A proposes the right existential witness but cannot close the resulting equation. B proposes a wrong witness but emits a useful factorial-rewrite program. Both original attempts reject on arithmetic. The same exact suffix from B executes successfully after A, with no supervision of witness choice. The reverse cross rejects. This is compelling because selecting the initial mathematical object and operating on that object are visibly distinct capabilities.

### Case B — pure handoff mismatch

C0 `mathd_algebra_137`, source indices21 and26:

```
A prefix: rw [eq_comm] at h₀; norm_num at h₀; norm_num
A suffix: linarith; <;> simp_all; <;> linarith
B prefix: rw [div_mul_eq_mul_div _ _ (by norm_num : (100 : ℝ) ≠ 0)] at h₀; norm_num
B suffix: ring_nf at h₀; field_simp at h₀; norm_cast at h₀; linarith
```

A fails to establish contradiction; B fails at the first rewrite. A-prefix+B-suffix succeeds with exact original syntax. This body occurred in C3 but not C0 128. The existence of a valid tail in B is stronger than judging its emitted intent.

### Case C — do not romanticize failed trajectories

C3 `mathd_algebra_33`: A writes a long sequence of explicit linear transformations but has wrong coefficients, B opens with false claims about x and y then `field_simp; linarith`. Cross simply restates the two original equations using A's first two lines and invokes B's final two. Correct but not evidence of profound mathematics. Likewise `algebra_manipexpr_apbeq2cceqiacpbceqm2` both raw trajectories have “no goals to be solved” errors: exact recombination can fix an overlong already-completed derivation. Hence valid recombination is not a guarantee of significant computation or new capability. Another C2 case `aime_1991_p1` substitutes an exact suffix with Unicode h₁/h₂ for A's incorrect identifiers h1/h2; the long prefix is preserved, but this is largely interface naming. These counterexamples are included, not filtered away.

## 2. Sharpening extremes of C2 vs C3: actual training outputs

The previous aggregate result showed C3 sharpens alternatives more than C2. We now inspect the actual native proof contents for the five strongest differences each direction in the strongest *unblocked* mode, using archived C2/C3 training groups and frozen C0 dominance archive. [Full 640 proposals](historical_proofs/training_cases.json). This is extreme-case inspection, not representative sampling.

- Workbook 62883, step557: C3 top alternative31/32 vs C2 2/32. 30 C3 proposals are verbatim `ring_nf; nlinarith [ha,hb,hc]`. C2 has 21 accepted proposals in the C0 dominant signature (mostly `norm_num` variants) and eight other tiny wrappers. The target contains `^(1 / 3)`; do not assume these scripts implement the intended difficult inequality. Exact acceptance does not mean substantive mathematical novelty.
- Workbook 47941, step595: C3 31 identical `positivity` vs C2 strongest alternative six, followed by five `eta_reduce at *; positivity` and other wrappers. This is a particularly clean example of alternative sharpening that is not strong evidence of creative mathematics.
- Workbook29101, step411: C3 25 accepted alternatives in one signature vs C2 max1; however C0 blocked mode C2 contains `field_simp [add_assoc]; rw [div_le_div_iff]; nlinarith [sq_nonneg (a-b), ...]; positivity; positivity`, while C3 dominant unblocked mode varies `[add_comm]` and uses explicit `by positivity` in the rewrite. Same fundamental tactic scheme; signature-level distinction is not a mathematical-mode distinction.
- Workbook5529, step586, `P Q : Polynomial ℝ`, hypothesis `h : P = Q`, goal `P = Q`: RRL proposes 30 copies of the blocked `subst h; rfl`, one `exact h`, one `cases P; cases Q; congr`. RTU has 31 accepted proposals and the largest alternative is an assortment of `congr` wrappers (18). Blocking the native easy solution does not force a valuable new algorithm.
- Workbook25432, step530, modular exponent example, hypothesis `hn: n^5 ≡ 1 [ZMOD a]`, goal `n^(5*m) ≡ 1 [ZMOD a]`: RTU's top alternative occurs18 times (14 exactly `simpa [pow_mul] using hn.pow m`); C3 only two such successes. Overall C2 21/32 accepted, C3 10/32. C3 retains costly induction attempts despite a short direct computational route. This is a concrete contrary case to “RRL is always better able to sharpen useful alternatives.”

A second six-case panel selected by *correctness* difference rather than alternative-mode counts also undermines a simple sharpening narrative ([384 raw proposals](historical_proofs/correctness_cases.json)). Workbook73882, RRL +17 correct: C3 produces 24 correct instances of the very blocked dominant mode vs C2 six; most common body is the same `intro t ht; nlinarith [sq_nonneg (t-1), sq_nonneg (t+1)]`. Workbook67334, RRL +16 correct on group-order divisibility: C3 13 blocked plus multiple variant constructor scripts, C2 zero blocked. In the other direction, workbook14185 binomial identity, RTU +13 correct: both arms attempt induction, but RTU has a much broader set of working `choose_succ_succ` and ring combinations, C3 only a few. This is evidence against treating a gain in actual correctness itself as proof that the intended alternative mode is responsible.

Takeaway: inspect actual behavior at the scale of a native group and theorem, not only the signature distribution. C3's stronger alternative concentration can mean a useful repertoire, or merely syntactic wrappers and easy tactics around the same solution. RTU can sharpen a particular useful alternative in at least some cases. C3’s within-group masking does not literally guarantee a new approach.

## 3. Blinded unsolved-root diagnostic

The exact positive lookup has a selection confound. After observing Case A, registered one final blinded panel: use only resolved C0 failures among first64, restrict roots to no C0 success among 128 and at least one accepted other-arm sample, but no access to successful proof text during pair selection. Choose highest line-similarity pair with the same top-level tactic count and at least 2 tactics per split half, with both halves different. Lexicographic fixed pairing, no manual intervention; cap 24 eligible roots. Only **three** roots meet the predeclared restrictions, partly because the base bank already solves most of the roots solved by subsequent models.

Local replay gives no crossed positives, but two are infrastructure-inconclusive (existing subset lacks Real.log and Real.sqrt). The remaining odd-square modulo theorem really rejects both crosses. Exact full historical-header adjudication completed on Trillium CPU account def-zhijing, job **3006956** (71 seconds, completed exit 0:0), on the unchanged 12 candidates. Job path `/scratch/memoozd/rrl/proof-cross-original-20261202`. Lean 4.9.0-rc1, recovered full mathlib4 checkout `2f65ba7f1a9144b20c8e7358513548e317d26de1`. No training, only 12 verifications. All 12 candidates rejected with full imports, no timeouts or missing-module errors; in particular **0/6 crossed candidates** on three unsolved-by-C0 roots. The actual failure cases included a type mismatch proving a logarithm positivity hypothesis, a rewrite trying to replace √16 when there is no such expression in the goal, and an omega goal lacking usable constraints; original and crossed attempts share genuine mathematical incompatibilities. The panel is tiny and selected by lexical similarity only; the observation is a negative boundary for this diagnostic, not proof that no cross can solve these roots. Do not expand it just for significance or claim new root coverage. Full [exact verifier results](historical_proofs/exact_results.json) and [scheduler provenance](historical_proofs/exact_sacct.txt). See [frozen panel](historical_proofs/blind_panel.json), [local blind result](historical_proofs/blind_results.json), and [exact-header script](historical_proofs/exact_header.py).

## 4. What this implies for possible methods (strict novelty veto)

The new evidence supports a research target: **the space of independently usable computational decisions can be larger than the space of individually successful complete trajectories**. But that claim is narrower than showing a model can solve a genuinely new task by recombination; the blinded unsolved-root diagnostic was negative under its frozen panel and confirms that further discovery cannot be assumed.

Candidate mechanisms brainstormed and eliminated:

1. Train on kernel-verified crosses entirely generated by the model: trajectory stitching and repair. No method novelty. This is explicitly a known combinatorial generalization problem in [Closing the Gap Between TD Learning and Supervised Learning](https://proceedings.iclr.cc/paper_files/paper/2024/file/3b11c5cc84b6da2838db348b37dbd1a2-Paper-Conference.pdf), and direct compiler-guided proof repairs [Fix, Not Just Resample](https://arxiv.org/abs/2610.26942) already exploit precise Lean failures. Crossed proofs are a diagnostic, not proposed SFT/RL training examples.
2. Let the model postpone committing the existential witness, obtaining proof constraints first: ordinary Lean metavariables, backward search and program sketching are direct precedents. Novelty veto. Also may add constraint solver to environment and fundamentally change the task.
3. Share one sampled suffix among independent original prefix trajectories and reward only successfully closed complete tasks: shared future in counterfactual credit assignment, common randomness, population search. Veto under strict bar; common future conditioning is not itself new.
4. Use the terminal verifier to find the mathematically complementary pair, then increase their joint probability: conventional recombination/search plus prioritization; rejected unless a precise new mechanism emerges distinct from data selection or counterfactual credit.
5. Enforce exact compositional portability of invariant/continuation across all native contexts: invalid as a general objective (model may legitimately develop context-specific computation, as original NAND raw cases show); it replaces native task with hand-designed robustness reward.

No proposed new trainer cleared novelty. No evaluation example may enter a policy-training objective, a blocklist or a restart archive. The best forward question remains whether some *native environment degree of freedom* makes complementary computations naturally discoverable without requiring humans to define the fragments, and without converting a diagnostic to a new reward based on its result.
