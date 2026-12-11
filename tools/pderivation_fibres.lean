/-
  Fibres.lean -- the fibres of Buium's p-derivation modulo prime powers.

  Companion to ../lean/PDerivation.lean (same conventions; the two lemmas `D` and
  `p_dvd_D` are re-stated here verbatim so this file checks on its own).

  Setting: p a prime, x : ℤ,
      D p x     := x - x ^ p          (numerator)
      delta p x := D p x / p          (Buium's p-derivation δ_p; exact by Fermat).

  Main results (all for every N : ℕ unless stated):
    * `D_shift`, `delta_shift`, `shift_lemma` (N ≥ 1):
          δ(x + p^N t) ≡ δ(x) + p^(N-1) t   [mod p^N]
    * `delta_modEq`, `well_defined`:
          x ≡ y [mod p^(N+1)]  →  δ x ≡ δ y [mod p^N]
    * `modEq_of_delta_modEq`:
          x ≡ y [mod p] ∧ δ x ≡ δ y [mod p^N]  →  x ≡ y [mod p^(N+1)]
    * `pairMap_bijective`: x ↦ (δ x mod p^N, x mod p) is a bijection
          ZMod (p^(N+1)) ≃ ZMod (p^N) × ZMod p
    * `deltaMod_surjective`, `card_fibre`: the induced map
          ZMod (p^(N+1)) → ZMod (p^N) is surjective and every fibre has exactly p elements
    * `teichmuller_iff`, `deltaMod_eq_zero_iff`, `card_teichmuller`:
          δ x ≡ 0 [mod p^N]  ↔  x^p ≡ x [mod p^(N+1)];
          so the fibre over 0 is the Teichmüller set, which has exactly p elements.

  Checked with: Lean v4.34.1, Mathlib d13f23b7, via
    cd ~/projects/lean-mathlib && lake env lean <this file>
-/
import Mathlib.NumberTheory.Multiplicity
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.Data.ZMod.Basic

namespace PDerivation.Fibres

/-- Numerator of Buium's p-derivation (as in PDerivation.lean). -/
def D (p : ℕ) (x : ℤ) : ℤ := x - x ^ p

/-- Fermat: `p ∣ x - x^p` (as in PDerivation.lean). -/
theorem p_dvd_D (p : ℕ) [Fact p.Prime] (x : ℤ) : (p : ℤ) ∣ D p x := by
  rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]
  unfold D
  push_cast
  rw [ZMod.pow_card, sub_self]

/-- Buium's p-derivation `δ_p(x) = (x - x^p) / p`. -/
def delta (p : ℕ) (x : ℤ) : ℤ := D p x / p

theorem D_eq_mul_delta (p : ℕ) [Fact p.Prime] (x : ℤ) : D p x = p * delta p x :=
  (Int.mul_ediv_cancel' (p_dvd_D p x)).symm

theorem p_ne_zero (p : ℕ) [hp : Fact p.Prime] : (p : ℤ) ≠ 0 := by
  exact_mod_cast hp.out.ne_zero

/-! ## 1. The shift lemma -/

/-- Binomial step: `p^(m+2) ∣ (x + p^(m+1) t)^p - x^p`.  (Any `p`; no primality.) -/
theorem pow_dvd_add_pow_sub_pow (p m : ℕ) (x t : ℤ) :
    (p : ℤ) ^ (m + 2) ∣ (x + (p : ℤ) ^ (m + 1) * t) ^ p - x ^ p := by
  have h1 := sq_dvd_add_pow_sub_sub ((p : ℤ) ^ (m + 1) * t) x p
  have h2 : (p : ℤ) ^ (m + 2) ∣ ((p : ℤ) ^ (m + 1) * t) ^ 2 :=
    ⟨(p : ℤ) ^ m * t ^ 2, by ring⟩
  have h3 : (p : ℤ) ^ (m + 2) ∣ x ^ (p - 1) * ((p : ℤ) ^ (m + 1) * t) * (p : ℤ) :=
    ⟨x ^ (p - 1) * t, by ring⟩
  have h4 := dvd_add (h2.trans h1) h3
  convert h4 using 1
  ring

/-- Shift lemma, division-free form: for every `m`,
    `p^(m+2) ∣ D(x + p^(m+1) t) - D(x) - p^(m+1) t`. -/
theorem D_shift (p m : ℕ) (x t : ℤ) :
    (p : ℤ) ^ (m + 2) ∣ D p (x + (p : ℤ) ^ (m + 1) * t) - D p x - (p : ℤ) ^ (m + 1) * t := by
  have h := pow_dvd_add_pow_sub_pow p m x t
  have e : D p (x + (p : ℤ) ^ (m + 1) * t) - D p x - (p : ℤ) ^ (m + 1) * t
      = -((x + (p : ℤ) ^ (m + 1) * t) ^ p - x ^ p) := by
    unfold D; ring
  rw [e]
  exact dvd_neg.mpr h

/-- Shift lemma for δ: `p^(m+1) ∣ δ(x + p^(m+1) t) - δ(x) - p^m t`. -/
theorem delta_shift (p : ℕ) [Fact p.Prime] (m : ℕ) (x t : ℤ) :
    (p : ℤ) ^ (m + 1) ∣ delta p (x + (p : ℤ) ^ (m + 1) * t) - delta p x - (p : ℤ) ^ m * t := by
  have h := D_shift p m x t
  rw [D_eq_mul_delta p (x + (p : ℤ) ^ (m + 1) * t), D_eq_mul_delta p x] at h
  have e : (p : ℤ) * delta p (x + (p : ℤ) ^ (m + 1) * t) - p * delta p x - (p : ℤ) ^ (m + 1) * t
      = p * (delta p (x + (p : ℤ) ^ (m + 1) * t) - delta p x - (p : ℤ) ^ m * t) := by ring
  have e2 : (p : ℤ) ^ (m + 2) = p * (p : ℤ) ^ (m + 1) := by ring
  rw [e, e2] at h
  exact (mul_dvd_mul_iff_left (p_ne_zero p)).mp h

/-- TARGET 1, in the requested form: for `N ≥ 1`,
    `p^N ∣ D(x + p^N t)/p - D(x)/p - p^(N-1) t`. -/
theorem shift_lemma (p : ℕ) [Fact p.Prime] {N : ℕ} (hN : 1 ≤ N) (x t : ℤ) :
    (p : ℤ) ^ N ∣ D p (x + (p : ℤ) ^ N * t) / p - D p x / p - (p : ℤ) ^ (N - 1) * t := by
  obtain ⟨m, rfl⟩ : ∃ m, N = m + 1 := ⟨N - 1, by omega⟩
  rw [Nat.add_sub_cancel]
  exact delta_shift p m x t

/-! ## 2. Well-definedness -/

/-- `D` is a polynomial, so it respects every congruence. -/
theorem D_modEq (p : ℕ) {n x y : ℤ} (h : x ≡ y [ZMOD n]) : D p x ≡ D p y [ZMOD n] :=
  h.sub (h.pow p)

theorem delta_modEq (p : ℕ) [Fact p.Prime] (N : ℕ) {x y : ℤ}
    (h : x ≡ y [ZMOD (p : ℤ) ^ (N + 1)]) : delta p x ≡ delta p y [ZMOD (p : ℤ) ^ N] := by
  have h1 := Int.ModEq.dvd (D_modEq p h)
  rw [D_eq_mul_delta p y, D_eq_mul_delta p x, ← mul_sub, pow_succ'] at h1
  exact Int.modEq_iff_dvd.mpr ((mul_dvd_mul_iff_left (p_ne_zero p)).mp h1)

/-- TARGET 2, in the requested form. -/
theorem well_defined (p : ℕ) [Fact p.Prime] (N : ℕ) {x y : ℤ}
    (h : x ≡ y [ZMOD (p : ℤ) ^ (N + 1)]) : D p x / p ≡ D p y / p [ZMOD (p : ℤ) ^ N] :=
  delta_modEq p N h

/-! ## 3. Injectivity of `x ↦ (δ x mod p^N, x mod p)` -/

theorem modEq_of_delta_modEq (p : ℕ) [Fact p.Prime] (N : ℕ) {x y : ℤ}
    (hx : x ≡ y [ZMOD p]) (hd : delta p x ≡ delta p y [ZMOD (p : ℤ) ^ N]) :
    x ≡ y [ZMOD (p : ℤ) ^ (N + 1)] := by
  induction N with
  | zero => simpa using hx
  | succ n ih =>
    have hd' : delta p x ≡ delta p y [ZMOD (p : ℤ) ^ n] :=
      Int.ModEq.of_dvd (pow_dvd_pow _ (Nat.le_succ n)) hd
    obtain ⟨s, hs⟩ := Int.modEq_iff_dvd.mp (ih hd')
    have hy : y = x + (p : ℤ) ^ (n + 1) * s := by rw [← hs]; ring
    have h1 := delta_shift p n x s
    rw [← hy] at h1
    have h2 := Int.modEq_iff_dvd.mp hd
    have h3 : (p : ℤ) ^ (n + 1) ∣ (p : ℤ) ^ n * s := by
      have h4 := dvd_sub h2 h1
      convert h4 using 1
      ring
    rw [pow_succ] at h3
    obtain ⟨u, rfl⟩ := (mul_dvd_mul_iff_left (pow_ne_zero n (p_ne_zero p))).mp h3
    exact Int.modEq_iff_dvd.mpr ⟨u, by rw [hs]; ring⟩

/-! ## 4. The counting statement over `ZMod` -/

instance instNeZeroPow (p N : ℕ) [hp : Fact p.Prime] : NeZero (p ^ N) :=
  ⟨pow_ne_zero N hp.out.ne_zero⟩

instance instNeZero (p : ℕ) [hp : Fact p.Prime] : NeZero p := ⟨hp.out.ne_zero⟩

/-- The map `ZMod (p^(N+1)) → ZMod (p^N)` induced by `δ_p` (via any integer lift;
    see `deltaMod_intCast` for independence of the lift). -/
def deltaMod (p N : ℕ) (x : ZMod (p ^ (N + 1))) : ZMod (p ^ N) :=
  (delta p (x.val : ℤ) : ZMod (p ^ N))

theorem lift_cast (p N : ℕ) [Fact p.Prime] (x : ZMod (p ^ (N + 1))) :
    ((x.val : ℤ) : ZMod (p ^ (N + 1))) = x := by
  rw [Int.cast_natCast, ZMod.natCast_zmod_val]

/-- `deltaMod` does not depend on the chosen lift. -/
theorem deltaMod_intCast (p N : ℕ) [Fact p.Prime] (z : ℤ) :
    deltaMod p N (z : ZMod (p ^ (N + 1))) = (delta p z : ZMod (p ^ N)) := by
  unfold deltaMod
  rw [ZMod.intCast_eq_intCast_iff, Nat.cast_pow]
  apply delta_modEq
  rw [ZMod.val_intCast, Nat.cast_pow]
  exact Int.mod_modEq _ _

/-- `x ↦ (δ x mod p^N, x mod p)`. -/
def pairMap (p N : ℕ) (x : ZMod (p ^ (N + 1))) : ZMod (p ^ N) × ZMod p :=
  (deltaMod p N x, ((x.val : ℤ) : ZMod p))

theorem pairMap_injective (p N : ℕ) [Fact p.Prime] : Function.Injective (pairMap p N) := by
  intro x y hxy
  simp only [pairMap, deltaMod, Prod.mk.injEq] at hxy
  obtain ⟨h1, h2⟩ := hxy
  rw [ZMod.intCast_eq_intCast_iff, Nat.cast_pow] at h1
  rw [ZMod.intCast_eq_intCast_iff] at h2
  have h3 := modEq_of_delta_modEq p N h2 h1
  have h4 : ((x.val : ℤ) : ZMod (p ^ (N + 1))) = ((y.val : ℤ) : ZMod (p ^ (N + 1))) := by
    rw [ZMod.intCast_eq_intCast_iff, Nat.cast_pow]
    exact h3
  rwa [lift_cast, lift_cast] at h4

theorem pairMap_bijective (p N : ℕ) [Fact p.Prime] : Function.Bijective (pairMap p N) := by
  rw [Fintype.bijective_iff_injective_and_card]
  refine ⟨pairMap_injective p N, ?_⟩
  simp only [Fintype.card_prod, ZMod.card, pow_succ]

/-- The bijection `ZMod (p^(N+1)) ≃ ZMod (p^N) × ZMod p`, first coordinate = `deltaMod`. -/
noncomputable def pairEquiv (p N : ℕ) [Fact p.Prime] :
    ZMod (p ^ (N + 1)) ≃ ZMod (p ^ N) × ZMod p :=
  Equiv.ofBijective _ (pairMap_bijective p N)

theorem pairEquiv_fst (p N : ℕ) [Fact p.Prime] (x : ZMod (p ^ (N + 1))) :
    (pairEquiv p N x).1 = deltaMod p N x := rfl

/-- TARGET 3a: the induced map is surjective. -/
theorem deltaMod_surjective (p N : ℕ) [Fact p.Prime] : Function.Surjective (deltaMod p N) :=
  fun y => ⟨(pairEquiv p N).symm (y, 0), by
    rw [← pairEquiv_fst, Equiv.apply_symm_apply]⟩

/-- TARGET 3b: every fibre of `ZMod (p^(N+1)) → ZMod (p^N)` has exactly `p` elements. -/
theorem card_fibre (p N : ℕ) [Fact p.Prime] (y : ZMod (p ^ N)) :
    Fintype.card {x : ZMod (p ^ (N + 1)) // deltaMod p N x = y} = p := by
  have f : {x : ZMod (p ^ (N + 1)) // deltaMod p N x = y} ≃ ZMod p :=
    { toFun := fun x => (pairEquiv p N x.1).2
      invFun := fun b => ⟨(pairEquiv p N).symm (y, b), by
        rw [← pairEquiv_fst, Equiv.apply_symm_apply]⟩
      left_inv := by
        rintro ⟨x, hx⟩
        apply Subtype.ext
        apply (pairEquiv p N).injective
        show pairEquiv p N ((pairEquiv p N).symm (y, (pairEquiv p N x).2)) = pairEquiv p N x
        rw [Equiv.apply_symm_apply]
        exact Prod.ext (by rw [pairEquiv_fst]; exact hx.symm) rfl
      right_inv := by
        intro b
        show (pairEquiv p N ((pairEquiv p N).symm (y, b))).2 = b
        rw [Equiv.apply_symm_apply] }
  rw [Fintype.card_congr f, ZMod.card]

/-! ## 5. The fibre over 0 is the Teichmüller set -/

theorem delta_modEq_zero_iff (p : ℕ) [Fact p.Prime] (N : ℕ) (x : ℤ) :
    delta p x ≡ 0 [ZMOD (p : ℤ) ^ N] ↔ x ^ p ≡ x [ZMOD (p : ℤ) ^ (N + 1)] := by
  rw [Int.modEq_zero_iff_dvd, Int.modEq_iff_dvd]
  show (p : ℤ) ^ N ∣ delta p x ↔ (p : ℤ) ^ (N + 1) ∣ D p x
  rw [D_eq_mul_delta, pow_succ', mul_dvd_mul_iff_left (p_ne_zero p)]

/-- TARGET 4, in the requested form. -/
theorem teichmuller_iff (p : ℕ) [Fact p.Prime] (N : ℕ) (x : ℤ) :
    D p x / p ≡ 0 [ZMOD (p : ℤ) ^ N] ↔ x ^ p ≡ x [ZMOD (p : ℤ) ^ (N + 1)] :=
  delta_modEq_zero_iff p N x

/-- TARGET 4 over `ZMod`: the fibre over `0` is `{x : x^p = x}`. -/
theorem deltaMod_eq_zero_iff (p N : ℕ) [Fact p.Prime] (x : ZMod (p ^ (N + 1))) :
    deltaMod p N x = 0 ↔ x ^ p = x := by
  conv_rhs => rw [← lift_cast p N x]
  rw [deltaMod, ZMod.intCast_zmod_eq_zero_iff_dvd, ← Int.cast_pow,
    ZMod.intCast_eq_intCast_iff]
  simp only [Nat.cast_pow]
  rw [← Int.modEq_zero_iff_dvd]
  exact delta_modEq_zero_iff p N _

/-- Corollary: there are exactly `p` Teichmüller points modulo `p^(N+1)`. -/
theorem card_teichmuller (p N : ℕ) [Fact p.Prime] :
    Fintype.card {x : ZMod (p ^ (N + 1)) // x ^ p = x} = p := by
  exact (Fintype.card_congr
    (Equiv.subtypeEquivRight fun x => (deltaMod_eq_zero_iff p N x).symm)).trans
    (card_fibre p N 0)

end PDerivation.Fibres

#print axioms PDerivation.Fibres.p_dvd_D
#print axioms PDerivation.Fibres.pow_dvd_add_pow_sub_pow
#print axioms PDerivation.Fibres.D_shift
#print axioms PDerivation.Fibres.delta_shift
#print axioms PDerivation.Fibres.shift_lemma
#print axioms PDerivation.Fibres.delta_modEq
#print axioms PDerivation.Fibres.well_defined
#print axioms PDerivation.Fibres.modEq_of_delta_modEq
#print axioms PDerivation.Fibres.deltaMod_intCast
#print axioms PDerivation.Fibres.pairMap_injective
#print axioms PDerivation.Fibres.pairMap_bijective
#print axioms PDerivation.Fibres.deltaMod_surjective
#print axioms PDerivation.Fibres.card_fibre
#print axioms PDerivation.Fibres.delta_modEq_zero_iff
#print axioms PDerivation.Fibres.teichmuller_iff
#print axioms PDerivation.Fibres.deltaMod_eq_zero_iff
#print axioms PDerivation.Fibres.card_teichmuller
