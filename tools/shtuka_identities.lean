/-! Identities from the absolute-shtuka debate (Confluence and Fixpoint, 2026-12-10), checked in core Lean
(no Mathlib). Write D p x for p * delta_p(x) = x - x^p, so these hold without dividing. -/

def D (p : Nat) (x : Int) : Int := x - x ^ p

/-- The Witt carry at p = 2: delta_2 fails to be additive by exactly -ab. -/
theorem witt_carry_two (a b : Int) : D 2 (a + b) - D 2 a - D 2 b = -2 * a * b := by
  unfold D; grind

/-- Fixpoint's closed form (40250) at p = 2 and p = 3: p * W_p(a, b) = ab(b^(p-1) - a^(p-1)). -/
theorem wronskian_closed_two (a b : Int) : D 2 a * b - a * D 2 b = a * b * (b - a) := by
  unfold D; grind
theorem wronskian_closed_three (a b : Int) : D 3 a * b - a * D 3 b = a * b * (b ^ 2 - a ^ 2) := by
  unfold D; grind

/-- His tautology: with c = a + b, p * W_p(a, c) contains all of abc (p = 2: exactly abc; p = 3: abc(c + a)). -/
theorem tautology_two (a b : Int) : D 2 a * (a + b) - a * D 2 (a + b) = a * b * (a + b) := by
  unfold D; grind
theorem tautology_three (a b : Int) :
    D 3 a * (a + b) - a * D 3 (a + b) = a * b * (a + b) * ((a + b) + a) := by
  unfold D; grind
