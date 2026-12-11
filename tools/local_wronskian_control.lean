/-
  local_wronskian_control.lean : a control that MUST FAIL to compile (core Lean 4.34.1).
  It restates the definitions of tools/local_wronskian.lean and asks Lean to prove the FALSE claim
  "a*b*c divides p*W_p(a,b)" at p = 2 for the triple 5 + 27 = 32. There 2*W_2(5,27) = 2970 and
  a*b*c = 4320, so the claim is false and `decide` must refuse it. If this file ever compiles,
  the definitions or the checker are wrong.
-/
def pδ (p : Nat) (x : Int) : Int := x - x ^ p
def pW (p : Nat) (a b : Int) : Int := pδ p a * b - a * pδ p b

example : (5 * 27 * 32 : Int) ∣ pW 2 5 27 := by decide
