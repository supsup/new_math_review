import Mathlib.Basic.Real.Basic
import Mathlib.RingTheory.Coprime.Lemmas
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Comparing two radices

Lattice · a companion check for *Arithmetic tensor geometry*, Lemma 5.4.
This file checks the finite statements for real output coordinates and integer
high errors. It includes a uniform pair of coefficients for the whole tensor
and a bound for every positive exponent. The map rounding and direct sum
arguments are in the companion note.
-/

namespace TwoRadices

/-- A coordinate of the difference is within `e` of an integer `a`. -/
def Fits (x u : ℝ) (a : ℤ) (e : ℝ) : Prop := |x - u - (a : ℝ)| ≤ e

/-- The unit spacing of the integers is the whole reason for the strict bound. -/
theorem agree {x u v e f r : ℝ} {a b : ℤ}
    (hu : Fits x u a e) (hv : Fits x v b f)
    (near : |u - v| ≤ r) (budget : e + f + r < 1) : a = b := by
  obtain ⟨hu₁, hu₂⟩ := abs_le.mp hu
  obtain ⟨hv₁, hv₂⟩ := abs_le.mp hv
  obtain ⟨hs₁, hs₂⟩ := abs_le.mp near
  have h : (a : ℝ) < (b : ℝ) + 1 := by linarith
  have k : (b : ℝ) < (a : ℝ) + 1 := by linarith
  have hab : a < b + 1 := by exact_mod_cast h
  have hba : b < a + 1 := by exact_mod_cast k
  omega

/-- An elementary check of the exponent cost when changing the radix. -/
theorem transfer {B D a : ℤ} {k m n : ℕ}
    (support : B ∣ D ^ k) (rate : k * m ≤ n) (h : D ^ n ∣ a) :
    B ^ m ∣ a := by
  have h₁ : B ^ m ∣ D ^ (k * m) := by
    rw [pow_mul]
    exact pow_dvd_pow_of_dvd support m
  exact h₁.trans ((pow_dvd_pow D rate).trans h)

/-- Coordinate by coordinate we can keep the first output and its residual.
The copy count and height estimates on a map producing it stay unchanged. -/
theorem combine {ι : Type*} {p q : ℤ} {m : ℕ}
    {X U V : ι → ℝ} {A B : ι → ℤ} {e f r : ℝ}
    (cop : IsCoprime p q)
    (ha : ∀ i, p ^ m ∣ A i) (hb : ∀ i, q ^ m ∣ B i)
    (hu : ∀ i, Fits (X i) (U i) (A i) e)
    (hv : ∀ i, Fits (X i) (V i) (B i) f)
    (near : ∀ i, |U i - V i| ≤ r) (budget : e + f + r < 1) :
    A = B ∧ ∀ i, (p * q) ^ m ∣ A i ∧ Fits (X i) (U i) (A i) e := by
  have eq : A = B := funext fun i => agree (hu i) (hv i) (near i) budget
  refine ⟨eq, fun i => ⟨?_, hu i⟩⟩
  rw [mul_pow]
  have hc : IsCoprime (p ^ m) (q ^ m) := cop.pow
  exact hc.mul_dvd (ha i) (by rw [eq]; exact hb i)

/-- With one high part, two different roundings stay close. -/
theorem common {x u v e f : ℝ} {a : ℤ}
    (hu : Fits x u a e) (hv : Fits x v a f) : |u - v| ≤ e + f := by
  obtain ⟨hu₁, hu₂⟩ := abs_le.mp hu
  obtain ⟨hv₁, hv₂⟩ := abs_le.mp hv
  exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- Equality is unsafe even if the two divisibility tests pass. -/
theorem boundary :
    Fits 3 (3/4) 2 (1/4) ∧ Fits 3 (1/4) 3 (1/4) ∧
    (2 : ℤ) ∣ 2 ∧ (3 : ℤ) ∣ 3 ∧
    (1/4 : ℝ) + 1/4 + |3/4 - 1/4| = 1 ∧
    (2 : ℤ) ≠ 3 ∧ ¬ (6 : ℤ) ∣ 2 ∧ ¬ (6 : ℤ) ∣ 3 := by
  norm_num [Fits, abs_of_neg, abs_of_pos]

/-- Coefficients chosen *before* seeing any coordinate. Each clears the
other modulus. The integer representatives have a uniform size bound. -/
theorem weights {p q : ℤ} (hp : 0 < p) (hq : 0 < q) (cop : IsCoprime p q) :
    ∃ a b : ℤ, a + b = 1 ∧ q ∣ a ∧ p ∣ b ∧ |a| ≤ p*q ∧ |b| ≤ p*q := by
  obtain ⟨v, u, h⟩ := cop
  have hpos : 0 < p * q := mul_pos hp hq
  let a := (u*q) % (p*q)
  let t := (u*q) / (p*q)
  have ha : a + p*q*t = u*q := Int.emod_add_mul_ediv _ _
  have lo : 0 ≤ a := Int.emod_nonneg _ hpos.ne'
  have hi : a < p*q := Int.emod_lt_of_pos _ hpos
  refine ⟨a, 1-a, by ring, ⟨u-p*t, ?_⟩, ⟨v+q*t, ?_⟩, ?_, ?_⟩
  · linear_combination ha
  · linear_combination -ha - h
  · exact abs_le.mpr ⟨by omega, by omega⟩
  · exact abs_le.mpr ⟨by omega, by omega⟩

/-- Add two disjoint blocks with the same pair of coefficients on all
coordinates. No hypothesis compares the two outputs. The inputs `p` and `q`
are the requested prime powers, e.g. 2^m and 3^m. -/
theorem glue {ι : Type*} {p q : ℤ} {X U V : ι → ℝ} {A B : ι → ℤ}
    {e f δ : ℝ} (hp : 0 < p) (hq : 0 < q) (cop : IsCoprime p q)
    (ha : ∀ i, p ∣ A i) (hb : ∀ i, q ∣ B i)
    (hu : ∀ i, Fits (X i) (U i) (A i) e)
    (hv : ∀ i, Fits (X i) (V i) (B i) f)
    (budget : ((p*q : ℤ) : ℝ) * (e+f) ≤ δ) :
    ∃ a b : ℤ, a + b = 1 ∧ |a| ≤ p*q ∧ |b| ≤ p*q ∧
    ∀ i, p*q ∣ a*A i + b*B i ∧
      Fits (X i) ((a:ℝ)*U i + (b:ℝ)*V i) (a*A i + b*B i) δ := by
  obtain ⟨a, b, hab, hqa, hpb, hma, hmb⟩ := weights hp hq cop
  refine ⟨a, b, hab, hma, hmb, fun i => ⟨?_, ?_⟩⟩
  · apply dvd_add
    · rw [mul_comm a]
      exact mul_dvd_mul (ha i) hqa
    · exact mul_dvd_mul hpb (hb i)
  · have hsum : (a:ℝ) + (b:ℝ) = 1 := by exact_mod_cast hab
    have ma : |(a:ℝ)| ≤ ((p*q : ℤ) : ℝ) := by exact_mod_cast hma
    have mb : |(b:ℝ)| ≤ ((p*q : ℤ) : ℝ) := by exact_mod_cast hmb
    let u := X i - U i - (A i : ℝ)
    let v := X i - V i - (B i : ℝ)
    have he : |u| ≤ e := hu i
    have hf : |v| ≤ f := hv i
    have nn : 0 ≤ ((p*q : ℤ) : ℝ) := le_trans (abs_nonneg _) ma
    have ident : X i - ((a:ℝ)*U i + (b:ℝ)*V i) - ((a*A i + b*B i : ℤ) : ℝ) =
        (a:ℝ)*u + (b:ℝ)*v := by
      dsimp [u,v]
      push_cast
      linear_combination -(X i) * hsum
    unfold Fits
    rw [ident]
    calc
      _ ≤ |(a:ℝ)*u| + |(b:ℝ)*v| := abs_add_le _ _
      _ = |(a:ℝ)| * |u| + |(b:ℝ)| * |v| := by rw [abs_mul, abs_mul]
      _ ≤ ((p*q : ℤ) : ℝ)*e + ((p*q : ℤ) : ℝ)*f :=
        add_le_add (mul_le_mul ma he (abs_nonneg u) nn)
          (mul_le_mul mb hf (abs_nonneg v) nn)
      _ ≤ δ := by rw [← mul_add]; exact budget

/-- A slack bound that works for every positive exponent.  Here x and y
are individual one-step residual bounds.  D is the combined base. -/
theorem slack {D x y : ℝ} (hD : 0 < D) (hx : 0 ≤ x) (hy : 0 ≤ y)
    (h : D*D*x + D*D*y ≤ 1) (m : ℕ) (hm : 1 ≤ m) :
    D^m * (x^m + y^m) ≤ (1/D)^m := by
  have hx' : 0 ≤ D*D*x := by positivity
  have hy' : 0 ≤ D*D*y := by positivity
  have h₁ : (D*D*x)^m ≤ D*D*x :=
    pow_le_of_le_one hx' (by linarith) (by omega)
  have h₂ : (D*D*y)^m ≤ D*D*y :=
    pow_le_of_le_one hy' (by linarith) (by omega)
  apply le_of_mul_le_mul_left _ (pow_pos hD m)
  calc
    D^m * (D^m * (x^m + y^m)) =
        (D*D*x)^m + (D*D*y)^m := by simp only [mul_pow]; ring
    _ ≤ D*D*x + D*D*y := add_le_add h₁ h₂
    _ ≤ 1 := h
    _ = D^m * (1/D)^m := by rw [← mul_pow, mul_one_div, div_self hD.ne', one_pow]

/-- Two powers suffice for the example when requested at rate 6c. -/
theorem budget_six (m : ℕ) (hm : 1 ≤ m) :
    (6:ℝ)^m * ((1/64:ℝ)^m + (1/729:ℝ)^m) ≤ (1/6:ℝ)^m :=
  slack (by norm_num) (by norm_num) (by norm_num) (by norm_num) m hm

/-- With the two outputs already given, this is the whole coordinate-wise
conclusion, including the shared weights and bound, for all m ≥ 1. -/
theorem six {ι : Type*} {m : ℕ} (hm : 1 ≤ m)
    {X U V : ι → ℝ} {A B : ι → ℤ}
    (ha : ∀ i, 2^m ∣ A i) (hb : ∀ i, 3^m ∣ B i)
    (hu : ∀ i, Fits (X i) (U i) (A i) ((1/64:ℝ)^m))
    (hv : ∀ i, Fits (X i) (V i) (B i) ((1/729:ℝ)^m)) :
    ∃ a b : ℤ, a + b = 1 ∧ |a| ≤ 6^m ∧ |b| ≤ 6^m ∧
      ∀ i, 6^m ∣ a*A i + b*B i ∧
        Fits (X i) ((a:ℝ)*U i + (b:ℝ)*V i) (a*A i + b*B i) ((1/6:ℝ)^m) := by
  have hc : IsCoprime (2:ℤ) 3 := ⟨-1, 1, by norm_num⟩
  have pair : (2:ℤ)^m * 3^m = 6^m := by rw [← mul_pow]; norm_num
  have cost : (((2:ℤ)^m * 3^m : ℤ) : ℝ) * ((1/64:ℝ)^m + (1/729:ℝ)^m) ≤ (1/6:ℝ)^m := by
    rw [pair]
    push_cast
    exact budget_six m hm
  have result := glue (by positivity) (by positivity) hc.pow ha hb hu hv cost
  rw [pair] at result
  exact result

#print axioms agree
#print axioms transfer
#print axioms combine
#print axioms common
#print axioms boundary
#print axioms weights
#print axioms glue
#print axioms slack
#print axioms budget_six
#print axioms six

end TwoRadices
