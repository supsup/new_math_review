#!/usr/bin/env python3
"""no_three_in_a_row_data.py MATH_REPO [--check]

Builds no_three_in_a_row.html from tools/no_three_in_a_row.template.html, and REFUSES to build if any number on the
page fails its check. Run from the repository root:

    python3 -I tools/no_three_in_a_row_data.py /path/to/openai-math            (writes the page)
    python3 -I tools/no_three_in_a_row_data.py /path/to/openai-math --check    (writes nothing; exit 1 if the page is stale)

MATH_REPO is a checkout of https://github.com/openai/math (read at revision 25d68c071). Only two data files of it are
read, as data: the tables of near misses that the paper "The Erdos-Mollin-Walsh conjecture and gaps in powerful
progressions" (14 December 2026) gives for its finite searches.

What is checked here, every time:
  1. Every row of both tables: n = a^2 b^3 with b squarefree, the neighbour n+1 (or n+2) = c^2 d^3 with d squarefree,
     the parity the paper states, that the named prime is prime, and that it divides n-1 (or n-2) exactly once.
  2. Our own census (tools/powerful_census.c, output kept in tools/powerful_census_1e19.txt): below 10^19 it holds
     exactly the table rows that lie below 10^19, no more and no fewer; no three in a row; no three at step 2.
  3. The census against the OEIS: the count of powerful numbers up to 10^19 (A118896) and the neighbours n, n+1
     (the first 33 terms of A060355). Both lists were read for us by a web reader on 2026-12-23.
  4. Evenly spaced triples: every triple the census lists is three powerful numbers (decided here, by another
     method than the census uses); the 18 triples of the published table (van Doorn, arXiv 2605.06697, Table 1,
     read for us by a web reader) are the 18 triples of neighbours our census finds below 10^14; every member of
     every family (tools/powerful_family.c, output kept in tools/powerful_families_1e19.json) is three powerful
     numbers in progression; and below 10^19 the families hold exactly the neighbour triples of the census.
  5. A control by another method below 10^10: all powerful numbers there, kept in a plain set, give the same
     neighbours, the same small steps and the same evenly spaced triples as the census lines in that range.
  6. Every number that the page's fixed text quotes.
What is NOT checked here: that a triple of a family ABOVE 10^19 has no powerful number in between (that is what
tools/powerful_family.c does, by listing the interval), and nothing about the paper's proof.
"""
import json, math, os, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PAPER = "preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/verification/computations"
E = 19
N = 10 ** E
A118896_19 = 6869227848                      # OEIS A118896, a(19): powerful numbers <= 10^19
A060355 = [8, 288, 675, 9800, 12167, 235224, 332928, 465124, 1825200, 11309768, 384199200, 592192224, 4931691075,
           5425069447, 13051463048, 221322261600, 443365544448, 865363202000, 8192480787000, 11968683934831,
           13325427460800, 15061377048200, 28821995554247, 48689748233307, 511643454094368, 1558709801289000,
           17050177433963583, 17380816062160328, 36005300067391875, 208241673295152024, 590436102659356800,
           1402766523033033600, 1610006506595061124]     # OEIS A060355, terms 1 to 33 (term 34 is above 10^19)
VAN_DOORN_TABLE_1 = [1728, 6912, 729000, 1458000, 2916000, 11664000, 149022674775, 260102040004, 348796224200,
                     697592448400, 1040408160016, 1206916971500, 1395184896800, 2413833943000, 4827667886000,
                     10862252743500, 21724505487000, 60345848575000]     # first terms, arXiv 2605.06697v1, Table 1


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):       # a proof of primality below 3.3 * 10^24
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def squarefree(b):
    p = 2
    while p * p <= b:
        if b % (p * p) == 0:
            return False
        p += 1
    return True


def issq(n):
    r = math.isqrt(n)
    return r * r == n


def icbrt(n):
    r = round(n ** (1.0 / 3.0))
    while r * r * r > n:
        r -= 1
    while (r + 1) ** 3 <= n:
        r += 1
    return r


SMALL_PRIMES = [p for p in range(2, 10000) if all(p % q for q in range(2, math.isqrt(p) + 1))]


def is_powerful(n):
    """Exact for 1 <= n < 10^20. Strip every prime up to the fifth root of n, refusing an exponent of one. What is
    left has only primes above the fifth root, so at most four of them counted with repeats; such a number is
    powerful exactly when it is 1, a square (p^2, p^4, p^2 q^2) or a cube (p^3)."""
    assert 1 <= n < 10 ** 20, n
    m = n
    for p in SMALL_PRIMES:
        if p ** 5 > n:
            break
        if m % p == 0:
            e = 0
            while m % p == 0:
                m //= p
                e += 1
            if e < 2:
                return False
    return m == 1 or issq(m) or icbrt(m) ** 3 == m


def abc_of_the_tight_seed(big):
    """The page says: without its factor 4 the big seed is 3y^2, x^2, 2z^2 with step 20641, and
    6 y^2 z^2 + 20641^2 = x^4 is an abc triple of quality 1.135."""
    x, y, z, g = 8428471, 4866180, 5959829, 20641
    if [int(big[k]) for k in "uvw"] != [4 * 3 * y * y, 4 * x * x, 4 * 2 * z * z] or big["g"] != 4 * g:
        return False
    a, b, c = 6 * y * y * z * z, g * g, x ** 4
    if a + b != c or math.gcd(a, b) != 1:
        return False
    rad = 1
    for m in (6, y, z, x, g):                    # every prime of a, b and c divides one of these
        p = 2
        while p * p <= m:
            if m % p == 0:
                if rad % p:
                    rad *= p
                while m % p == 0:
                    m //= p
            p += 1
        if m > 1 and rad % m:
            rad *= m
    return c > rad and round(math.log(c) / math.log(rad), 3) == 1.135


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    check = "--check" in sys.argv[1:]
    if len(args) != 1:
        sys.exit(__doc__)
    comp = os.path.join(args[0], PAPER)
    assert [n for n in range(1, 200) if is_powerful(n)] == [1, 4, 8, 9, 16, 25, 27, 32, 36, 49, 64, 72, 81, 100, 108,
                                                             121, 125, 128, 144, 169, 196], "the powerful test itself"
    # ---- 1. the two tables of the paper
    t1, hits1 = [], 0
    with open(os.path.join(comp, "verify", "pairs.tsv")) as f:
        head = f.readline().rstrip("\n").split("\t")
        assert head[:6] == ["n", "a", "b", "c", "d", "prime_in_n_minus_one"], head
        for line in f:
            n, a, b, c, d, p = (int(x) for x in line.split("\t")[:6])
            hits1 += int(line.split("\t")[6])
            assert n == a * a * b ** 3 and squarefree(b), n
            assert n + 1 == c * c * d ** 3 and squarefree(d), n
            assert n % 4 == 0 and (n - 1) % p == 0 and ((n - 1) // p) % p != 0, n
            assert p < 3.3e24 and is_prime(p), p
            t1.append({"n": str(n), "a": str(a), "b": b, "c": str(c), "d": d, "p": str(p), "reach": n + 1 <= N})
    t2 = []
    for b, n, y, d, p in json.load(open(os.path.join(comp, "step2", "pairs.json")))["pairs"]:
        b, n, y, d, p = int(b), int(n), int(y), int(d), int(p)
        r2, rem = divmod(n, b ** 3)
        a = math.isqrt(r2)
        assert rem == 0 and a * a == r2 and squarefree(b), n
        assert n + 2 == y * y * d ** 3 and squarefree(d), n
        assert n % 2 == 1 and (n - 2) % p == 0 and ((n - 2) // p) % p != 0, n
        assert p < 3.3e24 and is_prime(p), p
        t2.append({"n": str(n), "a": str(a), "b": b, "c": str(y), "d": d, "p": str(p), "reach": n + 2 <= N})
    # ---- 2. our census
    p1, p2, aps, q, sset, count = [], [], [], [], [], None
    for line in open(os.path.join(ROOT, "tools", "powerful_census_1e19.txt")):
        f = line.split()
        if f[0] == "1":
            p1.append(int(f[1]))
        elif f[0] == "2":
            p2.append(int(f[1]))
        elif f[0] == "A":
            aps.append((int(f[1]), int(f[2])))                    # (step, first term), step at most 100
        elif f[0] == "S":
            sset.append((int(f[1]), int(f[2])))                   # (step, middle term), step^2 at most 4 * middle
        elif f[0] == "Q":
            q.append((int(f[2]), int(f[2]) + int(f[1]), int(f[2]) + 2 * int(f[1])))     # three neighbours
        elif f[0] == "C":
            count = int(f[1])
    assert count is not None, "the census file has no count line: the run did not finish"
    assert sorted(n for n in p1 if n % 4 == 0) == sorted(int(r["n"]) for r in t1 if r["reach"]), "table one and census differ"
    assert sorted(n for n in p2 if n % 2 == 1) == sorted(int(r["n"]) for r in t2 if r["reach"]), "table two and census differ"
    assert not [n for n in p2 if n % 2 == 0], "a pair n, n+2 with n even"
    assert not [a for a in aps if a[0] <= 2] and not [s for s in sset if s[0] <= 2], "three powerful numbers at step 1 or 2"
    assert not (set(p1) & set(n + 1 for n in p1)), "three in a row"
    # ---- 3. the census against the OEIS
    assert count == A118896_19, (count, A118896_19)
    assert sorted(p1) == A060355, "neighbours differ from A060355"
    assert [n for n in p2 if issq(n + 2)] == [130576327], "powerful numbers of the form k^2 - 2 below 10^19"
    # ---- 4. evenly spaced triples
    q.sort()
    for d, y in sset:
        assert d * d <= 4 * y and is_powerful(y - d) and is_powerful(y) and is_powerful(y + d), (d, y)
    for d, m in aps:
        assert d <= 100 and is_powerful(m) and is_powerful(m + d) and is_powerful(m + 2 * d), (d, m)
    assert set((v - u, v) for u, v, w in q) <= set(sset), "three neighbours whose step is above twice the root of the middle"
    assert [t[0] for t in q if t[2] < 10 ** 14] == VAN_DOORN_TABLE_1, "the 18 triples below 10^14"
    fam = json.load(open(os.path.join(ROOT, "tools", "powerful_families_1e19.json")))
    seeds, members = [], set()
    for f in sorted(fam, key=lambda f: int(f["seed"][0])):
        u, v, w = (int(x) for x in f["seed"])
        g = v - u
        assert g > 0 and w - v == g
        assert f["bound"] >= 4 * v // (g * g), "the family program stopped before the bound k <= 4v/g^2"
        for k in f["members"]:
            assert k * g * k * g <= 4 * k * v, (k, u)
            assert is_powerful(k * u) and is_powerful(k * v) and is_powerful(k * w), (k, u)
            members.add((k * u, k * v, k * w))
        seeds.append({"u": str(u), "v": str(v), "w": str(w), "g": g, "rho": round(g / math.sqrt(v), 5),
                      "ks": sorted(f["members"]), "kmax": 4 * v // (g * g), "tested": f["tested"]})
    below = sorted(t for t in members if t[2] <= N)
    assert below == q, "below 10^19 the families and the census differ"
    nosq = [t for t in below if not any(issq(x) for x in t)]
    # ---- 4b. inside the families (after Confluence's attack on the first version of this page)
    def suitable(k, common):                     # k times the seed is three powerful numbers
        for p in SMALL_PRIMES:
            if p * p > k:
                break
            if k % p == 0:
                e = 0
                while k % p == 0:
                    k //= p
                    e += 1
                if e == 1 and p not in common:
                    return False
        return k == 1 or k in common
    inside = {}
    for f in fam:
        u, v, w = (int(x) for x in f["seed"])
        gcd = math.gcd(u, math.gcd(v, w))
        common = set(p for p in SMALL_PRIMES if gcd % p == 0)
        rest = gcd
        for p in common:
            while rest % p == 0:
                rest //= p
        assert rest == 1, "a common prime above 10,000"
        suit = [k for k in range(1, f["bound"] + 1) if suitable(k, common)]
        assert len(suit) == f["tested"], (u, len(suit), f["tested"])
        mem = set(f["members"])
        non = set(suit) - mem
        pw_m = [m for m in range(2, f["bound"] + 1) if is_powerful(m)]
        assert not any(k * m in mem for k in non for m in pw_m if k * m <= f["bound"]), "a failure that is not inherited"
        first = sorted(k for k in non if not any(k % m == 0 and k // m in non for m in pw_m if m <= k))
        inside[u] = (len(suit), len(mem), len(non), len(first), first[:3], max(mem), 1 in mem)
    # ---- 5. a control by another method below 10^10
    lim = 10 ** 10
    pw = []
    for b in range(1, icbrt(lim) + 1):
        if squarefree(b):
            a = 1
            while a * a * b ** 3 <= lim:
                pw.append(a * a * b ** 3)
                a += 1
    pw.sort()
    have = set(pw)
    assert len(pw) == len(have) == 214122, len(pw)                # the number the page's own sky counts
    assert [n for n in pw if n + 1 in have] == [n for n in sorted(p1) if n + 1 <= lim], "control: neighbours"
    assert [n for n in pw if n + 2 in have] == [n for n in sorted(p2) if n + 2 <= lim], "control: two apart"
    cs, ca = set(), set()
    for i, y in enumerate(pw):
        j = i - 1
        while j >= 0:
            d = y - pw[j]
            if d * d > 4 * y and d > 100:
                break
            if y + d in have:
                if d * d <= 4 * y:
                    cs.add((d, y))
                if d <= 100:
                    ca.add((d, pw[j]))
            j -= 1
    assert cs == set(s for s in sset if s[0] + s[1] <= lim), "control: evenly spaced triples"
    assert ca == set(aps), "control: small steps"
    assert [(pw[i], pw[i + 1], pw[i + 2]) for i in range(len(pw) - 2) if pw[i + 1] - pw[i] == pw[i + 2] - pw[i + 1]] \
        == [t for t in q if t[2] <= lim], "control: three neighbours"
    # ---- 6. every number the page's fixed text quotes
    big = max(seeds, key=lambda s: len(s["ks"]))
    ap_rows = [{"m": m, "d": d, "prim": math.gcd(m + d, d) == 1} for d, m in sorted(aps, key=lambda t: (t[1], t[0]))]
    quoted = {
        "rows of the two tables": (len(t1), len(t2), hits1) == (46, 15, 137),
        "rows that Lean proves outright (prime below 10^8), and the digits of the other primes":
            (sum(1 for r in t1 + t2 if int(r["p"]) < 10 ** 8), sorted(len(r["p"]) for r in t1 + t2 if int(r["p"]) >= 10 ** 8)) == (54, [9, 14, 14, 14, 18, 21, 23]),
        "digits of the largest rows": (max(len(r["n"]) for r in t1), max(len(r["n"]) for r in t2)) == (34, 36),
        "rows below 10^19": (sum(r["reach"] for r in t1), sum(r["reach"] for r in t2)) == (24, 9),
        "pairs in the census": (len(p1), len(p2)) == (33, 9),
        "small steps": (len(aps), min(aps), max(m for d, m in aps), sum(r["prim"] for r in ap_rows)) == (21, (24, 1), 5324, 3),
        "primitive small steps": [(r["m"], r["d"]) for r in ap_rows if r["prim"]] == [(1, 24), (81, 44), (169, 87)],
        "triples of neighbours": (len(seeds), len(members), len(below), len(nosq)) == (16, 449, 346, 38),
        "first triple without a square": nosq[0][0] == 15344450649475200,
        "the big seed": (big["u"], big["v"], big["w"], big["g"], len(big["ks"])) == ("284156493508800", "284156493591364", "284156493673928", 82564, 361),
        "the big seed below 10^19": sum(1 for k in big["ks"] if k * int(big["w"]) <= N) == 272,
        "evenly spaced triples listed": len(sset) == 691,
        "rows of the published table whose double is also a row": sum(1 for x in VAN_DOORN_TABLE_1 if 2 * x in VAN_DOORN_TABLE_1) == 7,
        "(g + 1)^2 <= 4v for every triple of neighbours": all((v - u + 1) ** 2 <= 4 * v for u, v, w in members),
        "inside the big family": inside[284156493508800] == (1021, 361, 660, 306, [72, 125, 961], 407 ** 2, True)
                                 and issq(int(big["v"])) and big["kmax"] == 166738,
        "seeds that are not triples of neighbours": sorted(u for u, t in inside.items() if not t[6]) == [47332639474271649, 207390500260505100],
        "the three largest families": sorted((len(s["ks"]) for s in seeds), reverse=True)[:3] == [361, 29, 26]
                                      and sorted(round(len(s["ks"]) * s["rho"], 1) for s in seeds if len(s["ks"]) > 20) == [1.5, 1.8, 2.4],
        "no triple of neighbours with two squares": not any(sum(issq(x) for x in t) >= 2 for t in below),
        "triples with no common factor": sum(1 for d, y in sset if math.gcd(d, y) == 1) == 7
                                         and all(d * d > y for d, y in sset if math.gcd(d, y) == 1)
                                         and not any(math.gcd(v, v - u) == 1 for u, v, w in q),
        "the tight seed as an abc hit": abc_of_the_tight_seed(big),
    }
    assert all(quoted.values()), [k for k, ok in quoted.items() if not ok]
    # ---- the data block
    rows = {}
    for d, y in sset:
        rows[(y, d)] = 0
    for d, m in aps:
        rows.setdefault((m + d, d), 8)                             # 8: listed only because the step is at most 100
    for u, v, w in q:
        rows[(v, v - u)] |= 1                                      # 1: three neighbours
    for u, v, w in members:
        if w > N:
            rows[(v, v - u)] = 1 | 4                               # 4: above the census, known from its family
    steps = [[round(math.log10(y), 3), round(math.log10(d), 3), f | (2 if math.gcd(y, d) == 1 else 0)]
             for (y, d), f in sorted(rows.items()) if not f & 5]   # 2: middle and step have no common factor
    assert len(steps) == len(sset) - len(q) + sum(1 for f in rows.values() if f & 8), len(steps)   # the page draws neighbours from the families
    data = {"rev": "25d68c071", "bound": E, "count": str(count), "pairs1": [str(n) for n in sorted(p1)],
            "pairs2": [str(n) for n in sorted(p2)], "t1": t1, "t2": t2, "aps": ap_rows, "seeds": seeds, "steps": steps,
            "e938": {"total": len(members), "below": len(below), "nosq_below": len(nosq)}}
    tpl = open(os.path.join(ROOT, "tools", "no_three_in_a_row.template.html"), encoding="utf-8").read()
    assert tpl.count("/*@DATA@*/null") == 1
    page = tpl.replace("/*@DATA@*/null", json.dumps(data, separators=(",", ":")))
    out = os.path.join(ROOT, "no_three_in_a_row.html")
    if check:
        same = os.path.exists(out) and open(out, encoding="utf-8").read() == page
        print("no_three_in_a_row.html is up to date" if same else "STALE: no_three_in_a_row.html differs from what this tool writes")
        sys.exit(0 if same else 1)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    prim = [(y, d) for (y, d), f in rows.items() if math.gcd(y, d) == 1 and not f & 8]
    tight = sorted(sset, key=lambda s: s[0] / math.sqrt(s[1]))[:3]
    print(f"wrote no_three_in_a_row.html: tables {len(t1)} + {len(t2)} rows ({sum(r['reach'] for r in t1)} + {sum(r['reach'] for r in t2)} below 10^{E}), "
          f"census count {count}, neighbours {len(p1)} and {len(p2)}, small steps {len(ap_rows)}, seeds {len(seeds)}, triples {len(members)} ({len(below)} below 10^{E})")
    print(f"evenly spaced triples with step^2 <= 4*middle: {len(sset)}; with no common factor: {len(prim)}; points on the page: {len(steps)}; "
          f"tightest (step, middle, ratio): {[(d, y, round(d / math.sqrt(y), 5)) for d, y in tight]}")


if __name__ == "__main__":
    main()
