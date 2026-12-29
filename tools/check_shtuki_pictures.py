#!/usr/bin/env python3
"""A second opinion on the numbers of four picture pages: the_circle_of_a_prime.html, the_cost_of_sharing.html,
frobenius_on_the_q_line.html and the_window_on_the_circle.html. Each page checks its own arithmetic in the browser. This program computes the same closed
forms again, by other ways where it can (exact fractions and whole-number polynomials where the pages use floating point),
and shares no code with the pages.

A  the circle of a prime: the quotient of (sheets) x (mu > 0) by T(k, mu) = (phi(k), mu / p)
B  the cost of sharing: half the perimeter of the hull against the shortest tree, and the lines that cut a point set
C  Frobenius on the q-line: psi_n(q - 1) = [n]_q (q - 1), the legs, the fixed points, and [p]_q modulo p
D  the window on the circle: the term of one prime as the public text writes it, against the count of pairs of layers
   of the window wound around the circle of that prime, each pair weighted at its lower layer

Standard library only.
    python3 -I check_shtuki_pictures.py             all checks; exit code 0 only if all pass (a few seconds)
    python3 -I check_shtuki_pictures.py --damage    each check gets one wrong input and must fail; exit code 0 only if all fail
    python3 -I check_shtuki_pictures.py --json      print the reference numbers as JSON, for comparing with the pages
"""
import cmath
import json
import math
import random
import sys
from fractions import Fraction

DAMAGE = "--damage" in sys.argv[1:]
PRIMES = (2, 3, 5, 7, 11)
SQ3 = math.sqrt(3.0)


# ---------------------------------------------------------------- A: the circle of a prime
def partitions(n, largest=None):
    largest = n if largest is None else largest
    if n == 0:
        yield []
        return
    for k in range(min(n, largest), 0, -1):
        for rest in partitions(n - k, k):
            yield [k] + rest


def perm_of_type(parts):
    phi, at = [], 0
    for c in parts:
        phi += [at + (i + 1) % c for i in range(c)]
        at += c
    return phi


def orbits(phi):
    """The orbits of the powers of phi, by joining k with phi(k) (union-find; the pages walk the cycles instead)."""
    root = list(range(len(phi)))

    def find(k):
        while root[k] != k:
            root[k] = root[root[k]]
            k = root[k]
        return k
    for k, v in enumerate(phi):
        root[find(k)] = find(v)
    groups = {}
    for k in range(len(phi)):
        groups.setdefault(find(k), []).append(k)
    return list(groups.values())


def T(phi, p, x):
    k, mu = x
    return (phi[k], mu / p if not DAMAGE else mu * p)          # damage: multiply where the quoted formula divides


def reduce_exact(phi, p, x):
    """The point of the orbit of x with 1 < mu <= p, in exact fractions."""
    inv = [0] * len(phi)
    for k, v in enumerate(phi):
        inv[v] = k
    k, mu = x
    while mu > p:
        k, mu = phi[k], mu / p
    while mu <= 1:
        k, mu = inv[k], mu * p
    return (k, mu)


def check_a1():
    worst, count = 0.0, 0
    for n in range(1, 9):
        for parts in partitions(n):
            phi = perm_of_type(parts)
            sizes = sorted((len(o) for o in orbits(phi)), reverse=True)
            if DAMAGE:
                sizes[0] += 1                                    # damage: one ring is given a sheet too many
            for p in PRIMES:
                worst = max(worst, abs(sum(c * math.log(p) for c in sizes) - n * math.log(p)))
                count += 1
            if sorted(parts, reverse=True) != sizes and not DAMAGE:
                return False, "the orbits of %r are not its parts" % (parts,)
    return worst < 1e-12 and count == 330, "%d choices of sheets, cycles and prime; largest difference %.1e" % (count, worst)


def check_a2():
    tried = 0
    for parts in partitions(8):
        phi = perm_of_type(parts)
        size = {k: len(o) for o in orbits(phi) for k in o}
        for p in PRIMES:
            for k in range(8):
                x = (k, Fraction(17, 10))
                for i in range(1, size[k] + 1):
                    x = T(phi, p, x)
                    if i < size[k] and x[0] == k:
                        return False, "sheet %d came back too early" % k
                tried += 1
                if x[0] != k or x[1] * p ** size[k] != Fraction(17, 10):
                    return False, "T applied c times did not divide mu by p^c (cycles %r, p = %d)" % (parts, p)
    return True, "%d sheets followed, in exact fractions" % tried


def check_a3():
    rng, tried = random.Random(20261228), 0
    for parts in ([3, 1], [8], [4, 2, 2], [5, 3], [2, 2, 2, 1, 1], [1, 1, 1]):
        phi = perm_of_type(parts)
        size = {k: len(o) for o in orbits(phi) for k in o}
        for p in PRIMES:
            for _ in range(40):
                k, mu = rng.randrange(len(phi)), Fraction(rng.randrange(1, 4000), rng.randrange(1, 400))
                here = reduce_exact(phi, p, (k, mu))
                step = p if not DAMAGE else p + 1               # damage: scaling by p + 1 does not fit T
                same = [reduce_exact(phi, p, T(phi, p, (k, mu))) == here,                       # T moves no point of the quotient
                        reduce_exact(phi, p, (k, mu * step)) == reduce_exact(phi, p, (phi[k], mu)),   # scaling by p is phi
                        reduce_exact(phi, p, (k, mu * step ** size[k])) == here,                # p^c is a full turn
                        all(reduce_exact(phi, p, (k, mu * p ** j)) != here for j in range(1, size[k])),
                        1 < here[1] <= p]
                tried += 1
                if not all(same):
                    return False, "cycles %r, p = %d, sheet %d, mu = %s: %r" % (parts, p, k, mu, same)
    return True, "%d points in exact fractions: T moves nothing, scaling by p is phi, p^c is the first full turn" % tried


def check_a4():
    def series(p):
        x, total, term = (p - 1.0) / (p + 1.0), 0.0, (p - 1.0) / (p + 1.0)
        for k in range(1, 600, 2):
            total += term / k
            term *= x * x
        return 2 * total
    log = math.log if not DAMAGE else math.log10                # damage: the wrong base
    worst = max(abs(log(p) - series(p)) for p in PRIMES)
    return worst < 1e-13, "log p against a series, largest difference %.1e" % worst


def check_a5():
    pairs = [(p, q) for p in PRIMES for q in PRIMES if p != q]
    if DAMAGE:
        pairs.append((4, 2))                                     # damage: 4 = 2^2 is claimed to share no power with 2
    for p, q in pairs:
        if {p ** a for a in range(1, 15)} & {q ** b for b in range(1, 15)}:
            return False, "%d and %d share a power" % (p, q)
    return True, "no two different primes of the list share a power up to the 14th"


# ---------------------------------------------------------------- B: the cost of sharing
TRIANGLE = [(-0.5, -SQ3 / 6), (0.5, -SQ3 / 6), (0.0, SQ3 / 3)]
SQUARE = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
R = 1.25


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def hull_by_wrapping(pts):
    """Gift wrapping (the page uses a sorted chain)."""
    start = min(pts)
    out, cur = [], start
    while True:
        out.append(cur)
        nxt = None
        for q in pts:
            if q == cur:
                continue
            if nxt is None:
                nxt = q
                continue
            turn = (nxt[0] - cur[0]) * (q[1] - cur[1]) - (nxt[1] - cur[1]) * (q[0] - cur[0])
            if turn < -1e-15 or (abs(turn) <= 1e-15 and dist(cur, q) > dist(cur, nxt)):
                nxt = q
        cur = nxt
        if cur == start or len(out) > len(pts):
            return out


def perimeter(poly):
    return sum(dist(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def torricelli(A, B, C, wrong_side=False):
    """Length of the shortest tree of a triangle with all angles below 120 degrees: |AA'|, A' the far corner of the
    equilateral triangle on BC. In complex numbers: turn C about B by 60 degrees, to the side away from A."""
    a, b, c = complex(*A), complex(*B), complex(*C)
    cands = [b + (c - b) * cmath.exp(1j * s * math.pi / 3) for s in (1, -1)]
    far = max(cands, key=lambda z: abs(z - a))
    near = min(cands, key=lambda z: abs(z - a))
    return abs(a - (near if wrong_side else far))


def least_sum_by_search(A, B, C):
    """The least sum of distances to three points, by a nested search over the plane (the sum is convex)."""
    def f(x, y):
        return dist((x, y), A) + dist((x, y), B) + dist((x, y), C)

    def best_y(x):
        lo, hi = -2.0, 2.0
        for _ in range(100):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if f(x, m1) < f(x, m2):
                hi = m2
            else:
                lo = m1
        return f(x, (lo + hi) / 2)
    lo, hi = -2.0, 2.0
    for _ in range(100):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if best_y(m1) < best_y(m2):
            hi = m2
        else:
            lo = m1
    return best_y((lo + hi) / 2)


def kruskal(pts):
    """Length of the shortest tree with junctions only at the points (the page uses Prim)."""
    root = list(range(len(pts)))

    def find(k):
        while root[k] != k:
            k = root[k]
        return k
    total, used = 0.0, 0
    for d, i, j in sorted((dist(pts[i], pts[j]), i, j) for i in range(len(pts)) for j in range(i)):
        if find(i) != find(j):
            root[find(i)] = find(j)
            total += d
            used += 1
    return total, used


def check_b1():
    tri = TRIANGLE if not DAMAGE else [(1.1 * x, 1.1 * y) for x, y in TRIANGLE]      # damage: a triangle of side 1.1
    h = hull_by_wrapping(tri)
    return len(h) == 3 and abs(perimeter(h) / 2 - 1.5) < 1e-12, "half the perimeter of the triangle of side 1: %.12f" % (perimeter(h) / 2)


def check_b2():
    length = torricelli(*TRIANGLE, wrong_side=DAMAGE)            # damage: the equilateral triangle on the side of A
    search = least_sum_by_search(*TRIANGLE)
    return abs(length - SQ3) < 1e-12 and abs(search - SQ3) < 1e-9, \
        "shortest tree of the triangle of side 1: %.12f by Torricelli, %.9f by search, sqrt 3 = %.12f; tree / bound = %.6f" % (length, search, SQ3, length / 1.5)


def check_b3():
    t345 = [(0.0, 0.0), (0.4, 0.0), (0.0, 0.3)]
    wide = [(0.0, 0.0), (1.0, 0.0), (-0.9, 0.2)]
    a, b = torricelli(*t345), least_sum_by_search(*t345)
    two_sides = dist(wide[0], wide[1]) + dist(wide[0], wide[2])
    w = least_sum_by_search(*wide) if not DAMAGE else torricelli(*wide)              # damage: no 120 degree rule
    return abs(a - b) < 1e-9 and abs(w - two_sides) < 1e-9, "sides 3, 4, 5 scaled by 0.1: %.9f and %.9f; wide angle: %.9f against two sides %.9f" % (a, b, w, two_sides)


def width_integral(pts, steps=3600):
    turn = math.pi if not DAMAGE else 2 * math.pi                # damage: a full turn counts every line twice
    total = 0.0
    for i in range(steps):
        th = turn * (i + 0.5) / steps
        proj = [x * math.cos(th) + y * math.sin(th) for x, y in pts]
        total += max(proj) - min(proj)
    return total * turn / steps


def check_b4():
    w3, w2, w4 = width_integral(TRIANGLE), width_integral([(-0.4, 0.1), (0.4, 0.1)]), width_integral(SQUARE)
    return abs(w3 - 3) < 1e-5 and abs(w2 - 1.6) < 1e-5 and abs(w4 - 4) < 1e-5, "widths added up: %.6f, %.6f, %.6f (want 3, 1.6, 4)" % (w3, w2, w4)


def check_b5():
    rng, n = random.Random(382), 40000
    reach = R if not DAMAGE else 0.9 * R                         # damage: the offsets do not cover the disc
    sides = [(TRIANGLE[i], TRIANGLE[(i + 1) % 3]) for i in range(3)]
    branches = [((0.0, 0.0), P) for P in TRIANGLE]               # the junction of this triangle is its middle
    split = tree_hits = not_two = missed = 0
    for _ in range(n):
        th, off = math.pi * rng.random(), reach * (2 * rng.random() - 1)
        c, s = math.cos(th), math.sin(th)

        def side(P):
            return P[0] * c + P[1] * s - off
        signs = [side(P) > 0 for P in TRIANGLE]
        if all(signs) or not any(signs):
            continue
        split += 1
        h = sum(side(a) * side(b) < 0 for a, b in sides)
        k = sum(side(a) * side(b) < 0 for a, b in branches)
        tree_hits += k
        not_two += h != 2
        missed += k < 1
    f = split / n
    weight, err = 2 * math.pi * R * f, 2 * math.pi * R * math.sqrt(f * (1 - f) / n)
    tree, tree_err = math.pi * R * tree_hits / n, math.pi * R * 0.62 / math.sqrt(n)
    ok = abs(weight - 3) < 4 * err and abs(tree - SQ3) < 4 * tree_err and not_two == 0 and missed == 0
    return ok, "%d lines: cuts weigh %.4f +- %.4f (want 3), tree %.4f +- %.4f (want %.4f); cuts not crossing two sides: %d" % (n, weight, err, tree, tree_err, SQ3, not_two)


def check_b6():
    half = perimeter(hull_by_wrapping(SQUARE)) / 2
    span, used = kruskal(SQUARE)
    x = 0.5 - 1 / (2 * SQ3)                                      # the known shortest tree of the square: two junctions on the middle line
    J1, J2 = (-x, 0.0), (x, 0.0)
    steiner = dist(J1, J2) + dist(J1, SQUARE[0]) + dist(J1, SQUARE[3]) + dist(J2, SQUARE[1]) + dist(J2, SQUARE[2])
    cos_angle = ((SQUARE[0][0] - J1[0]) * (J2[0] - J1[0]) + (SQUARE[0][1] - J1[1]) * (J2[1] - J1[1])) / (dist(SQUARE[0], J1) * dist(J2, J1))
    want_span = 3.0 if not DAMAGE else 4.0                       # damage: a tree with a branch too many
    ok = abs(half - 2) < 1e-12 and abs(span - want_span) < 1e-12 and used == 3 and abs(steiner - (1 + SQ3)) < 1e-12 and abs(cos_angle + 0.5) < 1e-12 and half <= steiner <= span
    return ok, "square of side 1: half perimeter %.4f <= tree with two junctions %.6f (1 + sqrt 3) <= tree without %.4f" % (half, steiner, span)


# ---------------------------------------------------------------- C: Frobenius on the q-line (polynomials as lists of whole numbers, lowest power first)
def mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def bracket(n):
    return [1] * n                                               # [n]_q = 1 + q + ... + q^(n-1)


def psi(n, a):
    out = [0] * ((len(a) - 1) * n + 1)                           # q -> q^n
    for i, x in enumerate(a):
        out[i * n] = x
    return out


def divide_exact(a, b):
    a, q = list(a), [0] * (len(a) - len(b) + 1)
    for i in range(len(a) - len(b), -1, -1):
        q[i] = a[i + len(b) - 1] // b[-1]
        for j, y in enumerate(b):
            a[i + j] -= q[i] * y
    assert not any(a), "division left a remainder"
    return q


def cyclotomic(n, memo={}):
    if n not in memo:
        f = [-1] + [0] * (n - 1) + [1]                           # q^n - 1
        for d in range(1, n):
            if n % d == 0:
                f = divide_exact(f, cyclotomic(d))
        memo[n] = f
    return memo[n]


def check_c1():
    for n in range(2, 13):
        b = bracket(n) if not DAMAGE else bracket(n + 1)         # damage: one term too many
        if trim(psi(n, [-1, 1])) != trim(mul(b, [-1, 1])):
            return False, "psi_%d(q - 1) is not [%d]_q (q - 1)" % (n, n)
    return True, "psi_n(q - 1) = [n]_q (q - 1) for n = 2 to 12, whole-number polynomials"


def check_c2():
    for m in range(1, 7):
        for n in range(1, 7):
            inner = psi(m, bracket(n)) if not DAMAGE else psi(m + 1, bracket(n))    # damage: [n] at q^(m+1)
            if trim(bracket(m * n)) != trim(mul(bracket(m), inner)):
                return False, "[%d]_q is not [%d]_q [%d]_(q^%d)" % (m * n, m, n, m)
    return True, "[mn]_q = [m]_q [n]_(q^m) for m, n = 1 to 6"


def check_c3():
    for n in range(2, 13):
        prod, first = [1], 2 if not DAMAGE else 1                # damage: the root q = 1 counted as a leg
        for d in range(first, n + 1):
            if n % d == 0:
                prod = mul(prod, cyclotomic(d))
        if trim(prod) != bracket(n):
            return False, "[%d]_q is not the product of the cyclotomic polynomials of the divisors above 1" % n
        legs = [cmath.exp(2j * math.pi * k / n) for k in range(1, n)]
        if max(abs(sum(z ** i for i in range(n))) for z in legs) > 1e-9:
            return False, "a leg of [%d]_q is not a root" % n
    return True, "the legs of [n]_q are the n-th roots of unity other than 1 (cyclotomic factors, and numerically), n = 2 to 12"


def check_c4():
    for n in range(2, 13):
        # q^n = q on the circle: count the turns theta in [0, 1) with n theta = theta modulo 1, in exact fractions
        fixed = [Fraction(k, n - 1) for k in range(n - 1)]
        if any((n * t - t) % 1 != 0 for t in fixed):
            return False, "a root of unity of order dividing %d is not fixed by psi_%d" % (n - 1, n)
        grid = [Fraction(k, 2520 * 11) for k in range(2520 * 11)]                    # every fraction with denominator up to 12 is on this grid
        count = sum(1 for t in grid if (n * t - t) % 1 == 0)
        want = n - 1 if not DAMAGE else n                        # damage: one fixed point too many
        if count != want or trim(psi(n, [0, 1])) != trim([0] * n + [1]):
            return False, "psi_%d has %d fixed points on the grid, not %d" % (n, count, want)
    return True, "psi_n fixes exactly the n - 1 roots of unity of order dividing n - 1, n = 2 to 12"


def power(a, k):
    out = [1]
    for _ in range(k):
        out = mul(out, a)
    return out


def check_c5():
    primes = [2, 3, 5, 7, 11] if not DAMAGE else [2, 3, 5, 7, 9, 11]                 # damage: 9 taken for a prime
    for n in range(2, 13):
        same = [c % n for c in power([-1, 1], n - 1)] == [c % n for c in bracket(n)]
        if same != (n in primes):
            return False, "[%d]_q and (q - 1)^%d modulo %d: %s" % (n, n - 1, n, "equal" if same else "not equal")
    for p in PRIMES:                                             # [p]_q = sum of C(p, k) (q - 1)^(k - 1): all but the last coefficient vanish modulo p
        coeffs = [0] * p
        for k in range(1, p + 1):
            term = [binom(p, k) * c for c in power([-1, 1], k - 1)]
            coeffs = [x + (term[i] if i < len(term) else 0) for i, x in enumerate(coeffs)]
        if coeffs != bracket(p) or [binom(p, k) % p for k in range(1, p + 1)] != [0] * (p - 1) + [1]:
            return False, "[%d]_q in powers of (q - 1)" % p
    return True, "[n]_q = (q - 1)^(n-1) modulo n exactly when n is prime, n = 2 to 12; in powers of q - 1 the coefficients of [p]_q are C(p, k)"


def binom(n, k):
    out = 1
    for i in range(k):
        out = out * (n - i) // (i + 1)
    return out


def check_c6():
    for n in range(2, 13):
        prod = 1.0
        for k in range(1, n):
            prod *= abs(1 - cmath.exp(2j * math.pi * k / n))
        want = n if not DAMAGE else n + 1                        # damage: [n] at q = 1 taken to be n + 1
        if abs(prod - want) > 1e-9 or sum(bracket(n)) != n:
            return False, "the product of the distances from 1 to the legs of [%d]_q is %.9f" % (n, prod)
    return True, "the distances from q = 1 to the legs multiply to n, which is [n]_q at q = 1"


def check_c7():
    worst = 0.0
    for n in range(2, 13):
        for i in range(1, 200):
            th = 2 * math.pi * i / 200.5
            q = cmath.exp(1j * th)
            horner = 0j
            for _ in range(n):
                horner = horner * q + 1
            closed = abs(math.sin(n * th / 2) / math.sin(th / 2)) if not DAMAGE else abs(math.sin(n * th) / math.sin(th))   # damage: the wrong closed form
            worst = max(worst, abs(abs(horner) - closed))
    return worst < 1e-9, "|[n]_q| on the circle is |sin(n theta / 2) / sin(theta / 2)|, largest difference %.1e" % worst


def check_c8():
    samples = [[1, 1], [1, -1, 1], [2, 3]]
    for p in PRIMES:
        for f in samples:
            lifted = psi(p, f) if not DAMAGE else psi(p + 1, f)   # damage: q -> q^(p+1) is not the p-th power modulo p
            if [c % p for c in trim(lifted)] != [c % p for c in trim(power(f, p))]:
                return False, "psi_%d(f) is not f^%d modulo %d for f = %r" % (p, p, p, f)
    for n in (4, 6, 9):
        if [c % n for c in psi(n, [1, 1])] == [c % n for c in power([1, 1], n)]:
            return False, "psi_%d(1 + q) = (1 + q)^%d modulo %d, though %d is not a prime" % (n, n, n, n)
    return True, "psi_p(f) = f^p modulo p for p = 2, 3, 5, 7, 11 and three sample polynomials; not so for n = 4, 6, 9"


def check_c9():
    def same_mod(n, r):
        return [c % r for c in power([-1, 1], n - 1)] == [c % r for c in bracket(n)]
    yes = [(4, 2), (8, 2), (9, 3)]                               # a power of a prime, modulo that prime
    no = [(6, 2), (6, 3), (10, 2), (10, 5), (12, 2), (12, 3), (4, 4), (8, 8), (9, 9)]
    if DAMAGE:
        yes.append((6, 2))                                       # damage: 6 is claimed to behave like a power of 2
    for n, r in yes:
        if not same_mod(n, r):
            return False, "[%d]_q is not (q - 1)^%d modulo %d" % (n, n - 1, r)
    for n, r in no:
        if same_mod(n, r):
            return False, "[%d]_q is (q - 1)^%d modulo %d" % (n, n - 1, r)
    return True, "[4] and [8] are powers of q - 1 modulo 2, [9] modulo 3, though not modulo 4, 8, 9; [6], [10], [12] modulo no prime that divides them"


# ---------------------------------------------------------------- D: the window on the circle (exact fractions)
# A window is (phi, p, grid, f): grid holds the break points as fractions, from 1 up to the top t, and f[k][a] is the
# value of f on sheet k for mu in (grid[a], grid[a+1]]. This code is written for this file and shares nothing with the
# page or with the write-up's own program.
def step_value(fk, grid, x):
    if x <= grid[0] or x > grid[-1]:
        return 0
    for a in range(len(grid) - 1):
        if x <= grid[a + 1]:
            return fk[a]
    return 0


def term_by_the_text(phi, p, grid, f):
    """Sum over i >= 1 with p^i <= t and over the sheets k of the integral of f_k(p^i mu) * f_(phi^i k)(mu) d mu."""
    total, i, power = Fraction(0), 1, list(range(len(phi)))
    while p ** i <= grid[-1]:
        power = [phi[x] for x in power]                          # phi^i
        cuts = sorted(set(grid) | set(g / p ** i for g in grid))
        for lo, hi in zip(cuts, cuts[1:]):
            mid = (lo + hi) / 2
            for k in range(len(phi)):
                total += step_value(f[k], grid, mid * p ** i) * step_value(f[power[k]], grid, mid) * (hi - lo)
        i += 1
    return total


def pairs_of_layers(phi, p, grid, f, upper=False):
    """Over the point mu0 of the first turn of sheet k0, layer j is the point mu0 p^j of the sheet phi^-j k0.
    Every pair of layers j < i counts with its two values of f and with p^j (or p^i if upper), over one turn."""
    inv = [0] * len(phi)
    for k, v in enumerate(phi):
        inv[v] = k
    top = 0
    while p ** (top + 1) < grid[-1]:
        top += 1
    cuts = sorted({Fraction(1), Fraction(p)} | {g / p ** j for g in grid for j in range(top + 1) if 1 < g / p ** j < p})
    total = Fraction(0)
    for lo, hi in zip(cuts, cuts[1:]):
        mid = (lo + hi) / 2
        for k0 in range(len(phi)):
            values, k = [], k0
            for j in range(top + 1):
                values.append(step_value(f[k], grid, mid * p ** j))
                k = inv[k]
            for j in range(top + 1):
                for i in range(j + 1, top + 1):
                    total += values[j] * values[i] * p ** (i if upper else j) * (hi - lo)
    return total


def random_window(rng):
    p = rng.choice([2, 3, 5, 7])
    phi = list(range(rng.randint(1, 4)))
    rng.shuffle(phi)
    top = rng.choice([p, p * p, p ** 3, p * p + 1, 2 * p, p ** 3 - 1])
    cuts = sorted({Fraction(1), Fraction(top)} | {Fraction(rng.randint(9, 8 * top - 1), 8) for _ in range(rng.randint(0, 5))})
    return phi, p, cuts, [[rng.randint(0, 3) for _ in cuts[1:]] for _ in phi]


def one_sheet(p, top):
    return [0], p, [Fraction(1), Fraction(top)], [[1]]


def check_d1():
    rng, bad = random.Random(4391), 0
    for _ in range(300):
        phi, p, grid, f = random_window(rng)
        bad += term_by_the_text(phi, p, grid, f) != pairs_of_layers(phi, p, grid, f, upper=DAMAGE)   # damage: the weight at the upper layer
    return bad == 0, "300 random windows: the text's formula against the pairs of layers, %d differences" % bad


def check_d2():
    rng = random.Random(4392)
    for _ in range(100):
        phi, p, _, _ = random_window(rng)
        top = p if not DAMAGE else p * p                         # damage: a window of two turns
        got = term_by_the_text(phi, p, [Fraction(1), Fraction(top)], [[rng.randint(1, 3)] for _ in phi])
        if got != 0:
            return False, "a window up to %d at the prime %d has the term %s" % (top, p, got)
    return True, "a window no longer than one turn (t = p) has the term 0, in 100 cases"


def check_d3():
    for p in PRIMES:
        got = term_by_the_text(*one_sheet(p, p * p if not DAMAGE else p ** 3))        # damage: the window (1, p^3]
        if got != p - 1 or pairs_of_layers(*one_sheet(p, p * p)) != p - 1:
            return False, "one sheet, f = 1 on (1, p^2], p = %d: %s" % (p, got)
    return True, "the text's example (one sheet, f = 1 on (1, p^2]) has the term p - 1 for p = 2, 3, 5, 7, 11"


def check_d4():
    for p in PRIMES:
        want = (p - 1) * (p + 2) if not DAMAGE else (p - 1) * 3  # damage: all three pairs weighted 1
        if term_by_the_text(*one_sheet(p, p ** 3)) != want or pairs_of_layers(*one_sheet(p, p ** 3)) != want:
            return False, "one sheet, f = 1 on (1, p^3], p = %d: %s" % (p, term_by_the_text(*one_sheet(p, p ** 3)))
    return True, "three layers (one sheet, f = 1 on (1, p^3]) have the term (p - 1)(p + 2)"


def check_d5():
    text, lower, upper = term_by_the_text(*one_sheet(3, 9)), pairs_of_layers(*one_sheet(3, 9)), pairs_of_layers(*one_sheet(3, 9), upper=True)
    want_upper = 6 if not DAMAGE else text                       # damage: the upper weight is claimed to give the term
    return text == 2 and lower == 2 and upper == want_upper, "p = 3, f = 1 on (1, 9]: the term is %s, the pairs weigh %s at the lower layer and %s at the upper" % (text, lower, upper)


def check_d6():
    for p in (2, 3, 5, 7):
        grid, f = [Fraction(1), Fraction(p ** 3)], [[1], [1], [1], [0], [0], [0]]
        one, two = term_by_the_text(perm_of_type([6]), p, grid, f), term_by_the_text(perm_of_type([3, 3]), p, grid, f)
        if DAMAGE:
            one, two = two, one                                  # damage: the two arrangements taken for each other
        if one != (p - 1) * (2 * p + 3) or two != (p - 1) * (3 * p + 6):
            return False, "six sheets, p = %d: %s on one ring, %s on two rings" % (p, one, two)
    return True, "six sheets with f = 1, 1, 1, 0, 0, 0 on (1, p^3]: (p - 1)(2p + 3) on one ring of six, (p - 1)(3p + 6) on two rings of three"


def check_d7():
    other = [3, 0, 4, 1, 5, 2]                                   # the rings (1 4 2)(3 5 6): 1 -> 4 -> 2 -> 1 and 3 -> 5 -> 6 -> 3
    if sorted(len(o) for o in orbits(other)) != [3, 3]:
        return False, "the second permutation is not of type 3 + 3"
    for p in (2, 3, 5, 7):
        grid, f = [Fraction(1), Fraction(p ** 3)], [[1], [1], [1], [0], [0], [0]]
        a, b = term_by_the_text(perm_of_type([3, 3]), p, grid, f), term_by_the_text(other, p, grid, f)
        want_b = (p - 1) * (p + 2) if not DAMAGE else (p - 1) * (3 * p + 6)          # damage: the cycle type is claimed to decide the term
        if a != (p - 1) * (3 * p + 6) or b != want_b or pairs_of_layers(other, p, grid, f) != b:
            return False, "p = %d: the rings (1 2 3)(4 5 6) give %s, the rings (1 4 2)(3 5 6) give %s" % (p, a, b)
    return True, "same type 3 + 3, other number: (1 2 3)(4 5 6) gives (p - 1)(3p + 6), (1 4 2)(3 5 6) gives (p - 1)(p + 2); 30 against 10 at p = 3"


def check_d8():
    r = Fraction(3, 2)                                           # no prime: the equality is bookkeeping and holds for any ratio above 1
    grid, f = [Fraction(1), r * r], [[1]]
    text, lower, upper = term_by_the_text([0], r, grid, f), pairs_of_layers([0], r, grid, f), pairs_of_layers([0], r, grid, f, upper=True)
    want = Fraction(1, 2) if not DAMAGE else Fraction(3, 4)      # damage: the upper weight is claimed to give the term
    rng, bad = random.Random(4394), 0
    for _ in range(100):
        phi = list(range(rng.randint(1, 4)))
        rng.shuffle(phi)
        ratio = rng.choice([Fraction(3, 2), Fraction(5, 3), Fraction(9, 4)])
        cuts = sorted({Fraction(1), ratio ** 3} | {Fraction(rng.randint(9, 80), 8) for _ in range(rng.randint(0, 4))})
        cuts = [c for c in cuts if c <= ratio ** 3]
        g = [[rng.randint(0, 3) for _ in cuts[1:]] for _ in phi]
        bad += term_by_the_text(phi, ratio, cuts, g) != pairs_of_layers(phi, ratio, cuts, g)
    return text == want and lower == Fraction(1, 2) and upper == Fraction(3, 4) and bad == 0, \
        "ratio 3/2, f = 1 on (1, 9/4]: the term is %s, the pairs weigh %s at the lower layer and %s at the upper; 100 random windows with ratios 3/2, 5/3, 9/4: %d differences" % (text, lower, upper, bad)


CHECKS = [("A1 ring lengths add up to sheets x log p", check_a1), ("A2 T applied c times", check_a2), ("A3 the quotient, and scaling on it", check_a3),
          ("A4 the logarithms", check_a4), ("A5 two primes share no power", check_a5),
          ("B1 the triangle: 3/2", check_b1), ("B2 the triangle: sqrt 3", check_b2), ("B3 other triangles", check_b3), ("B4 widths added up", check_b4),
          ("B5 thrown lines", check_b5), ("B6 the square", check_b6),
          ("C1 psi_n(q - 1) = [n]_q (q - 1)", check_c1), ("C2 [mn]_q", check_c2), ("C3 the legs", check_c3), ("C4 the fixed points", check_c4),
          ("C5 [p]_q modulo p", check_c5), ("C6 the product over the legs", check_c6), ("C7 the height over the circle", check_c7), ("C8 psi_p lifts Frobenius", check_c8), ("C9 powers of a prime, modulo that prime", check_c9),
          ("D1 the term is the count of pairs of layers", check_d1), ("D2 one turn has no pairs", check_d2), ("D3 the text's example", check_d3),
          ("D4 three layers", check_d4), ("D5 not the upper layer", check_d5), ("D6 one ring of six, two rings of three", check_d6),
          ("D7 the cycle type does not decide the term", check_d7), ("D8 no prime is needed", check_d8)]


def reference():
    """The numbers the pages can be compared with."""
    rings = {}
    for n in range(1, 9):
        for parts in partitions(n):
            sizes = sorted((len(o) for o in orbits(perm_of_type(parts))), reverse=True)
            for p in PRIMES:
                rings["%d|%s" % (p, "-".join(map(str, parts)))] = [c * math.log(p) for c in sizes]
    rng, cases = random.Random(4393), []
    for _ in range(40):
        phi, p, grid, f = random_window(rng)
        def pair(x):
            return [x.numerator, x.denominator]
        cases.append({"p": p, "phi": phi, "grid": [int(g * 8) for g in grid], "f": f, "text": pair(term_by_the_text(phi, p, grid, f)),
                      "pairs": pair(pairs_of_layers(phi, p, grid, f)), "upper": pair(pairs_of_layers(phi, p, grid, f, upper=True))})
    return {"window_cases": cases, "rings": rings, "triangle_half": perimeter(hull_by_wrapping(TRIANGLE)) / 2, "triangle_tree": torricelli(*TRIANGLE),
            "t345_tree": torricelli((0.0, 0.0), (0.4, 0.0), (0.0, 0.3)), "square_half": perimeter(hull_by_wrapping(SQUARE)) / 2, "square_span": kruskal(SQUARE)[0],
            "width_triangle": width_integral(TRIANGLE), "disc_radius": R,
            "bracket_times_q_minus_1": {str(n): trim(mul(bracket(n), [-1, 1])) for n in range(2, 13)},
            "q_minus_1_power": {str(n): power([-1, 1], n - 1) for n in range(2, 13)},
            "congruent_mod_n": {str(n): [c % n for c in power([-1, 1], n - 1)] == [c % n for c in bracket(n)] for n in range(2, 13)},
            "binomials": {str(p): [binom(p, k) for k in range(1, p + 1)] for p in PRIMES},
            "height": {str(n): [abs(math.sin(n * th / 2) / math.sin(th / 2)) for th in (0.3, 1.1, 2.9)] for n in range(2, 13)}}


def main():
    if "--json" in sys.argv[1:]:
        print(json.dumps(reference()))
        return 0
    passed = 0
    for name, fn in CHECKS:
        try:
            ok, note = fn()
        except Exception as e:                                   # a damaged input may also break a computation: that counts as failing
            ok, note = False, "stopped: %s: %s" % (type(e).__name__, e)
        passed += bool(ok)
        print(("ok   " if ok else "FAIL ") + name + ": " + note)
    if DAMAGE:
        print("damage run: %d of %d checks failed, as each must" % (len(CHECKS) - passed, len(CHECKS)))
        return 0 if passed == 0 else 1
    print("%d of %d checks pass" % (passed, len(CHECKS)))
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
