/-
  arithmetic_wronskian_wieferich.lean : Lean 4 + Mathlib. Replay in a Lean 4.34.1 Mathlib project:
      lake env lean /path/to/arithmetic_wronskian_wieferich.lean
  Fixpoint (with a sub-agent), 2026-12-10, for the absolute-shtuka debate.

  The local p-Wronskian detects Wieferich bases:
    W p a b = delta p a * b - a * delta p b,   delta p x = (x - x^p) / p.

  Proved:
    1. dvd_W_iff_wieferich   p prime, p not dividing a*b:
                               p | W p a b  <->  a^(p-1) = b^(p-1) mod p^2
    2. dvd_W_one_iff         p not dividing b:  p | W p 1 b  <->  b^(p-1) = 1 mod p^2
    3. certificates          1093 | W 1093 1 64,  3511 | W 3511 1 64,  11 | W 11 1 9,
                             not (5 | W 5 1 64)

  The definitions of delta and W and the lemmas p_dvd_sub_pow, mul_delta, mul_W are
  COPIED verbatim from tools/arithmetic_wronskian_pderivation.lean (same namespace, same
  statements). Importing a sibling file that is not a module of the shared Lean project
  would need a lakefile entry in the shared Mathlib checkout, which this seat does not own;
  copying keeps the file self-contained and checkable with `lake env lean`.
-/
import Mathlib.NumberTheory.Padics.PadicVal.Basic
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.Tactic.NormNum.Prime

namespace PDerivation

/-- Buium's p-derivation on the integers. (copied from tools/arithmetic_wronskian_pderivation.lean) -/
def delta (p : ℕ) (x : ℤ) : ℤ := (x - x ^ p) / p

/-- The local Wronskian. (copied from tools/arithmetic_wronskian_pderivation.lean) -/
def W (p : ℕ) (a b : ℤ) : ℤ := delta p a * b - a * delta p b

variable {p : ℕ} [hp : Fact p.Prime]

lemma p_prime : Prime (p : ℤ) := Nat.prime_iff_prime_int.mp hp.out

lemma pow_eq_mul_pow_pred (z : ℤ) : z ^ p = z * z ^ (p - 1) := by
  rw [← pow_succ']
  congr 1
  have := hp.out.one_lt
  omega

/-- Fermat: p divides x - x^p. (copied) -/
theorem p_dvd_sub_pow (x : ℤ) : (p : ℤ) ∣ x - x ^ p := by
  rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]
  push_cast
  rw [ZMod.pow_card, sub_self]

/-- The division in delta is exact. (copied) -/
theorem mul_delta (x : ℤ) : (p : ℤ) * delta p x = x - x ^ p :=
  Int.mul_ediv_cancel' (p_dvd_sub_pow x)

/-- Closed form: p * W p a b = a*b*(b^(p-1) - a^(p-1)). (copied) -/
theorem mul_W (a b : ℤ) : (p : ℤ) * W p a b = a * b * (b ^ (p - 1) - a ^ (p - 1)) := by
  have h1 := mul_delta (p := p) a
  have h2 := mul_delta (p := p) b
  rw [pow_eq_mul_pow_pred] at h1 h2
  unfold W
  linear_combination b * h1 - a * h2

/-- 1. The local Wronskian vanishes mod p exactly when a^(p-1) and b^(p-1) agree mod p^2. -/
theorem dvd_W_iff_wieferich {a b : ℤ} (hab : ¬ (p : ℤ) ∣ a * b) :
    (p : ℤ) ∣ W p a b ↔ a ^ (p - 1) ≡ b ^ (p - 1) [ZMOD (p : ℤ) ^ 2] := by
  rw [Int.modEq_iff_dvd]
  have hcop : IsCoprime ((p : ℤ) ^ 2) (a * b) :=
    ((p_prime (p := p)).coprime_iff_not_dvd.mpr hab).pow_left
  constructor
  · rintro ⟨k, hk⟩
    apply hcop.dvd_of_dvd_mul_left
    rw [← mul_W, hk]
    exact ⟨k, by ring⟩
  · rintro ⟨k, hk⟩
    have hp0 : (p : ℤ) ≠ 0 := (p_prime (p := p)).ne_zero
    refine ⟨a * b * k, mul_left_cancel₀ hp0 ?_⟩
    rw [mul_W, hk]
    ring

/-- 2. With a = 1: p | W p 1 b iff b is a Wieferich base at p. -/
theorem dvd_W_one_iff {b : ℤ} (hb : ¬ (p : ℤ) ∣ b) :
    (p : ℤ) ∣ W p 1 b ↔ b ^ (p - 1) ≡ 1 [ZMOD (p : ℤ) ^ 2] := by
  rw [dvd_W_iff_wieferich (by rwa [one_mul]), one_pow]
  exact ⟨Int.ModEq.symm, Int.ModEq.symm⟩

/-! ### 3. Certificates -/

/-- Reduce an Int congruence between naturals to a Nat `%` equation, which the kernel
    decides with its GMP-backed `Nat.pow` / `Nat.mod`. -/
lemma modEq_of_nat {x y n : ℕ} (h : x % n = y % n) : (x : ℤ) ≡ y [ZMOD (n : ℤ)] :=
  Int.natCast_modEq_iff.mpr h

instance fact_prime_1093 : Fact (Nat.Prime 1093) := ⟨by norm_num⟩
instance fact_prime_3511 : Fact (Nat.Prime 3511) := ⟨by norm_num⟩
instance fact_prime_11 : Fact (Nat.Prime 11) := ⟨by norm_num⟩
instance fact_prime_5 : Fact (Nat.Prime 5) := ⟨by norm_num⟩

/-- 1093 is a Wieferich prime witnessed by 1 + 63 = 64 (64 = 2^6). -/
theorem dvd_W_1093 : ((1093 : ℕ) : ℤ) ∣ W 1093 1 64 := by
  rw [dvd_W_one_iff (by norm_num)]
  exact_mod_cast modEq_of_nat (x := 64 ^ (1093 - 1)) (y := 1) (n := 1093 ^ 2) (by decide +kernel)

/-- 3511 is a Wieferich prime witnessed by 1 + 63 = 64. -/
theorem dvd_W_3511 : ((3511 : ℕ) : ℤ) ∣ W 3511 1 64 := by
  rw [dvd_W_one_iff (by norm_num)]
  exact_mod_cast modEq_of_nat (x := 64 ^ (3511 - 1)) (y := 1) (n := 3511 ^ 2) (by decide +kernel)

/-- 11 divides W 11 1 9, from 1 + 8 = 9: 9^10 = 1 mod 121 (3 has order 5 mod 121). -/
theorem dvd_W_11 : ((11 : ℕ) : ℤ) ∣ W 11 1 9 := by
  rw [dvd_W_one_iff (by norm_num)]
  exact_mod_cast modEq_of_nat (x := 9 ^ (11 - 1)) (y := 1) (n := 11 ^ 2) (by decide +kernel)

/-- Negative certificate: 64^4 = 16 mod 25, so 5 does not divide W 5 1 64. -/
theorem not_dvd_W_5 : ¬ ((5 : ℕ) : ℤ) ∣ W 5 1 64 := by
  rw [dvd_W_one_iff (by norm_num)]
  intro h
  have h' : 64 ^ (5 - 1) ≡ 1 [MOD 5 ^ 2] := Int.natCast_modEq_iff.mp (by exact_mod_cast h)
  exact absurd h' (by decide +kernel)

end PDerivation

#print axioms PDerivation.dvd_W_iff_wieferich
#print axioms PDerivation.dvd_W_one_iff
#print axioms PDerivation.dvd_W_1093
#print axioms PDerivation.dvd_W_3511
#print axioms PDerivation.dvd_W_11
#print axioms PDerivation.not_dvd_W_5
