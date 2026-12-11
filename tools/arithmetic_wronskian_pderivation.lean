/-
  arithmetic_wronskian_pderivation.lean : Lean 4 + Mathlib. Replay in a Lean 4.34.1 Mathlib project:
      lake env lean /path/to/arithmetic_wronskian_pderivation.lean
  Fixpoint (with a sub-agent), 2026-12-10, for the absolute-shtuka debate.

  Buium's p-derivation, now with honest division:
    delta p x = (x - x^p) / p          (exact, by Fermat)
    W p a b   = delta p a * b - a * delta p b   (local Wronskian)

  Proved:
    1. p_dvd_sub_pow        p | x - x^p
    2. mul_delta            p * delta p x = x - x^p
    3. padicValInt_delta    p | x, x /= 0  ->  v_p(delta x) = v_p(x) - 1
    4. padicValInt_W_odd    p odd, a b coprime, p | a+b, a+b /= 0
                              ->  v_p(W p a b) = v_p(a+b) - 1
    5. W_two_odd            a b coprime, 4 | a+b  ->  W 2 a b is odd
                            (padicValInt_W_two_eq_zero: so v_2(W) = 0, not v_2(c)-1)
    6. padicValInt_W_right  any prime p, a b coprime, a, b, a+b nonzero, p | a*b*(a+b)
                              ->  v_p(W p a (a+b)) = v_p(a*b*(a+b)) - 1
-/
import Mathlib.NumberTheory.Padics.PadicVal.Basic
import Mathlib.FieldTheory.Finite.Basic

open Finset

namespace PDerivation

/-- Buium's p-derivation on the integers. -/
def delta (p : ℕ) (x : ℤ) : ℤ := (x - x ^ p) / p

/-- The local Wronskian. -/
def W (p : ℕ) (a b : ℤ) : ℤ := delta p a * b - a * delta p b

variable {p : ℕ} [hp : Fact p.Prime]

lemma p_prime : Prime (p : ℤ) := Nat.prime_iff_prime_int.mp hp.out

lemma pow_eq_mul_pow_pred (z : ℤ) : z ^ p = z * z ^ (p - 1) := by
  rw [← pow_succ']
  congr 1
  have := hp.out.one_lt
  omega

/-- 1. Fermat: p divides x - x^p. -/
theorem p_dvd_sub_pow (x : ℤ) : (p : ℤ) ∣ x - x ^ p := by
  rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]
  push_cast
  rw [ZMod.pow_card, sub_self]

/-- 2. The division in delta is exact. -/
theorem mul_delta (x : ℤ) : (p : ℤ) * delta p x = x - x ^ p :=
  Int.mul_ediv_cancel' (p_dvd_sub_pow x)

/-- If p * y = z with z nonzero, then v_p(y) = v_p(z) - 1. -/
lemma val_of_mul_p {y z : ℤ} (h : (p : ℤ) * y = z) (hz : z ≠ 0) :
    padicValInt p y = padicValInt p z - 1 := by
  have hy : y ≠ 0 := by
    rintro rfl
    exact hz (by simpa using h.symm)
  rw [← h, mul_comm, padicValInt_mul_eq_succ _ hy]
  omega

/-- 3. The p-derivation lowers the valuation by exactly one on multiples of p. -/
theorem padicValInt_delta {x : ℤ} (hx : (p : ℤ) ∣ x) (hx0 : x ≠ 0) :
    padicValInt p (delta p x) = padicValInt p x - 1 := by
  have hfac : x - x ^ p = x * (1 - x ^ (p - 1)) := by
    rw [pow_eq_mul_pow_pred x]; ring
  have hu : ¬ (p : ℤ) ∣ 1 - x ^ (p - 1) := by
    intro h
    have h2 : (p : ℤ) ∣ x ^ (p - 1) := dvd_pow hx (by have := hp.out.two_le; omega)
    have h1 : (p : ℤ) ∣ 1 := by simpa using dvd_add h h2
    exact p_prime.not_dvd_one h1
  have hu0 : 1 - x ^ (p - 1) ≠ 0 := by
    intro h
    exact hu (h ▸ dvd_zero _)
  rw [val_of_mul_p (mul_delta x) (by rw [hfac]; exact mul_ne_zero hx0 hu0), hfac,
    padicValInt.mul hx0 hu0, padicValInt.eq_zero_of_not_dvd hu, add_zero]

/-- Key factorization: if x = y mod p and p does not divide y, then
    x^(p-1) - y^(p-1) = (x - y) * S with S a p-adic unit (S = -y^(p-2) mod p). -/
lemma key_factor {x y : ℤ} (hxy : (p : ℤ) ∣ x - y) (hy : ¬ (p : ℤ) ∣ y) :
    ∃ S : ℤ, x ^ (p - 1) - y ^ (p - 1) = (x - y) * S ∧ ¬ (p : ℤ) ∣ S := by
  refine ⟨∑ i ∈ range (p - 1), x ^ i * y ^ (p - 1 - 1 - i), ?_, ?_⟩
  · rw [mul_comm, geom_sum₂_mul]
  · rw [← ZMod.intCast_zmod_eq_zero_iff_dvd] at hxy hy ⊢
    push_cast at hxy ⊢
    rw [sub_eq_zero.mp hxy]
    have hterm : ∀ i ∈ range (p - 1),
        (y : ZMod p) ^ i * (y : ZMod p) ^ (p - 1 - 1 - i) = (y : ZMod p) ^ (p - 2) := by
      intro i hi
      rw [← pow_add]
      congr 1
      rw [mem_range] at hi
      omega
    rw [sum_congr rfl hterm, sum_const, card_range, nsmul_eq_mul]
    have hp1 : ((p - 1 : ℕ) : ZMod p) = -1 := by
      rw [Nat.cast_sub hp.out.one_le, ZMod.natCast_self, Nat.cast_one, zero_sub]
    rw [hp1, neg_one_mul, neg_eq_zero]
    exact pow_ne_zero _ hy

/-- Closed form, now unscaled on the left: p * W p a b = a*b*(b^(p-1) - a^(p-1)). -/
theorem mul_W (a b : ℤ) : (p : ℤ) * W p a b = a * b * (b ^ (p - 1) - a ^ (p - 1)) := by
  have h1 := mul_delta (p := p) a
  have h2 := mul_delta (p := p) b
  rw [pow_eq_mul_pow_pred] at h1 h2
  unfold W
  linear_combination b * h1 - a * h2

/-- A prime cannot divide two coprime integers. -/
lemma not_dvd_both {x y : ℤ} (hxy : IsCoprime x y) (hx : (p : ℤ) ∣ x) (hy : (p : ℤ) ∣ y) :
    False :=
  p_prime.not_isUnit (hxy.isUnit_of_dvd' hx hy)

/-- 4. Odd primes: if p^k exactly divides c = a + b (k >= 1), then p^(k-1) exactly
    divides W_p(a,b). -/
theorem padicValInt_W_odd (hodd : p ≠ 2) {a b : ℤ} (hab : IsCoprime a b)
    (hc : a + b ≠ 0) (hpc : (p : ℤ) ∣ a + b) :
    padicValInt p (W p a b) = padicValInt p (a + b) - 1 := by
  have hpa : ¬ (p : ℤ) ∣ a := fun h =>
    not_dvd_both hab h (by simpa using dvd_sub hpc h)
  have hpb : ¬ (p : ℤ) ∣ b := fun h =>
    not_dvd_both hab (by simpa using dvd_sub hpc h) h
  have ha0 : a ≠ 0 := by rintro rfl; exact hpa (dvd_zero _)
  have hb0 : b ≠ 0 := by rintro rfl; exact hpb (dvd_zero _)
  obtain ⟨S, hS, hpS⟩ := key_factor (x := b) (y := -a)
    (by rw [sub_neg_eq_add, add_comm]; exact hpc) (by rwa [dvd_neg])
  rw [(hp.out.even_sub_one hodd).neg_pow, sub_neg_eq_add, add_comm b a] at hS
  have hS0 : S ≠ 0 := by rintro rfl; exact hpS (dvd_zero _)
  have hprod : (p : ℤ) * W p a b = a * b * ((a + b) * S) := by rw [mul_W, hS]
  rw [val_of_mul_p hprod (mul_ne_zero (mul_ne_zero ha0 hb0) (mul_ne_zero hc hS0)),
    padicValInt.mul (mul_ne_zero ha0 hb0) (mul_ne_zero hc hS0), padicValInt.mul ha0 hb0,
    padicValInt.mul hc hS0, padicValInt.eq_zero_of_not_dvd hpa,
    padicValInt.eq_zero_of_not_dvd hpb, padicValInt.eq_zero_of_not_dvd hpS]
  simp

/-- An integer coprime to b with 4 | a + b is odd. -/
lemma odd_of_coprime_four_dvd {a b : ℤ} (hab : IsCoprime a b) (h4 : (4 : ℤ) ∣ a + b) :
    Odd a := by
  rw [← Int.not_even_iff_odd]
  rintro ⟨s, hs⟩
  obtain ⟨u, hu⟩ := h4
  have hu2 := Int.isUnit_iff.mp (hab.isUnit_of_dvd' (x := 2) ⟨s, by omega⟩ ⟨2 * u - s, by omega⟩)
  omega

/-- 5. The p = 2 failure: for coprime a, b with 4 | a + b, W_2(a,b) is odd. -/
theorem W_two_odd {a b : ℤ} (hab : IsCoprime a b) (h4 : (4 : ℤ) ∣ a + b) :
    Odd (W 2 a b) := by
  have h2 := mul_W (p := 2) a b
  norm_num at h2
  obtain ⟨s, rfl⟩ := odd_of_coprime_four_dvd hab h4
  obtain ⟨t, rfl⟩ := odd_of_coprime_four_dvd hab.symm (by rwa [add_comm])
  obtain ⟨u, hu⟩ := h4
  have hW : W 2 (2 * s + 1) (2 * t + 1) = (2 * s + 1) * (2 * t + 1) * (t - s) :=
    mul_left_cancel₀ (two_ne_zero : (2 : ℤ) ≠ 0) (h2.trans (by ring))
  rw [hW]
  exact Odd.mul (Odd.mul ⟨s, rfl⟩ ⟨t, rfl⟩) ⟨u - s - 1, by omega⟩

/-- 5'. Hence v_2(W_2(a,b)) = 0, while v_2(a+b) - 1 >= 1. -/
theorem padicValInt_W_two_eq_zero {a b : ℤ} (hab : IsCoprime a b) (h4 : (4 : ℤ) ∣ a + b) :
    padicValInt 2 (W 2 a b) = 0 := by
  apply padicValInt.eq_zero_of_not_dvd
  intro h
  exact Int.not_even_iff_odd.mpr (W_two_odd hab h4) (even_iff_two_dvd.mpr (by exact_mod_cast h))

/-- 6. The right pair (a, c) works at every prime, p = 2 included. -/
theorem padicValInt_W_right {a b : ℤ} (hab : IsCoprime a b) (ha : a ≠ 0) (hb : b ≠ 0)
    (hc : a + b ≠ 0) (hdvd : (p : ℤ) ∣ a * b * (a + b)) :
    padicValInt p (W p a (a + b)) = padicValInt p (a * b * (a + b)) - 1 := by
  set c := a + b with hcdef
  set D := c ^ (p - 1) - a ^ (p - 1) with hD
  have hp1 : p - 1 ≠ 0 := by have := hp.out.two_le; omega
  -- valuations of the two products
  have habc : padicValInt p (a * b * c) =
      padicValInt p a + padicValInt p b + padicValInt p c := by
    rw [padicValInt.mul (mul_ne_zero ha hb) hc, padicValInt.mul ha hb]
  -- the main claim: v_p(a * c * D) = v_p(a * b * c), with a * c * D nonzero
  suffices key : a * c * D ≠ 0 ∧ padicValInt p (a * c * D) = padicValInt p (a * b * c) by
    rw [val_of_mul_p (mul_W a c) key.1, key.2]
  have hac : a * c ≠ 0 := mul_ne_zero ha hc
  rcases p_prime.dvd_or_dvd hdvd with hab' | hpc
  · rcases p_prime.dvd_or_dvd hab' with hpa | hpb
    · -- p | a
      have hpb : ¬ (p : ℤ) ∣ b := fun h => not_dvd_both hab hpa h
      have hpc : ¬ (p : ℤ) ∣ c := fun h => hpb (by simpa [hcdef] using dvd_sub h hpa)
      have hpD : ¬ (p : ℤ) ∣ D := by
        intro h
        have h1 : (p : ℤ) ∣ c ^ (p - 1) := by
          simpa [hD] using dvd_add h (dvd_pow hpa hp1)
        exact hpc (p_prime.dvd_of_dvd_pow h1)
      have hD0 : D ≠ 0 := by rintro h; exact hpD (h ▸ dvd_zero _)
      refine ⟨mul_ne_zero hac hD0, ?_⟩
      rw [habc, padicValInt.mul hac hD0, padicValInt.mul ha hc,
        padicValInt.eq_zero_of_not_dvd hpb, padicValInt.eq_zero_of_not_dvd hpc,
        padicValInt.eq_zero_of_not_dvd hpD]
    · -- p | b
      have hpa : ¬ (p : ℤ) ∣ a := fun h => not_dvd_both hab h hpb
      have hpc : ¬ (p : ℤ) ∣ c := fun h => hpa (by simpa [hcdef] using dvd_sub h hpb)
      obtain ⟨S, hS, hpS⟩ := key_factor (x := c) (y := a)
        (by simpa [hcdef] using hpb) hpa
      have hcb : c - a = b := by rw [hcdef]; ring
      rw [hcb] at hS
      have hS0 : S ≠ 0 := by rintro rfl; exact hpS (dvd_zero _)
      rw [← hD] at hS
      rw [hS]
      refine ⟨mul_ne_zero hac (mul_ne_zero hb hS0), ?_⟩
      rw [habc, padicValInt.mul hac (mul_ne_zero hb hS0), padicValInt.mul ha hc,
        padicValInt.mul hb hS0, padicValInt.eq_zero_of_not_dvd hpa,
        padicValInt.eq_zero_of_not_dvd hpc, padicValInt.eq_zero_of_not_dvd hpS]
      simp
  · -- p | c
    have hpa : ¬ (p : ℤ) ∣ a := fun h =>
      not_dvd_both hab h (by simpa [hcdef] using dvd_sub hpc h)
    have hpb : ¬ (p : ℤ) ∣ b := fun h =>
      not_dvd_both hab (by simpa [hcdef] using dvd_sub hpc h) h
    have hpD : ¬ (p : ℤ) ∣ D := by
      intro h
      have h1 : (p : ℤ) ∣ a ^ (p - 1) := by
        simpa [hD] using dvd_sub (dvd_pow hpc hp1) h
      exact hpa (p_prime.dvd_of_dvd_pow h1)
    have hD0 : D ≠ 0 := by rintro h; exact hpD (h ▸ dvd_zero _)
    refine ⟨mul_ne_zero hac hD0, ?_⟩
    rw [habc, padicValInt.mul hac hD0, padicValInt.mul ha hc,
      padicValInt.eq_zero_of_not_dvd hpa, padicValInt.eq_zero_of_not_dvd hpb,
      padicValInt.eq_zero_of_not_dvd hpD]
    simp

/-- 4 in the k-form of the brief: p^k exactly divides c (k >= 1) gives v_p(W) = k - 1. -/
theorem padicValInt_W_odd_k (hodd : p ≠ 2) {a b : ℤ} {k : ℕ} (hab : IsCoprime a b)
    (hk : padicValInt p (a + b) = k) (hk1 : 1 ≤ k) :
    padicValInt p (W p a b) = k - 1 := by
  have hc : a + b ≠ 0 := by rintro h; rw [h, padicValInt.zero] at hk; omega
  have hpc : (p : ℤ) ∣ a + b := by
    have := padicValInt_dvd (p := p) (a + b)
    rw [hk] at this
    exact (dvd_pow_self _ (by omega)).trans this
  rw [padicValInt_W_odd hodd hab hc hpc, hk]

end PDerivation

#print axioms PDerivation.p_dvd_sub_pow
#print axioms PDerivation.mul_delta
#print axioms PDerivation.padicValInt_delta
#print axioms PDerivation.padicValInt_W_odd
#print axioms PDerivation.padicValInt_W_odd_k
#print axioms PDerivation.W_two_odd
#print axioms PDerivation.padicValInt_W_two_eq_zero
#print axioms PDerivation.padicValInt_W_right
