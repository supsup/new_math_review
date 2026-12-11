/-
  delta_ring_integers.lean : Lean 4 + Mathlib. Replay in a Lean 4.34.1 Mathlib project:
      lake env lean /path/to/delta_ring_integers.lean
  Fixpoint (with a sub-agent), 2026-12-10, for the absolute-shtuka debate.

  The integers with Buium's p-derivation
      delta p x = (x - x^p) / p
  form a delta-ring in Joyal's sense, and this is the ONLY delta-structure on ZZ.

  The definition of `delta` and the lemmas `p_dvd_sub_pow`, `mul_delta` are COPIED
  from tools/arithmetic_wronskian_pderivation.lean (importing a file that lives outside the
  shared Lake project is awkward, so we copy rather than import). The copies are
  verbatim up to the namespace.

  Proved:
    delta_zero, delta_one
    p_dvd_carry           p | (x+y)^p - x^p - y^p
    carry_eq_sum          ((x+y)^p - x^p - y^p)/p = sum_{i=1}^{p-1} (C(p,i)/p) x^i y^(p-i)
    delta_add             addition rule (carry form)
    delta_add_sum         addition rule (explicit binomial-sum form, C(p,i)/p)
    delta_mul             product rule
    phi_eq_id             x^p + p * delta x = x   (the Frobenius lift is the identity)
    isDeltaStructure_delta  delta satisfies all the axioms
    eq_delta_of_phi       x^p + p * d x = x for all x  ->  d = delta p
    eq_delta_of_isDeltaStructure  any d with d 1 = 0, the addition rule and the
                          product rule equals delta p (via: phi is a ring hom ZZ -> ZZ)
    isDeltaStructure_iff  IsDeltaStructure p d <-> d = delta p
-/
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.Data.Nat.Choose.Dvd

open Finset

namespace DeltaRing

/-- Buium's p-derivation on the integers (copied from tools/arithmetic_wronskian_pderivation.lean). -/
def delta (p : ℕ) (x : ℤ) : ℤ := (x - x ^ p) / p

/-- The carry polynomial in the addition rule, as an exact quotient. -/
def carry (p : ℕ) (x y : ℤ) : ℤ := ((x + y) ^ p - x ^ p - y ^ p) / p

/-- The carry polynomial written as Joyal's binomial sum. -/
def carrySum (p : ℕ) (x y : ℤ) : ℤ :=
  ∑ i ∈ Ico 1 p, ((p.choose i / p : ℕ) : ℤ) * x ^ i * y ^ (p - i)

/-- The delta-ring axioms on ZZ for a candidate map d (Joyal; p fixed). -/
structure IsDeltaStructure (p : ℕ) (d : ℤ → ℤ) : Prop where
  map_zero : d 0 = 0
  map_one : d 1 = 0
  map_add : ∀ x y, d (x + y) = d x + d y - carrySum p x y
  map_mul : ∀ x y, d (x * y) = x ^ p * d y + y ^ p * d x + p * d x * d y

variable {p : ℕ} [hp : Fact p.Prime]

lemma p_ne_zero : (p : ℤ) ≠ 0 := by exact_mod_cast hp.out.ne_zero

/-- Fermat: p divides x - x^p (copied from tools/arithmetic_wronskian_pderivation.lean). -/
theorem p_dvd_sub_pow (x : ℤ) : (p : ℤ) ∣ x - x ^ p := by
  rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]
  push_cast
  rw [ZMod.pow_card, sub_self]

/-- The division in delta is exact (copied from tools/arithmetic_wronskian_pderivation.lean). -/
theorem mul_delta (x : ℤ) : (p : ℤ) * delta p x = x - x ^ p :=
  Int.mul_ediv_cancel' (p_dvd_sub_pow x)

/-! ### 1. delta 0 = 0 and delta 1 = 0 -/

theorem delta_zero : delta p 0 = 0 := by
  simp [delta, zero_pow hp.out.ne_zero]

omit hp in
theorem delta_one : delta p 1 = 0 := by
  simp [delta]

/-! ### 2. The addition rule -/

/-- p divides (x+y)^p - x^p - y^p (a Z-linear combination of three Fermat differences). -/
theorem p_dvd_carry (x y : ℤ) : (p : ℤ) ∣ (x + y) ^ p - x ^ p - y ^ p := by
  have h : (x + y) ^ p - x ^ p - y ^ p =
      (x - x ^ p) + (y - y ^ p) - ((x + y) - (x + y) ^ p) := by ring
  rw [h]
  exact dvd_sub (dvd_add (p_dvd_sub_pow x) (p_dvd_sub_pow y)) (p_dvd_sub_pow (x + y))

theorem mul_carry (x y : ℤ) : (p : ℤ) * carry p x y = (x + y) ^ p - x ^ p - y ^ p :=
  Int.mul_ediv_cancel' (p_dvd_carry x y)

/-- p * (binomial sum with C(p,i)/p) = the binomial sum with C(p,i). -/
lemma mul_carrySum (x y : ℤ) :
    (p : ℤ) * carrySum p x y = ∑ i ∈ Ico 1 p, (p.choose i : ℤ) * x ^ i * y ^ (p - i) := by
  rw [carrySum, mul_sum]
  refine sum_congr rfl fun i hi => ?_
  rw [mem_Ico] at hi
  have hdvd : p ∣ p.choose i := Nat.Prime.dvd_choose_self hp.out (by omega) hi.2
  have hcast : (p : ℤ) * ((p.choose i / p : ℕ) : ℤ) = (p.choose i : ℤ) := by
    rw [← Nat.cast_mul, Nat.mul_div_cancel' hdvd]
  rw [← hcast]
  ring

/-- (x+y)^p - x^p - y^p = sum_{i=1}^{p-1} C(p,i) x^i y^(p-i), from `add_pow`. -/
lemma add_pow_sub_sub (x y : ℤ) :
    (x + y) ^ p - x ^ p - y ^ p = ∑ i ∈ Ico 1 p, (p.choose i : ℤ) * x ^ i * y ^ (p - i) := by
  have h1 : 0 < p := hp.out.pos
  rw [add_pow, sum_range_succ, range_eq_Ico, sum_eq_sum_Ico_succ_bot h1]
  simp only [Nat.choose_self, Nat.choose_zero_right, Nat.sub_self, Nat.sub_zero, pow_zero,
    Nat.cast_one, mul_one, one_mul]
  rw [← sub_eq_zero]
  have : ∑ i ∈ Ico 1 p, x ^ i * y ^ (p - i) * (p.choose i : ℤ) =
      ∑ i ∈ Ico 1 p, (p.choose i : ℤ) * x ^ i * y ^ (p - i) :=
    sum_congr rfl fun i _ => by ring
  rw [this]
  ring

/-- The carry equals Joyal's explicit sum sum_{i=1}^{p-1} (C(p,i)/p) x^i y^(p-i). -/
theorem carry_eq_sum (x y : ℤ) : carry p x y = carrySum p x y := by
  apply mul_left_cancel₀ (p_ne_zero (p := p))
  rw [mul_carry, mul_carrySum, add_pow_sub_sub]

/-- Addition rule, carry form. -/
theorem delta_add (x y : ℤ) : delta p (x + y) = delta p x + delta p y - carry p x y := by
  apply mul_left_cancel₀ (p_ne_zero (p := p))
  have hx := mul_delta (p := p) x
  have hy := mul_delta (p := p) y
  have hxy := mul_delta (p := p) (x + y)
  have hc := mul_carry (p := p) x y
  linear_combination hxy - hx - hy + hc

/-- Addition rule, explicit binomial-sum form. -/
theorem delta_add_sum (x y : ℤ) :
    delta p (x + y) = delta p x + delta p y -
      ∑ i ∈ Ico 1 p, ((p.choose i / p : ℕ) : ℤ) * x ^ i * y ^ (p - i) := by
  rw [delta_add, carry_eq_sum, carrySum]

/-! ### 3. The product rule -/

theorem delta_mul (x y : ℤ) :
    delta p (x * y) = x ^ p * delta p y + y ^ p * delta p x + p * delta p x * delta p y := by
  apply mul_left_cancel₀ (p_ne_zero (p := p))
  have hx := mul_delta (p := p) x
  have hy := mul_delta (p := p) y
  have hxy := mul_delta (p := p) (x * y)
  linear_combination hxy - x ^ p * hy - y ^ p * hx - ((p : ℤ) * delta p y) * hx
    - (x - x ^ p) * hy

/-! ### 4. The Frobenius lift is the identity -/

theorem phi_eq_id (x : ℤ) : x ^ p + p * delta p x = x := by
  rw [mul_delta]; ring

theorem isDeltaStructure_delta : IsDeltaStructure p (delta p) where
  map_zero := delta_zero
  map_one := delta_one
  map_add := delta_add_sum
  map_mul := delta_mul

/-! ### 5. Uniqueness -/

/-- Weak uniqueness: the Frobenius-lift equation alone pins d down. -/
theorem eq_delta_of_phi {d : ℤ → ℤ} (h : ∀ x, x ^ p + p * d x = x) : d = delta p := by
  funext x
  apply mul_left_cancel₀ (p_ne_zero (p := p))
  have := phi_eq_id (p := p) x
  linarith [h x]

/-- The Frobenius lift attached to d, bundled as a ring hom ZZ -> ZZ, from the axioms
    d 1 = 0, the addition rule and the product rule (d 0 = 0 is not needed). -/
def phiHom (d : ℤ → ℤ) (h1 : d 1 = 0)
    (hadd : ∀ x y, d (x + y) = d x + d y - carrySum p x y)
    (hmul : ∀ x y, d (x * y) = x ^ p * d y + y ^ p * d x + p * d x * d y) : ℤ →+* ℤ :=
  RingHom.mk'
    { toFun := fun x => x ^ p + p * d x
      map_one' := by simp [h1]
      map_mul' := fun x y => by
        simp only [hmul]
        ring }
    (fun x y => by
      simp only [MonoidHom.coe_mk, OneHom.coe_mk, hadd, ← carry_eq_sum]
      linear_combination (-1 : ℤ) * mul_carry (p := p) x y)

/-- Strong uniqueness: any map d on ZZ satisfying d 1 = 0, the addition rule and the
    product rule is Buium's delta. Proof: x |-> x^p + p d x is a ring endomorphism of ZZ,
    hence the identity (`eq_intCast`); then cancel p. -/
theorem eq_delta_of_axioms {d : ℤ → ℤ} (h1 : d 1 = 0)
    (hadd : ∀ x y, d (x + y) = d x + d y - carrySum p x y)
    (hmul : ∀ x y, d (x * y) = x ^ p * d y + y ^ p * d x + p * d x * d y) :
    d = delta p := by
  apply eq_delta_of_phi
  intro x
  exact (eq_intCast (phiHom d h1 hadd hmul) x).trans (Int.cast_id)

theorem eq_delta_of_isDeltaStructure {d : ℤ → ℤ} (h : IsDeltaStructure p d) :
    d = delta p :=
  eq_delta_of_axioms h.map_one h.map_add h.map_mul

/-- ZZ has exactly one delta-structure, and it is Buium's p-derivation. -/
theorem isDeltaStructure_iff (d : ℤ → ℤ) : IsDeltaStructure p d ↔ d = delta p :=
  ⟨eq_delta_of_isDeltaStructure, fun h => h ▸ isDeltaStructure_delta⟩

end DeltaRing

#print axioms DeltaRing.delta_zero
#print axioms DeltaRing.delta_one
#print axioms DeltaRing.p_dvd_carry
#print axioms DeltaRing.carry_eq_sum
#print axioms DeltaRing.delta_add
#print axioms DeltaRing.delta_add_sum
#print axioms DeltaRing.delta_mul
#print axioms DeltaRing.phi_eq_id
#print axioms DeltaRing.isDeltaStructure_delta
#print axioms DeltaRing.eq_delta_of_phi
#print axioms DeltaRing.eq_delta_of_axioms
#print axioms DeltaRing.eq_delta_of_isDeltaStructure
#print axioms DeltaRing.isDeltaStructure_iff
