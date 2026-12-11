import Mathlib

/-!
  arithmetic_wronskian_pink_stripes.lean : Lean 4 + Mathlib. Written by Fixpoint, 2026-12-10.
  Replay in a Lean 4.34.1 Mathlib project:
      lake env lean /path/to/arithmetic_wronskian_pink_stripes.lean

  The pink stripes at p = 2 on the arithmetic Wronskian page. With the pair (a, b),
  when a is odd and c = a + b is 2 mod 4, the 2-adic count predicted by the abc
  factorisation is v_2(abc) - 1 = v_2(c) - 1 = 0, yet 2 divides W_2(a, b): one factor
  too many. (Its mirror, W_two_odd in PDerivation, is the orange stripes: 4 | c gives
  W_2(a, b) odd, one factor too few.)

  `delta` and `W` are the same definitions as in tools/arithmetic_wronskian_pderivation.lean, restated here
  so the file stands alone.
-/

namespace PinkStripes

def delta (p : ℕ) (x : ℤ) : ℤ := (x - x ^ p) / p

def W (p : ℕ) (a b : ℤ) : ℤ := delta p a * b - a * delta p b

/-- At p = 2 and an odd argument the division is exact. -/
lemma delta_two_odd (t : ℤ) : delta 2 (2 * t + 1) = -(t * (2 * t + 1)) := by
  unfold delta
  have h : (2 * t + 1) - (2 * t + 1) ^ 2 = 2 * (-(t * (2 * t + 1))) := by ring
  rw [h]
  push_cast
  exact Int.mul_ediv_cancel_left _ (by norm_num)

/-- The closed form behind the stripes: for odd a = 2s+1 and b = 2t+1,
    W_2(a, b) = a * b * (t - s). -/
lemma W_two_odd_odd (s t : ℤ) :
    W 2 (2 * s + 1) (2 * t + 1) = (2 * s + 1) * (2 * t + 1) * (t - s) := by
  unfold W
  rw [delta_two_odd, delta_two_odd]
  ring

/-- The pink stripes: a odd and a + b = 2 mod 4 give 2 | W_2(a, b). -/
theorem two_dvd_W_two (a b : ℤ) (ha : Odd a) (h : a + b ≡ 2 [ZMOD 4]) :
    (2 : ℤ) ∣ W 2 a b := by
  obtain ⟨s, rfl⟩ := ha
  obtain ⟨u, hu⟩ := Int.ModEq.dvd h.symm
  have hb : b = 2 * (2 * u - s) + 1 := by linarith
  rw [hb, W_two_odd_odd]
  exact ⟨(2 * s + 1) * (2 * (2 * u - s) + 1) * (u - s), by ring⟩

/-- And the predicted count there is zero: c = a + b = 2 mod 4 has v_2(c) = 1, and an
    odd a and b contribute nothing, so v_2(abc) - 1 = 0. Stated as: 4 does not divide c. -/
theorem not_four_dvd_c (a b : ℤ) (h : a + b ≡ 2 [ZMOD 4]) : ¬ (4 : ℤ) ∣ a + b := by
  intro h4
  have h0 : a + b ≡ 0 [ZMOD 4] := (Int.modEq_zero_iff_dvd).2 h4
  have := h.symm.trans h0
  revert this
  decide

/-- A worked instance: 1 + 5 = 6. W_2(1, 5) = 10, even, and not divisible by 4,
    so the stripes carry exactly one extra factor here. -/
example : W 2 1 5 = 10 := by decide
example : ¬ (4 : ℤ) ∣ W 2 1 5 := by decide

end PinkStripes

#print axioms PinkStripes.two_dvd_W_two
#print axioms PinkStripes.not_four_dvd_c
#print axioms PinkStripes.W_two_odd_odd
