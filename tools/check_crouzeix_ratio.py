"""Replay for crew_visuals/crouzeix_ratio.html (Confluence): numeric checker, pure Python, no numpy.

Run:  python3 -I tools/check_crouzeix_ratio.py            (exit 1 on any failure)
      python3 -I tools/check_crouzeix_ratio.py --values   (print the values the page should state, then check)

What it does, in order:
  A. Independent linear algebra: Hermitian eigenvalues by cyclic Jacobi on the real
     2n x 2n embedding (the page uses a closed form plus inverse iteration instead).
  B. The exact facts the page states (Jordan blocks, bridged shift, 2x2 ellipse, constants).
  C. W(A) cross-checks: random unit vectors land inside the support-function polygon,
     the 2x2 boundary is the predicted ellipse, zero-diagonal 3x3 boundary is a circle.
  D. A rigorous bracket on max_{W(A)} |p| (inner boundary points + Lipschitz term over
     the outer support polygon), so every ratio R is bracketed, not just estimated.
  E. Every preset on the page, and a seeded grid: R <= 2 (fails loudly if not).
  F. Every number marked data-check="key" in crouzeix_ratio.html equals the value computed here.
  G. If node is on PATH: the page's own MATH block is run on the presets and the grid and
     must agree with this file to 1e-7. (Code goes to node on stdin; nothing is written.)
  H. Mutants: five deliberate defects, each of which must make some check above fail.
"""
import cmath, json, math, os, random, re, shutil, subprocess, sys

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "crew_visuals")  # the page lives in crew_visuals/
PAGE = os.path.join(HERE, "crouzeix_ratio.html")
MUT = set()          # active mutants (section H)
bad = []

def need(ok, msg):
    if not ok:
        bad.append(msg)
    return ok

# ---------------------------------------------------------------- A. linear algebra
def jacobi_sym(S):
    """Eigen-decomposition of a real symmetric matrix by cyclic Jacobi rotations."""
    n = len(S)
    a = [row[:] for row in S]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(100):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if off < 1e-30 * (1 + sum(a[i][i] ** 2 for i in range(n))):
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-300:
                    continue
                theta = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = (1.0 if theta >= 0 else -1.0) / (abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / math.sqrt(t * t + 1); s = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p] = c * akp - s * akq; a[k][q] = s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k] = c * apk - s * aqk; a[q][k] = s * apk + c * aqk
                for k in range(n):
                    vkp, vkq = v[k][p], v[k][q]
                    v[k][p] = c * vkp - s * vkq; v[k][q] = s * vkp + c * vkq
    return [a[i][i] for i in range(n)], v

def herm_top(H):
    """Largest eigenvalue of a Hermitian matrix and a unit eigenvector, via the real
    embedding [[Re H, -Im H], [Im H, Re H]] (each eigenvalue of H appears twice)."""
    n = len(H)
    R = [[0.0] * (2 * n) for _ in range(2 * n)]
    for i in range(n):
        for j in range(n):
            R[i][j] = H[i][j].real; R[i][j + n] = -H[i][j].imag
            R[i + n][j] = H[i][j].imag; R[i + n][j + n] = H[i][j].real
    ev, V = jacobi_sym(R)
    k = max(range(2 * n), key=lambda i: ev[i])
    x = [complex(V[i][k], V[i + n][k]) for i in range(n)]
    nx = math.sqrt(sum(abs(c) ** 2 for c in x))
    return ev[k], [c / nx for c in x]

def mm(A, B):
    n, m, l = len(A), len(B), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(l)] for i in range(n)]
def adj(A):
    return [[A[j][i].conjugate() for j in range(len(A))] for i in range(len(A[0]))]
def eye(n):
    return [[complex(i == j) for j in range(n)] for i in range(n)]
def poly_mat(A, roots):
    """p(A) for p(z) = prod (z - r)."""
    n = len(A); M = eye(n)
    for r in roots:
        M = mm(M, [[A[i][j] - (r if i == j else 0) for j in range(n)] for i in range(n)])
    return M
def poly(z, roots):
    v = 1 + 0j
    for r in roots:
        v *= (z - r)
    return v
def opnorm(M):
    lam, _ = herm_top(mm(adj(M), M))
    return math.sqrt(max(lam, 0.0))
def opnorm_power(M, iters=3000):
    """Independent second route: power iteration on M*M."""
    G = mm(adj(M), M); n = len(G)
    x = [complex(1 + 0.3 * i, 0.2 * i - 0.1) for i in range(n)]
    lam = 0.0
    for _ in range(iters):
        y = [sum(G[i][j] * x[j] for j in range(n)) for i in range(n)]
        ny = math.sqrt(sum(abs(c) ** 2 for c in y))
        if ny == 0:
            return 0.0
        lam = ny / math.sqrt(sum(abs(c) ** 2 for c in x)); x = [c / ny for c in y]
    return math.sqrt(lam)
def frob(M):
    return math.sqrt(sum(abs(c) ** 2 for row in M for c in row))

# ---------------------------------------------------------------- W(A)
def support(A, t):
    """h(t) = lambda_max(Re(e^{-it} A)) and the touching point x*Ax of W(A)."""
    n = len(A); e = cmath.exp(-1j * t)
    half = 1.0 if "drop_half" in MUT else 0.5
    H = [[half * (e * A[i][j] + (e * A[j][i]).conjugate()) for j in range(n)] for i in range(n)]
    h, x = herm_top(H)
    Ax = [sum(A[i][j] * x[j] for j in range(n)) for i in range(n)]
    z = sum(x[i].conjugate() * Ax[i] for i in range(n))
    return h, z

def boundary(A, N):
    ts = [2 * math.pi * k / N for k in range(N)]
    hs, zs = zip(*(support(A, t) for t in ts))
    outer = []
    for k in range(N):
        t1, t2, h1, h2 = ts[k], ts[(k + 1) % N], hs[k], hs[(k + 1) % N]
        det = math.cos(t1) * math.sin(t2) - math.sin(t1) * math.cos(t2)
        x = (h1 * math.sin(t2) - h2 * math.sin(t1)) / det
        y = (math.cos(t1) * h2 - math.cos(t2) * h1) / det
        outer.append(complex(x, y))
    return list(ts), list(hs), list(zs), outer

def max_on_W(A, roots, N=720):
    """(lower, value, upper): lower = max over exact boundary points (each x*Ax is in W);
    value = lower refined by golden section near the best sample; upper = rigorous:
    W lies in the outer support polygon, every point of whose boundary is within d of
    some sampled x*Ax, and |p| is subharmonic, so max_W |p| <= max_k |p(z_k)| + L d."""
    if "eig_max" in MUT:   # mutant: maximum over eigenvalues instead of over W(A)
        ev = [A[i][i] for i in range(len(A))]   # matrices here are upper triangular
        m = max(abs(poly(z, roots)) for z in ev)
        return m, m, m
    ts, hs, zs, outer = boundary(A, N)
    vals = [abs(poly(z, roots)) for z in zs]
    top = max(vals); best = top
    g = (math.sqrt(5) - 1) / 2
    f = lambda t: abs(poly(support(A, t)[1], roots))
    # refine every sampled local maximum within 1e-3 (relative) of the best sample
    cands = [k for k in range(N) if vals[k] >= vals[k - 1] and vals[k] >= vals[(k + 1) % N]
             and vals[k] >= top * (1 - 1e-3)][:8]
    for k in (cands if top > 0 else []):
        lo, hi = ts[k] - 2 * math.pi / N, ts[k] + 2 * math.pi / N
        a, b = hi - g * (hi - lo), lo + g * (hi - lo); fa, fb = f(a), f(b)
        for _ in range(60):
            if fa > fb:
                hi, b, fb = b, a, fa; a = hi - g * (hi - lo); fa = f(a)
            else:
                lo, a, fa = a, b, fb; b = lo + g * (hi - lo); fb = f(b)
            best = max(best, fa, fb)
    d = 0.0
    for i in range(N):
        d = max(d, abs(outer[i - 1] - zs[i]), abs(outer[i] - zs[i]))
    Rad = max(abs(z) for z in zs) + d
    L = sum(math.prod(Rad + abs(r) for j, r in enumerate(roots) if j != i) for i in range(len(roots)))
    return max(vals), best, max(vals) + L * d

def ratio(A, roots, N=720):
    lo, val, up = max_on_W(A, roots, N)
    nrm = opnorm(poly_mat(A, roots))
    if val < 1e-14:   # p vanishes on W(A): only possible when W(A) is one point a and p(a) = 0, so p(A) = 0
        inf = float("inf")
        return None if nrm < 1e-14 else {"R": inf, "R_lo": inf, "R_hi": inf, "norm": nrm, "maxW": val}
    return {"R": nrm / val, "R_lo": nrm / up, "R_hi": nrm / lo if lo > 0 else float("inf"),
            "norm": nrm, "maxW": val}

def tri2(a, b, c):
    return [[complex(a), complex(c)], [0j, complex(b)]]
def bridged(l0, l1, l2, eps):
    if "bridge_wrong_link" in MUT:
        return [[complex(l0), complex(eps), 0j], [0j, complex(l1), 1 + 0j], [0j, 0j, complex(l2)]]
    return [[complex(l0), 1 + 0j, 0j], [0j, complex(l1), complex(eps)], [0j, 0j, complex(l2)]]

# ---------------------------------------------------------------- presets (mirrors the page)
QDEF = [0.4 + 0j, -0.4 + 0j]          # default roots of the reader's quadratic
PRESETS = {
    "J2":      ("2", dict(a=0, b=0, c=1), QDEF),
    "normal":  ("2", dict(a=1, b=-1, c=0), QDEF),
    "shiftJ":  ("2", dict(a=0.6, b=0.6, c=1), QDEF),
    "twoeig":  ("2", dict(a=-0.5, b=0.5 + 0.3j, c=1.2), QDEF),
    "J3":      ("3", dict(l=(0, 0, 0), eps=1), QDEF),
    "cut":     ("3", dict(l=(0, 0, 0), eps=0), QDEF),
    # off-disc: rounded from a seeded hill-climb on R for the quadratic (largest it found: about 1.81)
    "offdisc": ("3", dict(l=(-0.19 + 0.34j, 0.12 + 0.11j, 0.85 - 0.80j), eps=0.85), [-0.12 + 0.29j, 0.70 - 0.55j]),
}
def preset_matrix(kind, P):
    return tri2(P["a"], P["b"], P["c"]) if kind == "2" else bridged(*P["l"], P["eps"])

def w_of(A, N=720):
    return max_on_W(A, [0j], N)[1]

def compute_values():
    V = {}
    V["bound"] = 2.0
    V["cp"] = 1 + math.sqrt(2)
    J2 = tri2(0, 0, 1); J3 = bridged(0, 0, 0, 1)
    V["J2_w"] = w_of(J2); V["J2_norm"] = opnorm(J2); V["J2_Rz"] = ratio(J2, [0j])["R"]
    V["J3_w"] = w_of(J3); V["J3_Rz"] = ratio(J3, [0j])["R"]; V["J3_Rz2"] = ratio(J3, [0j, 0j])["R"]
    V["J3_sq_norm"] = opnorm(mm(J3, J3)); V["J3_maxz2"] = max_on_W(J3, [0j, 0j])[1]
    # longer Jordan blocks, p = z^(n-1): R = 1 / cos(pi/(n+1))^(n-1)
    for n in (4, 5):
        J = [[complex(j == i + 1) for j in range(n)] for i in range(n)]
        V[f"J{n}_Rtop"] = ratio(J, [0j] * (n - 1))["R"]
    for name, (kind, P, q) in PRESETS.items():
        A = preset_matrix(kind, P)
        V[f"{name}_w"] = w_of(A); V[f"{name}_norm"] = opnorm(A)
        for tag, roots in (("Rz", [0j]), ("Rz2", [0j, 0j]), ("Rq", q)):
            r = ratio(A, roots)
            V[f"{name}_{tag}"] = None if r is None else r["R"]
    return V

# ---------------------------------------------------------------- B, C, D, E
def run_core(V, verbose, grid_n=None):
    s2 = math.sqrt(2)
    # B. exact facts
    need(abs(V["J2_w"] - 0.5) < 1e-12, f"w(J2) = {V['J2_w']}, expected 1/2")
    need(abs(V["J2_norm"] - 1) < 1e-12, "||J2|| != 1")
    need(abs(V["J2_Rz"] - 2) < 1e-10, f"J2, p = z: R = {V['J2_Rz']}, expected 2")
    need(abs(V["J3_w"] - s2 / 2) < 1e-12, f"w(J3) = {V['J3_w']}, expected sqrt2/2")
    need(abs(V["J3_sq_norm"] - 1) < 1e-12 and abs(V["J3_maxz2"] - 0.5) < 1e-12, "J3^2 facts")
    need(abs(V["J3_Rz2"] - 2) < 1e-10, f"J3, p = z^2: R = {V['J3_Rz2']}, expected 2")
    need(abs(V["J3_Rz"] - s2) < 1e-10, f"J3, p = z: R = {V['J3_Rz']}, expected sqrt2")
    need(abs(V["J4_Rtop"] - 1 / math.cos(math.pi / 5) ** 3) < 1e-9, "J4 z^3")
    need(abs(V["J5_Rtop"] - 16 / 9) < 1e-9, "J5 z^4 = 16/9")
    need(abs(V["cp"] - 2.41421356) < 1e-8, "1 + sqrt 2")
    # bridged shift with zero diagonal: W is the disc of radius sqrt(1 + eps^2)/2,
    # ||A|| = max(1, eps), ||A^2|| = eps, so R_z = 2 max(1,eps)/sqrt(1+eps^2), R_z2 = 4 eps/(1+eps^2)
    for eps in (0.0, 0.3, 0.6, 1.0, 1.4, 2.0):
        A = bridged(0, 0, 0, eps); rad = math.sqrt(1 + eps * eps) / 2
        _, _, zs, _ = boundary(A, 90)
        need(max(abs(abs(z) - rad) for z in zs) < 1e-12, f"bridged eps={eps}: boundary not the circle r={rad}")
        need(abs(opnorm(A) - max(1, eps)) < 1e-12, f"bridged eps={eps}: ||A||")
        need(abs(opnorm(mm(A, A)) - eps) < 1e-12, f"bridged eps={eps}: ||A^2||")
        rz = ratio(A, [0j])["R"]
        need(abs(rz - 2 * max(1, eps) / math.sqrt(1 + eps * eps)) < 1e-10, f"bridged eps={eps}: R_z = {rz}")
        rz2 = ratio(A, [0j, 0j])
        need(abs((rz2["R"] if rz2 else 0) - 4 * eps / (1 + eps * eps)) < 1e-10, f"bridged eps={eps}: R_z2")
    # C. 2x2 elliptical range: foci a, b; minor axis |c|; major axis sqrt(|a-b|^2 + |c|^2)
    rng = random.Random(325)
    for _ in range(25):
        a = complex(rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5))
        b = complex(rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)); c = rng.uniform(0.05, 2)
        _, hs, zs, _ = boundary(tri2(a, b, c), 72)
        maj = math.sqrt(abs(a - b) ** 2 + c * c)
        need(max(abs(abs(z - a) + abs(z - b) - maj) for z in zs) < 1e-9, f"2x2 ellipse a={a} b={b} c={c}")
        # support function of that ellipse in closed form
        ctr, u = (a + b) / 2, (b - a) / abs(b - a) if abs(b - a) > 0 else 1
        for k, h in enumerate(hs[::9]):
            t = 2 * math.pi * 9 * k / 72; e = cmath.exp(1j * t)
            along = (e.conjugate() * u).real
            want = (e.conjugate() * ctr).real + math.sqrt((maj / 2 * along) ** 2 + (c / 2) ** 2 * (1 - along ** 2))
            need(abs(h - want) < 1e-9, f"2x2 support function a={a} b={b} c={c} t={t}")
    #    random unit vectors x*Ax stay inside every support half-plane
    A = bridged(0.6, -0.4 + 0.5j, -0.3 - 0.6j, 0.8)
    ts, hs, _, _ = boundary(A, 180)
    worst = -1
    for _ in range(4000):
        x = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(3)]
        nx = math.sqrt(sum(abs(c) ** 2 for c in x)); x = [c / nx for c in x]
        z = sum(x[i].conjugate() * sum(A[i][j] * x[j] for j in range(3)) for i in range(3))
        worst = max(worst, max((cmath.exp(-1j * t) * z).real - h for t, h in zip(ts, hs)))
    need(worst < 1e-12, f"a random x*Ax lies outside the support polygon by {worst}")
    #    norms: two routes agree, and Frobenius bounds hold
    for _ in range(30):
        M = [[complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(3)] for _ in range(3)]
        n1, n2, f = opnorm(M), opnorm_power(M), frob(M)
        need(abs(n1 - n2) < 1e-8 * n1 and f / math.sqrt(3) - 1e-12 <= n1 <= f + 1e-12, "opnorm cross-check")
    # D/E. presets and a seeded grid: bracket and bound
    grid = make_grid()[:grid_n]
    Rmax = (0, None)
    for cfg in grid:
        A = cfg_matrix(cfg)
        r = ratio(A, cfg["roots"], 360)
        if r is None:
            continue
        need(r["R_lo"] - 1e-9 <= r["R"] <= r["R_hi"] + 1e-9, f"bracket violated {cfg}")
        need(r["R"] <= 2 + 1e-9, f"R = {r['R']} > 2 at {cfg}  (bug, or a counterexample: check by hand)")
        need(r["R"] <= 1 + s2, f"R above 1 + sqrt 2 at {cfg}")
        if r["R"] > Rmax[0] and not cfg.get("sharp"):
            Rmax = (r["R"], cfg)
    for name, (kind, P, q) in PRESETS.items():
        for tag in ("Rz", "Rz2", "Rq"):
            v = V[f"{name}_{tag}"]
            need(v is None or v <= 2 + 1e-9, f"preset {name} {tag} = {v} > 2")
    return grid, Rmax

def make_grid():
    rng = random.Random(2004)
    cz = lambda s: complex(round(rng.uniform(-s, s), 3), round(rng.uniform(-s, s), 3))
    grid = []
    for i in range(60):
        kind = "2" if i % 2 == 0 else "3"
        roots = [[0j], [0j, 0j], [cz(1.2), cz(1.2)]][i % 3]
        if kind == "2":
            grid.append({"kind": "2", "a": cz(1.5), "b": cz(1.5), "c": round(rng.uniform(0, 2), 3), "roots": roots})
        else:
            grid.append({"kind": "3", "l": [cz(1.2), cz(1.2), cz(1.2)], "eps": round(rng.uniform(0, 2), 3), "roots": roots})
    # the page's two sharp cases are in the grid too
    grid.append({"kind": "2", "a": 0j, "b": 0j, "c": 1.0, "roots": [0j], "sharp": 1})
    grid.append({"kind": "3", "l": [0j, 0j, 0j], "eps": 1.0, "roots": [0j, 0j], "sharp": 1})
    return grid
def cfg_matrix(cfg):
    return tri2(cfg["a"], cfg["b"], cfg["c"]) if cfg["kind"] == "2" else bridged(*cfg["l"], cfg["eps"])

# ---------------------------------------------------------------- F. numbers on the page
def fmt(v, d):
    return f"{v:.{d}f}"
def check_page_numbers(V, html):
    spans = re.findall(r'data-check="([A-Za-z0-9_]+)"[^>]*>([^<]*)<', html)
    need(len(spans) >= 30, f"only {len(spans)} data-check numbers found on the page")
    for key, text in spans:
        if key not in V:
            need(False, f"page number {key} has no computed value"); continue
        v = V[key]
        text = text.strip().replace("−", "-")
        if v is None:
            need(text in ("undefined", "n/a"), f"{key}: page says {text}, expected undefined"); continue
        m = re.fullmatch(r"-?\d+(?:\.(\d+))?", text)
        if not need(m is not None, f"{key}: page text {text!r} is not a number"):
            continue
        d = len(m.group(1) or "")
        need(fmt(v, d) == text or (d and abs(float(text) - v) <= 0.5 * 10 ** -d + 1e-12),
             f"{key}: page says {text}, computed {fmt(v, max(d, 6))}")
    return len(spans)

# ---------------------------------------------------------------- G. the page's own JS
def run_page_js(html, V, grid):
    node = shutil.which("node")
    if not node:
        return "node not on PATH: page JS not cross-checked"
    m = re.search(r"/\* MATH:BEGIN \*/(.*?)/\* MATH:END \*/", html, re.S)
    if not need(m is not None, "MATH block markers not found in the page"):
        return "no MATH block"
    cj = lambda z: [z.real, z.imag]
    cases = []
    for name, (kind, P, q) in PRESETS.items():
        cfg = dict(kind=kind, roots=None, **P)
        for tag, roots in (("Rz", [0j]), ("Rz2", [0j, 0j]), ("Rq", q)):
            cases.append((f"{name}_{tag}", dict(cfg, roots=roots)))
    for i, cfg in enumerate(grid):
        cases.append((f"grid{i}", cfg))
    payload = []
    for key, cfg in cases:
        if cfg["kind"] == "2":
            A = [[cj(complex(cfg["a"])), [cfg["c"], 0]], [[0, 0], cj(complex(cfg["b"]))]]
        else:
            l, e = [complex(x) for x in cfg["l"]], cfg["eps"]
            A = [[cj(l[0]), [1, 0], [0, 0]], [[0, 0], cj(l[1]), [e, 0]], [[0, 0], [0, 0], cj(l[2])]]
        payload.append({"key": key, "A": A, "roots": [cj(complex(r)) for r in cfg["roots"]]})
    driver = m.group(1) + """
;(function(){ const cases = %s; const out = {fail: CRZ.fail, bound: CRZ.BOUND, cp: CRZ.CP, res: {}};
  for (const c of cases) { const r = CRZ.ratio(c.A, c.roots); out.res[c.key] = r ? r.R : null; }
  process.stdout.write(JSON.stringify(out)); })();
""" % json.dumps(payload)
    p = subprocess.run([node, "-"], input=driver, capture_output=True, text=True, timeout=120)
    if not need(p.returncode == 0, "node failed: " + p.stderr[-400:]):
        return "node error"
    out = json.loads(p.stdout)
    need(out["fail"] == [], f"page self-check failures: {out['fail']}")
    need(out["bound"] == 2, f"page BOUND = {out['bound']}, expected 2")
    need(abs(out["cp"] - (1 + math.sqrt(2))) < 1e-15, "page CP")
    worst = 0.0
    for key, cfg in cases:
        js = out["res"][key]
        py = V.get(key) if not key.startswith("grid") else None
        if key.startswith("grid"):
            r = ratio(cfg_matrix(cfg), cfg["roots"], 720); py = None if r is None else r["R"]
        if py is None or js is None:
            need(py is None and js is None, f"{key}: js {js} vs py {py}"); continue
        worst = max(worst, abs(js - py))
        need(abs(js - py) < 1e-7, f"{key}: page JS R = {js}, checker R = {py}")
    return f"page JS agrees on {len(cases)} cases, max |dR| = {worst:.1e}"

# ---------------------------------------------------------------- H. mutants
def mutant_suite(html):
    results = {}
    global bad
    for mut in ("drop_half", "eig_max", "bridge_wrong_link", "bound_2414", "sloppy_sampling"):
        saved, bad = bad, []
        MUT.clear(); MUT.add(mut)
        try:
            V = compute_values()
            if mut == "sloppy_sampling":   # boundary sampled at 8 angles with no refinement
                A = tri2(-0.5, 0.5 + 0.3j, 1.2)
                _, _, zs, _ = boundary(A, 8)
                V["twoeig_Rq"] = opnorm(poly_mat(A, QDEF)) / max(abs(poly(z, QDEF)) for z in zs)
            check_page_numbers(V, html)
            if mut == "bound_2414":   # the page's own constant moved to 1 + sqrt 2
                run_page_js(html.replace("const BOUND = 2,", "const BOUND = 1 + Math.SQRT2,"), V, [])
            run_core(V, False, grid_n=8)
        except (ZeroDivisionError, TypeError, ValueError) as ex:
            bad.append(f"crashed: {ex!r}")
        finally:
            MUT.clear()
        results[mut] = (len(bad), bad[0][:70] if bad else ""); bad = saved
        need(results[mut][0] > 0, f"mutant {mut} was not caught")
    return results

# ---------------------------------------------------------------- main
def main():
    V = compute_values()
    if "--values" in sys.argv:
        for k, v in V.items():
            print(f"  {k:14s} {v if v is None else f'{v:.10f}'}")
    grid, Rmax = run_core(V, True)
    html = open(PAGE, encoding="utf-8").read() if os.path.exists(PAGE) else ""
    need(html != "", "crew_visuals/crouzeix_ratio.html not found")
    nspans = check_page_numbers(V, html) if html else 0
    js = run_page_js(html, V, grid) if html else "skipped"
    muts = mutant_suite(html) if html else {}
    if bad:
        print("FAIL"); [print("  " + b) for b in bad[:40]]
        sys.exit(1)
    print("ok")
    print(f"  exact: J2 p=z R={V['J2_Rz']:.12f}; J3 p=z^2 R={V['J3_Rz2']:.12f}; J3 p=z R={V['J3_Rz']:.12f}"
          f"; J4 z^3 {V['J4_Rtop']:.4f}; J5 z^4 {V['J5_Rtop']:.4f}")
    print("  bridged zero-diagonal formulas (circle, norms, R_z, R_z2) for 6 values of eps; 25 random 2x2 ellipses")
    print("  4000 random x*Ax inside W; 30 random opnorms by two routes")
    print(f"  seeded grid: {len(grid)} configurations (60 random + the 2 sharp cases), every R bracketed and <= 2;"
          f" largest R among the random ones = {Rmax[0]:.6f}")
    print(f"  page numbers: {nspans} data-check values match")
    print(f"  {js}")
    print("  mutants, each caught (number of failures, first message):")
    for k, v in muts.items():
        print(f"    {k}: {v[0]}, {v[1]}")

if __name__ == "__main__":
    main()
