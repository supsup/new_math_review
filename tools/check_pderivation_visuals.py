"""Recompute every number the two visuals display, independently of their JavaScript, and compare.

    python3 -I tools/check_pderivation_visuals.py          check both pages (exit 1 on any mismatch)
    python3 -I tools/check_pderivation_visuals.py --emit   print the EXPECTED JSON blocks the pages embed

Each page embeds <script type="application/json" id="expected">, recomputes the same numbers live in JS
and refuses to draw (red banner) if they differ. This script recomputes them a second time in Python with
different algorithms where it can, compares against the embedded block, and, if `node` is on PATH, also runs
each page's <script id="math"> block headless and compares that live JS output too. It writes no files.
"""
import json, os, re, shutil, subprocess, sys
from math import gcd, log

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "crew_visuals")  # the pages live in crew_visuals/
FAILS, PASSES = [], []

def check(cond, what):
    (PASSES if cond else FAILS).append(what)
    if not cond: print("  FAIL:", what)

def vp(n, p):
    k = 0
    while n % p == 0: n //= p; k += 1
    return k

# ---------------------------------------------------------------- visual 1: the p-derivation flow
def flow(p, N):
    M, Mn = p ** (N + 1), p ** N
    fx, d, v, st = [0] * M, [0] * M, [0] * M, [0] * M
    for x in range(M):
        fx[x] = pow(x, p, M)
        # delta_p from the exact integer formula (x - x^p)/p, then reduced: independent of the page's mod-M route
        d[x] = ((x - x ** p) // p) % Mn
        v[x] = N if d[x] == 0 else vp(d[x], p)
    for x in range(M):
        y, k = x, 0
        while fx[y] != y: y, k = fx[y], k + 1
        st[x] = k
    teich = [x for x in range(M) if fx[x] == x]
    hv, hs = [0] * (N + 1), [0] * (N + 1)
    for x in range(M): hv[v[x]] += 1; hs[st[x]] += 1
    h = 0
    for x in range(M):
        for val in (fx[x], d[x], v[x], st[x]): h = (h * 31 + val) % 1000000007
    fib = {}
    for x in range(M): fib[d[x]] = fib.get(d[x], 0) + 1
    fibre = len(fib) == Mn and set(fib.values()) == {p}
    mism = [x for x in range(M) if x % p and st[x] != N - v[x]]
    # cross-checks that are not displayed but justify the captions
    check(teich == sorted({pow(x, p ** N, M) for x in range(M)}), f"p={p} N={N}: fixed points of x->x^p = image of x->x^(p^N)")
    check(teich == sorted([0] + [x for x in range(M) if x % p and pow(x, p - 1, M) == 1]), f"p={p} N={N}: Teichmuller = {{0}} u mu_(p-1)")
    check(teich == [x for x in range(M) if d[x] == 0], f"p={p} N={N}: zeros of delta_p mod p^N = Teichmuller points")
    check(len(teich) == p and sorted(t % p for t in teich) == list(range(p)), f"p={p} N={N}: one Teichmuller point per residue mod p")
    check(all(vp((x - fx[x]) % M or M, p) == min(v[x] + 1, N + 1) for x in range(M)),
          f"p={p} N={N}: level of the arrow's deepest common node = v_p(delta_p x) + 1")
    check(hv == [(p - 1) * p ** (N - j) for j in range(N)] + [p], f"p={p} N={N}: v-class counts = valuation law of a uniform residue mod p^N")
    check(max(st) <= N, f"p={p} N={N}: every residue reaches a Teichmuller point within N steps")
    if p == 2:
        check(mism == ([x for x in range(M) if x % 4 == 3] if N >= 2 else []), f"p=2 N={N}: colourings differ on units exactly at x = 3 mod 4 (N >= 2)")
    else:
        check(mism == [], f"p={p} N={N}: on units steps = N - v_p(delta_p x)")
    return {"teich": teich, "hv": hv, "hs": hs, "digest": h, "fibre": fibre, "unitMismatch": len(mism)}

def flow_all():
    d2 = lambda x: (x - x * x) // 2
    check(all(d2(a + b) == d2(a) + d2(b) - a * b for a in range(-60, 61) for b in range(-60, 61)),
          "caption: delta_2(a + b) = delta_2(a) + delta_2(b) - ab (the Witt carry; proved in Identities.lean)")
    return {f"{p},{N}": flow(p, N) for p in (2, 3, 5, 7) for N in (1, 2, 3, 4)}

# ---------------------------------------------------------------- visual 2: abc triples
X = 10 ** 5
POP_BOUNDS = (1000, 3000, 10000)
FAMOUS = [  # (a, b, c, claimed factorisations from the brief)
    (2, 3 ** 10 * 109, 23 ** 5, "2", "3^10*109", "23^5"),
    (11 ** 2, 3 ** 2 * 5 ** 6 * 7 ** 3, 2 ** 21 * 23, "11^2", "3^2*5^6*7^3", "2^21*23"),
    (1, 2 * 3 ** 7, 5 ** 4 * 7, "1", "2*3^7", "5^4*7"),
    (283, 5 ** 11 * 13 ** 2, 2 ** 8 * 3 ** 8 * 17 ** 3, "283", "5^11*13^2", "2^8*3^8*17^3"),
]

def rad_sieve(n):
    r = [1] * (n + 1)
    for q in range(2, n + 1):
        if r[q] == 1:
            for m in range(q, n + 1, q): r[m] *= q
    return r

def factor(n):
    f, dd = [], 2
    while dd * dd <= n:
        if n % dd == 0:
            e = 0
            while n % dd == 0: n //= dd; e += 1
            f.append((dd, e))
        dd += 1
    if n > 1: f.append((n, 1))
    return f

def fstr(n):
    return "1" if n == 1 else "*".join(f"{q}^{e}" if e > 1 else f"{q}" for q, e in factor(n))

def radical(n):
    r = 1
    for q, _ in factor(n): r *= q
    return r

def evalf(s):
    out = 1
    for t in s.split("*"):
        b, _, e = t.partition("^"); out *= int(b) ** int(e or 1)
    return out

def abc_all():
    rad = rad_sieve(X)
    check(all(rad[n] == radical(n) for n in list(range(1, 2001)) + list(range(X - 2000, X + 1))), "radical sieve agrees with trial division")
    hrad = 0
    for n in range(1, X + 1): hrad = (hrad * 31 + rad[n]) % 1000000007
    # population counts: sum of phi(c)/2, from a totient sieve; brute force for the two small bounds
    phi = list(range(10001))
    for q in range(2, 10001):
        if phi[q] == q:
            for m in range(q, 10001, q): phi[m] -= phi[m] // q
    pop = {str(B): sum(phi[c] // 2 for c in range(3, B + 1)) for B in POP_BOUNDS}
    for B in (1000, 3000):
        brute = sum(1 for c in range(3, B + 1) for a in range(1, (c + 1) // 2) if 2 * a < c and gcd(a, c) == 1)
        check(brute == pop[str(B)], f"population count c <= {B}: brute force = totient sum")
    # floor line log c >= (log rad + log 4)/3, i.e. 4 rad(abc) <= c^3: exhaustive to 3000 (and it is rad <= abc <= c^3/4)
    check(all(4 * rad[a] * rad[c - a] * rad[c] <= c ** 3 for c in range(3, 3001) for a in range(1, (c + 1) // 2) if gcd(a, c) == 1),
          "every triple with c <= 3000 lies on or above the floor 4 rad <= c^3")
    # hits (rad(abc) < c) with c <= X, algorithm A: scan a over numbers sorted by radical while rad(a) < c/rad(c)
    order = sorted(range(1, X + 1), key=lambda n: rad[n])
    A = set()
    for c in range(3, X + 1):
        B = c / rad[c]
        if B <= 2: continue
        for a in order:
            if rad[a] >= B: break
            b = c - a
            if 2 * a < c and rad[a] * rad[b] * rad[c] < c and gcd(a, b) == 1: A.add((a, b, c))
    # algorithm B: the smaller-radical member x has rad(x)^2 < c/rad(c); x may be either a or b
    Bset = set()
    for c in range(3, X + 1):
        B = c / rad[c]
        for x in order:
            if rad[x] * rad[x] >= B: break
            if x >= c: continue
            y = c - x
            if rad[x] * rad[y] * rad[c] < c and gcd(x, y) == 1: Bset.add((min(x, y), max(x, y), c))
    check(A == Bset, f"hit list: two search algorithms agree ({len(A)} vs {len(Bset)})")
    hits = sorted(A, key=lambda t: (t[2], t[0]))
    hh = 0
    for a, b, c in hits: hh = (hh * 1000003 + a * 7 + c) % 1000000007
    def row(a, b, c):
        R = radical(a * b * c)
        return {"a": a, "b": b, "c": c, "fa": fstr(a), "fb": fstr(b), "fc": fstr(c), "rad": R,
                "q": f"{log(c) / log(R):.4f}", "excess": f"{c / R:.1f}"}
    top = sorted(hits, key=lambda t: -log(t[2]) / log(rad[t[0]] * rad[t[1]] * rad[t[2]]))[:5]
    fam = []
    for a, b, c, sa, sb, sc in FAMOUS:
        check(a + b == c and gcd(a, b) == 1, f"famous {sa} + {sb} = {sc}: sum and coprimality")
        check((evalf(sa), evalf(sb), evalf(sc)) == (a, b, c) and (fstr(a), fstr(b), fstr(c)) == (sa, sb, sc),
              f"famous {sa} + {sb} = {sc}: factorisations")
        fam.append(row(a, b, c))
    check(fam[0]["q"] == "1.6299", "2 + 3^10*109 = 23^5 has quality 1.6299 as the brief says")
    check(round(fam[0]["c"] / fam[0]["rad"]) == 428, "caption's 'about 428' for 2 + 3^10*109 = 23^5 is c/rad rounded")
    check(len(hits) and max(log(t[2]) / log(rad[t[0]] * rad[t[1]] * rad[t[2]]) for t in hits) < float(fam[2]["q"]) + 1e-12
          and top and top[0] == (1, 4374, 4375), "status line: the best hit with c <= 10^5 is 1 + 2*3^7 = 5^4*7")
    return {"radDigest": hrad, "pop": pop, "hitCount": len(hits), "hitCount1e4": sum(1 for t in hits if t[2] <= 10 ** 4),
            "hitDigest": hh, "top": [row(*t) for t in top], "famous": fam}

# ---------------------------------------------------------------- page plumbing
def embedded(page):
    html = open(os.path.join(HERE, page), encoding="utf-8").read()
    m = re.search(r'<script type="application/json" id="expected">(.*?)</script>', html, re.S)
    j = re.search(r'<script id="math">(.*?)</script>', html, re.S)
    return (json.loads(m.group(1)) if m else None), (j.group(1) if j else None)

def run_node(js, harness):
    node = shutil.which("node")
    if not node: return None
    out = subprocess.run([node, "-"], input=js + "\n" + harness, capture_output=True, text=True, timeout=300)
    if out.returncode != 0: print(out.stderr); return {"error": out.stderr}
    return json.loads(out.stdout)

HARNESS1 = """const o = {}; for (const p of [2,3,5,7]) for (const N of [1,2,3,4]) { const t = FLOW.table(p, N);
o[p + "," + N] = {teich: t.teich, hv: t.hv, hs: t.hs, digest: t.digest, fibre: t.fibre, unitMismatch: t.unitMismatch}; }
console.log(JSON.stringify(o));"""
HARNESS2 = """console.log(JSON.stringify(ABC.summary(true)));"""

def main():
    v1, v2 = flow_all(), abc_all()
    if "--emit" in sys.argv:
        print(json.dumps(v1, separators=(",", ":"))); print(json.dumps(v2, separators=(",", ":"))); return
    for page, want, harness in (("pderivation_flow.html", v1, HARNESS1), ("trivial_wronskian_gap.html", v2, HARNESS2)):
        exp, js = embedded(page)
        check(exp == want, f"{page}: embedded EXPECTED block equals the Python recomputation")
        if js is None: check(False, f"{page}: math script found"); continue
        live = run_node(js, harness)
        if live is None: print(f"  SKIP: {page}: node not on PATH, live JS not run")
        else: check(live == want, f"{page}: page's own JS (run headless in node) equals the Python recomputation")
    print(f"{len(PASSES)} checks passed, {len(FAILS)} failed")
    sys.exit(1 if FAILS else 0)

if __name__ == "__main__":
    main()
