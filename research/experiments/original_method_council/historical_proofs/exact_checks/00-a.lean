import Mathlib
import Aesop

set_option maxHeartbeats 0

open BigOperators Real Nat Topology Rat

theorem aime_1983_p1 (x y z w : ℕ) (ht : 1 < x ∧ 1 < y ∧ 1 < z) (hw : 0 ≤ w)
    (h0 : Real.log w / Real.log x = 24) (h1 : Real.log w / Real.log y = 40)
    (h2 : Real.log w / Real.log (x * y * z) = 12) : Real.log w / Real.log z = 60 := by
  have : 0 < Real.log x := Real.log_pos (show 1 < x by linarith)
  have : 0 < Real.log y := Real.log_pos (show 1 < y by linarith)
  have : 0 < Real.log z := Real.log_pos (show 1 < z by linarith)
  field_simp [*, Real.log_mul, Real.log_pow] at *
  linarith
#print axioms aime_1983_p1
