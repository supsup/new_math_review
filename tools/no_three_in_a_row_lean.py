#!/usr/bin/env python3
"""no_three_in_a_row_lean.py MATH_REPO [--check]

Writes tools/no_three_in_a_row.lean from the two tables of the paper (the same two files that
tools/no_three_in_a_row_data.py reads): one Lean theorem for each of the 61 rows.

    python3 -I tools/no_three_in_a_row_lean.py /path/to/openai-math
    cd /path/to/a/Mathlib/project && lake env lean /path/to/tools/no_three_in_a_row.lean

A row says: n and n + k are powerful and n - k is not (k = 1 in table one, k = 2 in table two). Lean proves the two
factorizations n = a^2 b^3 and n + k = c^2 d^3, that the row's prime p divides n - k, and that p^2 does not. For the
rows whose prime is below 10^8 Lean also proves that p is prime, so the row is proved outright. For the others the
theorem takes "p is prime" as a hypothesis; the page's build tool checks those primes by a test that is a proof in
that range, and Lean does not.
With --check nothing is written; the exit code says whether the file is what this tool would write.
"""
import json, os, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PAPER = "preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/verification/computations"
SMALL = 10 ** 8

HEAD = '''import Mathlib

/-!
# No three in a row: the 61 near misses of the paper's two tables, checked by Lean

Written by `tools/no_three_in_a_row_lean.py` from the tables of the paper "The Erdos-Mollin-Walsh conjecture and gaps
in powerful progressions" (openai/math at revision 25d68c071, family 385). Do not edit by hand.

A row of table one is a pair `n`, `n + 1` of powerful numbers; a row of table two is a pair `n`, `n + 2`. In each
row one prime divides the third number, `n - 1` or `n - 2`, exactly once, so the third number is not powerful.
This file proves each row. It proves NOTHING about the paper's theorem: not that the tables are complete, and not
the inequality that makes them enough.

%(full)d of the %(rows)d rows are proved outright. The other %(hyp)d take the primality of their spoiling prime (%(digits)s
digits) as a hypothesis.
-/

namespace NoThreeInARow

/-- Every prime that divides `n` divides it at least twice. -/
def Powerful (n : ℕ) : Prop := ∀ p : ℕ, p.Prime → p ∣ n → p ^ 2 ∣ n

/-- A square times a cube is powerful. -/
theorem powerful_sq_mul_cube (a b : ℕ) : Powerful (a ^ 2 * b ^ 3) := by
  intro p hp h
  rcases (Nat.Prime.dvd_mul hp).mp h with h1 | h1
  · exact Dvd.dvd.mul_right (pow_dvd_pow_of_dvd (hp.dvd_of_dvd_pow h1) 2) _
  · exact Dvd.dvd.mul_left ((pow_dvd_pow_of_dvd (hp.dvd_of_dvd_pow h1) 2).trans (pow_dvd_pow b (by norm_num))) _

/-- A prime that divides `m` exactly once shows that `m` is not powerful. -/
theorem not_powerful_of_once {m p : ℕ} (hp : p.Prime) (h1 : p ∣ m) (h2 : ¬ p ^ 2 ∣ m) : ¬ Powerful m :=
  fun h => h2 (h p hp h1)

/-- One near miss: `n` and `n + k` are powerful and `n - k` is not. -/
structure NearMiss (k n : ℕ) : Prop where
  left : Powerful n
  right : Powerful (n + k)
  third : ¬ Powerful (n - k)

theorem row (k n a b c d p : ℕ) (hn : n = a ^ 2 * b ^ 3) (hm : n + k = c ^ 2 * d ^ 3) (hp : p.Prime)
    (h1 : p ∣ n - k) (h2 : ¬ p ^ 2 ∣ n - k) : NearMiss k n where
  left := by rw [hn]; exact powerful_sq_mul_cube a b
  right := by rw [hm]; exact powerful_sq_mul_cube c d
  third := not_powerful_of_once hp h1 h2

'''


def rows(repo):
    comp = os.path.join(repo, PAPER)
    out = []
    with open(os.path.join(comp, "verify", "pairs.tsv")) as f:
        f.readline()
        for line in f:
            n, a, b, c, d, p = (int(x) for x in line.split("\t")[:6])
            out.append((1, n, a, b, c, d, p))
    for b, n, y, d, p in json.load(open(os.path.join(comp, "step2", "pairs.json")))["pairs"]:
        b, n, y, d, p = int(b), int(n), int(y), int(d), int(p)
        a = round((n // b ** 3) ** 0.5)
        while a * a * b ** 3 < n:
            a += 1
        while a * a * b ** 3 > n:
            a -= 1
        out.append((2, n, a, b, y, d, p))
    for k, n, a, b, c, d, p in out:                       # the arithmetic Lean will be asked to confirm
        assert n == a * a * b ** 3 and n + k == c * c * d ** 3 and (n - k) % p == 0 and (n - k) % (p * p) != 0, n
    return sorted(out)


def text(repo):
    rs = rows(repo)
    hyp = [r for r in rs if r[6] >= SMALL]
    body = [HEAD % {"rows": len(rs), "full": len(rs) - len(hyp), "hyp": len(hyp), "digits": ", ".join(str(len(str(r[6]))) for r in hyp)}]
    count = {1: 0, 2: 0}
    for k, n, a, b, c, d, p in rs:
        count[k] += 1
        name = f"table{'One' if k == 1 else 'Two'}_row{count[k]:02d}"
        args = f"{k} {n} {a} {b} {c} {d} {p}"
        if p < SMALL:
            body.append(f"theorem {name} : NearMiss {k} {n} :=\n  row {args} (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)\n")
        else:
            body.append(f"theorem {name} (hp : Nat.Prime {p}) : NearMiss {k} {n} :=\n  row {args} (by norm_num) (by norm_num) hp (by norm_num) (by norm_num)\n")
    body.append("end NoThreeInARow\n\n#print axioms NoThreeInARow.tableOne_row01\n#print axioms NoThreeInARow.tableTwo_row01\n"
                f"#print axioms NoThreeInARow.tableOne_row{count[1]:02d}\n")
    return "\n".join(body), len(rs), len(hyp)


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    if len(args) != 1:
        sys.exit(__doc__)
    t, n, h = text(args[0])
    out = os.path.join(ROOT, "tools", "no_three_in_a_row.lean")
    if "--check" in sys.argv[1:]:
        same = os.path.exists(out) and open(out, encoding="utf-8").read() == t
        print("tools/no_three_in_a_row.lean is up to date" if same else "STALE: tools/no_three_in_a_row.lean differs from what this tool writes")
        sys.exit(0 if same else 1)
    open(out, "w", encoding="utf-8").write(t)
    print(f"wrote tools/no_three_in_a_row.lean: {n} rows, {n - h} proved outright, {h} with the primality of the spoiling prime as a hypothesis")


if __name__ == "__main__":
    main()
