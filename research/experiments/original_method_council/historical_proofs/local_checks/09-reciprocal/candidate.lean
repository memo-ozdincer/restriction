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

theorem mathd_algebra_33 (x y z : ℝ) (h₀ : x ≠ 0) (h₁ : 2 * x = 5 * y) (h₂ : 7 * y = 10 * z) :
    z / x = 7 / 25 := by
  have hx : x = 25 * z / 35 := by linarith
  have hy : y = 20 * z / 35 := by linarith
  have hz : z = z := by linarith
  have : 2 * (2 * x) = 2 * (5 * y) := by linarith
  have : 4 * x = 10 * y := by linarith
  have : 4 * (4 * x) = 4 * (10 * y) := by linarith
  have : 16 * x = 40 * y := by linarith
  have : 16 * (7 * y) = 16 * (10 * z) := by linarith
  have : 112 * y = 160 * z := by linarith
  have : y = (160 / 112) * z := by linarith
  have : y = (20 / 14) * z := by linarith
  have : y = (10 / 7) * z := by linarith
  have : x = (5 / 2) * y := by linarith
  have : x = (5 / 2) * ((10 / 7) * z) := by linarith
  have : x = (50 / 14) * z := by linarith
  have : x = (25 / 7) * z := by linarith
  have : z / x = z / ((25 / 7) * z) := by linarith
  have : z / x = 7 / 25 := by linarith
  linarith
#print axioms mathd_algebra_33
