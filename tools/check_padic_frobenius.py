"""Recompute every number padic_frobenius.html displays, independently of its JavaScript, and compare.

    python3 -I tools/check_padic_frobenius.py            check the page (exit 1 on any mismatch)
    python3 -I tools/check_padic_frobenius.py --quick    only the cases with at most 20,000 residues
    python3 -I tools/check_padic_frobenius.py --emit     print the EXPECTED JSON block the page embeds

The page embeds <script type="application/json" id="expected">, recomputes the same numbers live in JS and
refuses to draw (red banner) if they differ. This script recomputes them a second time in Python by different
routes where it can, compares with the embedded block, and, if `node` is on PATH, runs the page's
<script id="math"> block headless and compares its live output too: the per-case tables, the Witt carry on
every pair for small moduli and on pseudo-random pairs for large ones, and the hover helpers (digits, v_p,
orbit, fibre) on sampled residues. It writes no files.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "crew_visuals")  # the page lives in crew_visuals/
PAGE = os.path.join(HERE, "padic_frobenius.html")
KR = {2: (2, 16), 3: (2, 10), 5: (2, 7), 7: (2, 6)}
QUICK = "--quick" in sys.argv
ONLY = [int(a.split("=")[1]) for a in sys.argv if a.startswith("--only=")]   # --only=5: one prime (for --emit in pieces)
FAILS, PASSES = [], []

def check(cond, what):
    (PASSES if cond else FAILS).append(what)
    if not cond: print("  FAIL:", what)

def vp(n, p):
    if n == 0: return float("inf")
    k = 0
    while n % p == 0: n //= p; k += 1
    return k

def cases():
    for p, (lo, hi) in KR.items():
        if ONLY and p not in ONLY: continue
        for K in range(lo, hi + 1):
            if not QUICK or p ** K <= 20000: yield p, K

# ---------------------------------------------------------------- the per-(p, K) table
def table(p, K):
    M, Mn = p ** K, p ** (K - 1)
    fx = [pow(x, p, M) for x in range(M)]
    d = [((x - x ** p) // p) % Mn for x in range(M)]        # exact integer (x - x^p)/p, then reduced (page: mod-M route)
    v = [K - 1 if dd == 0 else vp(dd, p) for dd in d]
    teich = [x for x in range(M) if fx[x] == x]
    lift = {t % p: t for t in teich}
    om = [lift[x % p] for x in range(M)]                      # page: x^(p^(K-1)); here: the fixed point over x mod p
    st = []
    for x in range(M):                                        # plain iteration, with a bound that would expose a cycle
        y, k = x, 0
        while fx[y] != y and k <= K: y, k = fx[y], k + 1
        st.append(k)
    hv, hs = [0] * K, [0] * K
    for x in range(M): hv[v[x]] += 1; hs[min(st[x], K - 1)] += 1
    h = 0
    for x in range(M):
        for val in (fx[x], d[x], v[x], st[x], om[x]): h = (h * 31 + val) % 1000000007
    fib = {}
    for x in range(M): fib.setdefault(d[x], []).append(x)
    fibre = len(fib) == Mn and all(len(m) == p for m in fib.values())
    fibre_classes = fibre and all(sorted(x % p for x in m) == list(range(p)) for m in fib.values())
    lower_one = sum(1 for x in range(1, M) if x % p == 0 and v[x] != vp(x, p) - 1)
    # cross-checks behind the captions and facts line (not themselves displayed)
    check(max(st) <= K - 1, f"p={p} K={K}: every orbit reaches a Teichmuller point within K-1 steps (no cycles)")
    check(len(teich) == p and sorted(t % p for t in teich) == list(range(p)), f"p={p} K={K}: one Teichmuller point per residue mod p")
    check(teich == [x for x in range(M) if d[x] == 0], f"p={p} K={K}: zeros of delta_p mod p^(K-1) = Teichmuller points")
    check(teich == sorted({0} | {x for x in range(M) if x % p and pow(x, p - 1, M) == 1}), f"p={p} K={K}: Teichmuller = {{0}} u mu_(p-1)")
    check(all(om[x] == pow(x, Mn, M) for x in range(M)), f"p={p} K={K}: Teichmuller lift = x^(p^(K-1)) (the page's route)")
    check(all(vp((x - fx[x]) % M or M, p) == v[x] + 1 for x in range(M) if fx[x] != x),
          f"p={p} K={K}: arc level v_p(x - x^p) = v_p(delta_p x) + 1 (caption: the arc rises over that ball)")
    check(all(fx[x] % p == x % p for x in range(M)), f"p={p} K={K}: x^p = x mod p (no arc leaves its top-level ball)")
    check(hv == [(p - 1) * p ** (K - 1 - j) for j in range(K - 1)] + [p],
          f"p={p} K={K}: v-class counts = (p-1)p^(K-1-j), and p for 0: the valuation law of a uniform residue, p-to-1")
    return {"n": M, "teich": teich, "hv": hv, "hs": hs, "digest": h, "fibre": fibre,
            "fibreClasses": fibre_classes, "lowerOne": lower_one}, (fx, d, v, st, om, fib)

# ---------------------------------------------------------------- the Witt carry
def witt(p, K, a, b):
    M, Mn = p ** K, p ** (K - 1)
    s = (a + b) % M
    de = lambda x: ((x - x ** p) // p) % Mn
    da, db, ds = de(a), de(b), de(s)
    C = ((a ** p + b ** p - (a + b) ** p) // p) % Mn         # exact integers, a + b NOT reduced (page: residues mod M)
    vC = K - 1 if C == 0 else vp(C, p)
    va, vb = (K if a == 0 else vp(a, p)), (K if b == 0 else vp(b, p))
    sm = (da + db) % Mn
    vab = min(va + vb, K - 1)
    return [s, da, db, ds, sm, C, vC, vab, (sm + C) % Mn == ds, vC >= vab]

def lcg_pairs(p, K, n, seed):
    M, x, out = p ** K, seed, []
    for _ in range(n):
        x = (x * 6364136223846793005 + 1442695040888963407) % 2 ** 64; a = (x >> 20) % M
        x = (x * 6364136223846793005 + 1442695040888963407) % 2 ** 64; b = (x >> 20) % M
        out.append((a, b))
    return out

def witt_pairs():
    out = []
    for p, K in cases():
        M = p ** K
        if M <= 125: pr = [(a, b) for a in range(M) for b in range(M)]
        else: pr = lcg_pairs(p, K, 400, 1000 * p + K) + [(1, 1), (p, p), (p, p * p), (2, M - 1), (M - 1, M - 1)]
        out += [(p, K, a, b) for a, b in pr]
    return out

def embedded_witt():
    """The few pairs the page embeds and checks on load: a = b = 1 (its default), (p, p), (2, M - 1), all cases."""
    return [[p, K, a, b] + witt(p, K, a, b) for p, K in cases() for a, b in ((1, 1), (p, p), (2, p ** K - 1))]

def identities():
    for p in (2, 3, 5, 7):
        R = range(-40, 41) if p < 5 else range(-15, 16)
        de = lambda x: (x - x ** p) // p
        car = lambda a, b: (a ** p + b ** p - (a + b) ** p) // p
        check(all((x - x ** p) % p == 0 for x in R), f"p={p}: delta_p is integral on Z (Fermat)")
        check(all(de(a + b) == de(a) + de(b) + car(a, b) for a in R for b in R), f"p={p}: delta_p(a+b) = delta_p(a) + delta_p(b) + C on a grid")
        check(all(vp(car(a, b), p) >= vp(a, p) + vp(b, p) for a in R for b in R if a and b and car(a, b)),
              f"p={p}: v_p(C) >= v_p(a) + v_p(b) on a grid")
        check(all(vp(de(x), p) == vp(x, p) - 1 for x in range(-3000, 3001) if x and x % p == 0),
              f"p={p}: p | x implies v_p(delta_p x) = v_p(x) - 1, all multiples of p in [-3000, 3000]")
    check(all((a * a + b * b - (a + b) ** 2) // 2 == -a * b for a in range(-60, 61) for b in range(-60, 61)), "caption: for p = 2, C = -ab")

# ---------------------------------------------------------------- hover helpers, sampled
def digits(x, p, K):
    s = ""
    for _ in range(K): s = str(x % p) + s; x //= p
    return s

def hover_samples(p, K, arrays):
    fx, d, v, st, om, fib = arrays
    M = p ** K
    xs = sorted(set([0, 1, M - 1, p, p * p % M] + [a for a, _ in lcg_pairs(p, K, 60, 77 * p + K)]))
    out = []
    for x in xs:
        orb, y = [x], x
        while fx[y] != y: y = fx[y]; orb.append(y)
        out.append([x, digits(x, p, K), None if x == 0 else vp(x, p), orb, fib[d[x]]])
        check(int(digits(x, p, K), p) == x, f"p={p} K={K}: digits({x}) read back")
        check(len(orb) - 1 == st[x] and orb[-1] == om[x], f"p={p} K={K}: orbit of {x} has st steps and ends at its Teichmuller lift")
    return out

# ---------------------------------------------------------------- run
def run_node(math_js, pairs, hover_cases):
    if not shutil.which("node"): print("  node not on PATH: skipped the live-JS comparison"); return None
    driver = math_js + """
const out = { tables: {}, witt: [], hover: {} };
const QUICK = %s, PAIRS = %s, HOVER = %s;
for (const [ps, [lo, hi]] of Object.entries(PADIC.KR)) for (let K = lo; K <= hi; K++) {
  const p = +ps; if (QUICK && p ** K > 20000) continue;
  const t = PADIC.table(p, K);
  out.tables[p + "," + K] = { n: t.M, teich: t.teich, hv: t.hv, hs: t.hs, digest: t.digest, fibre: t.fibre,
    fibreClasses: t.fibreClasses, lowerOne: t.lowerOne };
  if (HOVER[p + "," + K]) out.hover[p + "," + K] = HOVER[p + "," + K].map(x =>
    [x, PADIC.digits(x, p, K), x === 0 ? null : PADIC.vp(x, p), PADIC.orbit(t, x), PADIC.fibre(t, x)]);
}
for (const [p, K, a, b] of PAIRS) { const w = PADIC.witt(p, K, a, b);
  out.witt.push([p, K, a, b, w.s, w.da, w.db, w.ds, w.sum, w.C, w.vC, w.vab, w.ok, w.bound]); }
console.log(JSON.stringify(out));
""" % (json.dumps(QUICK), json.dumps(pairs), json.dumps(hover_cases))
    r = subprocess.run(["node", "-"], input=driver, capture_output=True, text=True, timeout=120)
    if r.returncode != 0: check(False, "node ran the math block: " + r.stderr[-400:]); return None
    return json.loads(r.stdout)

def main():
    html = open(PAGE, encoding="utf-8").read()
    js_kr = re.search(r"const KR = (\{[^}]*\})", html).group(1)
    check(json.loads(re.sub(r"(\d+):", r'"\1":', js_kr)) == {str(k): list(v) for k, v in KR.items()}, "page depth ranges = checker depth ranges")
    identities()
    tables, hover_py = {}, {}
    for p, K in cases():
        tables[f"{p},{K}"], arrays = table(p, K)
        hover_py[f"{p},{K}"] = hover_samples(p, K, arrays)
    expected = {"tables": tables, "witt": embedded_witt()}
    if "--emit" in sys.argv:
        if FAILS: sys.exit("not emitting: %d cross-checks failed" % len(FAILS))
        print(json.dumps(expected, separators=(",", ":"))); return
    m = re.search(r'<script type="application/json" id="expected">(.*?)</script>', html, re.S)
    try: emb = json.loads(m.group(1)) if m else None
    except ValueError: emb = None
    check(emb is not None, "page embeds an EXPECTED table")
    if emb:
        for k, t in tables.items(): check(emb["tables"].get(k) == t, f"embedded table {k} = Python")
        if not QUICK and not ONLY:
            check(set(emb["tables"]) == set(tables), "embedded table covers exactly the page's cases")
        mine = {f"{p},{K}" for p, K in cases()}
        check([r for r in emb["witt"] if f"{r[0]},{r[1]}" in mine] == expected["witt"], f"embedded Witt rows ({len(expected['witt'])}) = Python")
    pairs = witt_pairs()
    math_js = re.search(r'<script id="math">(.*?)</script>', html, re.S).group(1)
    live = run_node(math_js, pairs, {k: [h[0] for h in v] for k, v in hover_py.items()})
    if live:
        for k, t in tables.items(): check(live["tables"].get(k) == t, f"live JS table {k} = Python")
        py_w = [[p, K, a, b] + witt(p, K, a, b) for p, K, a, b in pairs]
        bad = [(x, y) for x, y in zip(live["witt"], py_w) if x != y]
        check(not bad and len(live["witt"]) == len(py_w), f"live JS Witt carry = Python on {len(py_w)} pairs" + (f"; first bad {bad[0]}" if bad else ""))
        check(all(w[-2] and w[-1] for w in py_w), "identity and valuation bound hold on every checked pair")
        for k, v in hover_py.items(): check(live["hover"].get(k) == v, f"live JS hover helpers {k} = Python ({len(v)} residues)")
    print(f"{len(PASSES)} checks passed, {len(FAILS)} failed" + (" (quick)" if QUICK else ""))
    sys.exit(1 if FAILS else 0)

if __name__ == "__main__":
    main()
