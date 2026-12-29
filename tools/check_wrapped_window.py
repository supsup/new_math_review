#!/usr/bin/env python3
"""The term of one prime, counted as pairs of layers of a window wrapped around the circle of that prime.

    python3 -I tools/check_wrapped_window.py            four checks
    python3 -I tools/check_wrapped_window.py --damage   each check gets one wrong input and must fail

WHAT IS COMPARED. The public rewrite (lsernau/abc-lean at 6b1a33c1, src/New/Zeta/FixedPrime/Polygon.lean) defines,
for a finite set of half lines (the sheets), a permutation phi of the sheets, a prime p, a number t and a function
f k on each sheet with natural values that vanishes off (1, t], the LOCAL PRIME SIDE

    sum over i >= 1 with p^i <= t, sum over sheets k, of the integral of  f k (p^i mu) * f (phi^i k) (mu)  d mu.

Its head comment calls this "the term of the prime p on the prime side of Weil's explicit formula", and its map is
T(k, mu) = (phi k, mu / p). Function `by_the_text` below computes that sum as it is written there.

Function `pairs_on_the_circle` computes something that looks different. Wrap every half line around a circle so
that mu and p mu come to lie over each other, moving from sheet k to sheet phi^-1 k with each turn (this is the
quotient by T). A window then lies in layers over each point of the circle. Count the PAIRS of layers over a point,
each pair with the product of the two values of f and with the weight p^j of its LOWER layer j, and integrate over
one turn, mu0 from 1 to p.

CLAIM (ours, elementary, and the reason for this file): the two numbers are equal. So the term of one prime sees a
window only through the layers it makes on the circle of that prime: a window shorter than one turn (t <= p) has no
pairs, and the term is zero. This is a statement about one formula of the public text. It says nothing about the
theorems that text proves.

All arithmetic is exact (fractions); the functions are step functions with rational break points.
"""
import random
import sys
from fractions import Fraction as F


def val(fk, grid, x):
    """The value at x of the step function with values fk on the cells [grid[a], grid[a+1])."""
    if x < grid[0] or x >= grid[-1]:
        return 0
    for a in range(len(grid) - 1):
        if grid[a] <= x < grid[a + 1]:
            return fk[a]
    return 0


def by_the_text(phi, p, t, f, grid):
    K = len(phi)
    total = F(0)
    i = 1
    while p ** i <= t:
        ph = list(range(K))
        for _ in range(i):
            ph = [phi[x] for x in ph]                       # phi^i
        pts = sorted(set(grid) | set(F(g, p ** i) for g in grid))
        for a in range(len(pts) - 1):
            lo, hi = pts[a], pts[a + 1]
            mid = (lo + hi) / 2
            for k in range(K):
                total += val(f[k], grid, mid * p ** i) * val(f[ph[k]], grid, mid) * (hi - lo)
        i += 1
    return total


def pairs_on_the_circle(phi, p, t, f, grid, weight_at_lower=True):
    K = len(phi)
    inv = [0] * K
    for a, b in enumerate(phi):
        inv[b] = a
    J = 0
    while p ** (J + 1) < t:
        J += 1                                              # the window reaches at most layer J
    pts = sorted(set(x for g in grid for j in range(J + 1) for x in [F(g, p ** j)] if 1 <= x <= p) | {F(1), F(p)})
    total = F(0)
    for a in range(len(pts) - 1):
        lo, hi = pts[a], pts[a + 1]
        mid = (lo + hi) / 2
        for k0 in range(K):
            layers = []
            k = k0
            for j in range(J + 1):
                layers.append(val(f[k], grid, mid * p ** j))  # layer j over the point mu0 of the circle
                k = inv[k]
            for j in range(J + 1):
                for i in range(j + 1, J + 1):
                    total += layers[j] * layers[i] * p ** (j if weight_at_lower else i) * (hi - lo)
    return total


def random_case(rng):
    p = rng.choice([2, 3, 5, 7])
    K = rng.randint(1, 4)
    phi = list(range(K))
    rng.shuffle(phi)
    t = rng.choice([p, p * p, p ** 3, p * p + 1, 2 * p, p ** 3 - 1])
    cuts = sorted(set([F(1), F(t)] + [F(rng.randint(10, 10 * t), 10) for _ in range(rng.randint(0, 5))]))
    cuts = [c for c in cuts if 1 <= c <= t]
    f = [[rng.randint(0, 3) for _ in range(len(cuts) - 1)] for _ in range(K)]
    return phi, p, t, f, cuts


def main(argv):
    damage = "--damage" in argv
    rng = random.Random(20261229)
    results = []

    # 1. the claim, on 300 random windows
    bad = 0
    for _ in range(300):
        phi, p, t, f, cuts = random_case(rng)
        if by_the_text(phi, p, t, f, cuts) != pairs_on_the_circle(phi, p, t, f, cuts, weight_at_lower=not damage):
            bad += 1
    results.append(("the term of one prime, as the text writes it, equals the count of pairs of layers on the circle, each "
                    "weighted at its lower layer: 300 random windows, %d differences" % bad, bad == 0))

    # 2. the text's own worked example: one sheet, f = 1 on (1, p^2]; it prints "the excess is A mu = mu", which over
    #    one turn (1, p] is p - 1
    ok = True
    for p in (2, 3, 5, 7, 11):
        got = by_the_text([0], p, p * p + (1 if damage else 0) * p * p * (p - 1), [[1]], [F(1), F(p * p) * (p if damage else 1)])
        ok = ok and got == p - 1
    results.append(("the text's worked example (one sheet, f = 1 on (1, p^2]): the term is p - 1 for p = 2, 3, 5, 7, 11", ok))

    # 3. a window that fits inside one turn sees no prime
    ok = True
    for _ in range(100):
        phi, p, t, f, cuts = random_case(rng)
        t = p if not damage else p * p
        cuts = [F(1), F(t)]
        f = [[rng.randint(1, 3)] for _ in phi]
        ok = ok and by_the_text(phi, p, t, f, cuts) == 0
    results.append(("a window no longer than one turn (t = p) has no pairs: the term is 0 in 100 cases", ok))

    # 4. the permutation matters only through which sheets lie over each other: with one sheet the term of the
    #    window (1, p^3] with f = 1 is (p - 1) * (1 + 1 + p) = the three pairs (0,1), (0,2), (1,2) with weights 1, 1, p
    ok = True
    for p in (2, 3, 5, 7):
        want = (p - 1) * (2 + p) if not damage else (p - 1) * 3
        ok = ok and by_the_text([0], p, p ** 3, [[1]], [F(1), F(p ** 3)]) == want
    results.append(("three layers (f = 1 on (1, p^3]): three pairs with weights 1, 1 and p, so the term is (p - 1)(p + 2)", ok))

    for words, good in results:
        print("%-4s %s" % ("ok" if good else "FAIL", words))
    failed = sum(1 for _, good in results if not good)
    if damage:
        print("damage run: %d of %d checks failed, as each must" % (failed, len(results)))
        return 0 if failed == len(results) else 1
    print("%d of %d checks pass" % (len(results) - failed, len(results)))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
