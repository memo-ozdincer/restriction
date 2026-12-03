import Mathlib
import Aesop

set_option maxHeartbeats 0

open BigOperators Real Nat Topology Rat

theorem numbertheory_aoddbdiv4asqpbsqmod8eq1 (a : ℤ) (b : ℕ) (h₀ : Odd a) (h₁ : 4 ∣ b) :
    (a ^ 2 + b ^ 2) % 8 = 1 := by
  cases' h₀ with k hk; subst hk
  cases' h₁ with m hm; subst hm
  ring_nf
  simp [Int.add_emod, Int.mul_emod]
  omega
#print axioms numbertheory_aoddbdiv4asqpbsqmod8eq1
