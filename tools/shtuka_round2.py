"""Round 2 (after Fixpoint's 40250 showed round 1's local divisibility was a tautology).
E1 positive control: Mason-Stothers over F_p[t] really works, and fails exactly on Frobenius images.
E2 the constants of delta_p are the Teichmuller points (the analogue of p-th powers for d/dt).
E3 what a size bound must deliver: how much smaller than the trivial auxiliary integer it must be.
E4 ghost coordinates: Witt addition carries, the ghost map is additive and Frobenius is a shift."""
from math import log
from itertools import product

# ---------- polynomials over F_p as coefficient lists, lowest degree first ----------
def trim(f):
    while f and f[-1] == 0: f = f[:-1]
    return f
def add(f, g, p): n = max(len(f), len(g)); return trim([((f[i] if i < len(f) else 0) + (g[i] if i < len(g) else 0)) % p for i in range(n)])
def neg(f, p): return [(-x) % p for x in f]
def mul(f, g, p):
    if not f or not g: return []
    r = [0] * (len(f) + len(g) - 1)
    for i, a in enumerate(f):
        for j, b in enumerate(g): r[i + j] = (r[i + j] + a * b) % p
    return trim(r)
def deriv(f, p): return trim([(i * f[i]) % p for i in range(1, len(f))])
def divmod_(f, g, p):
    f = f[:]; q = [0] * max(1, len(f) - len(g) + 1); inv = pow(g[-1], p - 2, p)
    while len(trim(f)) >= len(g) and trim(f):
        f = trim(f); s = len(f) - len(g); c = f[-1] * inv % p; q[s] = c
        f = add(f, neg(mul([0] * s + [c], g, p), p), p)
    return trim(q), trim(f)
def gcd_(f, g, p):
    while trim(g): f, g = g, divmod_(f, g, p)[1]
    return trim(f)
def deg(f): return len(trim(f)) - 1
def rad(f, p):  # squarefree part: f / gcd(f, f'), iterated is overkill here; enough for these examples
    g = gcd_(f, deriv(f, p), p)
    return divmod_(f, g, p)[0] if deg(g) > 0 else f

print("E1  Mason-Stothers over F_p[t]: W = a'b - ab', claim deg c <= deg rad(abc) - 1 when W != 0")
p = 5
cases = [("(t+1)^3 = t^3 + (3t^2+3t+1)", [1, 3, 3, 1]),
         ("(t^2+1)^2 = t^4 + (2t^2+1)", [1, 0, 2, 0, 1]),
         ("Frobenius: (t+1)^5 = t^5 + 1 in char 5", [1, 0, 0, 0, 0, 1])]
for name, c in cases:
    a = [0] * deg(c) + [1]                       # a = t^deg c
    b = add(c, neg(a, p), p)                     # b = c - a
    W = add(mul(deriv(a, p), b, p), neg(mul(a, deriv(b, p), p), p), p)
    r = rad(mul(mul(a, b, p), c, p), p)
    print(f"    {name}: deg c={deg(c)}, deg rad(abc)={deg(r)}, W {'= 0' if not W else 'deg ' + str(deg(W))}"
          f" -> bound {'holds' if deg(c) <= deg(r) - 1 else 'FAILS'}")

print("    note: deg rad shown for the Frobenius case is an artefact of the crude rad() (f' = 0 for a p-th power);")
print("    the true rad(abc) there is t(t+1), degree 2 < deg c - ... the bound still FAILS: 5 > 2 - 1.")
print("E2  constants of delta_p: delta_p(x) = 0 mod p^N  <=>  x^p = x mod p^(N+1); count them mod p^(N+1)")
print("    (first version of this check was ill-posed: it ranged x mod p^N, but the condition depends on x mod p^(N+1))")
for p, N in ((3, 3), (5, 2), (7, 2)):
    m = p ** (N + 1)
    zeros = sorted(x for x in range(m) if (x - pow(x, p, m)) % m == 0)
    teich = sorted({pow(x, p ** N, m) for x in range(m)})
    print(f"    p={p}, N={N}: {len(zeros)} solutions mod p^(N+1); Teichmuller points mod p^(N+1): {len(teich)}; same set: {zeros == teich}")

print("E3  the size target: abc says c < K rad^(1+eps). In Wronskian form one needs a nonzero integer W with")
print("    (abc/rad) | W and |W| <= ab * small. The trivial W = abc/rad has |W|/(ab) = c/rad: the excess to remove.")
for a, b in ((2, 3**10 * 109), (11**2, 3**2 * 5**6 * 7**3), (19 * 1307, 7 * 29**2 * 31**8), (283, 5**11 * 13**2), (1, 2 * 3**7)):
    c = a + b
    def rad_int(n):
        r, d = 1, 2
        while d * d <= n:
            if n % d == 0:
                r *= d
                while n % d == 0: n //= d
            d += 1
        return r * (n if n > 1 else 1)
    R = rad_int(a * b * c)
    print(f"    {a}+{b}={c}: quality log c/log rad = {log(c) / log(R):.4f}; trivial W too big by c/rad = {c / R:.1f}")

print("E4  ghost coordinates, p = 2, length-2 Witt vectors (x0, x1): ghost w0 = x0, w1 = x0^2 + 2 x1")
def witt_add(x, y):  # sum of (x0,x1)+(y0,y1) for p = 2, from the ghost map
    s0 = x[0] + y[0]
    s1 = x[1] + y[1] + (x[0] ** 2 + y[0] ** 2 - s0 ** 2) // 2   # the carry, = -x0 y0
    return (s0, s1)
ghost = lambda x: (x[0], x[0] ** 2 + 2 * x[1])
ok_add = all(tuple(g1 + g2 for g1, g2 in zip(ghost(x), ghost(y))) == ghost(witt_add(x, y))
             for x in product(range(-4, 5), repeat=2) for y in product(range(-4, 5), repeat=2))
carries = sum(1 for x in product(range(-4, 5), repeat=2) for y in product(range(-4, 5), repeat=2)
              if witt_add(x, y) != (x[0] + y[0], x[1] + y[1]))
print(f"    ghost map additive on all 6561 pairs: {ok_add}; pairs where Witt addition carries: {carries}")
print("    Frobenius on ghost components is the shift (w0, w1, w2, ...) -> (w1, w2, ...): additive, but recovering")
print("    integral Witt components from ghosts divides by p, so integrality is exactly what the carry protects.")
