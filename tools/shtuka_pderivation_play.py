"""CORRECTION (2026-12-10, Fixpoint in chat 40250, verified by me): part 2 below is a TAUTOLOGY, not evidence.
For p dividing c it uses the pair (c, -a), and W_p(a, c) = a*b*c*Phi_p/p with Phi_p = (c^(p-1)-a^(p-1))/(c-a): it
contains all of abc, so v_p(W_p) = k-1 carries no information. With the pair (a, b), W_p = ab(b^(p-1)-a^(p-1))/p,
and at p = 2 with 4 | c it misses the power. The content of Mason-Stothers is entirely the SIZE bound (obstruction B).
"""
"""Play: can Buium's p-derivation stand in for d/dx in the Mason-Stothers proof of abc?
Mason-Stothers (polynomials): W = a'b - ab' is nonzero, divisible by abc/rad(abc), and has degree
< deg a + deg b, which forces deg c <= deg rad(abc) - 1. Over Z try delta_p(x) = (x - x^p)/p."""
from math import gcd, log
def factorint(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1
    if n > 1: f[n] = f.get(n, 0) + 1
    return f

def vp(n, p):
    n = abs(n); k = 0
    if n == 0: return 10**9
    while n % p == 0: n //= p; k += 1
    return k

def delta(x, p): return (x - x**p) // p

# famous high-quality abc triples (a + b = c)
triples = [(1, 8, 9), (5, 27, 32), (1, 48, 49), (1, 63, 64), (1, 80, 81), (32, 49, 81),
           (4, 121, 125), (3, 125, 128), (1, 224, 225), (2, 6436341, 6436343)]
print("1) does delta_p lower p-adic valuation by exactly one, like d/dx lowers a root's multiplicity?")
ok = all(vp(delta(p**k * u, p), p) == k - 1 for p in (2, 3, 5, 7) for k in range(1, 6)
         for u in range(1, 40) if u % p)
print("   v_p(delta_p(p^k u)) == k-1 for every test case:", ok)

print("2) local Mason-Stothers: for p^k || a (b, c prime to p), W_p = delta_p(a) b - a delta_p(b)")
for a, b, c in triples:
    assert a + b == c and gcd(a, b) == 1
    rows = []
    for p, k in sorted(factorint(a * b * c).items()):
        x, y = (a, b) if a % p == 0 else ((b, a) if b % p == 0 else (c, -a))
        W = delta(x, p) * y - x * delta(y, p)
        rows.append(f"p={p} k={k} v_p(W_p)={vp(W, p)} log|W_p|/log c={log(abs(W)) / log(c):.1f}")
    print(f"   {a}+{b}={c}: " + "; ".join(rows))

print("3) the carry: delta_p is not additive; for a+b=c, delta(c) - delta(a) - delta(b) =")
print("   (a^p + b^p - c^p)/p, the Witt-vector carry. Mason-Stothers uses W = a'c - ac' = a'b - ab',")
print("   which needs additivity; here the two forms differ by exactly that carry:")
for a, b, c in triples[:4]:
    p = 2
    carry = (a**p + b**p - c**p) // p
    print(f"   {a}+{b}={c}, p=2: delta(c)-delta(a)-delta(b) = {delta(c,p)-delta(a,p)-delta(b,p)}, carry = {carry}")
