#!/usr/bin/env python3
"""Card on family 382, "Sixty-four sums, four numbers": a third check of tools/sixty_four_sums.json, by Fixpoint.
Shares no code with tools/sixty_four_sums_data.py and tools/check_sixty_four_sums.py.

1. Every value again, by the integral's path cut at 2/5 (the two programs of the file cut at 1/2 and at 1/3), in decimal
   arithmetic; compared with the file's strings, which are cut after their last decimal.
2. Every recipe against MY digits, in whole numbers.
3. The four numbers of the bound to all their decimals, and the bound again from the four certificate rows, in exact
   arithmetic (determinant, then Gram-Schmidt lengths as fractions).
Run: python3 -I tools/sixty_four_sums_recheck.py [another copy of the file]      about two seconds; standard library only.
Exit 0 if all of it holds, 1 if not.
"""
import json, pathlib, sys, time
from decimal import Decimal, getcontext, ROUND_FLOOR
from fractions import Fraction
from math import isqrt

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent / "sixty_four_sums.json"))
t0 = time.time()
bad = []


def need(ok, text):
    print(("ok   " if ok else "FAIL ") + text)
    if not ok:
        bad.append(text)


def blocks(word):                      # a word ending in 1 -> lengths of its runs "zeros, then a one"
    out, z = [], 0
    for c in word:
        if c == "0":
            z += 1
        else:
            out.append(z + 1); z = 0
    assert z == 0, word
    return tuple(out)


def dual(word):
    return "".join("1" if c == "0" else "0" for c in reversed(word))


class Cut:
    """zeta(word) = sum over j of  L_{1-p}(dual of the first j letters) * L_p(the other letters),  L_z(r) = sum over
    n1 > ... > nk >= 1 of z^n1 / (n1^r1 ... nk^rk). Here p = 2/5."""

    def __init__(self, digits):
        getcontext().prec = digits + 30
        self.terms = int((digits + 20) * 2.302585 / 0.5108256) + 5          # 0.6^terms < 10^-(digits+20)
        self.inv = [None] + [[Decimal(1) / (Decimal(n) ** r) for r in range(0, 11)] for n in range(1, self.terms + 1)]
        self.z = {"lo": Decimal(2) / 5, "hi": Decimal(3) / 5}
        self.memo = {}

    def L(self, which, r):
        if not r:
            return Decimal(1)
        key = (which, r)
        if key not in self.memo:
            k, z, zn = len(r), self.z[which], Decimal(1)
            T = [Decimal(0)] * k + [Decimal(1)]
            for n in range(1, self.terms + 1):
                zn *= z
                row = self.inv[n]
                for j in range(k):                 # T[j+1] still holds the sum over smaller indices only
                    t = T[j + 1] * row[r[j]]
                    T[j] += zn * t if j == 0 else t
            self.memo[key] = T[0]
        return self.memo[key]

    def zeta(self, word):
        return sum(self.L("hi", blocks(dual(word[:j]))) * self.L("lo", blocks(word[j:])) for j in range(len(word) + 1))


def cut_string(x, places):
    q = x.quantize(Decimal(1).scaleb(-places), rounding=ROUND_FLOOR)
    return format(q, "f")


# ---- 1. the values --------------------------------------------------------------------------------------------------
w8, places = d["weight8"], len(d["weight8"]["base"][0]["value"].split(".")[1])
c = Cut(places)
mine = {s["word"]: c.zeta(s["word"]) for s in w8["sums"]}
same = sum(cut_string(mine[s["word"]], places) == s["value"] for s in w8["sums"])
need(same == 64, "weight 8: %d of 64 values equal my own, all %d decimals, path cut at 2/5 (%d terms)" % (same, places, c.terms))
need(all(cut_string(mine[b["word"]], places) == b["value"] for b in w8["base"]), "the 4 base values equal my own")
x10 = d["examples10"]
p10 = len(x10["base"][0]["value"].split(".")[1])
m10 = {e["word"]: c.zeta(e["word"]) for e in x10["base"] + x10["sums"]}
same10 = sum(cut_string(m10[e["word"]], p10) == e["value"] for e in x10["base"] + x10["sums"])
need(same10 == len(x10["base"]) + len(x10["sums"]), "weight 10: %d of %d values equal my own" % (same10, len(x10["base"]) + len(x10["sums"])))

# ---- 2. the recipes against my digits ----------------------------------------------------------------------------------
def whole(x, places):
    return int(cut_string(x, places).replace(".", ""))


B = [whole(mine[b["word"]], places) for b in w8["base"]]
bottom = w8["bottom"]
held = sum(abs(bottom * whole(mine[s["word"]], places) - sum(t * b for t, b in zip(s["tops"], B))) < bottom + sum(abs(t) for t in s["tops"]) for s in w8["sums"])
need(held == 64, "weight 8: %d of 64 recipes hold against my digits (whole numbers, room only for the cut)" % held)
worst = max(abs(Fraction(sum(t * mine[b["word"]] for t, b in zip(s["tops"], w8["base"]))) / bottom - Fraction(mine[s["word"]])) for s in w8["sums"])
need(worst < Fraction(1, 10 ** (places + 15)), "weight 8: with my uncut values every recipe is right to better than 10^-%d" % (places + 15))
B10 = [whole(m10[b["word"]], p10) for b in x10["base"]]
held10 = sum(abs(x10["bottom"] * whole(m10[s["word"]], p10) - sum(t * b for t, b in zip(s["tops"], B10))) < x10["bottom"] + sum(abs(t) for t in s["tops"]) for s in x10["sums"])
need(held10 == len(x10["sums"]), "weight 10: %d of %d example recipes hold against my digits" % (held10, len(x10["sums"])))
floors = {}
for s in w8["sums"]:
    floors[s["ones"]] = floors.get(s["ones"], 0) + mine[s["word"]]
need(all(abs(v - mine["00000001"]) < Decimal(10) ** -(places + 15) for v in floors.values()) and len(floors) == 7, "the seven floors add up to my zeta(8)")
need(len({cut_string(v, places) for v in mine.values()}) == 36, "my 64 values are 36 different numbers")
print("     (values and recipes: %.1f s)" % (time.time() - t0))

# ---- 3. the bound ---------------------------------------------------------------------------------------------------------
bd = d["bound"]
P = bd["decimals"]
big = Cut(P)
long_mine = [cut_string(big.zeta(b["word"]), P) for b in w8["base"]]
need(long_mine == bd["values"], "the 4 numbers of the bound equal my own to all %d decimals (%d terms)" % (P, big.terms))
a = [int(v.replace(".", "")) for v in bd["values"]]
U = bd["certificate"]
n = len(U)


def det(m):
    m = [[Fraction(x) for x in row] for row in m]
    out = Fraction(1)
    for i in range(len(m)):
        piv = next((r for r in range(i, len(m)) if m[r][i] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != i:
            m[i], m[piv] = m[piv], m[i]; out = -out
        out *= m[i][i]
        for r in range(i + 1, len(m)):
            f = m[r][i] / m[i][i]
            m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return out


need(n == 4 and all(len(r) == 4 for r in U) and abs(det(U)) == 1, "the certificate rows are whole numbers with determinant +1 or -1, so they are another basis of the same lattice")
rows = [[Fraction(x) for x in r] + [Fraction(sum(p * q for p, q in zip(r, a)))] for r in U]
gs, least = [], None
for v in rows:                                               # Gram-Schmidt in exact fractions
    w = list(v)
    for g in gs:
        f = sum(x * y for x, y in zip(v, g)) / sum(y * y for y in g)
        w = [x - f * y for x, y in zip(w, g)]
    gs.append(w)
    sq = sum(x * x for x in w)
    least = sq if least is None or sq < least else least
floor_sq = least.numerator // least.denominator
lower = isqrt(floor_sq // (1 + n))                           # |m| >= shortest Gram-Schmidt length / sqrt(1 + n)
digits = len(str(lower)) - 1
need(lower >= 10 ** bd["coefficients_longer_than_10_to_the"], "my own Gram-Schmidt gives: a further relation needs a coefficient vector longer than 10^%d (the file says 10^%d)" % (digits, bd["coefficients_longer_than_10_to_the"]))
need(str(bd["coefficients_longer_than_10_to_the"]) in bd["sentence"] and str(P) in bd["sentence"], "the sentence names the same two numbers")
print("     (all: %.1f s)" % (time.time() - t0))
print("RESULT:", "all of it holds" if not bad else "%d FAILED" % len(bad))
sys.exit(1 if bad else 0)
