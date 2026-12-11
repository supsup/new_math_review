#!/usr/bin/env python3
"""Re-checks every number fourterm_surfaces.html displays.

Usage:  python3 -I tools/check_fourterm_surfaces.py          (pure Python; uses node, if present, to run the page's math block)

1. Real lines: enumerate all 3N^2 complex lines with complex roots (cmath), count the real ones, and
   compare with the page's closed rule (via node) for N = 2..12 and all 8 sign patterns.
2. Each real line lies on its surface: exact (Fraction) check at N + 1 parameter values, which forces
   the degree-N polynomial in the parameter to vanish identically.
3. Curvature: the implicit Gaussian-curvature formula reproduces K = -1/(x^2+y^2+z^2)^2 on the
   hyperboloid x^2 + y^2 - z^2 = 1 and K = 1 on the unit sphere; K <= 0 along every real line;
   K = 0 on the coordinate planes for N >= 3.
4. Statement coverage and the low-genus table (N - 8) delta <= 6(g - 1), recomputed and compared.
5. Overlay identities: the page's N = 4 list equals the 12 primitive solutions in fourterm_search_output.txt,
   every identity holds in exact integers, and the search reports zero solutions for N = 5..12.
6. Overlay placements: counts recomputed independently and each plotted point verified exactly.
7. Side facts quoted in the caption: 1^3 + 12^3 = 9^3 + 10^3, det(J - I) = -3 for the 4x4 case.
"""
import cmath
import itertools
import json
import os
import re
import shutil
import subprocess
from fractions import Fraction

TOOLS = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.join(os.path.dirname(TOOLS), "crew_visuals")  # the page lives in crew_visuals/
HTML = os.path.join(HERE, "fourterm_surfaces.html")
SEARCH = os.path.join(TOOLS, "fourterm_search_output.txt")  # the exhaustive N = 4 search this page overlays
fails = []
SIGNS8 = [tuple(-1 if m >> b & 1 else 1 for b in range(3)) for m in range(8)]
PAIRINGS = [(0, 1, 2, 3), (0, 2, 1, 3), (1, 2, 0, 3)]


def check(ok, msg):
    if not ok:
        fails.append(msg)


# ---------- 1, 2: lines ----------
def complex_lines(N, eps):
    c = list(eps) + [-1]
    out = []
    for pi, (i, j, k, l) in enumerate(PAIRINGS):
        ra, rb = -c[j] / c[i], -c[l] / c[k]
        for u in range(N):
            for v in range(N):
                a = cmath.rect(1, (cmath.phase(complex(ra)) + 2 * cmath.pi * u) / N)
                b = cmath.rect(1, (cmath.phase(complex(rb)) + 2 * cmath.pi * v) / N)
                out.append((pi, a, b))
    return out


def real_lines_bruteforce(N, eps):
    res = set()
    for pi, a, b in complex_lines(N, eps):
        if abs(a.imag) < 1e-9 and abs(b.imag) < 1e-9:
            res.add((pi, round(a.real), round(b.real)))
    return res


def line_on_surface_exact(N, eps, pi, a, b):
    i, j, k, _ = PAIRINGS[pi]
    for s in range(-N // 2 - 1, N - N // 2 + 1):  # N + 2 distinct integer values
        q = [Fraction(0)] * 3
        q[k] = Fraction(b)
        q[i] += a * s
        q[j] += s
        if sum(e * x ** N for e, x in zip(eps, q)) - 1 != 0:
            return False
    return True


# ---------- 3: curvature ----------
def K_implicit(g, h):
    """Gaussian curvature for F with diagonal Hessian h and gradient g."""
    g2 = sum(x * x for x in g)
    return (g[0] ** 2 * h[1] * h[2] + g[1] ** 2 * h[0] * h[2] + g[2] ** 2 * h[0] * h[1]) / g2 ** 2


def grad_hess(N, eps, q):
    g = [eps[a] * N * q[a] ** (N - 1) for a in range(3)]
    h = [eps[a] * N * (N - 1) * q[a] ** (N - 2) for a in range(3)]
    return g, h


def curvature_checks():
    # hyperboloid x^2 + y^2 - z^2 = 1 at a few points
    for t, z in [(0.3, 0.0), (1.1, 0.7), (2.0, -1.5)]:
        r = (1 + z * z) ** 0.5
        q = [r * cmath.cos(t).real, r * cmath.sin(t).real, z]
        g, h = grad_hess(2, (1, 1, -1), q)
        want = -1 / (q[0] ** 2 + q[1] ** 2 + q[2] ** 2) ** 2
        check(abs(K_implicit(g, h) - want) < 1e-12, f"hyperboloid K mismatch at {q}")
    g, h = grad_hess(2, (1, 1, 1), [0.6, 0.0, 0.8])
    check(abs(K_implicit(g, h) - 1) < 1e-12, "sphere K != 1")
    # K <= 0 along every real line, K = 0 on coordinate planes (N >= 3)
    worst = 0.0
    for N in range(2, 13):
        for eps in SIGNS8:
            for pi, a, b in real_lines_bruteforce(N, eps):
                i, j, k, _ = PAIRINGS[pi]
                for s in [x / 7 for x in range(-20, 21) if x != 0]:
                    q = [0.0] * 3
                    q[k] = float(b); q[i] += a * s; q[j] += s
                    g, h = grad_hess(N, eps, q)
                    if sum(x * x for x in g) == 0:
                        continue
                    K = K_implicit(g, h)
                    worst = max(worst, K)
                    check(K <= 1e-12, f"K > 0 on a real line: N={N} eps={eps} pairing={pi} s={s} K={K}")
            if N >= 3:
                # points on the surface with x = 0 and y, z != 0: K must vanish there
                for z in (0.4, 0.7, 1.3):
                    rhs = (1 - eps[2] * z ** N) / eps[1]          # y^N = rhs
                    if N % 2 == 0 and rhs <= 0:
                        continue
                    y = abs(rhs) ** (1 / N) * (1 if rhs > 0 else -1)
                    if y == 0:
                        continue
                    g, h = grad_hess(N, eps, [0.0, y, z])
                    check(K_implicit(g, h) == 0, f"K != 0 on x = 0 at N={N} eps={eps} z={z}")
    return worst


# ---------- 4: statement and genus table ----------
def covered(N):
    return N >= 7 and N != 8


def low_genus(N):
    out = []
    for g in (0, 1):
        # least integer delta >= 1 with (N - 8) delta <= 6 (g - 1), or None if there is none
        ok = [d for d in range(1, 200) if (N - 8) * d <= 6 * (g - 1)]
        out.append(ok[0] if ok else None)
    return out


# ---------- 5: identities ----------
def parse_search():
    txt = open(SEARCH).read()
    sols, zero = [], {}
    for blk in re.split(r"(?m)^N=", txt)[1:]:
        N = int(blk.split()[0])
        for m in re.finditer(r"(\d+)\^(\d+) \+ (\d+)\^\d+ = (\d+)\^\d+ \+ (\d+)\^\d+", blk):
            sols.append((N, (int(m.group(1)), int(m.group(3))), (int(m.group(4)), int(m.group(5)))))
        zero[N] = all(int(x) == 0 for x in re.findall(r"(\d+) solutions", blk))
    return sols, zero


# ---------- run the page's math block ----------
def run_page_math():
    if not shutil.which("node"):
        return None
    src = open(HTML).read()
    m = re.search(r"/\*MATH-BEGIN\*/(.*?)/\*MATH-END\*/", src, re.S)
    check(m is not None, "MATH markers not found in the page")
    driver = r"""
const out = { fail: FOURTERM.fail, lines: {}, genus: {}, covered: {}, sols: [], rat: {} };
for (let N = 2; N <= 12; N++) {
  out.genus[N] = FOURTERM.lowGenus(N); out.covered[N] = FOURTERM.covered(N);
  for (const e of FOURTERM.SIGNS8) {
    out.lines[N + ":" + e.join(",")] = FOURTERM.realLines(N, e).map(L => [L.pairing, L.a, L.b, L.eq]);
    const R = FOURTERM.ratPoints(N, e, 2.2), Rall = FOURTERM.ratPoints(N, e, 1e9);
    out.rat[N + ":" + e.join(",")] = { inBox: R.pts.length, images: R.images, sols: R.sols,
      pts: Rall.pts.map(p => [p.num, p.den]) };
  }
}
out.sols = FOURTERM.SOLUTIONS.map(S => [S.N, S.lhs, S.rhs, S.ok]);
process.stdout.write(JSON.stringify(out));
"""
    r = subprocess.run(["node", "-"], input="\"use strict\";\n" + m.group(1) + driver,
                       capture_output=True, text=True, timeout=30)
    check(r.returncode == 0, "node failed: " + r.stderr[:400])
    return json.loads(r.stdout) if r.returncode == 0 else None


def main():
    js = run_page_math()
    if js is None:
        print("node not available: page-vs-Python comparisons skipped")
    else:
        check(js["fail"] == [], f"page self-check failures: {js['fail']}")

    print("1-2. Real lines (count drawn / 3N^2):")
    for N in range(2, 13):
        row = []
        for eps in [(1, 1, -1), (1, 1, 1), (1, -1, -1), (-1, -1, -1)]:
            bf = real_lines_bruteforce(N, eps)
            check(len(complex_lines(N, eps)) == 3 * N * N, "complex count")
            for (pi, a, b) in bf:
                check(line_on_surface_exact(N, eps, pi, a, b), f"line not on surface N={N} eps={eps}")
            row.append(len(bf))
        for eps in SIGNS8:
            bf = real_lines_bruteforce(N, eps)
            if js:
                pg = {(L[0], L[1], L[2]) for L in js["lines"][f"{N}:{','.join(map(str, eps))}"]}
                check(pg == bf, f"page real lines differ at N={N} eps={eps}: {pg} vs {bf}")
        print(f"   N={N:2d}  3N^2={3*N*N:3d}   2+2:{row[0]}  3+1:{row[1]}  1+3:{row[2]}  0+4:{row[3]}")

    worst = curvature_checks()
    print(f"3. Curvature formula OK on sphere/hyperboloid; max K sampled on real lines = {worst:.3g} (must be <= 0)")

    print("4. Statement coverage and low-genus table:")
    for N in range(2, 13):
        lg = low_genus(N)
        if js:
            check(js["covered"][str(N)] == covered(N), f"coverage differs at N={N}")
            for g in (0, 1):
                pr = js["genus"][str(N)][g]
                py_excl = lg[g] is None
                check(pr["excluded"] == py_excl, f"genus {g} exclusion differs at N={N}")
                if not py_excl:
                    check(pr["minDeg"] == lg[g], f"genus {g} min degree differs at N={N}: {pr['minDeg']} vs {lg[g]}")
                check(pr["boundary"] == (N == 8 and g == 1), f"boundary flag at N={N} g={g}")
        print(f"   N={N:2d} covered={covered(N)!s:5}  g=0: " + ("excluded" if lg[0] is None else f"deg>={lg[0]}")
              + "   g=1: " + ("excluded" if lg[1] is None else f"deg>={lg[1]}"))

    print("5. Overlay identities:")
    sols, zero = parse_search()
    check(len(sols) == 12 and all(s[0] == 4 for s in sols), f"expected 12 N=4 solutions in search_output, got {len(sols)}")
    check(all(zero.get(N) for N in range(5, 13)), "search_output reports a solution for some N in 5..12")
    lit = [(4, (95800, 217519, 414560), (422481,)), (4, (2682440, 15365639, 18796760), (20615673,))]
    for N, l, r in sols + lit:
        check(sum(x ** N for x in l) == sum(x ** N for x in r), f"identity fails {l} {r}")
    if js:
        page = {(S[0], tuple(S[1]), tuple(S[2])) for S in js["sols"]}
        check(page == {(N, tuple(l), tuple(r)) for N, l, r in sols + lit}, "page solution list differs from fourterm_search_output + fourterm_geometry.py list")
        check(all(S[3] is True for S in js["sols"]), "page did not verify every identity")
    print(f"   {len(sols)} primitive 2=2 solutions at N=4 from fourterm_search_output.txt + 2 literature 3=1 identities: exact check done")

    print("6. Overlay placements (N = 4, box 2.2):")
    allsols = [(l + r, [1] * len(l) + [-1] * len(r)) for N, l, r in sols + lit]
    for eps in SIGNS8:
        c = list(eps) + [-1]
        seen = set()
        for v, s in allsols:
            for g in (1, -1):
                for P in itertools.permutations(range(4)):
                    if all(g * s[P[t]] == c[t] for t in range(4)):
                        for f in SIGNS8:
                            seen.add((tuple(f[t] * v[P[t]] for t in range(3)), v[P[3]]))
        inbox = sum(1 for num, den in seen if max(abs(x) for x in num) <= Fraction(22, 10) * den)
        for num, den in seen:
            check(sum(e * x ** 4 for e, x in zip(eps, num)) == den ** 4, "placement not on surface")
        if js:
            R = js["rat"][f"4:{','.join(map(str, eps))}"]
            check(R["images"] == len(seen) and R["inBox"] == inbox, f"overlay counts differ for eps={eps}: page {R['images']}/{R['inBox']} vs {len(seen)}/{inbox}")
            check({(tuple(p[0]), p[1]) for p in R["pts"]} == seen, f"overlay point sets differ for eps={eps}")
        print(f"   eps={eps}: {len(seen):3d} placements, {inbox:3d} inside the box")

    print("7. Side facts:")
    check(1 ** 3 + 12 ** 3 == 9 ** 3 + 10 ** 3 == 1729, "1729")
    M = [[0 if i == j else 1 for j in range(4)] for i in range(4)]

    def det(m):
        return m[0][0] if len(m) == 1 else sum((-1) ** c * m[0][c] * det([r[:c] + r[c + 1:] for r in m[1:]]) for c in range(len(m)))
    check(det(M) == -3, "det(J - I) != -3")
    print("   1^3 + 12^3 = 9^3 + 10^3 = 1729; det(J - I) = -3 (4x4)")

    print("\nRESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
    for f in fails[:20]:
        print("  -", f)
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
