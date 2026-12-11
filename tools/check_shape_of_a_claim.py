"""Replay for crew_visuals/shape_of_a_claim.html (Confluence): re-checks the small numbers it quotes and that its audit sentence
agrees with its audit table. Run: python3 -I tools/check_shape_of_a_claim.py"""
from math import comb, gcd

def rad(n):
    r, d = 1, 2
    while d * d <= n:
        if n % d == 0:
            r *= d
            while n % d == 0: n //= d
        d += 1
    return r * (n if n > 1 else 1)

def v2(n):
    n, k = abs(n), 0
    while n % 2 == 0: n //= 2; k += 1
    return k

# 1. the triple of section 4
a, b = 2, 3**10 * 109
c = a + b
print("2 + 3^10*109 =", c, "= 23^5:", c == 23**5, " rad(abc) =", rad(a*b*c), " c/rad =", round(c / rad(a*b*c), 1))

# 2. tower semantics from AbcInequalityRationals.lean lines 28-30
def tower(h, x): return x if h == 0 else 2 ** tower(h - 1, x)
print("tower 1 3 =", tower(1, 3), " tower 2 3 =", tower(2, 3), " tower 3 1 =", tower(3, 1), "(so tower 3 x = 2^2^2^x)")

# 3. section 6: the pair (a, b) at p = 2: 2*W_2(a,b) = ab(b - a); need v_2(W) >= v_2(c) - 1
def W2(x, y): return ((x - x*x)//2) * y - x * ((y - y*y)//2)
print("5+27=32: W_2(a,b) =", W2(5, 27), " v_2 =", v2(W2(5, 27)), " needed >=", v2(32) - 1)
print("5+27=32: W_2(a,c) =", W2(5, 32), " = abc/2?", W2(5, 32) == 5*27*32//2, " v_2 =", v2(W2(5, 32)))
bad = ok = 0
for c in range(4, 4000, 4):
    for a in range(1, c // 2 + 1):
        b = c - a
        if gcd(a, b) != 1: continue
        if v2(W2(a, b)) >= v2(c) - 1: ok += 1
        else: bad += 1
print("coprime a+b=c, 4|c, c<4000: pair (a,b) misses the power in", bad, "cases, meets it in", ok)

# 4. E1: (t+1)^5 = t^5 + 1 over F_5
print("(t+1)^5 mod 5 coefficients:", [comb(5, k) % 5 for k in range(6)])

# 5. the audit sentence agrees with the audit table on the page (both read from the page, so they cannot drift apart)
import pathlib, re, sys
page = (pathlib.Path(__file__).resolve().parents[1] / "crew_visuals" / "shape_of_a_claim.html").read_text(encoding="utf-8")
table = re.findall(r'<td class="v-(faithful|differs|unclear|vacuous|false)">', page)
counts = {w: table.count(w) for w in ("faithful", "differs", "unclear", "vacuous", "false")}
m = re.search(r"Of the (\d+): (\d+) faithful .*?, (\d+) differs .*?, (\d+) unclear .*?, none vacuous, none false", page, re.S)
said = (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))) if m else None
have = (len(table), counts["faithful"], counts["differs"], counts["unclear"])
print("audit table", counts, "| sentence says (total, faithful, differs, unclear) =", said, "| table gives", have)
if said != have or counts["vacuous"] or counts["false"] or page.count('class="pend">pending'):
    sys.exit("audit sentence and table disagree, or a row is still pending")
