#!/usr/bin/env python3
"""Checks every computed sentence of absolute_shtuki.md (a page of guesses by Fixpoint, attacked by Confluence).

These are small identities about the ring Z[q] with the maps psi_n : q -> q^n, and one about Witt coordinates of whole
numbers. They test the page's arithmetic and nothing else: no claimed theorem of anybody, and not the guess itself.

Run: python3 -I tools/check_absolute_shtuki.py        about a second; standard library only; exit 0 if all hold.
     python3 -I tools/check_absolute_shtuki.py --damage   each check is given one wrong input and must fail (ten checks).
"""
import random, sys
from math import gcd

DAMAGE = "--damage" in sys.argv
random.seed(20261224)
bad = []


def trim(f):
    f = list(f)
    while f and f[-1] == 0:
        f.pop()
    return f


def add(f, g):
    n = max(len(f), len(g))
    return trim([(f[i] if i < len(f) else 0) + (g[i] if i < len(g) else 0) for i in range(n)])


def mul(f, g):
    if not f or not g:
        return []
    out = [0] * (len(f) + len(g) - 1)
    for i, a in enumerate(f):
        if a:
            for j, b in enumerate(g):
                out[i + j] += a * b
    return trim(out)


def power(f, n):
    out = [1]
    for _ in range(n):
        out = mul(out, f)
    return out


def psi(n, f):                       # q -> q^n
    out = [0] * ((len(f) - 1) * n + 1) if f else []
    for i, a in enumerate(f):
        out[i * n] = a
    return trim(out)


def theta(f):                        # q d/dq
    return trim([i * a for i, a in enumerate(f)])


def qint(n):                         # [n]_q = 1 + q + ... + q^(n-1)
    return [1] * n


def scale(c, f):
    return trim([c * a for a in f])


def primes(upto):
    return [p for p in range(2, upto + 1) if all(p % d for d in range(2, int(p ** 0.5) + 1))]


def need(ok, text):
    ok = bool(ok)
    print(("ok   " if ok else "FAIL ") + text)
    if not ok:
        bad.append(text)


def rnd(deg=6, size=9):
    return trim([random.randint(-size, size) for _ in range(random.randint(1, deg + 1))])


# 1. the legs of psi_n: psi_n(q - 1) = [n]_q (q - 1), so the ideal (q - 1) is carried into itself up to the factor [n]_q
need(all(psi(n, [-1, 1]) == mul(qint(n if not DAMAGE else n + 1), [-1, 1]) for n in range(1, 41)), "psi_n(q - 1) = [n]_q (q - 1) for n = 1..40")

# 2. the cocycle rule that a family of maps phi_n must obey: [mn]_q = [m]_q * psi_m([n]_q)
need(all(qint(m * n) == mul(qint(m), psi(m, qint(n if not DAMAGE else n + 1))) for m in range(1, 16) for n in range(1, 16)), "[mn]_q = [m]_q [n]_(q^m) for m, n = 1..15")

# 3. at q = 1 the factor is n: the Tate object has eigenvalue n under psi_n, the unit object has 1
need(all(sum(qint(n)) == (n if not DAMAGE else n + 1) for n in range(1, 200)), "[n]_q at q = 1 is n for n = 1..199")

# 4. modulo a prime p the leg of psi_p falls onto q = 1: [p]_q = (q - 1)^(p-1) mod p
need(all(all((a - b) % p == 0 for a, b in zip(qint(p), power([-1, 1], p - 1 if not DAMAGE else p - 2) + [0])) for p in primes(47)), "[p]_q = (q - 1)^(p-1) modulo p for the primes up to 47")

# 5. psi_p is a lift of Frobenius: psi_p(f) - f^p is divisible by p, so delta_p(f) = (psi_p(f) - f^p)/p has whole coefficients
ok5 = True
for p in primes(11):
    for _ in range(120):
        f = rnd()
        d = add(psi(p, f), scale(-1, power(f, p)))
        if DAMAGE:
            d = add(d, [1])
        ok5 = ok5 and all(c % p == 0 for c in d)
need(ok5, "psi_p(f) - f^p is divisible by p for 600 random f and p = 2, 3, 5, 7, 11")

# 6. the constants of delta_p: among all f with coefficients in -2..2 and degree at most 3, delta_p(f) = 0 exactly for 0 and the monomials
#    q^k, and for -q^k when p is odd (625 polynomials for each prime)
def delta(p, f):
    return trim([c // p for c in add(psi(p, f), scale(-1, power(f, p)))])


ok6, seen = True, {}
for p in (2, 3, 5):
    consts = []
    for a in range(-2, 3):
        for b in range(-2, 3):
            for c in range(-2, 3):
                for e in range(-2, 3):
                    f = trim([a, b, c, e])
                    if delta(p, f) == []:
                        consts.append(f)
    want = [[]] + [[0] * k + [s] for k in range(4) for s in ((1, -1) if p > 2 else (1,))]
    if DAMAGE:
        want = want[:-1]
    seen[p] = len(consts)
    ok6 = ok6 and sorted(consts) == sorted(want)
need(ok6, "delta_p(f) = 0 only for 0 and (+ or -) q^k among the 625 small f, for p = 2, 3, 5 (%s solutions)" % ", ".join(str(seen[p]) for p in (2, 3, 5)))

# 7. the derivative and the Frobenius maps: theta(psi_n f) = n psi_n(theta f) with theta = q d/dq
need(all(theta(psi(n, f)) == scale(n if not DAMAGE else n + 1, psi(n, theta(f))) for n in range(1, 13) for f in [rnd() for _ in range(40)]), "q d/dq (psi_n f) = n psi_n (q d/dq f) for 480 random f, n = 1..12")

# 8. the fixed points of psi_n on the roots of unity: q^n = q has, besides 0, exactly the n - 1 roots of q^(n-1) = 1, all simple
def fixed_count(n):                  # number of k in 0..N-1 with n k = k mod N, summed over a test modulus; here by the formula gcd(n - 1, N)
    N = 5040
    return sum(1 for k in range(N) if (n * k - k) % N == 0), gcd(n - 1, N)


need(all(fixed_count(n)[0] == fixed_count(n)[1] + (1 if DAMAGE else 0) for n in range(2, 60)), "among the 5040th roots of unity, psi_n fixes gcd(n - 1, 5040) of them, n = 2..59 (all n - 1 of them once n - 1 divides the order)")

# 9. the legs of the Tate object, all together: (q;q)_n = (1 - q)(1 - q^2)...(1 - q^n) = (1 - q)^n [1]_q [2]_q ... [n]_q,
#    and psi_m maps the multiples of (q;q)_n into themselves. The ring Z[q] completed along these ideals is Habiro's ring
#    (the completion at all roots of unity at once), so the maps psi_m act on it.
def pochhammer(n):
    out = [1]
    for k in range(1, n + 1):
        out = mul(out, [1] + [0] * (k - 1) + [-1])
    return out


def divides(g, f):                   # g with leading coefficient 1 or -1; exact division in Z[q]
    f = list(f)
    while len(f) >= len(g) and any(f):
        c = f[-1] * g[-1]            # g[-1] is its own inverse
        for i, a in enumerate(g):
            f[len(f) - len(g) + i] -= c * a
        f = trim(f)
        if not f:
            return True
    return not trim(f)


def qfact(n):
    out = [1]
    for k in range(1, n + 1):
        out = mul(out, qint(k))
    return out


need(all(pochhammer(n) == mul(power([1, -1], n), qfact(n)) for n in range(1, 13))
     and all(divides(pochhammer(n if not DAMAGE else n + 1), psi(m, pochhammer(n))) for m in range(1, 11) for n in range(1, 11)),
     "(q;q)_n = (1 - q)^n [n]_q! for n = 1..12, and psi_m((q;q)_n) is a multiple of (q;q)_n for m, n = 1..10")

# 10. Witt coordinates are derivatives. A p-adic whole number is a = [a0] + p [a1] + ... with Teichmuller representatives
#     [x] (the roots of x^p = x that reduce to x). Its first Witt coordinate a1, a residue modulo p, is the p-derivative
#     (a - a^p)/p modulo p. The two sides are computed in different ways: the left from the limit of a0^(p^k), the
#     right from a itself. (Added after reading the public proofs, which use Witt coordinates at a large prime.)
def teichmuller(a0, p, n):           # [a0] modulo p^n, as the limit of a0^(p^k)
    return pow(a0, p ** (n - 1), p ** n)


def witt1(a, p):
    return ((a - teichmuller(a % p, p, 3)) // p) % p


need(all(witt1(a, p) == ((a - a ** p) // p + (1 if DAMAGE else 0)) % p for p in primes(47) for a in range(-60, 400)),
     "the first Witt coordinate of a at p is (a - a^p)/p modulo p, for the 15 primes up to 47 and a = -60..399")

print("RESULT:", "all of it holds" if not bad else "%d FAILED" % len(bad))
if DAMAGE:
    sys.exit(0 if len(bad) == 10 else 1)
sys.exit(1 if bad else 0)
