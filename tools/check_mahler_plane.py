"""Planar checks for family 087 (the Mahler conjectures), n = 2 only.

The sources (lean/docs/087.md and the two preprint introductions) state, for
every n >= 1:
  symmetric:  |K| |K°| >= 4^n / n!, equality exactly for linear Hanner bodies;
  general:    inf over interior z of |K| |(K - z)°| >= (n+1)^(n+1) / (n!)^2,
              equality exactly for simplices.
In the plane the floors are 8 (parallelograms) and 27/4 (triangles).
The disk value pi^2 is the classical Blaschke-Santalo ceiling; no source
here states it.

These computations ILLUSTRATE the planar case. They prove nothing about
dimension n, and a finite random search proves nothing even in the plane.

Polar of a convex polygon K about an interior point z: put w_i = v_i - z
(counter-clockwise).  The edge w_i -> w_{i+1} lies on the line a.x = 1 with
    D = w_i x w_{i+1},   a = ((w_{i+1}.y - w_i.y) / D, (w_i.x - w_{i+1}.x) / D),
and the polar (K - z)° is the polygon whose vertices are those a, in order.
Areas come from the shoelace formula.  Coordinates are Fractions wherever
they are rational, so the rational cases below are exact.

Usage:  python3 check_mahler_plane.py [--mutants]
Exit 0 only when every real check passes and (with --mutants) every mutant
is caught.
"""

import math
import random
import sys
from fractions import Fraction as F

SYM_FLOOR = F(8)          # 4^2 / 2!
GEN_FLOOR = F(27, 4)      # 3^3 / (2!)^2
PI2 = math.pi ** 2


# ----------------------------------------------------------------- exact Q(sqrt3)
class Q3:
    """a + b*sqrt(3) with Fraction a, b; enough field arithmetic for a hexagon."""

    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    @staticmethod
    def lift(x):
        return x if isinstance(x, Q3) else Q3(x)

    def __add__(self, o):
        o = Q3.lift(o)
        return Q3(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = Q3.lift(o)
        return Q3(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q3.lift(o) - self

    def __neg__(self):
        return Q3(-self.a, -self.b)

    def __mul__(self, o):
        o = Q3.lift(o)
        return Q3(self.a * o.a + 3 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = Q3.lift(o)
        n = o.a * o.a - 3 * o.b * o.b          # nonzero for o != 0 (sqrt3 irrational)
        return self * Q3(o.a / n, -o.b / n)

    def __rtruediv__(self, o):
        return Q3.lift(o) / self

    def sign(self):
        sa = (self.a > 0) - (self.a < 0)
        sb = (self.b > 0) - (self.b < 0)
        if sa == sb or sb == 0:
            return sa
        if sa == 0:
            return sb
        lhs, rhs = self.a * self.a, 3 * self.b * self.b
        return sa if lhs > rhs else (sb if rhs > lhs else 0)

    def __gt__(self, o):
        return (self - o).sign() > 0

    def __eq__(self, o):
        o = Q3.lift(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __abs__(self):
        return self if self.sign() >= 0 else -self

    def __repr__(self):
        return f"{self.a} + {self.b}*sqrt3"


def positive(x):
    return x.sign() > 0 if isinstance(x, Q3) else x > 0


# ----------------------------------------------------------------- the geometry
def cross(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def hull(points):
    """Convex hull, counter-clockwise, strict (collinear points dropped)."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def shoelace(poly, mut=None):
    """Signed area (positive for counter-clockwise)."""
    s = 0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if mut == "shoelace-sign":
            s += x0 * y1 + x1 * y0       # MUTANT (iii): sign error in the cross term
        else:
            s += x0 * y1 - x1 * y0
    return s / 2


def is_interior(poly, z):
    n = len(poly)
    for i in range(n):
        if not positive(cross(z, poly[i], poly[(i + 1) % n])):
            return False
    return True


def polar(poly, z, mut=None):
    """Vertices of (K - z)°, in order, for a CCW convex polygon K with z interior."""
    rhs = 2 if mut == "rhs2" else 1        # MUTANT (i): lines a.x = 2
    n = len(poly)
    out = []
    for i in range(n):
        wx0, wy0 = poly[i][0] - z[0], poly[i][1] - z[1]
        wx1, wy1 = poly[(i + 1) % n][0] - z[0], poly[(i + 1) % n][1] - z[1]
        d = wx0 * wy1 - wy0 * wx1
        out.append((rhs * (wy1 - wy0) / d, rhs * (wx0 - wx1) / d))
    return out


def product(poly, z, mut=None):
    """|K| |(K - z)°|; requires z strictly inside K."""
    if not is_interior(poly, z):
        raise ValueError("z is not an interior point")
    return shoelace(poly, mut) * shoelace(polar(poly, z, mut), mut)


def vertex_average(poly):
    n = len(poly)
    return (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n)


def area_centroid(poly):
    a = shoelace(poly)
    cx = cy = 0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        c = x0 * y1 - x1 * y0
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    return (cx / (6 * a), cy / (6 * a))


# ----------------------------------------------------------------- minimizing over z
def fast_product(poly_f, area_k, z):
    """Float |K| |(K - z)°| (inf outside the interior); poly_f is CCW floats."""
    zx, zy = z
    n = len(poly_f)
    ax = []
    ay = []
    for i in range(n):
        x0, y0 = poly_f[i]
        x1, y1 = poly_f[(i + 1) % n]
        wx0, wy0, wx1, wy1 = x0 - zx, y0 - zy, x1 - zx, y1 - zy
        d = wx0 * wy1 - wy0 * wx1
        if d <= 0.0:
            return math.inf
        ax.append((wy1 - wy0) / d)
        ay.append((wx0 - wx1) / d)
    s = 0.0
    for i in range(n):
        j = (i + 1) % n
        s += ax[i] * ay[j] - ax[j] * ay[i]
    return area_k * s / 2.0


def nelder_mead(f, x0, step, tol_x, max_iter):
    """Plain 2-D Nelder-Mead.  f may return inf (outside the domain)."""
    fx0 = f(x0)
    pts = [x0]
    for d in ((step, 0.0), (0.0, step)):
        s = 1.0
        while True:
            p = (x0[0] + s * d[0], x0[1] + s * d[1])
            if math.isfinite(f(p)) or s < 1e-12:
                break
            s *= 0.5
        pts.append(p)
    simplex = sorted(((f(p), p) for p in pts), key=lambda t: t[0])
    if not math.isfinite(fx0):
        raise ValueError("start point outside the domain")
    for _ in range(max_iter):
        simplex.sort(key=lambda t: t[0])
        (f0, p0), (f1, p1), (f2, p2) = simplex
        size = max(math.hypot(p1[0] - p0[0], p1[1] - p0[1]),
                   math.hypot(p2[0] - p0[0], p2[1] - p0[1]))
        if size < tol_x:
            break
        c = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        r = (2 * c[0] - p2[0], 2 * c[1] - p2[1])
        fr = f(r)
        if fr < f0:
            e = (3 * c[0] - 2 * p2[0], 3 * c[1] - 2 * p2[1])
            fe = f(e)
            simplex[2] = (fe, e) if fe < fr else (fr, r)
        elif fr < f1:
            simplex[2] = (fr, r)
        else:
            if fr < f2:
                k = ((c[0] + r[0]) / 2, (c[1] + r[1]) / 2)      # outside contraction
                fk = f(k)
                ok = fk <= fr
            else:
                k = ((c[0] + p2[0]) / 2, (c[1] + p2[1]) / 2)    # inside contraction
                fk = f(k)
                ok = fk < f2
            if ok:
                simplex[2] = (fk, k)
            else:
                q1 = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                q2 = ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2)
                simplex = [(f0, p0), (f(q1), q1), (f(q2), q2)]
    simplex.sort(key=lambda t: t[0])
    return simplex[0][1], simplex[0][0]


def minimize_over_z(poly, start=None, tight=True):
    """Minimize |K||(K-z)°| over interior z with restarted Nelder-Mead (floats)."""
    pf = [(float(x), float(y)) for x, y in poly]
    area_k = float(shoelace(poly))
    xs = [p[0] for p in pf]
    ys = [p[1] for p in pf]
    scale = max(max(xs) - min(xs), max(ys) - min(ys))
    z = start if start is not None else tuple(map(float, vertex_average(poly)))
    f = lambda q: fast_product(pf, area_k, q)
    tol = scale * (1e-12 if tight else 1e-7)
    step = scale * 0.1
    best = f(z)
    for _ in range(6 if tight else 2):
        z, val = nelder_mead(f, z, step, tol, 4000 if tight else 400)
        if val >= best - 1e-15 * abs(best) and step < scale * 0.01:
            best = min(best, val)
            break
        best = min(best, val)
        step = scale * 1e-3
    return z, best


# ----------------------------------------------------------------- the five items
def item1(mut=None):
    """Exact products.  Returns rows (name, value, expected, ok)."""
    rows = []
    cases = [
        ("unit square about its centre", [(0, 0), (1, 0), (1, 1), (0, 1)], (F(1, 2), F(1, 2)), SYM_FLOOR),
        ("3x1 rectangle about its centre", [(0, 0), (3, 0), (3, 1), (0, 1)], (F(3, 2), F(1, 2)), SYM_FLOOR),
        ("sheared parallelogram (0,0),(2,0),(3,1),(1,1)", [(0, 0), (2, 0), (3, 1), (1, 1)], (F(3, 2), F(1, 2)), SYM_FLOOR),
        ("triangle (0,0),(1,0),(0,1) about its centroid", [(0, 0), (1, 0), (0, 1)], (F(1, 3), F(1, 3)), GEN_FLOOR),
        ("affine-regular hexagon (1,0),(1,1),(0,1),(-1,0),(-1,-1),(0,-1)",
         [(1, 0), (1, 1), (0, 1), (-1, 0), (-1, -1), (0, -1)], (0, 0), F(9)),
    ]
    for name, poly, z, want in cases:
        poly = [(F(x), F(y)) for x, y in poly]
        v = product(poly, (F(z[0]), F(z[1])), mut)
        rows.append((name, v, want, v == want))
    h = Q3(0, F(1, 2))                       # sqrt3 / 2
    hexagon = [(Q3(1), Q3(0)), (Q3(F(1, 2)), h), (Q3(F(-1, 2)), h),
               (Q3(-1), Q3(0)), (Q3(F(-1, 2)), -h), (Q3(F(1, 2)), -h)]
    v = product(hexagon, (Q3(0), Q3(0)), mut)
    rows.append(("regular hexagon about its centre (exact in Q(sqrt3))", v, Q3(9), v == Q3(9)))
    return rows


def random_triangle(rng):
    while True:
        pts = [(F(rng.randint(-120, 120), rng.randint(1, 12)) / 10,
                F(rng.randint(-120, 120), rng.randint(1, 12)) / 10) for _ in range(3)]
        t = hull(pts)
        if len(t) == 3 and shoelace(t) >= F(1, 20):
            return t


def item2(mut=None, n=50, seed=8702):
    rng = random.Random(seed)
    worst_val = 0.0
    worst_loc = 0.0
    exact_ok = True
    samples = []
    for _ in range(n):
        t = random_triangle(rng)
        c = vertex_average(t)                    # = area centroid for a triangle
        assert c == area_centroid(t)
        exact = product(t, c, mut)
        if exact != GEN_FLOOR:
            exact_ok = False
        # start away from the centroid: a random interior point (barycentric)
        u = [rng.random() + 0.05 for _ in range(3)]
        s = sum(u)
        start = (sum(u[i] * float(t[i][0]) for i in range(3)) / s,
                 sum(u[i] * float(t[i][1]) for i in range(3)) / s)
        z, val = minimize_over_z(t, start, tight=True)
        dv = abs(val - float(GEN_FLOOR))
        dl = math.hypot(z[0] - float(c[0]), z[1] - float(c[1]))
        worst_val = max(worst_val, dv)
        worst_loc = max(worst_loc, dl)
        samples.append((t, c, z, val))
    ok = exact_ok and worst_val < 1e-9 and worst_loc < 1e-6
    return ok, exact_ok, worst_val, worst_loc, samples


def regular(nv):
    return [(math.cos(2 * math.pi * k / nv), math.sin(2 * math.pi * k / nv)) for k in range(nv)]


def item3():
    rows = []
    ok = True
    for nv in list(range(3, 13)) + [96]:
        p = product(regular(nv), (0.0, 0.0))
        closed = nv * nv * math.sin(math.pi / nv) ** 2
        good = abs(p - closed) < 1e-12 and p >= float(GEN_FLOOR) - 1e-12
        if nv % 2 == 0:
            good = good and p >= float(SYM_FLOOR) - 1e-12
        if nv == 96:
            good = good and 0 < PI2 - p < 1e-2
        ok = ok and good
        rows.append((nv, p, closed, good))
    return ok, rows


def random_polygon(rng):
    while True:
        k = rng.randint(3, 10)
        pts = [(rng.randint(-1000, 1000), rng.randint(-1000, 1000)) for _ in range(k)]
        h = hull(pts)
        if len(h) >= 3:
            return h


def symmetrize(poly):
    """hull(K' u -K') with K' = K moved so its vertex average is 0, scaled by
    the vertex count so the coordinates stay integers (scaling changes no product)."""
    n = len(poly)
    sx = sum(p[0] for p in poly)
    sy = sum(p[1] for p in poly)
    q = [(n * x - sx, n * y - sy) for x, y in poly]
    return hull(q + [(-x, -y) for x, y in q])


def max_vertex_triangle_ratio(poly):
    best = 0
    n = len(poly)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                best = max(best, abs(cross(poly[i], poly[j], poly[k])) / 2)
    return float(F(best) / shoelace(poly))


def item4(n=20000, seed=87):
    rng = random.Random(seed)
    counts = {}
    best_gen = (math.inf, None, None)
    best_gen4 = (math.inf, None, None)        # smallest among hulls with >= 4 vertices
    best_sym = (math.inf, None)
    for _ in range(n):
        poly = random_polygon(rng)
        counts[len(poly)] = counts.get(len(poly), 0) + 1
        z, val = minimize_over_z(poly, tight=False)
        if val < best_gen[0]:
            best_gen = (val, poly, z)
        if len(poly) >= 4 and val < best_gen4[0]:
            best_gen4 = (val, poly, z)
        s = symmetrize(poly)
        sval = fast_product([(float(x), float(y)) for x, y in s], float(shoelace(s)), (0.0, 0.0))
        if sval < best_sym[0]:
            best_sym = (sval, s)
    ok = best_gen[0] >= float(GEN_FLOOR) - 1e-9 and best_sym[0] >= float(SYM_FLOOR) - 1e-9
    return ok, counts, best_gen, best_gen4, best_sym


MUTANT_QUAD = [(F(0), F(0)), (F(6), F(0)), (F(2), F(2)), (F(0), F(1))]


def centre_rule_is_optimal(poly, rule):
    """The item-2 assertion, as a function: min over z is attained at rule(poly)."""
    c = rule(poly)
    at_c = product(poly, c)
    z, val = minimize_over_z(poly, tight=True)
    gap = float(at_c) - val
    dist = math.hypot(z[0] - float(c[0]), z[1] - float(c[1]))
    return (abs(gap) < 1e-9 and dist < 1e-6), at_c, z, val, gap, dist


# ----------------------------------------------------------------- driver
def fmt(x):
    if isinstance(x, F):
        return f"{x} (= {float(x):.15g})"
    return repr(x)


def main(argv):
    run_mutants = "--mutants" in argv
    all_ok = True

    print("Family 087, the plane n = 2.  Floors: symmetric 8, general 27/4 = 6.75; "
          "disk pi^2 = %.12f (classical ceiling)." % PI2)
    print("Illustration only: nothing here is a proof, in dimension n or in the plane.\n")

    print("[1] exact products (Fractions; the hexagon in exact Q(sqrt3) arithmetic, no floats)")
    for name, v, want, ok in item1():
        print(f"    {'ok  ' if ok else 'FAIL'} {name}: {fmt(v)}   expected {fmt(want)}")
        all_ok = all_ok and ok

    print("\n[2] 50 seeded random rational triangles (seed 8702)")
    ok2, exact_ok, wv, wl, _ = item2()
    print(f"    product at the centroid is exactly 27/4 in Fractions for all 50: {exact_ok}")
    print(f"    Nelder-Mead from a random interior start: max |min - 27/4| = {wv:.3e} (need < 1e-9)")
    print(f"    max distance from the minimizer found to the centroid  = {wl:.3e} (need < 1e-6)")
    print(f"    {'ok' if ok2 else 'FAIL'}")
    all_ok = all_ok and ok2

    print("\n[3] regular N-gons about their centre (floats; cross-checked with N^2 sin^2(pi/N))")
    ok3, rows = item3()
    for nv, p, closed, good in rows:
        tag = "symmetric" if nv % 2 == 0 else "not symmetric"
        print(f"    {'ok  ' if good else 'FAIL'} N={nv:3d} ({tag:13s}) product {p:.15f}  closed form {closed:.15f}")
    print(f"    96-gon: pi^2 - product = {PI2 - rows[-1][1]:.6e} (need 0 < . < 1e-2)")
    print("    (odd N are scored at their centre too: the general bound holds at every interior z,")
    print("     so the centre is a legitimate, if not always the sharpest, test point)")
    all_ok = all_ok and ok3

    print("\n[4] random search: 20,000 seeded hulls of 3..10 integer points (seed 87)")
    print("    One-sided by construction: every value computed is |K||(K-z)°| at a real interior z,")
    print("    and the general theorem bounds that at EVERY interior z, so a value below the floor")
    print("    would be a genuine counterexample.  A coarse minimizer can only stop above the true")
    print("    minimum (miss), never below it (manufacture).  Symmetric bodies are scored at their")
    print("    centre, which is exactly the quantity in the symmetric theorem.  Floats, tol 1e-9.")
    ok4, counts, bg, bg4, bs = item4()
    print(f"    hull vertex counts: {dict(sorted(counts.items()))}")
    print(f"    smallest general product {bg[0]:.15f} : {len(bg[1])} vertices {bg[1]}")
    print(f"    smallest with >= 4 vertices {bg4[0]:.15f} : {len(bg4[1])} vertices {bg4[1]}")
    print(f"      largest vertex triangle covers {max_vertex_triangle_ratio(bg4[1]):.4f} of its area")
    print(f"    smallest symmetrized product {bs[0]:.15f} : {len(bs[1])} vertices {bs[1]}")
    print(f"    general floor held (>= 27/4 - 1e-9) and symmetric floor held (>= 8 - 1e-9): {ok4}")
    all_ok = all_ok and ok4

    caught_all = True
    if run_mutants:
        print("\n[5] mutants (each must be caught)")
        r = item1("rhs2")
        caught = not all(ok for *_, ok in r)
        print(f"    (i) polar lines a.x = 2: square gives {fmt(r[0][1])}, triangle {fmt(r[3][1])} "
              f"-> {'CAUGHT by item 1' if caught else 'MISSED'}")
        caught_all = caught_all and caught

        ok_tri = all(centre_rule_is_optimal(t, vertex_average)[0] for t, *_ in item2(n=5, seed=11)[4])
        good, at_c, z, val, gap, dist = centre_rule_is_optimal(MUTANT_QUAD, vertex_average)
        c = vertex_average(MUTANT_QUAD)
        ac = area_centroid(MUTANT_QUAD)
        caught = ok_tri and not good and gap > 1e-4
        print(f"    (ii) z fixed at the vertex average.  On 5 triangles the rule holds: {ok_tri}.")
        print(f"         quadrilateral {[(int(x), int(y)) for x, y in MUTANT_QUAD]}:")
        print(f"         vertex average {c[0]}, {c[1]}: product {fmt(at_c)}")
        print(f"         area centroid {ac[0]}, {ac[1]}: product {float(product(MUTANT_QUAD, ac)):.15g}")
        print(f"         minimizer ({z[0]:.12f}, {z[1]:.12f}): product {val:.15f}")
        print(f"         excess at the vertex average {gap:.6e}, distance {dist:.6e}")
        print(f"         -> 'the vertex average is optimal' {'CAUGHT (false for quadrilaterals)' if caught else 'MISSED'}")
        caught_all = caught_all and caught

        r = item1("shoelace-sign")
        caught = not all(ok for *_, ok in r)
        print(f"    (iii) shoelace with x1*y0 added instead of subtracted: square gives {fmt(r[0][1])} "
              f"-> {'CAUGHT by item 1' if caught else 'MISSED'}")
        caught_all = caught_all and caught

    verdict = all_ok and caught_all
    print("\nRESULT:", "PASS" if verdict else "FAIL",
          "(real checks %s%s)" % ("pass" if all_ok else "FAIL",
                                  "; mutants " + ("all caught" if caught_all else "NOT all caught")
                                  if run_mutants else ""))
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
