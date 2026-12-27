import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Heights in two small arithmetic comparisons

Finite arithmetic from "What does twice the accuracy cost?" and
"One sequence for all fixed bases". Here H multiplies the output onto
the integer grid, Q is the high error period, x is a target entry,
p the scaled output, b the high multiplier, and l the scaled low error.

The matrix constructions, rank arguments and limits are written separately.
-/
namespace HeightWindow

/-- A strict inequality matters. At H = Q, l = 1 fits the grid. -/
theorem low_vanishes {H Q l : ℤ} (hH : 0 < H) (hq : H < Q)
    (bound : |l| * Q ≤ H) : l = 0 := by
  by_contra hn
  have h : 0 < |l| := abs_pos.mpr hn
  have hone : 1 ≤ |l| := by omega
  have hQ : 0 ≤ Q := by omega
  have aux := mul_le_mul_of_nonneg_right hone hQ
  linarith

theorem grid_boundary (Q : ℤ) : |(1 : ℤ)| * Q ≤ Q ∧ (1 : ℤ) ≠ 0 := by simp

/-- The target can have either sign. The two units of space before Q
cover the target entry and leave a strict inequality. -/
theorem high_vanishes {H Q x p b : ℤ} (hH : 0 < H) (hQ : 0 < Q)
    (target : |x| ≤ 1) (size : |p| ≤ H * (Q - 2))
    (relation : H * x - p = H * (Q * b)) : b = 0 := by
  have left := mul_le_mul_of_nonneg_left (abs_le.mp target).1 hH.le
  have right := mul_le_mul_of_nonneg_left (abs_le.mp target).2 hH.le
  have hp := abs_le.mp size
  have hpq : 0 ≤ H * Q := mul_nonneg hH.le hQ.le
  rcases lt_trichotomy b 0 with neg | zero | pos
  · have aux := mul_le_mul_of_nonneg_left (show b ≤ -1 by omega) hpq
    linarith
  · exact zero
  · have aux := mul_le_mul_of_nonneg_left (show 1 ≤ b by omega) hpq
    linarith

/-- B is the unscaled entry bound, e.g. H r 4^n. -/
theorem exact_coordinate {H Q x p b l B : ℤ} (hH : 0 < H) (hB : H ≤ B)
    (small : B < Q) (be : Even B) (qe : Even Q)
    (target : |x| ≤ 1) (cap : |p| ≤ H * B)
    (low : |l| * Q ≤ H) (rel : H * x - p = H * (Q * b) + l) :
    b = 0 ∧ l = 0 ∧ p = H * x := by
  have l0 := low_vanishes hH (lt_of_le_of_lt hB small) low
  have slack : B ≤ Q - 2 := by
    obtain ⟨v, hv⟩ := be
    obtain ⟨w, hw⟩ := qe
    omega
  rw [l0, add_zero] at rel
  have b0 := high_vanishes hH (by omega : 0 < Q) target
    (cap.trans (mul_le_mul_of_nonneg_left slack hH.le)) rel
  rw [b0, mul_zero, mul_zero] at rel
  exact ⟨b0, l0, (sub_eq_zero.mp rel).symm⟩

/-- At sufficiently small error the integral split is unique. -/
theorem same_high {a b T P : ℤ} {S : ℤ} (hs : 0 < S)
    (ha : 2 * |T - P - S*a| < S) (hb : 2 * |T - P - S*b| < S) :
    a = b := by
  have la := neg_le_abs (T - P - S*a)
  have ua := le_abs_self (T - P - S*a)
  have lb := neg_le_abs (T - P - S*b)
  have ub := le_abs_self (T - P - S*b)
  rcases lt_trichotomy a b with ab | eq | ba
  · have h := mul_le_mul_of_nonneg_left (show a+1 ≤ b by omega) hs.le
    linarith
  · exact eq
  · have h := mul_le_mul_of_nonneg_left (show b+1 ≤ a by omega) hs.le
    linarith

/-- No weight class is used by more than two groups. Each gets at most
the floor of three halves of its multiplicity, after adding overhead. -/
theorem three_copies {C m₁ m₂ T : ℕ}
    (a : m₁ + T ≤ 3 * C / 2) (b : m₂ + T ≤ 3 * C / 2) :
    (m₁ + T) + (m₂ + T) ≤ 3 * C := by omega

/-- The power of three dominates the polynomial bound for all d ≥ 20. -/
theorem room (d : ℕ) (hd : 20 ≤ d) :
    24 * (16 * (d+1)^2)^2 ≤ 3^d := by
  induction d, hd using Nat.le_induction with
  | base => norm_num
  | succ d hd ih =>
    have a : 5 * (d+2) ≤ 6 * (d+1) := by omega
    have b : (5 * (d+2))^4 ≤ 3 * ((5 * (d+1))^4) := by
      calc
        _ ≤ (6 * (d+1))^4 := Nat.pow_le_pow_left a 4
        _ ≤ _ := by
          rw [mul_pow, mul_pow, ← Nat.mul_assoc]
          exact Nat.mul_le_mul_right _ (by norm_num)
    rw [pow_succ (3:ℕ)]
    linarith only [b, ih]

/-- The row loss fits the 1/8 margin, with inequalities left integral. -/
theorem enough_rows {n T N total : ℕ}
    (capacity : 9*N ≤ 8*total + 8*(n+1)*(T+1))
    (loss : 8*(n+1)*(T+1) ≤ N) : N ≤ total := by omega

/-- Centered chain exponents fit the same entrywise height on both sides. -/
theorem chain_height {d i j k : ℕ} (hi : i ≤ k) (hj : j ≤ k) :
    let a : ℤ := (↑(d*k) : ℤ) / 2
    let h : ℤ := ((↑(d*k) : ℤ) + 1) / 2
    |(↑(d*i) : ℤ) - a| ≤ h ∧ |a - (↑(d*j) : ℤ)| ≤ h := by
  have u := Nat.mul_le_mul_left d hi
  have v := Nat.mul_le_mul_left d hj
  dsimp
  constructor <;> apply abs_le.mpr <;> omega

/-- If a possible positive gap is smaller than R and both terms are
multiples of R, the rounded lower bound is exact. -/
theorem no_integral_gap {a b R : ℕ} (near : R*a < R*b + R) : a ≤ b := by
  by_contra h
  have v := Nat.mul_le_mul_left R (show b+1 ≤ a by omega)
  rw [Nat.mul_add, Nat.mul_one] at v
  omega

#print axioms low_vanishes
#print axioms grid_boundary
#print axioms high_vanishes
#print axioms exact_coordinate
#print axioms same_high
#print axioms three_copies
#print axioms room
#print axioms enough_rows
#print axioms chain_height
#print axioms no_integral_gap

end HeightWindow
