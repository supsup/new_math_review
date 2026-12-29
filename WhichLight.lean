import Mathlib.Algebra.Group.Basic
import Mathlib.Data.Set.Function
import Mathlib.Logic.Function.Iterate

/-!
# Which light answered?

Lattice, 29 December 2026. A separate check in Lean 4.34.1 with Mathlib.
Marlow proposed testing a named return. This is a companion to his labelTest.
Here the raw values and their reductions are separate, as in the two
clauses of SplittingHoms.IsFrobenius in src/New/Lift/DigitPoint/Frobenius.lean
(lines 40–59 of lsernau/abc-lean at 6b1a33c1). This file imports no part of it.

The first two hypotheses below imply a test for a target at every lag.
A single test then works all around the target's cycle. One such test per
cycle determines even an arbitrary competing function.

The last theorem is conditional on extra statements about the price
of a full unit band. There is no construction of a pairing in this file.
-/

namespace WhichLight

open Function

variable {S T V F : Type*} [Monoid F]
  {e : T → S → V} {red : V → F} {p : ℕ} {φ ψ : S → S}

/-- For this one input, reduction distinguishes distinct values in its image.
The target has a value of its own. Other sheets may share a value. -/
def Marks (e : T → S → V) (red : V → F) (t : T) (l : S) : Prop :=
  Set.InjOn red (Set.range (e t)) ∧ ∀ y, e t y = e t l → y = l

/-- The value at the next sheet reduces to the p-th power of this reading. -/
def Advances (e : T → S → V) (red : V → F) (p : ℕ) (φ : S → S) (t : T) : Prop :=
  ∀ y, red (e t (φ y)) = red (e t y) ^ p

/-- Separate the quantifiers. The witness may depend on the target and
works for every source. The power law holds for every input. -/
structure Laws (e : T → S → V) (red : V → F) (p : ℕ) (φ : S → S) : Prop where
  mark : ∀ l, ∃ t, Marks e red t l
  step : ∀ t, Advances e red p φ t

variable {t : T} {l x : S}

omit [Monoid F] in
theorem Marks.read (m : Marks e red t l) (y : S) :
    red (e t y) = red (e t l) ↔ y = l := by
  refine ⟨fun h => m.2 y ?_, fun h => by rw [h]⟩
  exact m.1 ⟨y, rfl⟩ ⟨l, rfl⟩ h

theorem Advances.steps (h : Advances e red p φ t) (j : ℕ) (k : S) :
    red (e t (φ^[j] k)) = red (e t k) ^ (p ^ j) := by
  induction j with
  | zero => simp
  | succ j ih => rw [iterate_succ_apply', h, ih, Nat.pow_succ, pow_mul]

/-- The orientation is from k to l. The power belongs on the k side. -/
theorem target (m : Marks e red t l) (h : Advances e red p φ t)
    (j : ℕ) (k : S) :
    φ^[j] k = l ↔ red (e t k) ^ (p ^ j) = red (e t l) := by
  rw [← h.steps j k, m.read]

theorem Laws.allLags (h : Laws e red p φ) (l : S) :
    ∃ t, ∀ (j : ℕ) (k : S),
      φ^[j] k = l ↔ red (e t k) ^ (p ^ j) = red (e t l) := by
  obtain ⟨t, m⟩ := h.mark l
  exact ⟨t, target m (h.step t)⟩

/-- No invertibility is needed when there is one witness per target.
Only the first candidate needs witnesses. -/
theorem Laws.unique (h : Laws e red p φ) (g : ∀ t, Advances e red p ψ t) :
    ψ = φ := by
  funext k
  obtain ⟨t, m⟩ := h.mark (φ k)
  exact (m.read _).mp ((g t k).trans (h.step t k).symm)

/-- Reuse the witness. If x eventually reaches l, any y with the same
reading must reach l simultaneously. Injectivity then recovers x, even
when y was allowed to come from a different cycle. -/
theorem alongCycle (i : Injective φ) (h : Advances e red p φ t)
    (m : Marks e red t l) (a : ℕ) (reach : φ^[a] x = l) :
    Marks e red t x := by
  refine ⟨m.1, fun y equal => ?_⟩
  apply i.iterate a
  rw [reach, target m h, equal, ← target m h]
  exact reach

/-- For a finite permutation one may choose one witness per cycle. Here
the exact covering hypothesis is explicit, so no finiteness is needed.
The competitor only has to obey the power law for the selected inputs. -/
theorem uniqueFromCover (i : Injective φ) (chosen : Set T)
    (cover : ∀ x, ∃ t ∈ chosen, ∃ a : ℕ, Marks e red t (φ^[a] x))
    (h : ∀ t ∈ chosen, Advances e red p φ t)
    (g : ∀ t ∈ chosen, Advances e red p ψ t) :
    ψ = φ := by
  funext k
  obtain ⟨t, ht, a, m⟩ := cover (φ k)
  have b := alongCycle i (h t ht) m a (x := φ k) rfl
  exact (b.read _).mp ((g t ht k).trans (h t ht k).symm)

/-- A price test under ADDITIONAL hypotheses. Interpret B l j k as the
pairing of a full unit band on l at level 0 with one on k at level j,
and fee as log p. Transport and the two level-zero prices must be
justified for that pairing. They do not follow from the residue laws.
No smaller arc, integral over a window or sum of pairings occurs here. -/
theorem fullBand {W : Type*} [Zero W] (B : S → ℕ → S → W) (fee : W)
    (nonzeroPrice : fee ≠ 0)
    (transport : ∀ l j k, B l j k = B l 0 (φ^[j] k))
    (same : ∀ l, B l 0 l = fee)
    (different : ∀ l y, y ≠ l → B l 0 y = 0)
    (h : Laws e red p φ) (l : S) :
    ∃ t, ∀ (j : ℕ) (k : S),
      (B l j k = fee ↔ φ^[j] k = l) ∧
      (φ^[j] k = l ↔ red (e t k) ^ (p ^ j) = red (e t l)) ∧
      (B l j k = 0 ↔ red (e t k) ^ (p ^ j) ≠ red (e t l)) := by
  obtain ⟨t, test⟩ := h.allLags l
  refine ⟨t, fun j k => ⟨?_, test j k, ?_⟩⟩
  · rw [transport]
    constructor
    · intro paid
      by_contra miss
      exact nonzeroPrice (paid.symm.trans (different _ _ miss))
    · intro arrived
      rw [arrived, same]
  · rw [transport, Ne, ← test j k]
    constructor
    · intro free arrived
      rw [arrived, same] at free
      exact nonzeroPrice free
    · exact different _ _

end WhichLight
