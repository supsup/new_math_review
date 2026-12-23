#!/usr/bin/env python3
"""The separate checker of count_the_points.html (Confluence; family 386 of openai/math).

Usage:  python3 -I tools/check_count_the_points.py                  quick: the tables up to 100,000 in tools/count_the_points_data/
        python3 -I tools/check_count_the_points.py --full FOLDER    everything: the tables up to 1,000,000 in FOLDER
        (--page FILE checks another copy of the page, for trying out broken ones)

It shares no code with tools/count_points.c, tools/count_the_points_data.py or tools/count_the_points_art.py and imports none of
them. What it does differently: the points are counted by listing the squares and evaluating the equation at every x (and, for
p < 200, by trying all p^2 pairs); A(p^j) is 2 p^(j/2) cos(j t), with t the angle of the Frobenius root, not a recursion; S(T) is
minus the integral of the step function M(t) = sum over p^j < e^t of A(p^j) log p / p^j, not two running sums.

Tolerances. A printed number must be the computed one rounded to the printed digits: they may differ by half a unit of the last
printed digit plus 1e-7. Curves in the figures: every point within 0.05 of a drawing unit. One value of the sum that the page's
script checks itself against: 1e-8.

The zeros (round 2). The tool tools/count_the_points_zeros.py finds them with Hecke's integral in binary fixed point, step 1/50.
This checker evaluates the same classical integral by its own code: Python's decimal module (170 digits), step 1/40, the
coefficients a_n by its own sieve, cos and sin by its own series and the rotation e^(ikht) = (e^(iht))^k. It checks the symmetry
F(-v) = eps F(v) at two points; that the sign of Lambda(1 + it) changes across every listed zero within 1e-9 and stays the same
between neighbouring listed zeros, from just above 0 to 100 (so no odd number of zeros is missing in any gap); the number listed
against the counting formula, with arg Gamma by its own series; the moments; and the remainder rebuilt from the listed zeros against
the measured one. --small FOLDER takes the small tables and the zero files from another folder (to try broken copies).
Prints one line per check; exits 1 if any check fails. Standard library only."""
import argparse
import decimal
import time
import hashlib
import html
import json
import math
import re
import sys
from bisect import bisect_left
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SMALL = ROOT / "tools" / "count_the_points_data"
EULER = 0.57721566490153286
MILLION, CUT, GRID = 1_000_000, 100_000, 2000
FLOOR = -math.pi ** 2 / 6
CURVES = {"11a1": ((0, -1, 1, -10, -20), 11, 0), "37a1": ((0, 0, 1, -1, 0), 37, 1), "389a1": ((0, 1, 1, -2, 0), 389, 2),
          "5077a1": ((0, 0, 1, -7, 6), 5077, 3), "234446a1": ((1, -1, 0, -79, 289), 234446, 4)}
# as many points as the rank, to be shown independent (the last four are the ones the page names)
POINTS = {"37a1": [(0, 0)], "389a1": [(-1, 1), (0, 0)], "5077a1": [(-2, 3), (-1, 3), (0, 2)], "234446a1": [(0, 17), (1, 14), (3, 7), (5, -2)]}
FAILED = []


def report(ok, text):
    print(("ok    " if ok else "FAIL  ") + text)
    if not ok:
        FAILED.append(text)


# ---------- counting ----------
def primes_to(n):
    s = bytearray([1]) * (n + 1)
    s[:2] = b"\0\0"
    for i in range(2, math.isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if s[i]]


def points_by_pairs(co, p):
    a1, a2, a3, a4, a6 = co
    return 1 + sum(1 for x in range(p) for y in range(p) if (y * y + a1 * x * y + a3 * y - x ** 3 - a2 * x * x - a4 * x - a6) % p == 0)


def points_by_squares(co, p):
    """Odd p. With h = (a1 x + a3)/2, the equation says (y + h)^2 = x^3 + a2 x^2 + a4 x + a6 + h^2."""
    a1, a2, a3, a4, a6 = co
    ways = [0] * p
    for u in range(p):
        ways[u * u % p] += 1
    half, n = (p + 1) // 2, 1
    for x in range(p):
        h = (a1 * x + a3) * half
        n += ways[(((x + a2) * x + a4) * x + a6 + h * h) % p]
    return n


def bad_primes(co):
    """Primes dividing the discriminant, each with True if the curve has a node there (multiplicative reduction)."""
    a1, a2, a3, a4, a6 = co
    b2, b4, b6 = a1 * a1 + 4 * a2, 2 * a4 + a1 * a3, a3 * a3 + 4 * a6
    b8 = a1 * a1 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3 * a3 - a4 * a4
    disc = -b2 * b2 * b8 - 8 * b4 ** 3 - 27 * b6 * b6 + 9 * b2 * b4 * b6
    c4, out, m, p = b2 * b2 - 24 * b4, {}, abs(disc), 2
    while m > 1:
        if p * p > m:
            p = m
        e = 0
        while m % p == 0:
            m, e = m // p, e + 1
        if e:
            out[p] = (c4 % p != 0, e)
        p += 1
    return out


# ---------- independence ----------
def add(co, P, Q, p):
    """P + Q on the curve modulo p; None is the point at infinity."""
    a1, a2, a3, a4, a6 = co
    if P is None or Q is None:
        return Q if P is None else P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2:
        if (y1 + y2 + a1 * x2 + a3) % p == 0:
            return None
        lam = (3 * x1 * x1 + 2 * a2 * x1 + a4 - a1 * y1) * pow(2 * y1 + a1 * x1 + a3, p - 2, p)
    else:
        lam = (y2 - y1) * pow(x2 - x1, p - 2, p)
    x3 = (lam * lam + a1 * lam - a2 - x1 - x2) % p
    return x3, (-(lam * (x3 - x1) + y1) - a1 * x3 - a3) % p


def independent(co, pts, bad):
    """True if a finite computation shows the points independent. If some N_p is odd (p odd, good) there is no rational 2-torsion,
    because torsion of order 2 would survive modulo p. Then points are independent as soon as no sum of some of them is twice a
    rational point: a relation, divided by powers of 2, would have an odd coefficient, and torsion of odd order is itself twice
    something. And a sum is not twice a rational point if modulo one prime it is not twice a point."""
    a1, a2, a3, a4, a6 = co
    if any(y * y + a1 * x * y + a3 * y != x ** 3 + a2 * x * x + a4 * x + a6 for x, y in pts):
        return False, "a point is not on the curve"
    left, odd, used = set(range(1, 2 ** len(pts))), None, set()
    for p in primes_to(400)[2:]:
        if p in bad:
            continue
        group = [None] + [(x, y) for x in range(p) for y in range(p) if (y * y + a1 * x * y + a3 * y - x ** 3 - a2 * x * x - a4 * x - a6) % p == 0]
        if odd is None and len(group) % 2:
            odd = p
        twice = {add(co, P, P, p) for P in group}
        for s in sorted(left):
            total = None
            for i, (x, y) in enumerate(pts):
                if s >> i & 1:
                    total = add(co, total, (x % p, y % p), p)
            if total not in twice:
                left.discard(s)
                used.add(p)
        if not left and odd:
            return True, f"{2 ** len(pts) - 1} sum(s) of points, none of them twice a point (seen modulo {', '.join(map(str, sorted(used)))}); no 2-torsion (N_{odd} is odd)"
    return False, f"not decided: {len(left)} sums left, odd count {odd}"


# ---------- the sum ----------
class Sum:
    def __init__(self, table, N, r, limit):
        steps = []
        for p, a in table:
            if p >= limit:
                break
            lp, j, q = math.log(p), 1, p
            angle = None if N % p == 0 else math.acos(a / (2 * math.sqrt(p)))
            while q < limit:
                trace = float(a ** j) if angle is None else 2 * math.sqrt(q) * math.cos(j * angle)
                steps.append((j * lp, trace * lp / q))
                j, q = j + 1, q * p
        steps.sort()
        self.at, self.height, self.area = [0.0], [0.0], [0.0]     # M just after each step, and its integral up to the step
        for t, w in steps:
            self.area.append(self.area[-1] + self.height[-1] * (t - self.at[-1]))
            self.height.append(self.height[-1] + w)
            self.at.append(t)
        self.r, self.c, self.powers = r, math.log(2 * math.pi) - math.log(N) / 2 + EULER, len(steps)

    def S(self, T):
        i = bisect_left(self.at, T) - 1
        return 0.0 if i < 0 else -(self.area[i] + self.height[i] * (T - self.at[i]))

    def R(self, T):
        return self.S(T) - self.r * T * T / 2 - self.c * T

    def Z(self, T):
        return self.R(T) - FLOOR - dilog(math.exp(-T))


def dilog(x):
    """Li_2 on [0, 1): the series up to 1/2, the reflection formula above."""
    if x > 0.5:
        return math.pi ** 2 / 6 - math.log(x) * math.log1p(-x) - dilog(1 - x)
    return math.fsum(x ** k / (k * k) for k in range(1, 60))


# ---------- the zeros, by Hecke's integral in decimal ----------
DIGITS, STEP = 170, 40                      # decimal digits; v runs in steps of 1/40
TINY = decimal.Decimal(10) ** -(DIGITS + 10)


def dpi():
    """pi by the Gauss-Legendre iteration."""
    one = decimal.Decimal(1)
    a, b, t, p = one, one / one.__class__(2).sqrt(), one / 4, one
    for _ in range(12):
        a, b, t, p = (a + b) / 2, (a * b).sqrt(), t - p * ((a - b) / 2) ** 2, 2 * p
    return (a + b) ** 2 / (4 * t)


def dcis(x):
    """cos x + i sin x for a decimal x, by the series of e^(ix)."""
    c, s, term, k = decimal.Decimal(1), decimal.Decimal(0), decimal.Decimal(1), 0
    while abs(term) > TINY:
        k += 1
        term = term * x / k
        if k % 4 == 1: s += term
        elif k % 4 == 2: c -= term
        elif k % 4 == 3: s -= term
        else: c += term
    return c, s


def an_sieve(ap, N, top):
    """a_n for n <= top: a_(p^k) by a_p a_(p^(k-1)) - p a_(p^(k-2)) (good p) or a_p^k (bad p), then a_n = product over prime powers."""
    least = [0] * (top + 1)
    for p in range(2, top + 1):
        if not least[p]:
            for m in range(p, top + 1, p):
                if not least[m]:
                    least[m] = p
    a = [0, 1] + [0] * (top - 1)
    for n in range(2, top + 1):
        p, q = least[n], 1
        while n % (q * p) == 0:
            q *= p
        if q < n:
            a[n] = a[q] * a[n // q]
        elif q == p:
            a[n] = ap[p]
        else:
            a[n] = ap[p] ** round(math.log(q, p)) if N % p == 0 else ap[p] * a[q // p] - p * a[q // (p * p)]
    return a


class Hecke:
    def __init__(self, N, r, ap):
        decimal.getcontext().prec = DIGITS
        D = decimal.Decimal
        self.N, self.r, self.h = N, r, D(1) / STEP
        self.pi = dpi()
        self.c0 = 2 * self.pi / D(N).sqrt()
        top = int((DIGITS + 12) * math.log(10) / float(self.c0) * math.exp(0.7)) + 10
        if max(ap) < top:
            sys.exit(f"REFUSING: conductor {N} needs a_p up to {top:,}")
        self.a = an_sieve(ap, N, top)
        self.F, k = [], 0
        while True:
            f = self.F_at(k * self.h)
            self.F.append(f)
            if k > 20 and abs(f) < TINY:
                break
            k += 1

    def F_at(self, v):
        ev = v.exp()
        q = (-self.c0 * ev).exp()
        qn, s, a = decimal.Decimal(1), decimal.Decimal(0), self.a
        for n in range(1, len(a)):
            qn *= q
            if qn < TINY:
                break
            if a[n]:
                s += a[n] * qn
        return s * ev

    def symmetry(self, v):
        k = round(v * STEP)
        plus, minus = self.F[k], self.F_at(-k * self.h)
        eps = 1 if (plus > 0) == (minus > 0) else -1
        return eps, abs(minus - eps * plus) / abs(plus)

    def moment(self, j):
        tot = sum(f * (k * self.h) ** j for k, f in enumerate(self.F) if k)
        return self.h * ((self.F[0] if j == 0 else 0) + (1 + self.eps * (-1) ** j) * tot)

    def real_changes(self, points):
        """Changes of sign (or zeros) of Lambda(1 + w) at w = j/points, j = 1..points, on the real axis from the centre to s = 2."""
        D, changes, prev = decimal.Decimal, 0, 0
        for j in range(1, points + 1):
            e = (self.h * j / points).exp()
            einv, up, down = 1 / e, D(1), D(1)
            acc = self.F[0] if self.eps == 1 else D(0)
            for f in self.F[1:]:
                up, down = up * e, down * einv
                acc += f * (up + self.eps * down)
            sign = (acc > 0) - (acc < 0)
            if sign == 0 or (prev and sign != prev):
                changes += 1
            prev = sign or prev
        return changes

    def sign(self, t):
        """The sign of Lambda(1 + it) (eps = +1) or of Lambda(1 + it)/i (eps = -1)."""
        c, s = dcis(self.h * decimal.Decimal(repr(t)))
        zr, zi, acc = c, s, (self.F[0] / 2 if self.eps == 1 else 0)
        for f in self.F[1:]:
            acc += f * (zr if self.eps == 1 else zi)
            zr, zi = zr * c - zi * s, zr * s + zi * c
        return 1 if acc > 0 else -1 if acc < 0 else 0


def arg_gamma_series(T, K=200000):
    """arg Gamma(1 + iT) = -gamma T + sum over k of (T/k - atan(T/k)), the tail beyond K estimated by T^3/(6 K^2)."""
    return -EULER * T + math.fsum(T / k - math.atan(T / k) for k in range(1, K + 1)) + T ** 3 / (6 * K * K)


def check_zeros(tables, small, page_numbers, sums, Tend, full):
    """Returns the numbers worked out here, for the page check."""
    out, info = {}, json.loads((small / "zeros.json").read_text())
    arg = {T: arg_gamma_series(T) for T in (20, 40, 60, 80, 100)}
    for name, (co, N, r) in CURVES.items():
        t0 = time.time()
        E = Hecke(N, r, tables[name])
        sym = [E.symmetry(v) for v in (0.3, 0.7)]
        E.eps = sym[0][0]
        report(all(e == (-1) ** r for e, _ in sym) and all(d < D10(-140) for _, d in sym),
               f"{name}: F(-v) = eps F(v) with eps = {E.eps:+d} at v = 0.3 and 0.7, to {float(sym[0][1]):.0e} and {float(sym[1][1]):.0e} (at most 1e-140 asked)")
        mu = [E.moment(j) for j in range(r + 3)]
        low = [abs(mu[j] / mu[r]) for j in range(r) if (j - r) % 2 == 0]
        places = int(page_numbers.get("places", "0"))
        worst = max(low) if low else decimal.Decimal(0)
        report(all(v < D10(-places) for v in low), f"{name}: the moments below the rank vanish relative to mu_{r}: largest {float(worst):.0e}" +
               (f" (the page says {places} decimal places for the rank 4 curve)" if r == 4 else ""))
        real = info[name]["real_axis"]
        report(real["sign_changes"] == 0 and E.real_changes(real["points"]) == 0,
               f"{name}: the completed function keeps one sign at {real['points']} points of the real axis between the centre and s = 2 (no real zero is seen there)")
        out["realpoints"] = real["points"]
        zs = [float(v) for v in (small / f"zeros-{name}.txt").read_text().splitlines() if not v.startswith("#")]
        left = [E.sign(g - 1e-9) for g in zs]
        right = [E.sign(g + 1e-9) for g in zs]
        start = (1 if mu[r] > 0 else -1) * (-1) ** (r // 2)                  # Lambda(1 + it) ~ mu_r (it)^r / r! near t = 0
        changes = all(a * b == -1 for a, b in zip(left, right))
        gaps = all(right[i] == left[i + 1] for i in range(len(zs) - 1)) and left[0] == start and right[-1] == E.sign(100.0)
        report(changes and gaps and zs == sorted(zs) and zs[-1] < 100, f"{name}: each of the {len(zs)} listed zeros is a sign change within 1e-9, and the sign "
               "stays the same between neighbouring zeros from just above 0 to 100")
        cnt = [(T, sum(1 for g in zs if g <= T), (T * math.log(math.sqrt(N) / (2 * math.pi)) + arg[T]) / math.pi - r / 2) for T in arg]
        report(all(abs(f - c) <= 2 for _, f, c in cnt) and len(zs) == info[name]["zeros"],
               f"{name}: listed against the counting formula: " + ", ".join(f"{T}: {f}/{c:.2f}" for T, f, c in cnt))
        Lr = mu[r] * E.c0 / math.factorial(r)
        second = 2 * mu[r + 2] / ((r + 1) * (r + 2) * mu[r])
        out.update({f"{name}.Lr": float(Lr), f"{name}.exact": float(second), f"{name}.nz": len(zs), f"{name}.nzf": cnt[-1][2],
                    f"{name}.ceil": FLOOR + 2 * float(second)})
        if r == 4:
            out["L4short"] = float(Lr)
        s, tail = sums[name], float(second) - math.fsum(2 / (g * g) for g in zs)
        rebuild = lambda T, zs=zs, tail=tail: math.fsum(2 / (g * g) * (1 - math.cos(g * T)) for g in zs) + tail + FLOOR + dilog(math.exp(-T))
        grid = [1 + (Tend - 1) * j / 3000 for j in range(3001)]
        out[f"{name}.diff-own"] = max(abs(s.R(T) - rebuild(T)) for T in grid)
        if full:
            Tm = math.log(MILLION)
            out[f"{name}.diff"] = max(abs(s.R(T) - rebuild(T)) for T in (Tm * j / 1400 for j in range(1, 1401)) if T >= 1)
        out[f"{name}.rebuild"] = rebuild
        print(f"      ({name}: {time.time() - t0:.1f} s)")
    out["zerostotal"] = sum(out[f"{n}.nz"] for n in CURVES)
    return out


def check_lean(counts):
    """tools/count_the_points.lean, read as text: every number it states must be this checker's own count. Lean is not run here."""
    text = (ROOT / "tools" / "count_the_points.lean").read_text(encoding="utf-8")
    ints = lambda t, sep: tuple(int(x.strip("()")) for x in t.split(sep))
    defs = {m.group(1): ints(m.group(2), ", ") for m in re.finditer(r"^def E(\w+) \(p : ℕ\) : WeierstrassCurve \(ZMod p\) := ⟨(.*)⟩$", text, re.M)}
    pts = [(m.group(1), int(m.group(2)), m.group(3), int(m.group(4)), int(m.group(5)))
           for m in re.finditer(r"^theorem points_(\w+?)_(\d+) : Nat\.card \(E(\w+) (\d+)\)\.toAffine\.Point = (\d+) := by$", text, re.M)]
    deg = [(m.group(1), int(m.group(2)), int(m.group(3)), ints(m.group(4), " "), int(m.group(5)))
           for m in re.finditer(r"^theorem count_(\w+?)_(\d+) : \(solutions (\d+) (.*)\)\.card = (\d+) := by decide$", text, re.M)]
    top = max([p for _, p, *_ in pts] + [p for _, p, *_ in deg], default=0)
    good = defs == {n: CURVES[n][0] for n in CURVES}
    good &= all(n == e and p == q and CURVES[n][1] % p and counts[n][p] == v for n, p, e, q, v in pts)
    good &= all(p == q and co == CURVES[n][0] and CURVES[n][1] % p == 0 and counts[n][p] == v + 1 for n, p, q, co, v in deg)
    good &= sorted([(n, p) for n, p, *_ in pts] + [(n, p) for n, p, *_ in deg]) == sorted((n, p) for n in CURVES for p in primes_to(top))
    good &= "theorem paper_example : (solutions 5 0 0 0 (-(34 ^ 2)) 0).card = 7 := by decide" in text
    code = re.sub(r"/-.*?-/", " ", text, flags=re.S)
    clean = not re.search(r"native_decide|\bsorry\b|^\s*axiom ", code, re.M)
    report(good and clean and top >= 5, f"the Lean file states {len(pts)} point counts and {len(deg)} counts of solutions, for all five curves and every prime up to {top}, "
           "each equal to this checker's own count, and uses no sorry, axiom or native_decide; Lean itself is not run here")
    return {"lean.points": len(pts), "lean.degenerate": len(deg), "lean.pmax": top}


def D10(e):
    return decimal.Decimal(10) ** e


# ---------- the page ----------
def number(text):
    return float(text.replace("\u2212", "-").replace(",", ""))


def digits(text):
    return len(text.split(".")[1]) if "." in text else 0


def check_figures(page, sums, limit):
    top, seen, worst = math.log(limit), 0, 0.0
    figs = re.findall(r'<svg class="(wide|narrow)" data-fig="([SR])" data-box="([^"]+)" data-range="([^"]+)"(.*?)</svg>', page, re.S)
    for _, which, box, rng, body in figs:
        x0, x1, y0, y1 = map(float, box.split(","))
        Tmax, v0, v1 = map(float, rng.split(","))
        if abs(Tmax - math.log(MILLION)) > 1e-8:
            return False, "the T axis does not end at log 1,000,000"
        lines = dict(re.findall(r'<polyline class="c k\d" data-curve="([^"]+)" points="([^"]+)"', body))
        if set(lines) != set(CURVES):
            return False, f"figure {which} does not show the five curves"
        for name, pts in lines.items():
            pts = [tuple(map(float, q.split(","))) for q in pts.split()]
            for i, (x, y) in enumerate(pts):
                T = Tmax * i / (len(pts) - 1)
                if T > top:
                    break
                v = (sums[name].S if which == "S" else sums[name].R)(T)
                worst = max(worst, abs(x - (x0 + (x1 - x0) * T / Tmax)), abs(y - (y1 - (y1 - y0) * (v - v0) / (v1 - v0))))
                seen += 1
        for name, pts in re.findall(r'<polyline class="ceil k\d" data-ceil="([^"]+)" points="([^"]+)"', body):
            ceil = FLOOR + 2 * ZEROS[f"{name}.exact"]
            pts = [tuple(map(float, q.split(","))) for q in pts.split()]
            for i, (x, y) in enumerate(pts, start=1):
                T = Tmax * i / len(pts)
                worst = max(worst, abs(x - (x0 + (x1 - x0) * T / Tmax)), abs(y - (y1 - (y1 - y0) * (ceil + dilog(math.exp(-T)) - v0) / (v1 - v0))))
                seen += 1
        if which == "R":
            f = float(re.search(r'data-floor="1"[^>]*y1="([\d.]+)"', body).group(1))
            worst = max(worst, abs(f - (y1 - (y1 - y0) * (FLOOR - v0) / (v1 - v0))))
    panels = re.findall(r'<g data-panel="([^"]+)" data-box="([^"]+)" data-range="([^"]+)">(.*?)</g>', page, re.S)
    for name, box, rng, body in panels:
        x0, x1, y0, y1 = map(float, box.split(","))
        Tmax, v0, v1 = map(float, rng.split(","))
        for kind, pts in re.findall(r'<polyline class="(c k\d|rebuilt)" data-curve="' + name + '" points="([^"]+)"', body):
            pts = [tuple(map(float, q.split(","))) for q in pts.split()]
            for i, (x, y) in enumerate(pts):
                T = Tmax * i / (len(pts) - 1)
                if kind != "rebuilt" and T > top:
                    break
                v = sums[name].R(T) if kind != "rebuilt" else (ZEROS[f"{name}.rebuild"](T) if T > 0 else 0.0)
                worst = max(worst, abs(x - (x0 + (x1 - x0) * T / Tmax)), abs(y - (y1 - (y1 - y0) * (v - v0) / (v1 - v0))))
                seen += 1
    return len(figs) == 4 and len(panels) == 10 and worst <= 0.05, f"{len(figs)} figures and {len(panels)} panels, {seen:,} points of the drawn curves recomputed, worst distance {worst:.3f} of a drawing unit"


def check_rings(page, tables):
    drawn = (ROOT / "art" / "count_the_points_rings.svg").read_text(encoding="utf-8").strip()
    if drawn not in page:
        return False, "the picture on the page is not the file in art/"
    total = 0
    for name in ("11a1", "234446a1"):
        body = re.search(rf'<g data-curve="{name}">(.*?)</g>', drawn, re.S).group(1)
        got = {}
        for kind, p, x, y, r, big, xe, ye, gap in re.findall(
                r'<path data-row="(\w+)" data-p="(\d+)" data-dots="\d+" d="M([\d.]+) ([\d.]+)A([\d.]+) [\d.]+ 0 (\d) 1 ([\d.]+) ([\d.]+)"[^>]*stroke-dasharray="0 ([\d.]+)"', body):
            x, y, r, xe, ye, gap = map(float, (x, y, r, xe, ye, gap))
            angle = math.atan2(xe - x, y + r - ye) % (2 * math.pi)
            if (angle > math.pi) != (big == "1"):
                return False, f"{name}, p = {p}: the arc goes the wrong way round"
            got.setdefault(int(p), {})[kind] = int(angle * r / gap) + 1
        for p, a in tables[name].items():
            if p <= 400:
                n = p + 1 - a
                want = {"seats": min(n, p + 1)}
                if n > p + 1:
                    want["extra"] = n - p - 1
                if got.pop(p, None) != want:
                    return False, f"{name}, p = {p}: wrong number of dots"
                total += n
        if got:
            return False, f"{name}: rings that should not be there"
    return True, f"the picture is the file in art/, and its {total:,} dots, counted from the arcs, are N_p on every ring"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", metavar="FOLDER")
    ap.add_argument("--page", default=str(ROOT / "count_the_points.html"))
    ap.add_argument("--small", default=str(SMALL))
    args = ap.parse_args()
    small_dir = Path(args.small)
    folder, limit = (Path(args.full), MILLION) if args.full else (small_dir, CUT)
    started = time.time()
    page = Path(args.page).read_text(encoding="utf-8")
    print(f"mode: {'full' if args.full else 'quick'}; tables up to {limit:,} from {folder}")

    # 1. tables and counts
    tables, wanted = {}, primes_to(limit)
    for name in CURVES:
        rows = [tuple(map(int, line.split())) for line in (folder / f"ap-{name}.txt").read_text().splitlines()]
        tables[name] = dict(rows)
        good = [p for p, _ in rows] == wanted and all(a * a <= 4 * p for p, a in rows)
        report(good, f"{name}: the table lists every prime up to {limit:,} once, and every a_p is within Hasse's bound")
    if args.full:
        sha = {w[0]: w[-1] for w in (line.split() for line in (small_dir / "README.txt").read_text().splitlines()) if len(w) == 7 and w[0] in CURVES}
        same = all(hashlib.sha256((folder / f"ap-{n}.txt").read_bytes()).hexdigest() == sha[n] for n in CURVES)
        cut = all((small_dir / f"ap-{n}.txt").read_text() == "".join(f"{p} {a}\n" for p, a in tables[n].items() if p <= CUT) for n in CURVES)
        report(same and cut, "the full tables have the SHA-256 written in tools/count_the_points_data/README.txt, and the small tables are their beginnings")
    small, counts = primes_to(3000), {}
    for name, (co, N, r) in CURVES.items():
        counts[name] = {p: points_by_pairs(co, p) if p == 2 else points_by_squares(co, p) for p in small}
        off = [p for p in small if p + 1 - counts[name][p] != tables[name][p]]
        off += [p for p in small if p < 200 and points_by_pairs(co, p) != counts[name][p]]
        report(not off, f"{name}: the points counted again modulo all {len(small)} primes up to 3,000 (below 200 also pair by pair) agree with the table" + (f"; NOT at {off[:5]}" if off else ""))
    paper = (0, 0, 0, -34 ** 2, 0)
    ways = [sum(1 for y in range(5) if (y * y - x ** 3 + 34 ** 2 * x) % 5 == 0) for x in range(5)]
    report(ways == [1, 1, 2, 2, 1] and points_by_pairs(paper, 5) == 8, "the paper's example: one y for x = 0, 1, 4, two for x = 2, 3, and eight points in all")
    lean = check_lean(counts)

    # 2. the curves
    for name, (co, N, r) in CURVES.items():
        bad = bad_primes(co)
        fine = math.prod(bad) == N and all(node and e < 12 for node, e in bad.values()) and all(abs(tables[name][p]) == 1 for p in bad if p in tables[name])
        report(fine, f"{name}: the discriminant is divisible by {', '.join(map(str, bad))} only, with a node at each, so the conductor is {N:,}")
        if r:
            ok, why = independent(co, POINTS[name], bad)
            report(ok, f"{name}: {r} independent point(s) {', '.join(map(str, POINTS[name]))}: {why}")
    text = html.unescape(re.sub(r"\s+", " ", page))
    report("(0, 17), (1, 14), (3, 7) and (5, \u22122)" in text, "the page names these four points for the curve of rank 4")

    # 3. the sums, the floor, the bounds
    sums = {n: Sum(tables[n].items(), N, r, limit) for n, (co, N, r) in CURVES.items()}
    Tend, Tmax = math.log(limit), math.log(MILLION)
    grid = [Tend * k / 2500 for k in range(1, 2501)]
    for name, s in sums.items():
        z = [s.Z(T) for T in grid]
        # between two prime powers Z is concave (S is linear there; -(r/2)T^2 and -Li2(e^-T) are concave), so its least value
        # on each piece is at an end: positive at every prime power and at the end means positive everywhere in between
        ends = [s.Z(t) for t in s.at[1:]] + [s.Z(Tend)]
        low = min(v for T, v in zip(grid, z) if T >= 1)
        report(min(z) > 0 and min(ends) > 0, f"{name}: Z(T) > 0 at {len(grid):,} values of T up to log {limit:,}, and at all {len(ends) - 1:,} prime powers (so in between too); least value for T >= 1: {low:.4f}")
        b = 2 * (s.S(Tend) - s.c * Tend - FLOOR - dilog(math.exp(-Tend))) / Tend ** 2
        report(s.r <= b < s.r + 1, f"{name}: under the Riemann hypothesis for L(E,s) the count to {limit:,} gives order of vanishing <= {b:.4f}, so <= {s.r}")

    # 3b. the zeros, and the remainder rebuilt from them
    global ZEROS
    named = dict(re.findall(r'<span data-n="([^"]+)">([^<]*)</span>', page))
    ZEROS = check_zeros({n: dict(tables[n]) for n in CURVES} if args.full else {n: dict(tables[n]) for n in CURVES}, small_dir, named, sums, Tend, bool(args.full))
    bound = number(named.get("zerobound", "0"))
    own = max(ZEROS[f"{n}.diff-own"] for n in CURVES)
    report(own <= bound, f"rebuilt from the listed zeros, the remainder agrees with the measured one to {own:.4f} at 3,001 points on 1 <= T <= log {limit:,} "
           f"(the page says within {named.get('zerobound')})")

    # 4. the numbers on the page
    last = CURVES["234446a1"][1]
    want = {"floor": FLOOR, "tmax": Tmax, "grid": GRID, "primes": len(primes_to(MILLION - 1)), "meangap": 2 * math.pi / (math.log(last) - 2 * math.log(2 * math.pi))}
    want["powers"] = sum(1 for p in primes_to(MILLION - 1) for j in range(1, 20) if p ** j < MILLION)
    want.update(lean)
    for name, s in sums.items():
        want.update({f"{name}.N": CURVES[name][1], f"{name}.rank": s.r, f"{name}.lin": s.c})
    for name in ("11a1", "234446a1"):
        t = [(p, a) for p, a in tables[name].items() if p <= 400]
        want.update({f"rings.{name}.mean": sum(a * p ** -0.5 for p, a in t) / len(t), f"rings.{name}.more": sum(a < 0 for _, a in t),
                     f"rings.{name}.fewer": sum(a > 0 for _, a in t), "rings.primes": len(t)})
    for k in ("Lr", "exact", "nz", "nzf", "ceil"):
        want.update({f"{n}.{k}": ZEROS[f"{n}.{k}"] for n in CURVES})
    want.update({"L4short": ZEROS["L4short"], "zerostotal": ZEROS["zerostotal"], "rebuiltgrid": 1400, "realpoints": ZEROS["realpoints"]})
    later = {f"{n}.{k}" for n in CURVES for k in ("read", "fit", "Rmin", "Rmax", "bound", "zeros", "diff")} | {"gapabove", "worstfit", "near", "spanmin", "spanmax"}
    claims = {"places", "zerobound"}        # checked above as claims (a bound that must hold), not as values
    if args.full:
        pts, misses = [Tmax * k / GRID for k in range(1, GRID + 1)], []
        for name, s in sums.items():
            R = [s.R(T) for T in pts]
            up = [(T, v) for T, v in zip(pts, R) if T >= Tmax / 2]
            # slope of S - (r/2)T^2 = c + slope of R, by the normal equations of a straight line
            m, sx, sy = len(up), sum(T for T, _ in up), sum(v for _, v in up)
            extra = (m * sum(T * v for T, v in up) - sx * sy) / (m * sum(T * T for T, _ in up) - sx * sx)
            misses.append(abs(extra))
            want[f"{name}.span"] = max(v for _, v in up) - min(v for _, v in up)
            want[f"{name}.diff"] = ZEROS[f"{name}.diff"]
            want.update({f"{name}.read": s.r + 2 * R[-1] / Tmax ** 2, f"{name}.fit": s.c + extra, f"{name}.Rmin": min(R), f"{name}.Rmax": max(R),
                         f"{name}.zeros": sy / m - FLOOR, f"{name}.bound": s.r + 2 * s.Z(Tmax) / Tmax ** 2})
        want.update({"spanmin": min(want[f"{n}.span"] for n in CURVES), "spanmax": max(want[f"{n}.span"] for n in CURVES)})
        want.update({"gapabove": want["11a1.Rmin"] - FLOOR, "worstfit": max(misses), "near": math.sqrt(12 * want["234446a1.zeros"]) / Tmax ** 2})
        report(min(want[f"{n}.Rmin"] for n in CURVES) == want["11a1.Rmin"], "the lowest remainder of the five is the one of the curve of rank 0, as the page says")
        lv = [want[f"{n}.zeros"] for n in CURVES]
        report(lv == sorted(lv), "the measured 2 sum 1/g^2 grows with the conductor over the five curves, as the page says")
    shown = re.findall(r'<span data-n="([^"]+)">([^<]*)</span>', page)
    unknown = [k for k, _ in shown if k not in want and k not in later and k not in claims]
    report(not unknown and page.count(" data-n=") == len(shown), f"every named number on the page is one this checker knows ({len(shown)} places)" + (f"; NOT {unknown}" if unknown else ""))
    missing = [k for k in later | claims | {k for k in want if not k.endswith(".span")} if k not in {q for q, _ in shown}]
    report(not missing, "no named number is missing from the page" + (f"; MISSING {missing}" if missing else ""))
    wrong = [f"{k}: page {t}, here {want[k]:.6f}" for k, t in shown if k in want and abs(number(t) - want[k]) > 0.5 * 10 ** -digits(t) + 1e-7]
    done = [k for k, _ in shown if k in want]
    report(not wrong, f"{len(done)} of the {len(shown)} numbers were worked out again and agree to the last printed digit" + ("; WRONG " + "; ".join(wrong) if wrong else ""))
    visible = re.sub(r"<(script|style|svg|pre)\b.*?</\1>", " ", page, flags=re.S)
    visible = re.sub(r'<span data-n="[^"]+">[^<]*</span>', " ", visible)
    stray = [m for m in re.findall(r"\d+(?:[.,]\d+)+", html.unescape(re.sub(r"<[^>]+>", " ", visible))) if m not in ("3,000", "1.4", "1.1", "4.1", "2209.12832", "2611.21447")]
    report(not stray, "no other number with a decimal point or a thousands comma is typed into the text (apart from 3,000, this checker's range, the labels Corollary 1.4, Theorem 1.1 and Theorem 4.1, and two arXiv numbers)" + (f"; FOUND {stray}" if stray else ""))

    # 5. figures, the script's data, the picture
    report(*check_figures(page, sums, limit))
    data = json.loads(re.search(r"^const DATA = (\{.*\});$", page, re.M).group(1))["curves"]
    few, good, values = [p for p in small if p <= 499], len(data) == 5, 0
    for d, (name, (co, N, r)) in zip(data, CURVES.items()):
        good &= d["name"] == name and tuple(d["a"]) == co and d["N"] == N and d["rank"] == r and d["counts"] == [counts[name][p] for p in few]
        # the script's sum up to 499 includes everything below 500; the term at 499 itself has weight zero
        good &= abs(d["S499"] - sums[name].S(math.log(499))) < 1e-8
        values += len(d["counts"]) + 1
    report(good, f"the {values} numbers the page's script tests itself against (N_p to 499 and one sum, for five curves) are right; the script itself is not run here")
    report(*check_rings(page, tables))
    outside = [u for u in re.findall(r'(?:src|href)="([^"#]+)"', page) if "://" in u or not (ROOT / u).exists()] + re.findall(r"@import|url\(|fetch\(|XMLHttpRequest", page)
    report(not outside, "the page loads nothing, and every link leads to a file of this repository" + (f"; NOT {outside}" if outside else ""))

    markers = len(re.findall(r"\[\[SOURCE TO BE READ", page))
    print(f"note  {markers} sentence(s) on the page still wait for a source: [[SOURCE TO BE READ BY CONFLUENCE: ...]]")
    if not args.full:
        print(f"note  NOT worked out again in quick mode, because they need the tables up to 1,000,000 (run --full FOLDER): {', '.join(sorted(later))}; "
              "and the measured curves in the figures to the right of 100,000; the remainder against the zeros is checked to log 100,000 only")
    print(f"time  {time.time() - started:.0f} s")
    print(f"{len(FAILED)} CHECK(S) FAILED" if FAILED else f"ALL CHECKS PASS ({'full' if args.full else 'quick'} mode)")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
