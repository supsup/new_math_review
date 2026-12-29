#!/usr/bin/env python3
"""Is one step up an orbit an EQUALITY? A prediction made in the crew's debate, tried on the definitions.

    python3 -I tools/check_polygon_step.py            three checks
    python3 -I tools/check_polygon_step.py --damage   each check gets one wrong input and must fail

WHERE IT COMES FROM. The public rewrite (lsernau/abc-lean at 6b1a33c1, src/New/Zeta/FixedPrime/Polygon.lean) proves, at
every point x = (k, mu) of the sheets, the inequality `mul_add_polygonTail_le` (lines 221 to 232 of that file):

    f(x) * A(x) * min(mu, t)  +  G(x)   <=   sum over j < f(x) of Psi_j(x)  +  G(T x),        T(k, mu) = (phi k, mu / p)

with, in that file's own definitions (lines 62 to 105), for functions f k with natural values at most n that vanish
off (1, t], and L = the whole part of the logarithm of t in base p:
    A(k, mu)      the number of digits above x on its orbit: the sum over i < L of f(phi^-(i+1) k, p^(i+1) mu)
    sigma_l(x)    the slope: the largest min(nu, t) over the points T^m x = (., nu) with nu > 1 at which more than l
                  digits lie at the point and above it; 0 if there is none
    Psi_j(x)      the sum of sigma_l(x) over j <= l < N, with N = n (L + 1)
    G(x)          the tail: the sum of Psi_j(x) over A(x) <= j < N
Summed along orbits and integrated, this inequality is what bounds the term of one prime (the "local prime side") by
a pairing with the polygon Psi.

THE PREDICTION (Lattice, round 1 of the debate of 29 December 2026): under these hypotheses the inequality is an
equality at EVERY point. If so, this whole step is bookkeeping along the orbits, and what the argument has to prove
about one prime sits elsewhere, in the inequality between the polygon and the local pairing.
Lattice's control: with the look-ahead of A cut to nothing (A = 0 everywhere) on one filled sheet, p = 2, t = 4,
N = 3, the two sides at mu = 3 differ by 3/2.

This program computes both sides in exact fractions from the definitions above, written by us from the text of the
definitions. It checks our reading of four definitions and one statement. It proves nothing about the rewrite, and it
says nothing about the theorems that text proves.
"""
import random
import sys
from fractions import Fraction as F

DAMAGE = "--damage" in sys.argv[1:]


def ilog(p, t):
    """The whole part of log_p t, for whole numbers p >= 2 and t >= 1."""
    L = 0
    while p ** (L + 1) <= t:
        L += 1
    return L


class Setting:
    def __init__(self, phi, p, t, f, grid, lookahead=None):
        self.phi, self.p, self.t, self.f, self.grid = phi, p, t, f, grid
        self.K = len(phi)
        self.inv = [0] * self.K
        for a, b in enumerate(phi):
            self.inv[b] = a
        self.L = ilog(p, t)
        self.n = max(max(row) for row in f) or 1
        self.N = self.n * (self.L + 1)
        self.R = self.L if lookahead is None else lookahead     # how far A looks up the orbit (the text: L)

    def val(self, k, mu):
        g = self.grid
        if not (g[0] < mu <= g[-1]):                            # f lives on (1, t]: left-open, right-closed cells
            return 0
        for a in range(len(g) - 1):
            if g[a] < mu <= g[a + 1]:
                return self.f[k][a]
        return 0

    def A(self, k, mu):
        total, kk = 0, k
        for i in range(self.R):
            kk = self.inv[kk]                                   # phi^-(i+1) k
            total += self.val(kk, self.p ** (i + 1) * mu)
        return total

    def sigma(self, l, k, mu):
        best, kk, nu = F(0), k, F(mu)
        while nu > 1:                                           # the points T^m x with second coordinate above 1
            if l < self.A(kk, nu) + self.val(kk, nu):
                best = max(best, min(nu, F(self.t)))
            kk, nu = self.phi[kk], nu / self.p
        return best

    def Psi(self, j, k, mu):
        return sum((self.sigma(l, k, mu) for l in range(j, self.N)), F(0))

    def G(self, k, mu):
        return sum((self.Psi(j, k, mu) for j in range(self.A(k, mu), self.N)), F(0))

    def sides(self, k, mu):
        b, A = self.val(k, mu), self.A(k, mu)
        left = b * A * min(F(mu), F(self.t)) + self.G(k, mu)
        right = sum((self.Psi(j, k, mu) for j in range(b)), F(0)) + self.G(self.phi[k], F(mu) / self.p)
        return left, right


def random_setting(rng):
    p = rng.choice([2, 3, 5])
    K = rng.randint(1, 3)
    phi = list(range(K))
    rng.shuffle(phi)
    t = rng.choice([p, p + 1, p * p, p * p + 1, p ** 3, 2 * p * p])
    cuts = sorted(set([F(1), F(t)] + [F(rng.randint(10, 10 * t), 10) for _ in range(rng.randint(0, 4))]))
    f = [[rng.randint(0, 2) for _ in range(len(cuts) - 1)] for _ in range(K)]
    return phi, p, t, f, cuts


def main():
    rng = random.Random(20261229)
    results = []

    # 1. the prediction: equality at every point, on random settings, at random points and at every break point
    points = worst_gap = 0
    unequal = 0
    never_below = True
    for _ in range(120):
        phi, p, t, f, cuts = random_setting(rng)
        S = Setting(phi, p, t, f, cuts, lookahead=0 if DAMAGE else None)   # damage: A looks no further than itself
        mus = [F(rng.randint(1, 40 * t), 30) for _ in range(6)] + [c for c in cuts] + [c / p for c in cuts] + [F(1), F(1, 2), F(t) + 1]
        for mu in mus:
            for k in range(S.K):
                left, right = S.sides(k, mu)
                points += 1
                if left != right:
                    unequal += 1
                    worst_gap = max(worst_gap, abs(right - left))
                if left > right:
                    never_below = False
    results.append(("one step up the orbit is an EQUALITY at every point tried: %d points in 120 random settings, %d unequal"
                    % (points, unequal) + ("" if unequal == 0 else ", largest gap %s" % worst_gap), unequal == 0))

    # 2. Lattice's control: no look-ahead, one filled sheet, p = 2, t = 4, N = 3, at mu = 3: a gap of 3/2
    S = Setting([0], 2, 4, [[1]], [F(1), F(4)], lookahead=0)
    left, right = S.sides(0, F(3))
    want = F(3, 2) if not DAMAGE else F(1)
    results.append(("the control with the look-ahead cut off (one filled sheet, p = 2, t = 4, N = %d, mu = 3): the sides are %s and %s, "
                    "a gap of %s (predicted 3/2)" % (S.N, left, right, right - left), S.N == 3 and right - left == want))

    # 3. the text's own example in the head of the file: one sheet, f = 1 on (1, p^2]. On the orbit of mu in (1, p] the
    #    weights of the digits 0, 1 are 2 mu, mu at mu, and p mu + mu, mu at p mu; the excess A mu is mu.
    ok = True
    for p in (2, 3, 5):
        S = Setting([0], p, p * p, [[1]], [F(1), F(p * p)])
        for mu in (F(3, 2), F(p), F(5, 4)):
            if not (1 < mu <= p):
                continue
            lower = [S.Psi(0, 0, mu), S.Psi(1, 0, mu)]
            upper = [S.Psi(0, 0, p * mu), S.Psi(1, 0, p * mu)]
            want_lower = [2 * mu, mu] if not DAMAGE else [mu, mu]
            ok = ok and lower == want_lower and upper == [p * mu + mu, mu] and S.A(0, mu) * mu == mu and S.A(0, p * mu) == 0
    results.append(("the text's worked example: the weights of the digits 0 and 1 are 2 mu, mu at mu and p mu + mu, mu at p mu, "
                    "and the excess A mu is mu, for p = 2, 3, 5", ok))

    for words, good in results:
        print("%-4s %s" % ("ok" if good else "FAIL", words))
    failed = sum(1 for _, good in results if not good)
    if DAMAGE:
        print("damage run: %d of %d checks failed, as each must" % (failed, len(results)))
        return 0 if failed == len(results) else 1
    print("%d of %d checks pass" % (len(results) - failed, len(results)))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
