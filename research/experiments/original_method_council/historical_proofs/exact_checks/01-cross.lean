import Mathlib
import Aesop

set_option maxHeartbeats 0

open BigOperators Real Nat Topology Rat

theorem mathd_algebra_493 (f : ℝ → ℝ) (h₀ : ∀ x, f x = x ^ 2 - 4 * Real.sqrt x + 1) :
    f (f 4) = 70 := by
  have h₁ : Real.sqrt (4) = 2 := by
    rw [Real.sqrt_eq_iff_mul_self_eq] <;> norm_num
  rw [h₀]
  rw [h₀]
  norm_num
  have h₁ : Real.sqrt 16 = 4 := by
    rw [Real.sqrt_eq_iff_mul_self_eq] <;> linarith
  rw [h₁]
  norm_num
#print axioms mathd_algebra_493
