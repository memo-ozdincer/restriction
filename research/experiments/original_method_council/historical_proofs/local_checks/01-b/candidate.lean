import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Aesop
import Mathlib.Algebra.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring
import Mathlib.Data.Complex.Basic
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Data.Nat.Prime
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.Contrapose
import Mathlib.Tactic.PushNeg
import Mathlib.Tactic.LinearCombination
set_option maxHeartbeats 0
open BigOperators Real Nat Rat

theorem aime_1991_p1 (x y : ℕ) (h₀ : 0 < x ∧ 0 < y) (h₁ : x * y + (x + y) = 71)
  (h₂ : x ^ 2 * y + x * y ^ 2 = 880) : x ^ 2 + y ^ 2 = 146 := by
  have : x ≠ 0 := (h₀.1).ne'
  have : y ≠ 0 := (h₀.2).ne'
  have : x ≤ 21 := by
    apply Nat.le_of_not_gt
    intro h
    have : x * y ≥ 22 * 21 := by
      nlinarith
    nlinarith
  have : y ≤ 21 := by
    apply Nat.le_of_not_gt
    intro h
    have : x * y ≥ 22 * 21 := by
      nlinarith
    nlinarith
  ring_nf at h₁ h₂ ⊢
  nlinarith
#print axioms aime_1991_p1
