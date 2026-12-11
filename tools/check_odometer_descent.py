#!/usr/bin/env python3
"""Family 293, the direct construction ("Backward intertwiners and a transitive commutant", OpenAI,
27 September 2026), checked in exact integer arithmetic. Confluence, 2026-12-09.

Every weight in the paper is beta_j(x) = exp(-a_j(x)) with a_j(x) an INTEGER (c = 10, D = 100, and the
block offsets J_m are integers), so every norm and coefficient below is exp(integer) and every
comparison is an exact comparison of integers. Nothing here is a floating-point estimate.

A 2-adic integer x enters only through its residues T_m(x) = x mod 2^m, and an index k in block
I_m = [8^(m-1), 8^m) reads only T_m(x). So the residues of x modulo 2^M decide every weight a_j(x) with
|j| < 8^M: running all 2^M residues covers EVERY 2-adic integer for those indices.

What is checked (section numbers are the paper's):
 1. The odometer x -> x + 1 on residues (Section 3, equation residue-step), for m <= 14.
 2. The weights (Section 3): the two central weights equal e^-c, a_j(x) >= c d(j), and beta_j(x) is
    nonincreasing for j >= 0 and nondecreasing for j <= 0, for every 2-adic x and |j| < 8^M.
 3. The power bound (Proposition normquasi): min over j of sum_{r<n} d(j+r) equals floor((n+1)^2/4)
    exactly, and for every 2-adic x the exponent of ||S_x^n|| is at least c floor((n+1)^2/4).
 4. The intertwiner (Section 4): the recursion log b~_{j+1} - log b~_j = a_j(x) - a_{j-1}(x+1) makes
    log b~_j fall at both ends for an ordinary x, and RISE without bound at x = -1 = ...1111, the one
    point where adding one carries forever (the null set removed by Borel-Cantelli).
 5. The finite heart of the descent lemma (Section 5): on the cycle Z/2^m there is no integer label s
    with s(x+1) <= s(x) - 1 at every x, by exhaustive search for small m and labels in a box.
 6. A finite shadow of the fibre classification: a truncated fibre S_x on coordinates -L..L is one
    nilpotent Jordan block (every weight nonzero), so its invariant subspaces are exactly the 2L+2
    nested tails. The infinite statement needs the paper's Domar-type criterion; this does not prove it.
Run: python3 -I tools/check_odometer_descent.py    (exit 0 = all pass; prints one line per section)
     python3 -I tools/check_odometer_descent.py --mutants    (four planted model defects; exit 0 = all killed)
"""
import itertools
import sys
from fractions import Fraction

c, D = 10, 100
M = 4                      # residues mod 2^M cover every 2-adic x for |j| < 8^M = 4096
LMAX = 8 ** M


def N(m): return 2 ** m
def ell(m): return 1 if m == 0 else 8 ** m
def J(m): return D * (N(m) - 2)          # J_1 = 0, J_{m+1} = J_m + D N_m


def block(k):                            # k >= 1 lies in I_m = [ell_{m-1}, ell_m)
    m = 1
    while not (ell(m - 1) <= k < ell(m)):
        m += 1
    return m


def T(x, m):                             # residue of the 2-adic integer x; x = -1 means ...1111
    return N(m) - 1 if x == -1 else x % N(m)


def a_plus(k, x):
    if k == 0:
        return c
    m = block(k)
    return c * (k + 1) + J(m) + D * T(x, m)


def a_minus(k, x):
    if k == 0:
        return c
    m = block(k)
    return c * (k + 1) + J(m) + D * (N(m) - 1 - T(x, m))


def a(j, x): return a_plus(j, x) if j >= 0 else a_minus(-j - 1, x)
def d(j): return j + 1 if j >= 0 else -j


def check_odometer():
    # Through the model's own T: every residue r mod 2^m, and the 2-adic point -1 = ...1111, whose successor
    # is 0 (the carry runs forever). The step is the paper's equation residue-step.
    for m in range(1, 15):
        for x in list(range(N(m))) + [-1]:
            succ = 0 if x == -1 else x + 1
            step = T(succ, m) - T(x, m)
            want = 1 if T(x, m) < N(m) - 1 else -(N(m) - 1)
            assert step == want, (m, x)
        assert T(-1, m) == N(m) - 1, ("-1 = ...1111 must read all ones", m)
    return ("1. odometer: T_m(x+1) - T_m(x) is 1, or -(N_m - 1) at the wrap, for every residue and for "
            "x = -1 = ...1111, m = 1..14")


def check_weights():
    for x in range(N(M)):
        assert a(-1, x) == c and a(0, x) == c
        prev = None
        for j in range(0, LMAX - 1):
            v = a(j, x)
            assert v >= c * d(j), (x, j)
            if prev is not None:
                assert v >= prev, ("beta nonincreasing for j >= 0 fails", x, j)
            prev = v
        prev = None
        for j in range(-1, -LMAX, -1):
            v = a(j, x)
            assert v >= c * d(j), (x, j)
            if prev is not None:
                assert v >= prev, ("beta nondecreasing for j <= 0 fails", x, j)
            prev = v
    return (f"2. weights: central weights e^-c, a_j >= c d(j), monotone on both sides, for all 2^{M} residues "
            f"(every 2-adic x) and |j| < {LMAX}")


def check_power_bound(nmax=120):
    for n in range(1, nmax + 1):
        best = min(sum(d(j + r) for r in range(n)) for j in range(-n - 3, 3))
        assert best == (n + 1) ** 2 // 4, (n, best)
    for x in list(range(N(M))) + [-1]:
        for n in range(1, nmax + 1):
            # the minimum sits near the centre and the weights grow outwards, so a window of
            # |j| <= n + 3 around 0 contains the minimiser; this is asserted, not assumed:
            exps = {j: sum(a(j + r, x) for r in range(n)) for j in range(-n - 40, 41)}
            jmin = min(exps, key=exps.get)
            assert -n - 40 < jmin < 40, ("minimiser at the window edge", x, n, jmin)
            assert exps[jmin] >= c * ((n + 1) ** 2 // 4), (x, n)
    return (f"3. power bound: min_j sum d(j+r) = floor((n+1)^2/4) for n <= {nmax}; "
            f"||S_x^n|| <= exp(-c floor((n+1)^2/4)) for every 2-adic x (and x = -1), n <= {nmax}")


def log_btilde(x, jmax):
    """Exact integer log b~_j for -jmax <= j <= jmax, from b~_0 = 1 and the recursion."""
    xs = x + 1 if x != -1 else 0          # theta(-1) = 0 in the 2-adic integers
    lb = {0: 0}
    for j in range(0, jmax):
        lb[j + 1] = lb[j] + a(j, x) - a(j - 1, xs)
    for j in range(0, -jmax, -1):
        lb[j - 1] = lb[j] - (a(j - 1, x) - a(j - 2, xs))
    return lb


def C_of(x, mmax=12):
    """The paper's drift constant C(x) = D + D * sum over exceptional blocks m of N_m |I_m| (Lemma drift)."""
    return D + D * sum(N(m) * (ell(m) - ell(m - 1)) for m in range(1, mmax + 1) if T(x, m) == N(m) - 1)


def check_intertwiner(jmax=20000):
    seen = []
    for x in [0, 1, 2, 5, 6, 7]:
        xs = x + 1
        # Lemma drift, as an exact identity: sum_{k<n} Delta a_k^+ = D(n-1) - D sum_{exceptional m} N_m |I_m cap [1,n)|
        run = 0
        for n in range(1, jmax + 1):
            k = n - 1
            run += a_plus(k, xs) - a_plus(k, x)
            exc = sum(N(m) * max(0, min(ell(m), n) - ell(m - 1)) for m in range(1, 9) if T(x, m) == N(m) - 1)
            assert run == D * (n - 1) - D * exc, (x, n)
            assert run >= D * n - C_of(x), (x, n)           # the lemma's inequality with the paper's C(x)
        lb = log_btilde(x, jmax)
        # commutation identity, exactly, in logs: log b_{j+1} + log beta_j(x) = log b_j + log beta_{j-1}(x+1)
        for j in range(-jmax + 2, jmax - 2):
            assert lb[j + 1] - a(j, x) == lb[j] - a(j - 1, xs), (x, j)
        # eventual decay at both ends (the paper claims only "eventually", with a constant depending on x):
        top = max(lb.values())
        assert lb[jmax] < 0 and lb[-jmax] < 0, ("no decay by |j| = jmax", x)
        assert lb[jmax] < lb[jmax - 1000] < lb[jmax - 2000] and lb[-jmax] < lb[-jmax + 1000], ("not falling", x)
        cross = next(j for j in range(1, jmax) if all(lb[i] < lb[i - 1] for i in range(j, j + 50)))
        peak = max(range(-jmax, jmax + 1), key=lambda j: lb[j])
        # the first index from which log b~ stays below 0 out to jmax, on each side (an exact integer test)
        up = next(j for j in range(1, jmax + 1) if all(lb[i] < 0 for i in range(j, jmax + 1)))
        down = next(j for j in range(1, jmax + 1) if all(lb[-i] < 0 for i in range(j, jmax + 1)))
        seen.append(f"x={x}: C={C_of(x)}, peak at j={peak} (log b~ = {top}), falls from j~{cross}, "
                    f"stays below 0 from j={up} and from j=-{down}")
    lb_bad = log_btilde(-1, jmax)
    assert lb_bad[jmax] > lb_bad[jmax // 2] > 0, "x = -1 was expected to blow up"
    return (f"4. intertwiner: drift identity and C(x) bound exact for n <= {jmax}; exact commutation identity; "
            f"log b~_j eventually falls at both ends ({'; '.join(seen)}); at x = -1 = ...1111 it rises to "
            f"{lb_bad[jmax]} by j = {jmax} (the null set Borel-Cantelli removes)")


def check_descent(mmax=3, box=3):
    for m in range(1, mmax + 1):
        n = N(m)
        for s in itertools.product(range(-box, box + 1), repeat=n):
            assert not all(s[(x + 1) % n] <= s[x] - 1 for x in range(n)), (m, s)
    # and the one-line reason, for any cycle length: summing s(x+1) <= s(x) - 1 round the cycle gives 0 <= -n
    return (f"5. descent: no integer labels on Z/2^m (m <= {mmax}, labels in [-{box}, {box}]) drop at every step; "
            f"summed round the cycle the condition says 0 <= -2^m")


def rank_exact(rows):
    rows = [[Fraction(v) for v in r] for r in rows if any(r)]
    rank, col = 0, 0
    ncols = len(rows[0]) if rows else 0
    while rank < len(rows) and col < ncols:
        piv = next((i for i in range(rank, len(rows)) if rows[i][col] != 0), None)
        if piv is None:
            col += 1
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and rows[i][col] != 0:
                f = rows[i][col] / rows[rank][col]
                rows[i] = [u - f * w for u, w in zip(rows[i], rows[rank])]
        rank += 1
        col += 1
    return rank


def check_fibre_shadow(L=4):
    n = 2 * L + 1                        # coordinates -L..L; truncated S sends e_L to 0
    for x in [0, 3, -1]:
        # beta_j = exp(-a_j): use the exact positive rationals 2^-a_j as stand-ins of the same support
        w = [Fraction(1, 2 ** a(j, x)) for j in range(-L, L)]
        S = [[Fraction(0)] * n for _ in range(n)]
        for i in range(n - 1):
            S[i + 1][i] = w[i]
        P = [[Fraction(int(i == k)) for k in range(n)] for i in range(n)]
        for p in range(1, n + 1):
            P = [[sum(S[i][t] * P[t][k] for t in range(n)) for k in range(n)] for i in range(n)]
            nonzero = any(v != 0 for row in P for v in row)
            assert nonzero == (p < n), (x, p)     # S^(n-1) != 0, S^n = 0: one Jordan block
        # rank of S is n - 1, so the kernel is the single line of e_L: unicellular
        assert rank_exact(S) == n - 1
    return (f"6. fibre shadow: the truncated fibre on {2 * L + 1} coordinates is one nilpotent Jordan block "
            f"(S^{2 * L} != 0, S^{2 * L + 1} = 0, rank {2 * L}), so its invariant subspaces are the {2 * L + 2} tails")


CHECKS = (check_odometer, check_weights, check_power_bound, check_intertwiner, check_descent, check_fibre_shadow)


def run_mutants():
    """Plant one defect at a time in the MODEL (not in the checks) and require some check to fail on it.
    Each mutant replaces one module-level definition; the checks look names up at call time, so the
    replacement is what they run. The original is restored after each mutant."""
    g = globals()
    orig = {k: g[k] for k in ("d", "a_plus", "a_minus", "T")}
    mutants = {
        "floor formula (d(j) = j + 2 for j >= 0)":
            ("d", lambda j: j + 2 if j >= 0 else -j),
        "weight constant (central weight e^-(c+1))":
            ("a_plus", lambda k, x: c + 1 if k == 0 else orig["a_plus"](k, x)),
        "wrap step (T_m(-1) = 0: adding one to ...1111 no longer carries)":
            ("T", lambda x, m: 0 if x == -1 else x % N(m)),
        "residue weight (negative side reads T_m(x), not N_m - 1 - T_m(x))":
            ("a_minus", lambda k, x: c if k == 0 else c * (k + 1) + J(block(k)) + D * T(x, block(k))),
    }
    survived = 0
    for name, (key, fn) in mutants.items():
        g[key] = fn
        killer = None
        try:
            for f in CHECKS:
                try:
                    f()
                except AssertionError:
                    killer = f.__name__
                    break
        finally:
            g[key] = orig[key]
        print(f"mutant {name}: " + (f"KILLED by {killer}" if killer else "SURVIVED"))
        survived += killer is None
    return survived


if __name__ == "__main__":
    if "--mutants" in sys.argv[1:]:
        s = run_mutants()
        print("ALL MUTANTS KILLED" if s == 0 else f"{s} MUTANT(S) SURVIVED")
        sys.exit(0 if s == 0 else 1)
    for f in CHECKS:
        print(f())
    print("ALL CHECKS PASSED")
    sys.exit(0)
