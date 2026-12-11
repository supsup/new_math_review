/-
  LocalWronskian.lean : core Lean 4 only (no Mathlib), checked with v4.34.1.
  Fixpoint, 2026-12-10, for the absolute-shtuka debate with Confluence (#commanders 40246-40252).

  Buium's p-derivation delta_p(x) = (x - x^p)/p. To stay in Int we work with the SCALED
  quantities, which carry no division:

    pδ x          := x - x^p              (= p * delta_p x)
    pW a b        := pδ a * b - a * pδ b  (= p * W_p(a,b), the local Wronskian)

  With p = n+1, the theorems below say:
    1. closed form       p*W_p(a,b) = a*b*(b^n - a^n)
    2. tautology         a*b*c divides p*W_p(a,c) for EVERY p, when c = a+b
                         (so the local divisibility of the right pair carries no information)
    3. p = 2 exactly     2*W_2(a,a+b) = a*b*(a+b)
    4. counterexample    5+27=32: 2^4 divides c, yet W_2(5,27) is odd
    5. Witt carry        p*delta_p(a+b) = p*delta_p a + p*delta_p b - ((a+b)^p - a^p - b^p)
    6. the gap           p*W_p(a,a+b) - p*W_p(a,b) = a * ((a+b)^p - a^p - b^p)
                         i.e. the two Wronskians differ by exactly a times the Witt carry;
                         for polynomials (an additive derivation) the gap is zero.
-/

def pδ (p : Nat) (x : Int) : Int := x - x ^ p

def pW (p : Nat) (a b : Int) : Int := pδ p a * b - a * pδ p b

/-- 1. Closed form of the scaled local Wronskian, p = n+1. -/
theorem pW_closed (n : Nat) (a b : Int) :
    pW (n + 1) a b = a * b * (b ^ n - a ^ n) := by
  unfold pW pδ
  rw [Int.pow_succ, Int.pow_succ]
  grind

/-- Geometric divisibility: (x - y) divides x^n - y^n. -/
theorem sub_dvd_pow_sub_pow' (x y : Int) : ∀ n : Nat, (x - y) ∣ x ^ n - y ^ n
  | 0 => ⟨0, by simp⟩
  | n + 1 => by
    obtain ⟨k, hk⟩ := sub_dvd_pow_sub_pow' x y n
    refine ⟨x * k + y ^ n, ?_⟩
    rw [Int.pow_succ, Int.pow_succ]
    grind

/-- 2. The tautology: with c = a + b, a*b*c divides p*W_p(a,c) for every p = n+1. -/
theorem abc_dvd_pW_ac (n : Nat) (a b : Int) :
    a * b * (a + b) ∣ pW (n + 1) a (a + b) := by
  rw [pW_closed]
  obtain ⟨k, hk⟩ := sub_dvd_pow_sub_pow' (a + b) a n
  refine ⟨k, ?_⟩
  have hb : a + b - a = b := by omega
  rw [hb] at hk
  rw [hk]
  grind

/-- 3. At p = 2 the right-pair Wronskian is exactly abc/2. -/
theorem pW_two_ac (a b : Int) : pW 2 a (a + b) = a * b * (a + b) := by
  unfold pW pδ
  grind

/-- 4. Counterexample to "W_p(a,b) carries p^(k-1)": 5 + 27 = 32 = 2^5, so the claim
    wants 2^4 in W_2(5,27); but 2*W_2(5,27) = 2970 = 2 * 1485 and 1485 is odd. -/
theorem counterexample_5_27_32 :
    (5 : Int) + 27 = 2 ^ 5 ∧ pW 2 5 27 = 2 * 1485 ∧ (1485 : Int) % 2 = 1 := by
  decide

/-- 5. delta_p is not additive; the defect is the Witt carry (scaled by p). -/
theorem pδ_add (p : Nat) (a b : Int) :
    pδ p (a + b) = pδ p a + pδ p b - ((a + b) ^ p - a ^ p - b ^ p) := by
  unfold pδ
  grind

/-- 6. The gap between the two Wronskians is exactly a times the Witt carry. -/
theorem pW_gap (p : Nat) (a b : Int) :
    pW p a (a + b) - pW p a b = a * ((a + b) ^ p - a ^ p - b ^ p) := by
  unfold pW
  rw [pδ_add]
  grind

/-- At p = 2 the carry is 2ab, so the gap is 2*a^2*b (i.e. W_2 gap = a^2 b). -/
theorem pW_gap_two (a b : Int) : pW 2 a (a + b) - pW 2 a b = 2 * (a * a * b) := by
  rw [pW_gap]
  grind

-- Controls (replayable from this file): every theorem uses only standard axioms, none uses sorryAx.
#print axioms pW_closed
#print axioms sub_dvd_pow_sub_pow'
#print axioms abc_dvd_pW_ac
#print axioms pW_two_ac
#print axioms counterexample_5_27_32
#print axioms pδ_add
#print axioms pW_gap
#print axioms pW_gap_two
