#!/usr/bin/env python3
"""Checks tools/sixty_four_sums.json for the card on family 382. Standard library only; shares no code with the program that
made the file, and takes another way wherever there is one:
- digits: the path of the integral is cut at 1/3 (the file's values come from a cut at 1/2), so every number that enters is
  another number and only the results can agree;
- relations: interleavings are listed by the places of the first word's letters, and products of nested sums by lattice paths;
- three values with a known closed form are held against pi, which is computed here by Machin's formula;
- the bound is checked from its certificate, four rows of whole numbers, without any lattice program.

Run: python3 tools/check_sixty_four_sums.py               a few seconds
     python3 tools/check_sixty_four_sums.py --self-test   damages the data in many ways; every damage must be refused
"""
import copy, itertools, json, math, pathlib, sys
from fractions import Fraction

FILE = pathlib.Path(__file__).resolve().parent / "sixty_four_sums.json"
PRIME = 2 ** 61 - 1


class Refused(Exception):
    pass


def need(ok, what):
    if not ok:
        raise Refused(what)


# ---- words, by strings ----------------------------------------------------------------------------------------------
def spell(index):
    return "".join("0" * (a - 1) + "1" for a in index)


def read(word):
    return [len(z) + 1 for z in word.split("1")[:-1]]


def mirror(word):
    return word[::-1].translate(str.maketrans("01", "10"))


def all_words(k):
    return ["0" + format(i, "0%db" % (k - 2)) + "1" if k > 2 else "01" for i in range(2 ** (k - 2))]


def tilings(k):
    """every way to lay a strip of length k with tiles of 2 and 3"""
    return [[]] if k == 0 else [] if k < 2 else [[a] + t for a in (2, 3) for t in tilings(k - a)]


# ---- digits, with the path cut at 1/3 -------------------------------------------------------------------------------
def pieces(z, longest, bits):
    """the iterated sum at z of every word up to that length that ends in 1, in units of 2^-bits"""
    terms = int(bits / -math.log2(z)) + 40
    power, p = [0] * (terms + 1), 1 << bits
    for n in range(1, terms + 1):
        p = p * z.numerator // z.denominator
        power[n] = p
    coefficient = {"1": [0] + [(1 << bits) // n for n in range(1, terms + 1)]}
    for length in range(2, longest + 1):
        for tail in [w for w in coefficient if len(w) == length - 1]:
            c = coefficient[tail]
            coefficient["0" + tail] = [0] + [c[n] // n for n in range(1, terms + 1)]
            before = list(itertools.accumulate(c))
            coefficient["1" + tail] = [0] + [before[n - 1] // n for n in range(1, terms + 1)]
    out = {w: sum(x * y for x, y in zip(c, power)) >> bits for w, c in coefficient.items()}
    out[""] = 1 << bits
    return out


class Digits:
    def __init__(self, places, longest):
        self.places, self.bits = places, int(places * 3.32193) + 80
        self.low, self.high = pieces(Fraction(1, 3), longest, self.bits), pieces(Fraction(2, 3), longest, self.bits)

    def cut(self, word, places=None):
        """the value with that many decimals, as a whole number, cut; and refuse to answer when the cut could go either way"""
        places = places or self.places
        x = sum(self.high[mirror(word[:i])] * self.low[word[i:]] for i in range(len(word) + 1)) >> self.bits
        lo, hi = ((x + e) * 10 ** places >> self.bits for e in (-(1 << 40), 1 << 40))
        need(lo == hi, "the last decimal of %s cannot be decided with %d bits" % (word, self.bits))
        return lo


def whole(text):
    return int(text.replace(".", ""))


def pi_scaled(places):
    one = 10 ** (places + 20)

    def arctan_of_one_over(n):
        total, term, k = 0, one // n, 0
        while term:
            total += (-1) ** k * (term // (2 * k + 1))
            term //= n * n
            k += 1
        return total

    return Fraction(4 * (4 * arctan_of_one_over(5) - arctan_of_one_over(239)), one)


# ---- relations ------------------------------------------------------------------------------------------------------
def interleavings(u, v):
    n, out = len(u) + len(v), {}
    for places in itertools.combinations(range(n), len(u)):
        word, a, b = [], iter(u), iter(v)
        chosen = set(places)
        for i in range(n):
            word.append(next(a) if i in chosen else next(b))
        w = "".join(word)
        out[w] = out.get(w, 0) + 1
    return out


def merged(s, t):
    """all lattice paths from (0, 0) to (len s, len t) with steps right, up and diagonal: a diagonal step is an equal index"""
    out, stack = {}, [((), 0, 0)]
    while stack:
        head, i, j = stack.pop()
        if i == len(s) and j == len(t):
            w = spell(head)
            out[w] = out.get(w, 0) + 1
            continue
        if i < len(s):
            stack.append((head + (s[i],), i + 1, j))
        if j < len(t):
            stack.append((head + (t[j],), i, j + 1))
        if i < len(s) and j < len(t):
            stack.append((head + (s[i] + t[j],), i + 1, j + 1))
    return out


def relations(k):
    pairs = [(u, v) for a in range(2, k // 2 + 1) for u in all_words(a) for v in all_words(k - a) if a < k - a or u <= v]
    pairs += [("1", v) for v in all_words(k - 1)] if k > 2 else []
    for u, v in pairs:
        r = interleavings(u, v)
        for w, n in merged(read(u), read(v)).items():
            r[w] = r.get(w, 0) - n
        r = {w: n for w, n in r.items() if n}
        need(all(w[0] == "0" for w in r), "a divergent sum is left in the relation of %s and %s" % (u, v))
        yield r


def rank(rows, columns):
    """rank modulo a prime, which is at most the true rank"""
    at, kept = {w: i for i, w in enumerate(columns)}, {}
    for r in rows:
        row = [0] * len(columns)
        for w, n in r.items():
            row[at[w]] = n % PRIME
        for lead, other in kept.items():
            f = row[lead]
            if f:
                row = [(x - f * y) % PRIME for x, y in zip(row, other)]
        lead = next((i for i, x in enumerate(row) if x), None)
        if lead is not None:
            f = pow(row[lead], -1, PRIME)
            kept[lead] = [x * f % PRIME for x in row]
    return len(kept)


# ---- the checks -----------------------------------------------------------------------------------------------------
def determinant(m):
    m, sign, last = [r[:] for r in m], 1, 1
    for c in range(len(m) - 1):
        p = next((r for r in range(c, len(m)) if m[r][c]), None)
        if p is None:
            return 0
        if p != c:
            m[c], m[p], sign = m[p], m[c], -sign
        for r in range(c + 1, len(m)):
            for k in range(c + 1, len(m)):
                m[r][k] = (m[r][k] * m[c][c] - m[r][c] * m[c][k]) // last
        last = m[c][c]
    return sign * m[-1][-1]


def shortest_gram_schmidt(rows):
    """the squared length of the shortest Gram-Schmidt vector, exactly"""
    dot, stars = lambda x, y: sum(p * q for p, q in zip(x, y)), []
    for row in rows:
        star = [Fraction(x) for x in row]
        for s in stars:
            f = Fraction(dot(row, s)) / dot(s, s)
            star = [x - f * y for x, y in zip(star, s)]
        stars.append(star)
    return min(dot(s, s) for s in stars)


def recipe_agrees(bottom, tops, value, base):
    """every value is cut after its last decimal, so the two sides may differ by less than this many units of it"""
    return abs(bottom * whole(value) - sum(n * whole(b) for n, b in zip(tops, base))) < bottom + sum(map(abs, tops))


def check(d, ready):
    say = []
    eight, k = d["weight8"], 8
    base, sums, bottom = eight["base"], eight["sums"], eight["bottom"]
    by = {s["word"]: s for s in sums}
    need(sorted(by) == all_words(k) and len(sums) == 64, "the 64 words of weight 8, each once")
    need(sorted(b["index"] for b in base) == sorted(tilings(k)) and [b["name"] for b in base] == list("ABCD"), "the four words in 2 and 3")
    for s in sums + base:
        need(spell(s["index"]) == s["word"], "%s is not the word of %s" % (s["word"], s["index"]))
    for s in sums:
        need(s["dual"] == mirror(s["word"]) and s["ones"] == s["word"].count("1"), "mirror and ones of %s" % s["word"])
    say.append("64 words of weight 8, their indices, mirrors and floors")

    digits, long = ready["short"], ready["long"]
    for s in sums + base:
        need(len(s["value"].split(".")[1]) == digits.places and whole(s["value"]) == digits.cut(s["word"]), "the value of %s" % s["word"])
    for b in base:
        need(by[b["word"]]["value"] == b["value"], "base value of %s" % b["name"])
    say.append("all 64 values, to %d decimals, by the path cut at 1/3" % digits.places)

    pi8 = pi_scaled(140) ** 8
    for index, part, name in (([8], Fraction(1, 9450), "pi^8/9450"), ([2, 2, 2, 2], Fraction(1, math.factorial(9)), "pi^8/9!"),
                              ([3, 1, 3, 1], Fraction(2, math.factorial(10)), "2 pi^8/10!")):
        need(whole(by[spell(index)]["value"]) == math.floor(pi8 * part * 10 ** 100), "zeta(%s) is not %s" % (index, name))
    say.append("three values against pi: zeta(8), zeta(2,2,2,2), zeta(3,1,3,1)")

    total = whole(eight["floor_total"])
    need(total == whole(by["00000001"]["value"]), "the floor total is not zeta(8)")
    for ones in range(1, 8):
        floor = [whole(s["value"]) for s in sums if s["ones"] == ones]
        need(len(floor) == math.comb(6, ones - 1) and 0 <= total - sum(floor) + 1 <= len(floor) + 1, "floor %d" % ones)
    need(all(by[s["dual"]]["value"] == s["value"] and by[s["dual"]]["tops"] == s["tops"] for s in sums), "a mirror pair differs")
    need(len({s["value"] for s in sums}) == 36 and sum(s["dual"] == s["word"] for s in sums) == 8, "36 different values, 8 own mirrors")
    say.append("seven floors of 1, 6, 15, 20, 15, 6, 1 sums, each with the total zeta(8); 36 different values")

    for s in sums:
        need([Fraction(x) for x in s["recipe"]] == [Fraction(n, bottom) for n in s["tops"]], "the fractions of %s" % s["word"])
        need(recipe_agrees(bottom, s["tops"], s["value"], [b["value"] for b in base]), "the recipe of %s misses its value" % s["word"])
    for i, b in enumerate(base):
        need(by[b["word"]]["tops"] == [bottom * (i == j) for j in range(4)], "%s is not itself" % b["name"])
    for r in ready["relations"][8]:
        need(all(sum(n * by[w]["tops"][j] for w, n in r.items()) == 0 for j in range(4)), "a relation does not hold for the recipes")
    say.append("all 64 recipes: exact in every one of the %d relations, and they meet the values" % len(ready["relations"][8]))

    need([c["weight"] for c in d["counts"]] == list(range(2, 13)), "the weights 2 to 12")
    size = {}
    for c in d["counts"]:
        w = c["weight"]
        size[w] = c["numbers"]
        need(c["sums"] == 2 ** (w - 2) and c["numbers"] == len(tilings(w)) and c["rank"] == c["sums"] - c["numbers"], "the counts of weight %d" % w)
        need(w < 5 or size[w] == size[w - 2] + size[w - 3], "the rule of the counts at weight %d" % w)
        if w in ready["ranks"]:
            need((c["relations"], c["rank"]) == ready["ranks"][w], "relations and rank at weight %d" % w)
        # a mirror pair counts once; a word that is its own mirror is fixed by its first half, and there is none of odd length
        need(c["different"] == (c["sums"] + (2 ** (w // 2 - 1) if w % 2 == 0 else 0)) // 2, "different values at weight %d" % w)
    say.append("the counts of weights 2 to 12; relations and rank computed again for weights 2 to %d (11 and 12 rest on the first program)" % max(ready["ranks"]))

    ten = d["examples10"]
    need([b["index"] for b in ten["base"]] and sorted(b["index"] for b in ten["base"]) == sorted(tilings(10)), "the seven words of weight 10")
    for s in ten["sums"] + ten["base"]:
        need(spell(s["index"]) == s["word"] and whole(s["value"]) == digits.cut(s["word"]), "weight 10, %s" % s["index"])
    for s in ten["sums"]:
        need(recipe_agrees(ten["bottom"], s["tops"], s["value"], [b["value"] for b in ten["base"]]), "weight 10, the recipe of %s" % s["index"])
    say.append("%d examples of weight 10" % len(ten["sums"]))

    bound, rows = d["bound"], d["bound"]["certificate"]
    n = bound["numbers"]
    need(n == len(rows) == 4 and bound["weight"] == 8 and all(len(r) == n and all(isinstance(x, int) for x in r) for r in rows), "the form of the certificate")
    a = [whole(x) for x in bound["values"]]
    need(all(len(x.split(".")[1]) == bound["decimals"] == long.places for x in bound["values"]), "the decimals of the bound")
    need(a == [long.cut(b["word"]) for b in base], "the long values of the bound")
    need(abs(determinant(rows)) == 1, "the certificate is no basis of the lattice")
    least = shortest_gram_schmidt([r + [sum(x * y for x, y in zip(r, a))] for r in rows])
    # a relation m would give the lattice vector (m, sum m_i a_i) with a last entry of at most sum |m_i|, so of length <= |m| sqrt(1 + n)
    exponent = len(str(math.isqrt(math.floor(least / (1 + n))))) - 1
    need(exponent == bound["coefficients_longer_than_10_to_the"] and "10^%d:" % exponent in bound["sentence"] and "not a proof" in bound["sentence"], "the size of the bound")
    say.append("the bound, from its certificate: no further relation with a coefficient vector up to 10^%d" % exponent)
    return say


def prepare(top=10):
    rel = {k: list(relations(k)) for k in range(2, top + 1)}
    return {"short": Digits(100, 10), "long": Digits(450, 8), "relations": rel,
            "ranks": {k: (len(rel[k]), rank(rel[k], all_words(k))) for k in rel}}


def damages(d):
    """each is one lie the file could tell"""
    def edit(name, f):
        x = copy.deepcopy(d)
        f(x)
        return name, x

    def last_digit(o, key):
        o[key] = o[key][:-1] + str((int(o[key][-1]) + 1) % 10)

    def swap(o, i, j, key):
        o[i][key], o[j][key] = o[j][key], o[i][key]

    s = lambda x: x["weight8"]["sums"]
    yield edit("one last decimal of one value", lambda x: last_digit(s(x)[17], "value"))
    yield edit("a base value and the same sum, both in the last decimal", lambda x: (last_digit(x["weight8"]["base"][1], "value"), last_digit(next(e for e in s(x) if e["word"] == "00100101"), "value")))
    yield edit("two values changed for one another", lambda x: swap(s(x), 3, 9, "value"))
    yield edit("one whole number of one recipe off by one", lambda x: s(x)[11]["tops"].__setitem__(2, s(x)[11]["tops"][2] + 1))
    yield edit("one fraction of one recipe", lambda x: s(x)[11]["recipe"].__setitem__(0, "1/7"))
    yield edit("two recipes changed for one another, numbers and fractions", lambda x: (swap(s(x), 5, 6, "tops"), swap(s(x), 5, 6, "recipe")))
    yield edit("the common bottom", lambda x: x["weight8"].__setitem__("bottom", 4126))
    yield edit("a mirror word", lambda x: s(x)[20].__setitem__("dual", s(x)[21]["dual"]))
    yield edit("the number of ones", lambda x: s(x)[20].__setitem__("ones", 5))
    yield edit("an index that is not the word", lambda x: s(x)[2].__setitem__("index", [2, 6]))
    yield edit("one sum missing", lambda x: s(x).pop())
    yield edit("one sum twice", lambda x: s(x).__setitem__(5, copy.deepcopy(s(x)[6])))
    yield edit("the names of two base numbers", lambda x: swap(x["weight8"]["base"], 1, 2, "name"))
    yield edit("the floor total", lambda x: last_digit(x["weight8"], "floor_total"))
    yield edit("one count of sums", lambda x: x["counts"][6].__setitem__("sums", 63))
    yield edit("one rank", lambda x: x["counts"][6].__setitem__("rank", 59))
    yield edit("the number of relations at weight 9", lambda x: x["counts"][7].__setitem__("relations", 161))
    yield edit("the number of different values at weight 8", lambda x: x["counts"][6].__setitem__("different", 35))
    yield edit("a weight missing", lambda x: x["counts"].pop(4))
    yield edit("an example of weight 10", lambda x: x["examples10"]["sums"][1]["tops"].__setitem__(0, x["examples10"]["sums"][1]["tops"][0] + 1))
    yield edit("a decimal far out in a long value", lambda x: x["bound"]["values"].__setitem__(2, x["bound"]["values"][2][:-1] + str((int(x["bound"]["values"][2][-1]) + 1) % 10)))
    yield edit("one number of the certificate", lambda x: x["bound"]["certificate"][0].__setitem__(0, x["bound"]["certificate"][0][0] + 1))
    yield edit("a certificate row doubled (no longer a basis, and longer)", lambda x: x["bound"]["certificate"].__setitem__(0, [2 * v for v in x["bound"]["certificate"][0]]))
    yield edit("the plain basis as certificate", lambda x: x["bound"].__setitem__("certificate", [[int(i == j) for j in range(4)] for i in range(4)]))
    yield edit("a larger bound than the certificate gives", lambda x: x["bound"].__setitem__("coefficients_longer_than_10_to_the", 112))
    yield edit("a sentence that says proof", lambda x: x["bound"].__setitem__("sentence", x["bound"]["sentence"].replace("evidence, not a proof", "a proof")))


if __name__ == "__main__":
    data, ready = json.loads(FILE.read_text()), prepare()
    for line in check(data, ready):
        print("ok  ", line)
    if "--self-test" in sys.argv[1:]:
        missed, n = [], 0
        for name, bad in damages(data):
            n += 1
            need(bad != data, "the damage changes nothing: " + name)
            try:
                check(bad, ready)
                missed.append(name)
                print("MISSED ", name)
            except Refused as why:
                print("refused ", name, "|", why)
        print("%d of %d damages refused" % (n - len(missed), n))
        sys.exit(1 if missed else 0)
