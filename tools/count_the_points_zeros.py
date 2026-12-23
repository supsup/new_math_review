#!/usr/bin/env python3
"""The zeros of L(E,s) for the five curves of count_the_points.html (after Confluence's lzeros.py, made self-contained).

Usage:  python3 -I tools/count_the_points_zeros.py [FOLDER]       (FOLDER: the tables ap-<curve>.txt, default tools/count_the_points_data)

Writes tools/count_the_points_data/zeros-<curve>.txt (the heights g > 0 of the zeros 1 + ig of L(E,s) below 100, found on the line)
and tools/count_the_points_data/zeros.json (the numbers below, per curve). tools/count_the_points_data.py reads both and never computes
zeros itself; tools/check_count_the_points.py checks them by a route of its own. About 20 seconds; the tables up to 100,000 are enough.

METHOD (classical, Hecke's integral; nothing here is from the paper under review). With q = exp(-2 pi u / sqrt N),
    phi(u) = sum a_n q^n,  Lambda(s) = (sqrt N / 2 pi)^s Gamma(s) L(E,s) = integral_0^inf phi(u) u^(s-1) du.
Modularity gives phi(1/u) = eps u^2 phi(u). With u = e^v and F(v) = phi(e^v) e^v this is F(-v) = eps F(v), and
    Lambda(1 + w) = integral over the whole line of F(v) e^(wv) dv.
F is analytic in a strip and decays doubly exponentially both ways, so the trapezoid sum with step h = 1/50 converges geometrically.
On the line w = it the value is real (eps = +1) or purely imaginary (eps = -1); its sign changes are zeros ON the line. The value is
smaller than F by about e^(-pi t / 2), so the sums are done in binary fixed point with PREC bits (Python integers).
Moments mu_j = integral F(v) v^j dv = Lambda^(j)(1):  L^(r)(E,1) = mu_r 2 pi / sqrt N (the lower moments vanish), and
    2 sum over g > 0 of 1/g^2 = (log Lambda_r)''(1) = 2 mu_(r+2) / ((r+1)(r+2) mu_r),   Lambda_r(1 + w) = Lambda(1 + w) / w^r.
Checks that can fail (each printed): F(-v) = eps F(v) computed from both sides at v = 0.3, 0.7, 1.1 (this tests every a_n used, the
conductor and the sign); the moments below the rank vanish; the number of sign changes against the counting formula
(T log(sqrt N / 2 pi) + arg Gamma(1 + iT)) / pi - r/2. Standard library only."""
import cmath
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tools" / "count_the_points_data"
CURVES = [("11a1", 11, 0), ("37a1", 37, 1), ("389a1", 389, 2), ("5077a1", 5077, 3), ("234446a1", 234446, 4)]
PREC, H_DEN, TMAX, SCAN = 520, 50, 100, 50          # bits; step 1/50 in v; zeros below 100; scan t in steps of 1/50
HEIGHTS = (20, 40, 60, 80, 100)
REAL = 200                                               # points of the real axis between the centre and s = 2
ONE = 1 << PREC


def fmul(a, b):
    return (a * b) >> PREC


def log2rel(a, b):
    """log2 |a/b|, to the nearest bit, for fixed-point numbers; None if a = 0."""
    return abs(a).bit_length() - abs(b).bit_length() if a else None


def to_float(a):
    return math.ldexp(a >> max(0, a.bit_length() - 60), max(0, a.bit_length() - 60) - PREC) if a >= 0 else -to_float(-a)


def atan_inv(n):
    x, s, k, sign = ONE // n, ONE // n, 1, -1
    while x:
        x //= n * n
        s += sign * (x // (2 * k + 1))
        k, sign = k + 1, -sign
    return s


PI = 16 * atan_inv(5) - 4 * atan_inv(239)


def exp_fp(x):
    m = max(0, abs(x).bit_length() - PREC + 40)
    y, term, s, k = x >> m, ONE, ONE, 1
    while term:
        term = fmul(term, y) // k
        s += term
        k += 1
    for _ in range(m):
        s = fmul(s, s)
    return s


def cos_sin_fp(th):
    x2, c, term, k = fmul(th, th), ONE, ONE, 0
    while term:
        k += 2
        term = -fmul(term, x2) // (k * (k - 1))
        c += term
    s = term = th
    k = 1
    while term:
        k += 2
        term = -fmul(term, x2) // (k * (k - 1))
        s += term
    return c, s


def coefficients(ap, N, nmax):
    """a_n for n <= nmax from a_p: multiplicative, a_(p^e) = a_p a_(p^(e-1)) - p a_(p^(e-2)) at good p, a_p^e at bad p."""
    a, spf = [0] * (nmax + 1), list(range(nmax + 1))
    a[1] = 1
    for i in range(2, math.isqrt(nmax) + 1):
        if spf[i] == i:
            for j in range(i * i, nmax + 1, i):
                if spf[j] == j:
                    spf[j] = i
    for n in range(2, nmax + 1):
        p, m, e = spf[n], n, 0
        while m % p == 0:
            m, e = m // p, e + 1
        if m > 1:
            a[n] = a[m] * a[n // m]
        elif e == 1:
            a[n] = ap[p]
        elif N % p == 0:
            a[n] = ap[p] ** e
        else:
            a[n] = ap[p] * a[n // p] - p * a[n // (p * p)]
    return a


class Curve:
    def __init__(self, name, N, r, ap):
        self.name, self.N, self.r = name, N, r
        self.h = (1 << PREC) // H_DEN
        self.c0 = (2 * PI << PREC) // math.isqrt(N << (2 * PREC))          # 2 pi / sqrt N
        self.nmax = int(PREC * math.log(2) / to_float(self.c0)) + 50
        need = int(self.nmax * 3.2) + 10                                     # room for F at negative v
        if max(ap) < need:
            sys.exit(f"REFUSING: {name} needs a_p up to {need:,}; the table ends at {max(ap):,}")
        self.a = coefficients(ap, N, need)
        eh, ev, self.F = exp_fp(self.h), ONE, []
        while True:
            f = self.F_at(ev)
            self.F.append(f)
            if len(self.F) > 20 and f == 0:
                break
            ev = fmul(ev, eh)
        self.K = len(self.F) - 1

    def F_at(self, ev):
        q, qn, s, a = exp_fp(-fmul(self.c0, ev)), ONE, 0, self.a
        for n in range(1, len(a)):
            qn = fmul(qn, q)
            if qn == 0:
                break
            if a[n]:
                s += a[n] * qn
        return fmul(s, ev)

    def symmetry(self):
        out = []
        for v in (0.3, 0.7, 1.1):
            k = round(v * H_DEN)
            fp, fm = self.F[k], self.F_at(exp_fp(-k * self.h))
            eps = 1 if (fp > 0) == (fm > 0) else -1
            out.append((eps, log2rel(fm - eps * fp, fp)))
        return out

    def moment(self, j):
        sgn = 1 + self.eps * (-1) ** j
        if sgn == 0:
            return 0
        s = sum(self.F[k] * (k * self.h) ** j for k in range(1, self.K + 1))
        s = sgn * (s >> (PREC * j)) + (self.F[0] if j == 0 else 0)
        return fmul(s, self.h)

    def real_changes(self):
        """Changes of sign (or zeros) of Lambda(1 + w) at w = j/REAL, j = 1..REAL: h times the sum of F_k (e^(w k h) + eps e^(-w k h))."""
        changes, prev = 0, 0
        for j in range(1, REAL + 1):
            e = exp_fp((self.h * j) // REAL)
            einv, up, down = (ONE << PREC) // e, ONE, ONE
            acc = self.F[0] * ONE if self.eps == 1 else 0
            for k in range(1, self.K + 1):
                up, down = fmul(up, e), fmul(down, einv)
                acc += self.F[k] * (up + self.eps * down)
            sign = (acc > 0) - (acc < 0)
            if sign == 0 or (prev and sign != prev):
                changes += 1
            prev = sign or prev
        return changes

    def value(self, t_num, t_den):
        """Proportional to Lambda(1 + it): the cosine sum for eps = +1, the sine sum for eps = -1 (t = t_num / t_den)."""
        c, s = cos_sin_fp((self.h * t_num) // t_den)
        F, two_c = self.F, 2 * c
        if self.eps == 1:
            c0, c1, acc = ONE, c, F[0] * ONE // 2 + F[1] * c
        else:
            c0, c1, acc = 0, s, F[1] * s
        for k in range(2, self.K + 1):
            c0, c1 = c1, ((two_c * c1) >> PREC) - c0
            acc += F[k] * c1
        return acc

    def zeros(self):
        zs, prev = [], None
        for j in range(1, TMAX * SCAN + 1):
            v = self.value(j, SCAN)
            if prev is not None and v and (v > 0) != (prev > 0):
                lo, hi, den, flo = j - 1, j, SCAN, prev
                for _ in range(46):
                    lo, hi, den = 2 * lo, 2 * hi, 2 * den
                    fm = self.value(lo + 1, den)
                    if fm == 0 or (fm > 0) == (flo > 0):
                        lo, flo = lo + 1, fm or flo
                    else:
                        hi = lo + 1
                zs.append((lo + hi) / (2 * den))
            if v:
                prev = v
        return zs


def arg_gamma(z):
    s = 0j
    while z.real < 25:
        s -= cmath.log(z)
        z += 1
    s += (z - 0.5) * cmath.log(z) - z + 0.5 * math.log(2 * math.pi) + 1 / (12 * z) - 1 / (360 * z ** 3) + 1 / (1260 * z ** 5)
    return s.imag


def formula(N, r, T):
    return (T * math.log(math.sqrt(N) / (2 * math.pi)) + arg_gamma(complex(1, T))) / math.pi - r / 2


def digits(a, b, places):
    """a / b as a decimal string with the given number of places, exactly rounded, from fixed-point a and b."""
    scale = 10 ** places
    q = (2 * abs(a) * scale + abs(b)) // (2 * abs(b))
    sign = "-" if (a < 0) != (b < 0) and q else ""
    return f"{sign}{q // scale}.{q % scale:0{places}d}"


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    summary = {}
    for name, N, r in CURVES:
        t0 = time.time()
        ap = {int(p): int(a) for p, a in (line.split() for line in (folder / f"ap-{name}.txt").read_text().splitlines())}
        E = Curve(name, N, r, ap)
        sym = E.symmetry()
        E.eps = sym[0][0]
        if any(e != E.eps for e, _ in sym) or (-1) ** r != E.eps:
            sys.exit(f"REFUSING: {name}: the sign of the symmetry is not (-1)^rank")
        mu = [E.moment(j) for j in range(r + 3)]
        low = {j: log2rel(mu[j], mu[r]) for j in range(r) if (j - r) % 2 == 0}     # the odd ones vanish by the symmetry itself
        if any(v > -400 for v in low.values()):
            sys.exit(f"REFUSING: {name}: a moment below the rank does not vanish: {low}")
        fact = math.factorial(r)
        lr = digits(fmul(mu[r], E.c0), fact << PREC, 15)                          # L^(r)(E,1)/r!
        second = digits(2 * mu[r + 2], (r + 1) * (r + 2) * mu[r], 12)
        zs = E.zeros()
        counts = [[T, sum(1 for z in zs if z <= T), round(formula(N, r, T), 4)] for T in HEIGHTS]
        if any(abs(f - c) > 2 for _, f, c in counts):
            sys.exit(f"REFUSING: {name}: the zeros found do not track the counting formula: {counts}")
        (OUT / f"zeros-{name}.txt").write_text(f"# positive heights g of the zeros 1 + ig of L(E,s), E = {name}, below {TMAX}: sign changes on the line; "
                                               f"tools/count_the_points_zeros.py, {PREC} bits, step 1/{H_DEN}\n" + "".join(f"{z:.12f}\n" for z in zs))
        summary[name] = {"N": N, "rank": r, "eps": E.eps, "symmetry_log2": [s for _, s in sym], "vanishing_log2": {str(j): v for j, v in low.items()},
                         "L_r_over_r_factorial": lr, "two_sum_inv_g2": second, "zeros_below": TMAX, "zeros": len(zs), "counts": counts,
                         "step": f"1/{H_DEN}", "bits": PREC, "real_axis": {"points": REAL, "sign_changes": E.real_changes()}}
        print(f"{name}: eps {E.eps:+d}, symmetry to 2^{', 2^'.join(str(s) for _, s in sym)}; vanishing moments "
              f"{', '.join(f'mu_{j} 2^{v}' for j, v in low.items()) or 'none'}; L^({r})(E,1)/{r}! = {lr}; (log Lambda_r)''(1) = {second}; "
              f"{len(zs)} zeros below {TMAX}; real axis {summary[name]['real_axis']['sign_changes']} changes of sign at {REAL} points; found/formula {', '.join(f'{T}: {f}/{c:.2f}' for T, f, c in counts)} ({time.time() - t0:.1f} s)")
    (OUT / "zeros.json").write_text(json.dumps(summary, indent=1) + "\n")
    print("wrote tools/count_the_points_data/zeros-<curve>.txt and zeros.json")


if __name__ == "__main__":
    main()
