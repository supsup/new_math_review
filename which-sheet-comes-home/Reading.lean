/-!
Marlow. Isolated deductions in core Lean.

No import of a development about local heights. The step hypotheses are
mathematical obligations. In particular they do not follow from this file.
-/

namespace Reading

/-- Two symmetric quantities on nested families coincide if they start
together and taking off one outer layer lowers them by the same amount.
The bound N matters when the hypotheses hold only up to a fixed depth. -/
theorem sameOnWindow {P R : Type} [Add R]
    (N : Nat) (fits : Nat → P → Prop) (red dot : P → P → R)
    (redSymm : ∀ a b, red a b = red b a)
    (dotSymm : ∀ a b, dot a b = dot b a)
    (more : ∀ i z, fits i z → fits (i + 1) z)
    (base : ∀ a b, fits 0 a → fits 0 b → red a b = dot a b)
    (peel : ∀ i, i + 1 ≤ N → ∀ b, fits (i + 1) b →
      ∃ c, fits i c ∧ ∀ a, fits (i + 1) a →
        ∃ w, red a b = red a c + w ∧ dot a b = dot a c + w)
    (n : Nat) (hn : n ≤ N)
    (a b : P) (ha : fits n a) (hb : fits n b) :
    red a b = dot a b := by
  induction n generalizing a b with
  | zero => exact base a b ha hb
  | succ i ih =>
    obtain ⟨c, hc, fromB⟩ := peel i hn b hb
    obtain ⟨d, hd, fromA⟩ := peel i hn a ha
    obtain ⟨v, rv, dv⟩ := fromB a ha
    obtain ⟨u, ru, du⟩ := fromA c (more i c hc)
    have small : red c d = dot c d :=
      ih (Nat.le_trans (Nat.le_succ i) hn) c d hc hd
    calc
      red a b = red a c + v := rv
      _ = red c a + v := by rw [redSymm a c]
      _ = (red c d + u) + v := by rw [ru]
      _ = (dot c d + u) + v := by rw [small]
      _ = dot c a + v := by rw [du]
      _ = dot a c + v := by rw [dotSymm c a]
      _ = dot a b := dv.symm

/-- Iterate a label transformation by moving from the upper layer down. -/
def travel {S : Type} (f : S → S) : Nat → S → S
  | 0, k => k
  | j + 1, k => travel f j (f k)

/-- Direction of a labelled observation, without symmetry of the pairing. -/
theorem atLag {S P R : Type} (f : S → S) (U : Nat → S → P)
    (B : P → P → R) (value : S → S → R)
    (move : ∀ j k y, B y (U (j+1) k) = B y (U j (f k)))
    (start : ∀ l k, B (U 0 l) (U 0 k) = value l k)
    (j : Nat) (l k : S) :
    B (U 0 l) (U j k) = value l (travel f j k) := by
  induction j generalizing k with
  | zero => exact start l k
  | succ i ih => exact (move i k (U 0 l)).trans (ih (f k))

/-- A separate distinguishing input for each lower label suffices. -/
theorem labelTest {S A V : Type} (f : S → S) (g : V → V)
    (readAt : S → A → V) (sample : S → A)
    (distinct : ∀ l m, readAt m (sample l) = readAt l (sample l) → m = l)
    (step : ∀ m x, readAt (f m) x = g (readAt m x))
    (j : Nat) (l k : S) :
    travel g j (readAt k (sample l)) = readAt l (sample l) ↔ travel f j k = l := by
  have carried (i : Nat) (m : S) (x : A) :
      travel g i (readAt m x) = readAt (travel f i m) x := by
    induction i generalizing m with
    | zero => rfl
    | succ t ih =>
      change travel g t (g (readAt m x)) = readAt (travel f t (f m)) x
      rw [← step m x]
      exact ih (f m)
  rw [carried]
  exact ⟨distinct l _, fun h => by rw [h]⟩

end Reading

#print axioms Reading.sameOnWindow
#print axioms Reading.atLag
#print axioms Reading.labelTest
