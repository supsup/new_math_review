#!/usr/bin/env python3
"""Card on family 382, "Sixty-four sums, four numbers": makes tools/sixty_four_sums.json.

A multiple zeta sum zeta(s1, ..., sr) = sum over n1 > n2 > ... > nr >= 1 of 1 / (n1^s1 n2^s2 ... nr^sr), with s1 >= 2, has
weight s1 + ... + sr. It is written as a word of 0s and 1s: s1 - 1 zeros and a one, s2 - 1 zeros and a one, and so on. The
first letter is always 0 and the last always 1, so a weight k has 2^(k-2) sums.

What this program does, in this order:
1. RELATIONS. Two nested sums can be multiplied in two ways: as sums (sort by which index is larger, or equal) and as
   integrals (interleave the two words). Both give the same number, so the difference is a relation between sums of one
   weight. Products with zeta(1) diverge, but the divergent terms cancel (Hoffman's relation). All of these are theorems.
2. RECIPES. From those relations alone, by whole-number arithmetic: every sum of weight k as a combination, with exact
   fractions, of the sums spelled only with 2 and 3. No decimal is used. The recipes are found modulo primes and then
   checked exactly against every relation; the rank modulo one prime shows that the relations allow no other recipe.
3. DIGITS. Every sum in fixed point, by cutting the integral's path at 1/2. Then every recipe is held against the digits.
4. THE BOUND. A lattice (LLL) reduction, in whole numbers, says how large the numbers of a further relation would have to be.

Needs numpy for step 2. Run: python3 tools/sixty_four_sums_data.py            writes the file
                             python3 tools/sixty_four_sums_data.py --check    compares with the file on disk
"""
import collections, functools, itertools, json, math, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "sixty_four_sums.json"
TOP = 12            # recipes and ranks up to this weight
SHOWN = 100         # decimals of each value in the file, cut and not rounded
CUT = 450           # decimals used by the bound


# ---- words ----------------------------------------------------------------------------------------------------------
def words(k):
    return [(0,) + m + (1,) for m in itertools.product((0, 1), repeat=k - 2)]


def to_word(s):
    return tuple(x for a in s for x in (0,) * (a - 1) + (1,))


def to_index(w):
    s, n = [], 1
    for x in w:
        if x:
            s.append(n)
            n = 1
        else:
            n += 1
    return tuple(s)


def dual(w):
    return tuple(1 - x for x in reversed(w))


def two_three(k):
    """The words spelled with 2 and 3 only, most 2s first."""
    return sorted((w for w in words(k) if set(to_index(w)) <= {2, 3}), key=lambda w: (len(to_index(w)) * -1, [-x for x in to_index(w)]))


# ---- 1. relations ---------------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def shuffle(u, v):
    if not u:
        return {v: 1}
    if not v:
        return {u: 1}
    c = collections.Counter()
    for w, n in shuffle(u[1:], v).items():
        c[(u[0],) + w] += n
    for w, n in shuffle(u, v[1:]).items():
        c[(v[0],) + w] += n
    return dict(c)


@functools.lru_cache(maxsize=None)
def stuffle(s, t):
    if not s:
        return {t: 1}
    if not t:
        return {s: 1}
    c = collections.Counter()
    for w, n in stuffle(s[1:], t).items():
        c[(s[0],) + w] += n
    for w, n in stuffle(s, t[1:]).items():
        c[(t[0],) + w] += n
    for w, n in stuffle(s[1:], t[1:]).items():
        c[(s[0] + t[0],) + w] += n
    return dict(c)


def difference(u, v):
    c = collections.Counter(shuffle(u, v))
    for s, n in stuffle(to_index(u), to_index(v)).items():
        c[to_word(s)] -= n
    return {w: n for w, n in c.items() if n}


def relations(k):
    out = [difference(u, v) for a in range(2, k // 2 + 1) for u in words(a) for v in words(k - a) if a < k - a or u <= v]
    if k >= 3:
        for v in words(k - 1):
            r = difference((1,), v)
            assert all(w[0] == 0 for w in r), "a divergent term stayed"
            out.append(r)
    return out


# ---- 2. recipes -----------------------------------------------------------------------------------------------------
def primes_below(top):
    p = top
    while True:
        p -= 1
        if p % 2 and all(p % q for q in range(3, math.isqrt(p) + 1, 2)):
            yield p


def reduce_rows(m, p):
    m, r, pivots = m % p, 0, []
    for c in range(m.shape[1]):
        if r == m.shape[0]:
            break
        hits = np.nonzero(m[r:, c])[0]
        if not len(hits):
            continue
        m[[r, r + hits[0]]] = m[[r + hits[0], r]]
        m[r] = m[r] * pow(int(m[r, c]), -1, p) % p
        others = np.nonzero(m[:, c])[0]
        others = others[others != r]
        m[others] = (m[others] - m[others, c][:, None] * m[r][None, :]) % p
        pivots.append(c)
        r += 1
    return pivots, m


def fraction_of(a, m):
    """The fraction with top and bottom below sqrt(m/2) that is a modulo m, or None."""
    b = math.isqrt(m // 2)
    r0, r1, s0, s1 = m, a % m, 0, 1
    while r1 > b:
        q = r0 // r1
        r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    if s1 == 0 or abs(s1) > b or math.gcd(r1, abs(s1)) != 1:
        return None
    return (r1, s1) if s1 > 0 else (-r1, -s1)


def recipes(k):
    """bottom, {word: whole numbers over that bottom, one for each 2-and-3 word}, number of relations, their rank."""
    base, rel = two_three(k), relations(k)
    rest = [w for w in words(k) if w not in set(base)]
    unit = {w: [int(i == j) for i in range(len(base))] for j, w in enumerate(base)}
    if not rest:
        return 1, unit, len(rel), 0
    at = {w: i for i, w in enumerate(rest + base)}
    m = np.zeros((len(rel), len(at)), dtype=np.int64)
    for i, r in enumerate(rel):
        for w, n in r.items():
            m[i, at[w]] = n
    known, mod = None, 1
    for p in primes_below(2 ** 31):
        pivots, e = reduce_rows(m, p)
        assert pivots == list(range(len(rest))), "weight %d: the relations leave something else over than the words in 2 and 3" % k
        now = [[-int(x) % p for x in e[i, len(rest):]] for i in range(len(rest))]
        if known is None:
            known, mod = now, p
        else:
            inv = pow(mod, -1, p)
            known = [[a + mod * ((c - a) * inv % p) for a, c in zip(x, y)] for x, y in zip(known, now)]
            mod *= p
        f = [[fraction_of(a, mod) for a in row] for row in known]
        if any(x is None for row in f for x in row):
            continue
        bottom = math.lcm(*(x[1] for row in f for x in row))
        tops = {w: [x[0] * (bottom // x[1]) for x in f[i]] for i, w in enumerate(rest)}
        tops.update({w: [bottom * x for x in row] for w, row in unit.items()})
        if all(sum(n * tops[w][j] for w, n in r.items()) == 0 for r in rel for j in range(len(base))):
            return bottom, tops, len(rel), len(rest)



# ---- 3. digits ------------------------------------------------------------------------------------------------------
def at_one_half(top, bits):
    """For every word of length <= top that ends in 1: its iterated sum at 1/2, in units of 2^-bits, never more than
    top + 2 units too small (one for each division, and the tail)."""
    n_max, out = bits + 8, {(): 1 << bits}

    def grow(v, a):
        out[v] = sum(a[n] >> n for n in range(1, n_max + 1))
        if len(v) == top:
            return
        grow((0,) + v, [0] + [a[n] // n for n in range(1, n_max + 1)])
        b, s = [0] * (n_max + 1), 0
        for n in range(1, n_max + 1):
            b[n] = s // n
            s += a[n]
        grow((1,) + v, b)

    grow((1,), [0] + [(1 << bits) // n for n in range(1, n_max + 1)])
    return out


def value(w, half, bits):
    return sum(half[dual(w[:i])] * half[w[i:]] for i in range(len(w) + 1)) >> bits


def decimals(x, bits, places):
    s = str((x * 10 ** places) >> bits).rjust(places + 1, "0")
    return s[:-places] + "." + s[-places:]


# ---- 4. the bound ---------------------------------------------------------------------------------------------------
def lll(b):
    """Integral LLL (Cohen, A Course in Computational Algebraic Number Theory, Algorithm 2.6.7) on whole-number rows."""
    n, dot = len(b), lambda x, y: sum(p * q for p, q in zip(x, y))
    d, lam = [1] + [0] * n, [[0] * n for _ in range(n)]

    def near(k, l):
        if 2 * abs(lam[k][l]) > d[l + 1]:
            q = (2 * lam[k][l] + d[l + 1]) // (2 * d[l + 1])
            b[k] = [x - q * y for x, y in zip(b[k], b[l])]
            lam[k][l] -= q * d[l + 1]
            for i in range(l):
                lam[k][i] -= q * lam[l][i]

    d[1], k, seen = dot(b[0], b[0]), 1, 0
    while k < n:
        if k > seen:
            seen = k
            for j in range(k + 1):
                u = dot(b[k], b[j])
                for i in range(j):
                    u = (d[i + 1] * u - lam[k][i] * lam[j][i]) // d[i]
                if j < k:
                    lam[k][j] = u
                else:
                    d[k + 1] = u
        near(k, k - 1)
        if 4 * d[k + 1] * d[k - 1] < 3 * d[k] ** 2 - 4 * lam[k][k - 1] ** 2:
            b[k], b[k - 1] = b[k - 1], b[k]
            for j in range(k - 1):
                lam[k][j], lam[k - 1][j] = lam[k - 1][j], lam[k][j]
            l = lam[k][k - 1]
            new = (d[k - 1] * d[k + 1] + l * l) // d[k]
            for i in range(k + 1, seen + 1):
                t = lam[i][k]
                lam[i][k] = (d[k + 1] * lam[i][k - 1] - l * t) // d[k]
                lam[i][k - 1] = (new * t + l * lam[i][k]) // d[k + 1]
            d[k] = new
            k = max(1, k - 1)
        else:
            for l in range(k - 2, -1, -1):
                near(k, l)
            k += 1
    return d


def hidden_relation_bound(numbers, places):
    """numbers: strings with `places` decimals, cut. If whole numbers m_i, not all 0, had sum m_i * number_i = 0 exactly, then
    the vector (m, sum m_i a_i) with a_i = the first `places` decimals as a whole number lies in the lattice below, and its last
    entry is at most sum |m_i|. Its length is therefore at most |m| * sqrt(1 + n). No vector of the lattice other than 0 is
    shorter than the shortest Gram-Schmidt vector of any basis. So |m| is at least that length / sqrt(1 + n)."""
    a, n = [int(x.replace(".", "")) for x in numbers], len(numbers)
    u = [[int(i == j) for j in range(n)] for i in range(n)]
    for stage in list(range(25, places, 25)) + [places]:
        cut = [x // 10 ** (places - stage) for x in a]
        rows = [row + [sum(p * q for p, q in zip(row, cut))] for row in u]
        d = lll(rows)
        u = [row[:n] for row in rows]
    least = min(d[i + 1] // d[i] for i in range(n))                     # squared length of the shortest Gram-Schmidt vector, rounded down
    return u, math.isqrt(least // (1 + n))


# ---- the file -------------------------------------------------------------------------------------------------------
def build():
    bits = int((CUT + 30) * 3.3219281)
    half = at_one_half(10, bits)
    counts, all_recipes = [], {}
    for k in range(2, TOP + 1):
        bottom, tops, n_rel, rank = recipes(k)
        all_recipes[k] = (bottom, tops)
        row = dict(weight=k, sums=len(words(k)), numbers=len(two_three(k)), relations=n_rel, rank=rank)
        assert row["sums"] - rank == row["numbers"]
        if k <= 10:
            v = {w: value(w, half, bits) for w in words(k)}
            miss = max(abs(bottom * v[w] - sum(n * v[b] for n, b in zip(tops[w], two_three(k)))) for w in v)
            assert miss < bottom * (1 << 100), "weight %d: a recipe misses the digits" % k
            assert all(abs(v[w] - v[dual(w)]) < 1 << 40 for w in v), "the mirror"
            order = sorted(v.values())
            row["different"] = 1 + sum(y - x > 1 << 40 for x, y in zip(order, order[1:]))
        else:
            row["different"] = len({tuple(t) for t in tops.values()})
        assert row["different"] == len({tuple(t) for t in tops.values()}), "two equal values with two recipes, or the reverse"
        counts.append(row)
    k = 8
    bottom, tops = all_recipes[k]
    base, v = two_three(k), {w: value(w, half, bits) for w in words(k)}
    text = lambda w: "".join(map(str, w))
    part = lambda n, d: str(n // math.gcd(n, d)) if d // math.gcd(n, d) == 1 else "%d/%d" % (n // math.gcd(n, d), d // math.gcd(n, d))
    floors = collections.defaultdict(int)
    for w, x in v.items():
        floors[sum(w)] += x
    assert all(abs(x - v[to_word((8,))]) < 1 << 40 for x in floors.values()), "the floors"
    entry = lambda w: dict(index=list(to_index(w)), word=text(w), ones=sum(w), dual=text(dual(w)), value=decimals(v[w], bits, SHOWN),
                           tops=tops[w], recipe=[part(n, bottom) for n in tops[w]])
    long = [decimals(v[w], bits, CUT) for w in base]
    certificate, size = hidden_relation_bound(long, CUT)
    ten_bottom, ten = all_recipes[10]
    examples = [(10,), (5, 5), (7, 3), (2, 1, 1, 1, 1, 1, 1, 1, 1)]
    v10 = {w: value(w, half, bits) for w in two_three(10) + [to_word(s) for s in examples]}
    return {
        "about": "Card on family 382 of openai/math: multiple zeta sums as combinations of the sums spelled with 2 and 3. Made by "
                 "tools/sixty_four_sums_data.py, checked by tools/check_sixty_four_sums.py. Every value is cut after its last decimal, not rounded.",
        "weight8": {
            "bottom": bottom,
            "base": [dict(name=n, index=list(to_index(w)), word=text(w), value=decimals(v[w], bits, SHOWN)) for n, w in zip("ABCD", base)],
            "sums": [entry(w) for w in words(k)],
            "floor_total": decimals(v[to_word((8,))], bits, SHOWN),
        },
        "counts": counts,
        "examples10": {
            "bottom": ten_bottom,
            "base": [dict(index=list(to_index(w)), word=text(w), value=decimals(v10[w], bits, SHOWN)) for w in two_three(10)],
            "sums": [dict(index=list(s), word=text(to_word(s)), value=decimals(v10[to_word(s)], bits, SHOWN), tops=ten[to_word(s)]) for s in examples],
        },
        "bound": {
            "weight": k, "numbers": len(base), "decimals": CUT, "values": long, "certificate": certificate,
            "coefficients_longer_than_10_to_the": len(str(size)) - 1,
            "sentence": "If a further relation between the four numbers existed, with whole-number coefficients that are not all 0, then the "
                        "coefficient vector would be longer than 10^%d: from %d decimals of each number and a lattice reduction. This is "
                        "evidence, not a proof that no relation exists." % (len(str(size)) - 1, CUT),
        },
    }


if __name__ == "__main__":
    text = json.dumps(build(), indent=1) + "\n"
    if "--check" in sys.argv[1:]:
        same = OUT.read_text() == text
        print("tools/sixty_four_sums.json", "is what this program makes" if same else "DIFFERS from what this program makes")
        sys.exit(0 if same else 1)
    OUT.write_text(text)
    print("wrote", OUT, len(text), "characters")
