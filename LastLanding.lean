import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Order.ConditionallyCompleteLattice.Indexed
import Mathlib.Logic.Function.Iterate
import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Data.Nat.Log

/-!
The last landing. A finite dissection by Lattice.

The finite dissection works in an additive commutative monoid. In the second
part the prices are real. It proves the local balance, gives the exact error
when it fails, and finds the least lookahead that works in every case.

See the accompanying note for the connection to the polygon of an orbit in
lsernau/abc-lean at 6b1a33c1. This file imports no part of that project.
It makes no assertion about integrals or local pairings.
-/

open Finset

namespace LastLanding

variable {M : Type*} [AddCommMonoid M]

/-- Weight of one column. Each price from this index onward appears once. -/
def column (s : ℕ → M) (N j : ℕ) : M :=
  ∑ i ∈ Ico j N, s i

/-- Total weight starting from a specified column. -/
def tail (s : ℕ → M) (N a : ℕ) : M :=
  ∑ j ∈ Ico a N, column s N j

/-- Upper digits, current digits, upper digits one step below. -/
def above (c : ℕ → ℕ) (R : ℕ) : ℕ := ∑ i ∈ range R, c (i+1)
def nextAbove (c : ℕ → ℕ) (R : ℕ) : ℕ := ∑ i ∈ range R, c i

/-- Only the top slot is omitted. Valid even with no lookahead. -/
theorem omitted (c : ℕ → ℕ) (R : ℕ) :
    nextAbove c R + c R = above c R + c 0 := by
  unfold nextAbove above
  rw [← sum_range_succ, sum_range_succ']

variable {s z : ℕ → M} {N a b C : ℕ} {w : M}

/-- Lift off a strip of width a in the sum for each j below b. -/
theorem cut_one (fits : a + b ≤ N) (front : ∀ i < a + b, s i = w)
    (j : ℕ) (hj : j < b) :
    column s N j = a • w + column s N (a+j) := by
  have part : (∑ i ∈ Ico j (a+j), s i) = a • w := by
    calc
      _ = ∑ _i ∈ Ico j (a+j), w := by
        refine sum_congr rfl (fun i hi => front i ?_)
        have := (mem_Ico.mp hi).2
        omega
      _ = _ := by simp
  unfold column
  rw [← sum_Ico_consecutive s (show j ≤ a+j by omega) (by omega : a+j ≤ N), part]

/-- The precise remainder before using any condition on the top slot. -/
theorem dissection (fits : a + b ≤ N) (start : C ≤ a + b)
    (front : ∀ i < a + b, s i = w) (rear : ∀ i ≥ a + b, s i = z i) :
    (∑ j ∈ range b, column s N j) + tail z N C =
      b • (a • w) + tail s N a + ∑ j ∈ Ico C (a+b), column z N j := by
  have read : (∑ j ∈ range b, column s N j) =
      b • (a • w) + ∑ j ∈ Ico a (a+b), column s N j := by
    calc
      _ = ∑ j ∈ range b, (a • w + column s N (a+j)) :=
        sum_congr rfl (fun j hj => cut_one fits front j (mem_range.mp hj))
      _ = _ := by simp [sum_add_distrib, sum_Ico_eq_sum_range]
  have same : (∑ j ∈ Ico (a+b) N, column s N j) =
      ∑ j ∈ Ico (a+b) N, column z N j := by
    refine sum_congr rfl (fun j hj => ?_)
    unfold column
    exact sum_congr rfl (fun i hi => rear i ((mem_Ico.mp hj).1.trans (mem_Ico.mp hi).1))
  unfold tail
  rw [read, ← sum_Ico_consecutive (column z N) start fits,
    ← sum_Ico_consecutive (column s N) (Nat.le_add_right a b) fits, same]
  ac_rfl

/-- If the omitted slot is occupied, the lower landing is dark. -/
theorem balance (c : ℕ → ℕ) (R : ℕ)
    (fits : above c R + c 0 ≤ N)
    (front : ∀ i < above c R + c 0, s i = w)
    (rear : ∀ i ≥ above c R + c 0, s i = z i)
    (dark : c R ≠ 0 → ∀ i, z i = 0) :
    c 0 • (above c R • w) + tail s N (above c R) =
      (∑ j ∈ range (c 0), column s N j) + tail z N (nextAbove c R) := by
  have h := omitted c R
  rw [dissection fits (by omega : nextAbove c R ≤ above c R + c 0) front rear]
  by_cases top : c R = 0
  · have eq : nextAbove c R = above c R + c 0 := by omega
    simp [eq]
  · simp [column, dark top]

/-! Now supply actual prices. A world may have any number of sheets.
The only geometric information used is the height law and recovering a point
after one step down. The bound on the count includes repeated digits.
-/
noncomputable section

structure Flight (X : Type*) where
  up : X → X
  down : X → X
  recover : ∀ x, up (down x) = x
  p : ℕ
  big : 1 < p
  t : ℕ
  radius : ℕ
  n : ℕ
  height : X → ℝ
  scale : ∀ x, height (up x) = p * height x
  count : X → ℕ
  bound : ∀ x, count x ≤ n
  support : ∀ x, count x ≠ 0 → 1 < height x ∧ height x ≤ t

namespace Flight

variable {X : Type*} (F : Flight X)

/-- The floor-log radius always fits. When t is a positive power of p, one can save a level. -/
theorem floor_log_fits (p t : ℕ) (hp : 1 < p) : t ≤ p^(p.log t+1) :=
  (Nat.lt_pow_succ_log_self hp _).le

def slots := F.n * (F.radius + 1)
def digit (x : X) (i : ℕ) := F.count (F.up^[i] x)
def high (x : X) := above (F.digit x) F.radius
def total (x : X) := F.high x + F.count x

def price (x : X) : ℝ :=
  if 1 < F.height x then min (F.height x) (F.t : ℝ) else 0

def offer (x : X) (i m : ℕ) : ℝ :=
  if i < F.total (F.down^[m] x) then F.price (F.down^[m] x) else 0

def slope (x : X) (i : ℕ) : ℝ := ⨆ m : ℕ, F.offer x i m

def G (x : X) : ℝ := tail (F.slope x) F.slots (F.high x)

theorem big_cast : (1 : ℝ) < F.p := by
  simpa using (Nat.cast_lt (α := ℝ)).mpr F.big

theorem pos : (0 : ℝ) < F.p := lt_trans zero_lt_one F.big_cast

theorem next_height (x : X) :
    (F.p : ℝ) * F.height (F.down x) = F.height x := by
  rw [← F.scale, F.recover]

theorem previous_height (x : X) (m : ℕ) :
    F.height (F.up^[m] x) = (F.p : ℝ)^m * F.height x := by
  induction m with
  | zero => simp
  | succ k ih =>
    rw [Function.iterate_succ_apply', F.scale, ih, pow_succ', mul_assoc]

theorem high_down (x : X) :
    F.high (F.down x) = nextAbove (F.digit x) F.radius := by
  unfold high above nextAbove
  refine sum_congr rfl (fun i _ => ?_)
  simp only [digit, Function.iterate_succ_apply, F.recover]

theorem fits (x : X) : F.high x + F.count x ≤ F.slots := by
  have h : F.high x ≤ F.radius * F.n := by
    calc
      F.high x ≤ ∑ _i ∈ range F.radius, F.n := by
        unfold high above digit
        exact sum_le_sum (fun i _ => F.bound (F.up^[i+1] x))
      _ = _ := by simp
  unfold slots
  rw [Nat.mul_add, Nat.mul_one, Nat.mul_comm F.n F.radius]
  exact Nat.add_le_add h (F.bound x)

/-- An occupied top forces the next step at or below the lower endpoint. -/
theorem dark_if_omitted (room : F.t ≤ F.p^(F.radius+1)) (x : X) (h : F.digit x F.radius ≠ 0) :
    F.height (F.down x) ≤ 1 := by
  have bound := (F.support (F.up^[F.radius] x) h).2
  rw [F.previous_height] at bound
  have hp : (F.t : ℝ) ≤ (F.p : ℝ)^(F.radius+1) := by
    simpa using (Nat.cast_le (α := ℝ)).mpr room
  rw [pow_succ] at hp
  have small : F.height x ≤ F.p :=
    le_of_mul_le_mul_left (bound.trans hp) (pow_pos F.pos _)
  apply le_of_mul_le_mul_left _ F.pos
  rw [F.next_height, mul_one]
  exact small

theorem price_nonneg (x : X) : 0 ≤ F.price x := by
  unfold price
  split
  · rename_i h
    exact le_min (zero_le_one.trans h.le) (Nat.cast_nonneg _)
  · exact le_rfl

theorem price_dark (x : X) (h : F.height x ≤ 1) : F.price x = 0 :=
  ite_eq_right (not_lt.mpr h)

theorem price_down (x : X) : F.price (F.down x) ≤ F.price x := by
  by_cases lit : 1 < F.height (F.down x)
  · have w : F.height (F.down x) ≤ F.height x := by
      calc
        _ ≤ (F.p : ℝ) * F.height (F.down x) :=
          le_mul_of_one_le_left (zero_le_one.trans lit.le) F.big_cast.le
        _ = _ := F.next_height x
    unfold price
    rw [ite_eq_left lit, ite_eq_left (lt_of_lt_of_le lit w)]
    exact min_le_min w le_rfl
  · rw [F.price_dark _ (le_of_not_gt lit)]
    exact F.price_nonneg _

theorem later (x : X) (m : ℕ) : F.price (F.down^[m] x) ≤ F.price x := by
  induction m with
  | zero => exact le_rfl
  | succ k ih =>
    rw [Function.iterate_succ_apply']
    exact (F.price_down _).trans ih

theorem offer_nonneg (x : X) (i m : ℕ) : 0 ≤ F.offer x i m := by
  unfold offer
  split
  · exact F.price_nonneg _
  · exact le_rfl

theorem offer_le (x : X) (i m : ℕ) : F.offer x i m ≤ F.price x := by
  unfold offer
  split
  · exact F.later x m
  · exact F.price_nonneg x

theorem bounded (x : X) (i : ℕ) : BddAbove (Set.range (F.offer x i)) :=
  ⟨F.price x, Set.forall_mem_range.mpr (F.offer_le x i)⟩

theorem slope_nonneg (x : X) (i : ℕ) : 0 ≤ F.slope x i :=
  (F.offer_nonneg x i 0).trans (le_ciSup (F.bounded x i) 0)

theorem slope_le (x : X) (i : ℕ) : F.slope x i ≤ F.price x :=
  ciSup_le (F.offer_le x i)

theorem front (x : X) (i : ℕ) (hi : i < F.total x) :
    F.slope x i = F.price x := by
  apply le_antisymm (F.slope_le x i)
  have hit : F.offer x i 0 = F.price x := ite_eq_left hi
  rw [← hit]
  exact le_ciSup (F.bounded x i) 0

theorem rear (x : X) (i : ℕ) (hi : F.total x ≤ i) :
    F.slope x i = F.slope (F.down x) i := by
  apply le_antisymm
  · refine ciSup_le ?_
    intro m
    cases m with
    | zero =>
      have miss : F.offer x i 0 = 0 := ite_eq_right (not_lt.mpr hi)
      rw [miss]
      exact F.slope_nonneg (F.down x) i
    | succ k => exact le_ciSup (F.bounded (F.down x) i) k
  · exact ciSup_le (fun m => le_ciSup (F.bounded x i) (m+1))

theorem dark (x : X) (h : F.height x ≤ 1) (i : ℕ) : F.slope x i = 0 :=
  le_antisymm ((F.slope_le x i).trans (F.price_dark x h).le) (F.slope_nonneg x i)

/-- The rectangle is paid at the uncapped height whenever it is nonempty. -/
theorem rectangle (x : X) :
    F.count x • (F.high x • F.price x) = F.count x • (F.high x • F.height x) := by
  by_cases b : F.count x = 0
  · simp [b]
  · obtain ⟨pos, top⟩ := F.support x b
    rw [price, ite_eq_left pos, min_eq_left top]

/-- The one-step balance, including all endpoint and empty cases. -/
theorem landing (room : F.t ≤ F.p^(F.radius+1)) (x : X) :
    F.count x • (F.high x • F.height x) + F.G x =
      (∑ j ∈ range (F.count x), column (F.slope x) F.slots j) + F.G (F.down x) := by
  rw [← F.rectangle x]
  unfold G
  rw [F.high_down]
  exact balance (F.digit x) F.radius (F.fits x) (F.front x) (F.rear x)
    (fun h => F.dark _ (F.dark_if_omitted room x h))

def leftSide (x : X) : ℝ :=
  F.count x • (F.high x • F.height x) + F.G x

def rightSide (x : X) : ℝ :=
  (∑ j ∈ range (F.count x), column (F.slope x) F.slots j) + F.G (F.down x)

/-- The exact error, even if the radius was too small. -/
theorem difference (x : X) :
    F.rightSide x = F.leftSide x +
      ∑ j ∈ Ico (F.high (F.down x)) (F.total x),
        column (F.slope (F.down x)) F.slots j := by
  have h : F.high (F.down x) + F.digit x F.radius = F.total x := by
    rw [F.high_down]
    exact omitted (F.digit x) F.radius
  unfold rightSide leftSide G
  rw [← F.rectangle x]
  exact dissection (F.fits x) (Nat.le_of_add_right_le h.le) (F.front x) (F.rear x)

/-- It suffices to have pebbles at the two endpoints of the missed span. -/
theorem strict (x : X) (lost : F.digit x F.radius ≠ 0) (lit : F.count (F.down x) ≠ 0) :
    F.leftSide x < F.rightSide x := by
  have h : F.high (F.down x) + F.digit x F.radius = F.total x := by
    rw [F.high_down]
    exact omitted (F.digit x) F.radius
  have hi : F.high (F.down x) < F.total x := by omega
  have hN : F.total x ≤ F.slots := F.fits x
  have ip : F.high (F.down x) < F.total (F.down x) :=
    Nat.lt_add_of_pos_right (Nat.pos_of_ne_zero lit)
  have hp : 0 < F.slope (F.down x) (F.high (F.down x)) := by
    rw [F.front _ _ ip, price, ite_eq_left (F.support _ lit).1, min_eq_left (F.support _ lit).2]
    exact lt_trans zero_lt_one (F.support _ lit).1
  have nn (j : ℕ) : 0 ≤ column (F.slope (F.down x)) F.slots j :=
    sum_nonneg (fun i _ => F.slope_nonneg _ i)
  rw [F.difference x]
  apply lt_add_of_pos_right
  apply lt_of_lt_of_le _ (single_le_sum (fun j _ => nn j) (mem_Ico.mpr ⟨le_rfl, hi⟩))
  exact lt_of_lt_of_le hp (single_le_sum (fun i _ => F.slope_nonneg (F.down x) i)
    (mem_Ico.mpr ⟨le_rfl, hi.trans_le hN⟩))

def filled (p t r : ℕ) (hp : 1 < p) : Flight ℝ where
  up u := p * u
  down u := u / p
  recover u := mul_div_cancel₀ u (Nat.cast_ne_zero.mpr (by omega : p ≠ 0))
  p := p
  big := hp
  t := t
  radius := r
  n := 1
  height u := u
  scale _ := rfl
  count u := if 1 < u ∧ u ≤ t then 1 else 0
  bound _ := by split <;> omega
  support u h := by
    by_contra no
    exact h (ite_eq_right no)

/-- If the geometric test fails, a filled single sheet already gives strictness. -/
theorem filled_strict (p t r : ℕ) (hp : 1 < p) (short : p^(r+1) < t) :
    ∃ x, (filled p t r hp).leftSide x < (filled p t r hp).rightSide x := by
  let F := filled p t r hp
  have big : (1 : ℝ) < p := by simpa using (Nat.cast_lt (α := ℝ)).mpr hp
  have pos : (0 : ℝ) < p := lt_trans zero_lt_one big
  have space : (p : ℝ)^(r+1) < t := by simpa using (Nat.cast_lt (α := ℝ)).mpr short
  let x : ℝ := t / (p : ℝ)^r
  have top : (p : ℝ)^r * x = t :=
    mul_div_cancel₀ _ (pow_pos pos r).ne'
  have ht : (1 : ℝ) < t :=
    lt_of_le_of_lt (one_le_pow₀ big.le) space
  have lo : 1 < x / p := by
    rw [one_lt_div pos]
    apply lt_of_mul_lt_mul_left _ (pow_nonneg pos.le r)
    rw [top, ← pow_succ]
    exact space
  have le : x / p ≤ t := by
    unfold x
    rw [div_div, ← pow_succ]
    exact div_le_self (Nat.cast_nonneg _) (one_le_pow₀ big.le)
  refine ⟨x, F.strict x ?_ ?_⟩
  · have hue : F.up^[r] x = t := by
      calc
        F.up^[r] x = (p : ℝ)^r * x := F.previous_height x r
        _ = _ := top
    change F.count (F.up^[r] x) ≠ 0
    rw [hue]
    simp [F, filled, ht]
  · change (if 1 < x / p ∧ x / p ≤ (t : ℝ) then (1 : ℕ) else 0) ≠ 0
    simp [lo, le]

/-- A uniform statement for every underlying type in the first universe. -/
def universal (p t r : ℕ) : Prop :=
  ∀ (Y : Type) (E : Flight Y), E.p = p → E.t = t → E.radius = r →
    ∀ y, E.leftSide y = E.rightSide y

theorem exact_cutoff (p t r : ℕ) (hp : 1 < p) :
    universal p t r ↔ t ≤ p^(r+1) := by
  constructor
  · intro all
    by_contra short
    obtain ⟨x, gap⟩ := filled_strict p t r hp (lt_of_not_ge short)
    exact gap.ne (all ℝ (filled p t r hp) rfl rfl rfl x)
  · intro room Y E ep et er y
    exact E.landing (by rw [ep, et, er]; exact room) y

/-- For integral ceilings this expression includes t = 0 and t = 1. -/
theorem least_radius (p t r : ℕ) (hp : 1 < p) :
    universal p t r ↔ p.log (t-1) ≤ r := by
  rw [exact_cutoff p t r hp]
  constructor
  · intro h
    have pos : 0 < p^(r+1) := pow_pos (by omega : 0 < p) _
    have h' := Nat.log_lt_of_lt_pow' (Nat.succ_ne_zero r)
      (by omega : t-1 < p^(r+1))
    omega
  · intro h
    have h' := Nat.lt_pow_of_log_lt hp (Nat.lt_succ_of_le h)
    change t-1 < p^(r+1) at h'
    omega

end Flight

end

end LastLanding

#print axioms LastLanding.Flight.landing
#print axioms LastLanding.Flight.least_radius
