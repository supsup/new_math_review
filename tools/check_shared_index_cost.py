#!/usr/bin/env python3
"""Checks for section 6 of absolute_shtuki.md: "half the perimeter of the convex hull, times the number of bits".

The collection's family 382 DEFINES the cost of an index shared between factors placed at points of the plane as half the
perimeter of the convex hull of the points times log2 of the number of values. This program checks our READING of that
definition, which is ours and not the paper's: the number is exactly what a count of straight cuts gives.

The argument. Lay wires in the plane, wire e with length len(e) and capacity cap(e) bits. A straight line that has points of
the set on both sides must be crossed by wires of total capacity at least n, if all the points are to share n bits. The lines
of the plane carry a natural measure (direction times offset). In that measure the lines crossing a segment of length L weigh
2 L (check 2), and the lines that split a point set weigh the perimeter of its convex hull (check 1, Cauchy's formula). So

    2 * sum of cap(e) len(e)  =  integral over lines of the capacity crossing the line  >=  n * perimeter,

and the cost of any wiring is at least n * perimeter / 2.

What is checked, with numbers:
 1. the lines that split a point set weigh the perimeter of its hull           (120 random sets, numerical integration)
 2. the lines that cross a segment of length L weigh 2 L                       (40 random segments)
 3. wires along the hull, each of capacity n/2, are crossed by EVERY splitting line with capacity exactly n, so this wiring
    costs exactly n * perimeter / 2 when the points are the corners of a convex polygon     (60 polygons, 2,000 lines each)
 4. three points at the corners of a triangle of side 1: the bound is 3/2; the shortest tree that joins them (through the
    Fermat point) has length sqrt(3), so copying n bits along a tree costs sqrt(3) n > 3n/2
 5. that tree is crossed by every splitting line with capacity at least n, and with 2n by a set of lines of positive weight:
    this is where its extra cost sits; the integral of its crossing capacity is 2 sqrt(3)
 6. a point INSIDE the hull is never alone on one side of a line, so straight cuts cannot see whether it is wired at all:
    the bound is a lower bound and not a wiring plan

Standard library only. Run:  python3 -I tools/check_shared_index_cost.py            about 10 seconds
                             python3 -I tools/check_shared_index_cost.py --damage   each check gets one wrong input and must fail
"""
import math
import random
import sys

DAMAGE = "--damage" in sys.argv[1:]
STEPS = 20000          # directions in the numerical integration over half a turn


def hull(points):
    """Convex hull, counter-clockwise, by the monotone chain."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out
    lower, upper = half(pts), half(reversed(pts))
    return lower[:-1] + upper[:-1]


def perimeter(poly):
    if len(poly) == 2:
        return 2 * math.dist(poly[0], poly[1])        # a segment, walked there and back
    return sum(math.dist(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def weight_of_splitting_lines(points, steps=STEPS):
    """Integral over directions of the width of the set: the weight of the lines with points on both sides."""
    total = 0.0
    for k in range(steps):
        a = math.pi * (k + 0.5) / steps
        c, s = math.cos(a), math.sin(a)
        proj = [x * c + y * s for x, y in points]
        total += max(proj) - min(proj)
    return total * math.pi / steps


def crossing_capacity(wires, c, s, offset):
    """Total capacity of the wires that the line {x c + y s = offset} crosses."""
    cap = 0.0
    for (p, q, w) in wires:
        a, b = p[0] * c + p[1] * s - offset, q[0] * c + q[1] * s - offset
        if (a < 0 < b) or (b < 0 < a):
            cap += w
    return cap


def random_splitting_line(points, rng):
    a = rng.uniform(0, math.pi)
    c, s = math.cos(a), math.sin(a)
    proj = [x * c + y * s for x, y in points]
    lo, hi = min(proj), max(proj)
    return c, s, rng.uniform(lo, hi)


def fermat_point(tri):
    """The point with the least sum of distances to three points (Weiszfeld's iteration)."""
    x = sum(p[0] for p in tri) / 3
    y = sum(p[1] for p in tri) / 3
    for _ in range(2000):
        ws = [1 / max(math.dist((x, y), p), 1e-15) for p in tri]
        x = sum(w * p[0] for w, p in zip(ws, tri)) / sum(ws)
        y = sum(w * p[1] for w, p in zip(ws, tri)) / sum(ws)
    return x, y


def check1(rng):
    worst = 0.0
    for _ in range(120):
        pts = [(rng.uniform(-3, 3), rng.uniform(-3, 3)) for _ in range(rng.randint(2, 12))]
        want = perimeter(hull(pts))
        if DAMAGE:
            want *= 1.01                                          # a perimeter one percent too long
        worst = max(worst, abs(weight_of_splitting_lines(pts) - want) / want)
    return worst < 2e-6, "largest relative difference %.1e over 120 sets of 2 to 12 points" % worst


def check2(rng):
    worst = 0.0
    for _ in range(40):
        p, q = (rng.uniform(-3, 3), rng.uniform(-3, 3)), (rng.uniform(-3, 3), rng.uniform(-3, 3))
        want = (1.0 if DAMAGE else 2.0) * math.dist(p, q)         # damage: L in place of 2 L
        worst = max(worst, abs(weight_of_splitting_lines([p, q]) - want) / want)
    return worst < 2e-6, "largest relative difference %.1e over 40 segments" % worst


def check3(rng):
    lines = bad = 0
    worst_cost = 0.0
    for _ in range(60):
        k = rng.randint(3, 9)
        angles = sorted(rng.uniform(0, 2 * math.pi) for _ in range(k))
        pts = [(math.cos(a), math.sin(a)) for a in angles]        # on a circle: convex position
        h = hull(pts)
        if len(h) != k:
            continue
        cap = 0.4 if DAMAGE else 0.5                              # damage: wires a fifth too thin
        wires = [(h[i], h[(i + 1) % k], cap) for i in range(k)]
        for _ in range(2000):
            c, s, off = random_splitting_line(h, rng)
            lines += 1
            if abs(crossing_capacity(wires, c, s, off) - 1.0) > 1e-12:
                bad += 1
        cost = sum(w * math.dist(p, q) for p, q, w in wires)
        worst_cost = max(worst_cost, abs(cost - perimeter(h) / 2))
    return bad == 0 and worst_cost < 1e-12 and lines > 100000, \
        "%d splitting lines, %d not crossed with capacity exactly 1; cost equals half the perimeter to %.0e" % (lines, bad, worst_cost)


TRI = [(0.0, 0.0), (1.0, 0.0), (0.5, math.sqrt(3) / 2)]


def check4(_rng):
    f = fermat_point(TRI)
    tree = sum(math.dist(f, p) for p in TRI)
    bound = perimeter(hull(TRI)) / 2
    want = 1.5 if not DAMAGE else 1.4                             # damage: a wrong bound
    ok = abs(bound - want) < 1e-12 and abs(tree - math.sqrt(3)) < 1e-9 and tree > bound
    return ok, "bound %.6f, shortest tree %.6f = sqrt(3), ratio %.4f" % (bound, tree, tree / bound)


def check5(rng):
    f = fermat_point(TRI)
    wires = [(f, p, 1.0) for p in TRI]
    if DAMAGE:
        wires = wires[:2]                                         # damage: one corner left unwired
    lines, below, double = 200000, 0, 0
    for _ in range(lines):
        c, s, off = random_splitting_line(TRI, rng)
        cap = crossing_capacity(wires, c, s, off)
        below += cap < 1.0 - 1e-12
        double += cap > 1.0 + 1e-12
    # the integral of the crossing capacity over all lines is 2 * (cost of the wiring)
    steps, total = 4000, 0.0
    for k in range(steps):
        a = math.pi * (k + 0.5) / steps
        c, s = math.cos(a), math.sin(a)
        for (p, q, w) in wires:
            total += w * abs((p[0] - q[0]) * c + (p[1] - q[1]) * s)
    total *= math.pi / steps
    ok = below == 0 and double > 0 and abs(total - 2 * math.sqrt(3)) < 1e-6
    return ok, "%d lines: %d crossed with less than 1, %d with 2 (%.1f percent); integral %.6f = 2 sqrt(3)" % (
        lines, below, double, 100.0 * double / lines, total)


def check6(rng):
    inner = (0.5, math.sqrt(3) / 6)                               # the centre of the triangle
    pts = TRI + [inner]
    alone = 0
    for _ in range(200000):
        c, s, off = random_splitting_line(pts, rng)
        side = [(x * c + y * s - off) > 0 for x, y in pts]
        alone += (side[3] != side[0]) and (side[3] != side[1]) and (side[3] != side[2])
    hull_wires = [(TRI[i], TRI[(i + 1) % 3], 0.5) for i in range(3)]
    least = min(crossing_capacity(hull_wires, *random_splitting_line(pts, rng)) for _ in range(20000))
    same = abs(perimeter(hull(pts)) - perimeter(hull(TRI))) < 1e-12
    want_alone = 0 if not DAMAGE else 1                           # damage: claim that a line isolates it
    return alone == want_alone and same and least > 1.0 - 1e-12, \
        "the inner point is alone on one side of %d of 200000 lines; wires on the hull, which do not reach it, meet every cut" % alone


def main():
    rng = random.Random(382)
    checks = [("1 splitting lines weigh the perimeter of the hull", check1), ("2 a segment of length L is crossed by lines of weight 2 L", check2),
              ("3 wires along a convex polygon meet every cut exactly", check3), ("4 the triangle: 3/2 against sqrt(3)", check4),
              ("5 the tree meets every cut and wastes capacity", check5), ("6 a point inside the hull is invisible to straight cuts", check6)]
    passed = 0
    for name, fn in checks:
        ok, note = fn(rng)
        passed += ok
        print(("ok   " if ok else "FAIL ") + name + ": " + note)
    if DAMAGE:
        print("damage run: %d of %d checks failed, as each must" % (len(checks) - passed, len(checks)))
        return 0 if passed == 0 else 1
    print("%d of %d checks pass" % (passed, len(checks)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
