#!/usr/bin/env python3
"""Exact checks on the k x k grid for the card on family 167 (planar distances).

The grid {0..k-1}^2 with n = k^2 points ILLUSTRATES two statements and proves
nothing about them:

  * the weak pinned planar distance theorem (all but o(n) pins see at least
    n^(1-eps) distinct distances; no explicit rate is given), and
  * the power saving for planar unit distances (u(n) <= C n^beta, beta < 4/3).

Every count below is exact integer arithmetic; only the exponents printed in
item 4 are floating point, and they are labels, not checks.

  python3 tools/check_pinned_distances.py              # real checks
  python3 tools/check_pinned_distances.py --mutants    # real checks + two mutants
  python3 tools/check_pinned_distances.py --json       # values for the page test

Exit 0 only when every real check passes (and, with --mutants, both mutants are
caught by the same expected values).
"""

import json
import math
import sys

EXPECTED = {
    "distinct_k10": 50,
    "distinct_k100": 3663,
    "top_k100": (1105, 98176),
    "r2_1105": 32,
}
SIZES = (10, 30, 100, 300)
PIN_SIZES = (10, 30, 100)
EPS = ((1, 10), (2, 10))          # eps = 0.1 and 0.2 as exact fractions
SAWIN = 1.014114                  # cited by the unit-distance paper

FAILURES = []


def check(label, ok):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
    if not ok:
        FAILURES.append(label)
    return ok


# ---------------------------------------------------------------- item 1 ---
def vector_range(k, mutant=None):
    """Absolute coordinates of difference vectors: 0..k-1 (|a| < k)."""
    if mutant == "off_by_one":
        return range(k - 1)       # deliberate error: drops |a| = k-1
    return range(k)


def distinct_squared(k, mutant=None):
    """Distinct nonzero a^2+b^2 over difference vectors with |a|,|b| < k."""
    r = vector_range(k, mutant)
    return len({a * a + b * b for a in r for b in r} - {0})


def distinct_squared_brute(k):
    pts = [(i, j) for i in range(k) for j in range(k)]
    seen = set()
    for idx, (x1, y1) in enumerate(pts):
        for x2, y2 in pts[idx + 1:]:
            seen.add((x1 - x2) ** 2 + (y1 - y2) ** 2)
    return len(seen)


# ---------------------------------------------------------------- item 2 ---
def pair_counts(k, mutant=None):
    """dict D -> number of UNORDERED pairs of grid points at squared distance D.

    Each vector (a, b) with |a|,|b| < k occurs (k-|a|)(k-|b|) times as an
    ordered pair; the four sign choices of (a, b) are counted by `mult`.
    """
    ordered = {}
    r = vector_range(k, mutant)
    for a in r:
        for b in r:
            if a == 0 and b == 0:
                continue
            mult = (2 if a else 1) * (2 if b else 1)
            d = a * a + b * b
            ordered[d] = ordered.get(d, 0) + mult * (k - a) * (k - b)
    if mutant == "ordered":
        return ordered            # deliberate error: ordered pairs, not halved
    out = {}
    for d, c in ordered.items():
        assert c % 2 == 0
        out[d] = c // 2
    return out


def top_distance(k, mutant=None):
    counts = pair_counts(k, mutant)
    best = max(counts.values())
    ties = sorted(d for d, c in counts.items() if c == best)
    return ties[0], best, ties


def pair_counts_brute(k):
    pts = [(i, j) for i in range(k) for j in range(k)]
    out = {}
    for idx, (x1, y1) in enumerate(pts):
        for x2, y2 in pts[idx + 1:]:
            d = (x1 - x2) ** 2 + (y1 - y2) ** 2
            out[d] = out.get(d, 0) + 1
    return out


def r2_brute(d):
    m = math.isqrt(d)
    return sum(1 for x in range(-m, m + 1) for y in range(-m, m + 1)
               if x * x + y * y == d)


def r2_jacobi(d):
    d1 = sum(1 for t in range(1, d + 1) if d % t == 0 and t % 4 == 1)
    d3 = sum(1 for t in range(1, d + 1) if d % t == 0 and t % 4 == 3)
    return 4 * (d1 - d3)


# ---------------------------------------------------------------- item 3 ---
def pinned_brute(k):
    """|D_x| for every pin x, by listing every other grid point."""
    prof = []
    for i in range(k):
        for j in range(k):
            s = {(i - x) ** 2 + (j - y) ** 2 for x in range(k) for y in range(k)}
            s.discard(0)
            prof.append(len(s))
    return prof


def pinned_symmetric(k):
    """|D_x| for every pin, using the reflection symmetry of the grid.

    From column i the horizontal offsets run over -i..k-1-i, so their absolute
    values are exactly 0..A with A = max(i, k-1-i) (reflection a -> -a).  So
    |D_x| depends only on (A, B) and equals the number of distinct nonzero
    a^2+b^2 with 0<=a<=A, 0<=b<=B.  For each A the set is grown row by row in
    B, so the whole table costs O(k^3) instead of O(k^4).
    """
    lo = (k - 1 + 1) // 2         # smallest possible A = ceil((k-1)/2)
    table = {}
    for A in range(lo, k):
        seen = set()
        for B in range(k):
            for a in range(A + 1):
                seen.add(a * a + B * B)
            if B >= lo:
                table[(A, B)] = len(seen - {0})
    return [table[(max(i, k - 1 - i), max(j, k - 1 - j))]
            for i in range(k) for j in range(k)]


def median2(values):
    """Twice the median (exact integer): sum of the two middle values for even n."""
    v = sorted(values)
    m = len(v)
    return 2 * v[m // 2] if m % 2 else v[m // 2 - 1] + v[m // 2]


def at_least_power(count, n, eps):
    """count >= n^(1-eps) exactly, eps = p/q:  count^q >= n^(q-p)."""
    p, q = eps
    return count ** q >= n ** (q - p)


def fmt_half(twice):
    return str(twice // 2) if twice % 2 == 0 else f"{twice // 2}.5"


# ---------------------------------------------------------------- runs -----
def run_items_1_2(mutant=None, verbose=True):
    """Items 1 and 2 with their asserted expected values. Returns failure count."""
    before = len(FAILURES)
    say = print if verbose else (lambda *a, **k: None)
    say("Item 1: distinct nonzero squared distances on the k x k grid")
    d10 = distinct_squared(10, mutant)
    d100 = distinct_squared(100, mutant)
    for k in SIZES:
        say(f"  k = {k:3d}  n = {k*k:6d}  distinct = {distinct_squared(k, mutant)}")
    check(f"k = 10 gives {EXPECTED['distinct_k10']} (got {d10})", d10 == EXPECTED["distinct_k10"])
    check(f"k = 100 gives {EXPECTED['distinct_k100']} (got {d100})", d100 == EXPECTED["distinct_k100"])
    say("Item 2: most repeated squared distance (unordered pairs)")
    for k in SIZES:
        d, c, ties = top_distance(k, mutant)
        say(f"  k = {k:3d}  D = {d:6d}  pairs = {c:,}  r2(D) = {r2_brute(d)}"
            + ("" if len(ties) == 1 else f"  (ties: {ties})"))
    d, c, _ = top_distance(100, mutant)
    check(f"k = 100: D = 1105 with 98,176 pairs (got D = {d}, {c:,})", (d, c) == EXPECTED["top_k100"])
    return len(FAILURES) - before


def run_real():
    print("=== real checks ===")
    run_items_1_2()

    print("  cross-checks against brute force over all point pairs:")
    for k in (10, 30):
        check(f"k = {k}: vector method distinct count = brute force",
              distinct_squared(k) == distinct_squared_brute(k))
        check(f"k = {k}: vector method pair counts = brute force (every D)",
              pair_counts(k) == pair_counts_brute(k))
    for k in SIZES:
        pc = pair_counts(k)
        check(f"k = {k}: pair counts sum to n(n-1)/2",
              sum(pc.values()) == k * k * (k * k - 1) // 2)

    print("  r2 of the most repeated distances, brute force vs Jacobi 4(d1 - d3):")
    for k in SIZES:
        d, _, _ = top_distance(k)
        rb, rj = r2_brute(d), r2_jacobi(d)
        check(f"k = {k}: D = {d}: r2 brute = {rb}, Jacobi = {rj}", rb == rj)
    check("r2(1105) = 32 (brute force)", r2_brute(1105) == EXPECTED["r2_1105"])
    check("r2(1105) = 32 (Jacobi)", r2_jacobi(1105) == EXPECTED["r2_1105"])

    print("Item 3: pinned profile |D_x| over all n pins")
    pins = {}
    for k in PIN_SIZES:
        sym = pinned_symmetric(k)
        if k <= 30:
            check(f"k = {k}: symmetric shortcut = brute force at all {k*k} pins",
                  sym == pinned_brute(k))
        check(f"k = {k}: no pin sees more than the grid's {distinct_squared(k)} distances",
              max(sym) <= distinct_squared(k))
        n = k * k
        med2 = median2(sym)
        fr = {}
        for eps in EPS:
            hit = sum(1 for c in sym if at_least_power(c, n, eps))
            fr[eps] = hit
        pins[k] = {"min": min(sym), "median2": med2, "max": max(sym), "hits": fr}
        print(f"  k = {k:3d}  n = {n:6d}  min = {min(sym)}  median = {fmt_half(med2)}"
              f"  max = {max(sym)}")
        for eps in EPS:
            p, q = eps
            print(f"      eps = {p/q:.1f}: n^(1-eps) = {n ** (1 - p/q):9.2f}   pins with"
                  f" |D_x| >= n^(1-eps): {fr[eps]}/{n} = {fr[eps]/n:.4f}")

    print("Item 4: unit distances after rescaling the most repeated distance to 1")
    print("  (finite-n exponents log(count)/log(n); NOT asymptotic exponents)")
    for k in SIZES:
        n = k * k
        _, c, _ = top_distance(k)
        print(f"  k = {k:3d}  n = {n:6d}  count = {c:9,d}  exponent = {math.log(c)/math.log(n):.6f}"
              f"   n^(4/3) = {n ** (4/3):14,.1f}   n^{SAWIN} = {n ** SAWIN:11,.1f}")
        check(f"k = {k}: count < n^(4/3) (exact: count^3 < n^4)", c ** 3 < n ** 4)
    return pins


def run_mutants():
    print("=== mutants (each must FAIL the expected values) ===")
    caught = 0
    for name, label in (("off_by_one", "vector range 0..k-2 instead of 0..k-1"),
                        ("ordered", "ordered pairs counted instead of unordered")):
        print(f"  mutant '{name}': {label}")
        saved = len(FAILURES)
        fails = run_items_1_2(mutant=name, verbose=False)
        del FAILURES[saved:]      # mutant failures are the desired outcome
        ok = fails > 0
        caught += ok
        print(f"  -> mutant '{name}' {'CAUGHT' if ok else 'NOT CAUGHT'} ({fails} expected values failed)")
    return caught


def json_values():
    out = {}
    for k in (10, 30):
        d, c, _ = top_distance(k)
        sym = pinned_symmetric(k)
        out[str(k)] = {
            "distinct": distinct_squared(k), "topD": d, "topPairs": c,
            "r2": r2_brute(d), "pinMin": min(sym), "pinMedian": median2(sym) / 2,
            "pinMax": max(sym),
            "pinHits01": sum(1 for v in sym if at_least_power(v, k * k, (1, 10))),
            "pinHits02": sum(1 for v in sym if at_least_power(v, k * k, (2, 10))),
            "pinProfile": sym,
        }
    return out


def main(argv):
    if "--json" in argv:
        print(json.dumps(json_values()))
        return 0
    run_real()
    real_ok = not FAILURES
    print(f"real checks: {'ALL PASS' if real_ok else 'FAILED: ' + '; '.join(FAILURES)}")
    if "--mutants" in argv:
        caught = run_mutants()
        print(f"mutants caught: {caught}/2")
        return 0 if real_ok and caught == 2 else 1
    return 0 if real_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
