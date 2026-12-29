#!/usr/bin/env python3
"""The small exact tests of the crew's debate on section 9 of absolute_shtuki.md (29 December 2026), in one place.

    python3 -I tools/check_shtuki_debate.py            eight checks
    python3 -I tools/check_shtuki_debate.py --damage   each check gets one wrong input or one wrong expected value
                                                       and must fail

Each check is a control or a kill that one seat proposed against another seat's idea (section 12 of the page says who
proposed what). The two sides of the two identities come from the sibling programs check_wrapped_window.py (the term of
one prime as a count of pairs of layers) and check_polygon_step.py (one step up an orbit), which state where their
definitions were read in the public rewrite (lsernau/abc-lean at 6b1a33c1). Everything is exact: fractions and whole
numbers, no floating point.

What this is not. It checks our reading of a few definitions and some arithmetic of our own. It computes no local
pairing and no height, it runs nothing of the rewrite, and it says nothing about the theorems that text proves.
"""
import os
import random
import sys
from fractions import Fraction as F

DAMAGE = "--damage" in sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv, sys.argv = sys.argv, [sys.argv[0]]          # the siblings read --damage on import; they must not see ours
import check_polygon_step as STEP                   # noqa: E402
import check_wrapped_window as WIN                  # noqa: E402
sys.argv = _argv

TEXT = WIN.by_the_text
PAIRS = WIN.pairs_on_the_circle


def random_window(rng, ratios, sheets):
    a = rng.choice(ratios)
    K = rng.choice(sheets)
    phi = list(range(K))
    rng.shuffle(phi)
    t = rng.choice([a * a, a ** 3, F(7), F(9, 2)])
    cuts = sorted(set([F(1), F(t)] + [F(1) + (F(t) - 1) * F(rng.randint(1, 19), 20) for _ in range(rng.randint(0, 3))]))
    f = [[rng.randint(0, 2) for _ in range(len(cuts) - 1)] for _ in range(K)]
    return phi, a, t, f, cuts


def inverse(phi):
    inv = [0] * len(phi)
    for a, b in enumerate(phi):
        inv[b] = a
    return inv


# --- the cubic of check 7: arithmetic modulo (D, p) with D = x^3 + x^2 - 2x - 1, coefficients low degree first
D = [-1, -2, 1, 1]


def red(a, p):
    a = [c % p for c in a] + [0] * 3
    for d in range(len(a) - 1, 2, -1):
        c = a[d]
        if c:
            for i in range(4):
                a[d - 3 + i] = (a[d - 3 + i] - c * D[i]) % p
    return tuple(a[:3])


def mul(a, b, p):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] = (r[i + j] + x * y) % p
    return red(r, p)


def power(a, n, p):
    r, a = (1, 0, 0), red(list(a), p)
    while n:
        if n & 1:
            r = mul(r, a, p)
        a = mul(a, a, p)
        n >>= 1
    return r


def step_of_frobenius(p, labels):
    """By how many places the p-th power moves the labels x, x^2 - 2, 1 - x - x^2 (None if it does not permute them)."""
    L = [red(l, p) for l in labels]
    moves = set()
    for i, l in enumerate(L):
        q = power(l, p, p)
        if q not in L:
            return None
        moves.add((L.index(q) - i) % 3)
    return moves.pop() if len(moves) == 1 else None


def main():
    rng = random.Random(20261229)
    out = []

    # 1. Marlow's control on the pair count: no prime, no Frobenius. Ratio 3/2, one sheet, f = 1 on (1, 9/4].
    a, grid = F(3, 2), [F(1), F(9, 4)]
    text, pairs = TEXT([0], a, F(9, 4), [[1]], grid), PAIRS([0], a, F(9, 4), [[1]], grid)
    upper = PAIRS([0], a, F(9, 4), [[1]], grid, weight_at_lower=False)
    want = F(1, 2) if not DAMAGE else F(3, 4)
    out.append(("the pair count with the ratio 3/2 and no prime: the text's formula %s, pairs %s, with the upper weight %s "
                "(expected 1/2, 1/2, 3/4)" % (text, pairs, upper), text == pairs == want and upper == F(3, 4)))

    # 2. the same on random windows with ratios that are no primes and any permutation of 1 to 4 sheets
    n = bad = 0
    for _ in range(200):
        phi, a, t, f, cuts = random_window(rng, [F(3, 2), F(5, 4), F(7, 3)], [1, 2, 3, 4])
        n += 1
        bad += TEXT(phi, a, t, f, cuts) != PAIRS(inverse(phi) if DAMAGE else phi, a, t, f, cuts)
    out.append(("the pair count equals the text's formula for ratios 3/2, 5/4, 7/3 and any permutation: %d windows, %d unequal"
                % (n, bad), bad == 0))

    # 3. Lattice's equality, attacked: ratios that are no primes; and Confluence's kill (a larger bound n, points at or
    #    below 1 with no digit there and digits above)
    pts = bad = low = 0
    for i in range(110):
        if i < 60:
            a = rng.choice([F(3, 2), F(5, 4), F(7, 3), F(5, 2)])
            K = rng.randint(1, 3)
            phi = list(range(K))
            rng.shuffle(phi)
            t = rng.choice([a, a * a, a * a + F(1, 3), a ** 3, F(7), F(9, 2)])
            cuts = sorted(set([F(1), F(t)] + [F(1) + (F(t) - 1) * F(rng.randint(1, 19), 20) for _ in range(rng.randint(0, 3))]))
            f = [[rng.randint(0, 2) for _ in range(len(cuts) - 1)] for _ in range(K)]
            S = STEP.Setting(phi, a, t, f, cuts, lookahead=0 if DAMAGE else None)
        else:
            phi, p, t, f, cuts = STEP.random_setting(rng)
            S = STEP.Setting(phi, p, t, f, cuts, lookahead=0 if DAMAGE else None)
            S.n += rng.randint(1, 3)
            S.N = S.n * (S.L + 1)
        a = S.p
        mus = [F(1) + (F(S.t) * a - 1) * F(rng.randint(1, 59), 60) for _ in range(4)] + list(cuts) + [c / a for c in cuts]
        mus += [F(1), F(1, 2), F(2, 3), F(1) / a, F(1) / (a * a)]
        for mu in mus:
            for k in range(S.K):
                left, right = S.sides(k, mu)
                pts += 1
                bad += left != right
                low += mu <= 1 and S.val(k, mu) == 0 and S.A(k, mu) > 0
    out.append(("one step up an orbit stays an equality for ratios that are no primes, for a larger bound n, and at points "
                "at or below 1 with digits above (%d of those): %d points, %d unequal" % (low, pts, bad), bad == 0 and low > 0))

    # 4. Lattice's attack on a reading with one sheet: (0 1)(2 3) against (0 2)(1 3) on four sheets, p = 2
    A_, B_ = [1, 0, 3, 2], [2, 3, 0, 1]
    same_one = all(TEXT(A_, 2, t, [[1], [0], [0], [0]], [F(1), F(t)]) == TEXT(B_, 2, t, [[1], [0], [0], [0]], [F(1), F(t)])
                   for t in (2, 3, 4, 5, 8))
    two = [(TEXT(A_, 2, t, [[1], [1], [0], [0]], [F(1), F(t)]), TEXT(B_, 2, t, [[1], [1], [0], [0]], [F(1), F(t)])) for t in (3, 4, 5, 8)]
    want_two = [(1, 0), (2, 0), (F(7, 2), F(1, 2)), (8, 2)] if not DAMAGE else [(1, 1), (2, 0), (F(7, 2), F(1, 2)), (8, 2)]
    out.append(("(0 1)(2 3) against (0 2)(1 3): with one sheet lit the same term at every window tried; with two sheets lit "
                "they differ: %s at t = 3, 4, 5, 8" % ", ".join("%s against %s" % x for x in two), same_one and two == want_two))

    # 5. orientation: a directed 3-cycle against its reverse, p = 2; unequal windows tell them apart, equal ones do not
    grid = [F(1), F(2), F(3)]
    uneq = [[1, 1], [1, 0], [0, 0]]
    eq = [[1, 1], [1, 1], [0, 0]]
    fwd, rev = TEXT([1, 2, 0], 2, 3, uneq, grid), TEXT([2, 0, 1], 2, 3, uneq, grid)
    fwd2, rev2 = TEXT([1, 2, 0], 2, 3, eq, grid), TEXT([2, 0, 1], 2, 3, eq, grid)
    want = (F(1, 2), F(0)) if not DAMAGE else (F(1, 2), F(1, 2))
    out.append(("a 3-cycle against its reverse: %s against %s with unequal windows, %s against %s with equal ones"
                % (fwd, rev, fwd2, rev2), (fwd, rev) == want and fwd2 == rev2))

    # 6. the direction of the label law is forced by the text's formula: 'lower label = phi^lag (upper label)'
    n = same = differ = 0
    for _ in range(300):
        p = rng.choice([2, 3])
        K = rng.choice([3, 4, 5])
        phi = list(range(K))
        while True:
            rng.shuffle(phi)
            if any(phi[phi[i]] != i for i in range(K)):       # not an involution: phi and its inverse differ
                break
        t = rng.choice([p * p, p * p + 1, p ** 3])
        cuts = sorted(set([F(1), F(t)] + [F(rng.randint(10, 10 * t), 10) for _ in range(rng.randint(0, 3))]))
        f = [[rng.randint(0, 2) for _ in range(len(cuts) - 1)] for _ in range(K)]
        text = TEXT(phi, p, t, f, cuts)
        n += 1
        same += text == PAIRS(phi, p, t, f, cuts)
        differ += text != PAIRS(inverse(phi), p, t, f, cuts)
    floor = 100 if not DAMAGE else 301
    out.append(("the text's term equals the sum over pairs whose labels return in the direction lower = phi^lag(upper): "
                "%d of %d windows; with the direction reversed %d of %d differ" % (same, n, differ, n), same == n and differ >= floor))

    # 7. Marlow's cubic: the p-th power moves the three labels forward at 19, back at 31, not at all at 29; at 7 they collide
    labels = [[0, 1, 0], [-2, 0, 1], [1, -1, -1]]
    steps = dict((p, step_of_frobenius(p, labels)) for p in (19, 29, 31, 13, 41, 43))
    at7 = [sum(c * 2 ** i for i, c in enumerate(l)) % 7 for l in labels]          # the one root of D modulo 7 is 2
    triple = [(-8) % 7, 12 % 7, (-6) % 7, 1] == [c % 7 for c in D]               # (x - 2)^3 = x^3 - 6x^2 + 12x - 8
    want = {19: 1, 29: 0, 31: 2, 13: 0, 41: 0, 43: 0} if not DAMAGE else {19: 2, 29: 0, 31: 1, 13: 0, 41: 0, 43: 0}
    out.append(("the cubic x^3 + x^2 - 2x - 1 with labels x, x^2 - 2, 1 - x - x^2: the p-th power moves the labels by %s places "
                "at p = 19, 29, 31; modulo 7 the cubic is (x - 2)^3 and the three labels have the residues %s"
                % ([steps[19], steps[29], steps[31]], at7), steps == want and triple and at7 == [2, 2, 2]))

    # 8. Marlow's three numbers for the difference of two polygons, from the slope definitions only (no pairing computed):
    #    the integral over (p r, p^2 r] of the sum over l < N of (l + 1)(sigma_l(k, x) - sigma_l(phi k, x / p)) dx / x
    def gap(S, r):
        p = S.p
        lo, hi = F(p * r), F(p * p * r)
        br = set([lo, hi])
        for c in S.grid:
            for j in range(-4, 5):
                v = F(c) * F(p) ** j
                if lo < v < hi:
                    br.add(v)
        br = sorted(br)
        total = F(0)
        for a, b in zip(br, br[1:]):
            x = (a + b) / 2
            for k in range(S.K):
                total += sum((l + 1) * (S.sigma(l, k, x) - S.sigma(l, S.phi[k], x / p)) for l in range(S.N)) / x * (b - a)
        return total

    def pencil(S, r):
        p = S.p
        lo, hi = F(p * r), F(p * p * r)
        br = set([lo, hi])
        for c in S.grid:
            for j in range(-4, 5):
                v = F(c) * F(p) ** j
                if lo < v < hi:
                    br.add(v)
        br = sorted(br)
        total = F(0)
        for a, b in zip(br, br[1:]):
            x = (a + b) / 2
            for k in range(S.K):
                m = S.A(k, x) + S.val(k, x)
                total += (1 - F(1, p)) * F(m * (m + 1), 2) * (b - a)
        return total

    three = [gap(STEP.Setting([0], 2, 4, f, g), 1) for f, g in (([[1]], [F(1), F(4)]), ([[2]], [F(1), F(4)]), ([[1, 0]], [F(1), F(2), F(4)]))]
    n = bad = 0
    for _ in range(40):
        phi, p, t, f, cuts = STEP.random_setting(rng)
        S = STEP.Setting(phi, p, t, f, cuts)
        n += 1
        bad += gap(S, 1) != pencil(S, 1)
    want = [1, 3, 0] if not DAMAGE else [1, 2, 0]
    out.append(("the difference of two polygon starts, from the slopes: %s for f = 1, f = 2 and an empty top half (predicted 1, 3, 0); "
                "it equals (1 - 1/p) m(m+1)/2 integrated, on %d random settings with %d unequal" % (", ".join(str(x) for x in three), n, bad),
                three == want and bad == 0))

    for words, good in out:
        print("%-4s %s" % ("ok" if good else "FAIL", words))
    failed = sum(1 for _, good in out if not good)
    if DAMAGE:
        print("damage run: %d of %d checks failed, as each must" % (failed, len(out)))
        return 0 if failed == len(out) else 1
    print("%d of %d checks pass" % (len(out) - failed, len(out)))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
