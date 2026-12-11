#!/usr/bin/env python3
# Independent exact numbers for the page crew_visuals/thorp_shuffle.html (family 238, openai/math:
# "Optimal-order mixing of the Thorp shuffle", September 26 2026). Plain Python 3, standard library only;
# every probability is an integer count over an explicit power-of-two denominator, every distance a Fraction.
#
# THE CONVENTION (the page uses the same one).
#   Positions 0..n-1, counted from the top of the deck (left on the page); n = 2^d.
#   Pair i (0 <= i < n/2) is (the card at position i, the card at position i + n/2).
#   The pair lands at the new positions 2i and 2i+1.
#   Coin bit 0 = tails: the top-half card goes first (new position 2i), its partner second (2i+1).
#   Coin bit 1 = heads: the bottom-half card goes first.
#   A deck is a tuple D with D[p] = the card (its starting position) now at position p; we start from
#   the identity deck, so the deck after t shuffles IS the permutation whose law is q_d^{*t}.
# What does and does not depend on that choice is checked below ("convention checks").
#
# Usage:  python3 tools/check_thorp_exact.py [--mutants] [--dump FILE.json]
#   exit 0 only if every real check passes (and, with --mutants, every mutant is caught).
#
# The computations ILLUSTRATE small decks (n = 2, 4, 8 for the whole deck; up to 64 for one card). They
# prove nothing asymptotic. The paper's upper bound (1600d shuffles suffice as d -> infinity) is not
# computed anywhere here; the source calls 1600 an explicit choice in the proof, not a proposed sharp constant.
import sys, json, random, operator
from fractions import Fraction
from math import factorial
from collections import defaultdict

FAILS = []

def check(ok, label):
    print(("  ok    " if ok else "  FAIL  ") + label)
    if not ok:
        FAILS.append(label)
    return ok

def dec(fr, digits=12):
    return ("%." + str(digits) + "f") % (fr.numerator / fr.denominator) if fr.denominator else "nan"

def frs(fr):
    return "%d/%d" % (fr.numerator, fr.denominator)

# ---------------------------------------------------------------- the shuffle and its variants
class Spec:
    """One shuffle rule. partner(i, n) = the bottom-half position paired with top position i.
    w_tails, w_heads = integer coin weights (fair = 1, 1). heads_bottom_first = the convention above."""
    def __init__(self, name, n, partner=None, w_tails=1, w_heads=1, heads_bottom_first=True):
        self.name, self.n, self.h = name, n, n // 2
        self.partner = partner or (lambda i, n: i + n // 2)
        self.wt, self.wh, self.hbf = w_tails, w_heads, heads_bottom_first
        self.W = w_tails + w_heads
        self.pairs = [(i, self.partner(i, n)) for i in range(self.h)]
        cover = sorted(p for pr in self.pairs for p in pr)
        assert cover == list(range(n)), "pairing is not a perfect matching of the positions: " + name

    def first_is_top(self, bit):
        return (bit == 0) if self.hbf else (bit == 1)

    def step_perms(self):
        """All coin strings with positive weight: (getter, weight, src) with src[new] = old position."""
        out = []
        for mask in range(1 << self.h):
            w, src = 1, [None] * self.n
            for i, (a, b) in enumerate(self.pairs):
                bit = (mask >> i) & 1
                w *= self.wh if bit else self.wt
                first, second = (a, b) if self.first_is_top(bit) else (b, a)
                src[2 * i], src[2 * i + 1] = first, second
            if w:
                out.append((operator.itemgetter(*src), w, tuple(src)))
        return out

    def card_moves(self):
        """moves[p] = list of (new position, weight) for the card now at position p."""
        moves = [None] * self.n
        for i, (a, b) in enumerate(self.pairs):
            for p, is_top in ((a, True), (b, False)):
                m = []
                for bit, w in ((0, self.wt), (1, self.wh)):
                    if w:
                        goes_first = (self.first_is_top(bit) == is_top)
                        m.append((2 * i if goes_first else 2 * i + 1, w))
                moves[p] = m
        return moves

def thorp(n):
    return Spec("Thorp n=%d" % n, n)

# ---------------------------------------------------------------- exact full-deck law
def evolve(spec, T, start=None, mode="right"):
    """laws[t] = dict permutation-tuple -> integer count; denominator spec.W ** (h t).
    mode 'right': D'[new] = D[src[new]] (the physical shuffle, the convention above).
    mode 'left' : D'[p] = src[D[p]]  (the step applied on the label side; product in reversed order)."""
    n = spec.n
    steps = spec.step_perms()
    law = {tuple(start) if start else tuple(range(n)): 1}
    laws = [law]
    for _ in range(T):
        new = defaultdict(int)
        if mode == "right":
            for D, c in law.items():
                for g, w, _src in steps:
                    new[g(D)] += c * w
        else:
            for D, c in law.items():
                for _g, w, src in steps:
                    new[tuple(src[x] for x in D)] += c * w
        law = dict(new)
        laws.append(law)
    return laws

def tv_from_uniform(law, den, nf):
    """Exact TV = sum over g of (mu(g) - 1/n!)^+ ; mu(g) = c/den."""
    pos = sum(c * nf - den for c in law.values() if c * nf > den)
    return Fraction(pos, den * nf)

def bound(n, t):
    return 1 - Fraction(2 ** (t * n // 2), factorial(n))

def inverse_law(law):
    out = {}
    for D, c in law.items():
        inv = [0] * len(D)
        for p, x in enumerate(D):
            inv[x] = p
        out[tuple(inv)] = c
    return out

def full_deck_report(spec, T, quiet=False):
    """Returns a dict of per-t results for a full-deck law."""
    n, h, nf = spec.n, spec.h, factorial(spec.n)
    laws = evolve(spec, T)
    rows = []
    for t, law in enumerate(laws):
        den = spec.W ** (h * t)
        tv = tv_from_uniform(law, den, nf)
        masses = set(law.values())
        rows.append(dict(t=t, law=law, den=den, tv=tv, bd=bound(n, t), support=len(law),
                         total=sum(law.values()), equal_masses=(len(masses) == 1)))
    return rows

def full_deck_checks(spec, rows, label, expect_tmix=True):
    """The real assertions on a full-deck law. Returns True if all pass (records failures)."""
    n, h, nf = spec.n, spec.h, factorial(spec.n)
    ok = True
    ok &= check(all(r["total"] == r["den"] for r in rows), label + ": every law sums to its denominator")
    ok &= check(all(r["tv"] >= r["bd"] for r in rows), label + ": TV >= 1 - 2^(tn/2)/n! at every t (the paper's bound)")
    # equality characterisation: TV == bound  <=>  support has exactly 2^(tn/2) permutations of equal mass
    # 2^(-tn/2) and 2^(tn/2) <= n!  (then TV = |A| (2^(-tn/2) - 1/n!) = 1 - 2^(tn/2)/n!)
    pre = [r for r in rows if r["support"] == 2 ** (h * r["t"]) and 2 ** (h * r["t"]) <= nf]
    ok &= check(any(r["t"] >= 1 for r in pre), label + ": the equality case is not vacuous (some t >= 1 has full support <= n!)")
    ok &= check(all(r["tv"] == r["bd"] for r in pre),
                label + ": TV == bound exactly at every t whose support has 2^(tn/2) permutations (<= n!)")
    eq_ts = [r["t"] for r in rows if r["tv"] == r["bd"]]
    ok &= check(eq_ts == [r["t"] for r in pre], label + ": TV == bound ONLY at those t (equality t = %s)" % eq_ts)
    ok &= check(all(rows[i + 1]["tv"] <= rows[i]["tv"] for i in range(len(rows) - 1)), label + ": TV non-increasing in t")
    if n >= 3:
        ok &= check(all(r["tv"] > 0 for r in rows),
                    label + ": TV > 0 at every t (masses are dyadic, 1/n! is not: never exactly uniform)")
    if expect_tmix:
        hit = [r["t"] for r in rows if r["tv"] <= Fraction(1, 4)]
        ok &= check(bool(hit), label + ": TV <= 1/4 reached within t <= %d" % rows[-1]["t"])
    return ok

def tmix(rows):
    for r in rows:
        if r["tv"] <= Fraction(1, 4):
            return r["t"]
    return None

def print_full_table(spec, rows):
    n, h = spec.n, spec.h
    print("   t  support  2^(tn/2)   TV exact (reduced)                         TV decimal       bound 1-2^(tn/2)/n!   TV==bound")
    for r in rows:
        t = r["t"]
        print("  %2d  %7d  %9d   %-42s %.12f   %+.12f    %s" % (
            t, r["support"], 2 ** (h * t), frs(r["tv"]), r["tv"].numerator / r["tv"].denominator,
            r["bd"].numerator / r["bd"].denominator, "EQUAL" if r["tv"] == r["bd"] else ""))

# ---------------------------------------------------------------- formula for the t_mix lower bound
def formula_tmix_lb(n):
    """ceil((2/n) log2(3 n!/4)) by integer comparisons only:
    it is the least integer t with 2^(t n/2) >= 3 n!/4, i.e. 2^(t n/2 + 2) >= 3 n!."""
    X = 3 * factorial(n)
    m = X.bit_length() - 2          # least m with 2^(m+2) >= X  (X is not a power of 2)
    assert 2 ** (m + 2) >= X and 2 ** (m + 1) < X
    t = -(-2 * m // n)              # least t with t n/2 >= m
    assert 2 ** (t * n // 2 + 2) >= X and (t == 0 or 2 ** ((t - 1) * n // 2 + 2) < X)
    return t

# ---------------------------------------------------------------- one card, two cards
def card_laws(spec, T):
    """laws[t][s][p] = integer count (denominator W^t) that the card starting at s is at p after t shuffles."""
    n, moves = spec.n, spec.card_moves()
    cur = [[1 if p == s else 0 for p in range(n)] for s in range(n)]
    out = [cur]
    for _ in range(T):
        nxt = [[0] * n for _ in range(n)]
        for s in range(n):
            row, nr = cur[s], nxt[s]
            for p in range(n):
                if row[p]:
                    for q, w in moves[p]:
                        nr[q] += row[p] * w
        cur = nxt
        out.append(cur)
    return out

def row_uniform(row, den, n):
    return all(c * n == den for c in row)

def card_checks(spec, label, quiet=False):
    """Every starting card is uniform at t = d and NOT uniform at t = d-1. Returns (ok, laws)."""
    n = spec.n
    d = n.bit_length() - 1
    laws = card_laws(spec, d + 1)
    W = spec.W
    first_uniform = []
    for s in range(n):
        ft = next((t for t in range(d + 2) if row_uniform(laws[t][s], W ** t, n)), None)
        first_uniform.append(ft)
    at_d = all(row_uniform(laws[d][s], W ** d, n) for s in range(n))
    not_dm1 = all(not row_uniform(laws[d - 1][s], W ** (d - 1), n) for s in range(n))
    ok1 = check(at_d, "%s: every card uniform after t = d = %d shuffles" % (label, d))
    ok2 = check(not_dm1, "%s: no card uniform after t = d-1 = %d shuffles" % (label, d - 1))
    return ok1 and ok2, laws, first_uniform

def two_card_report(n, extra):
    """Joint law of two cards (all ordered starting pairs) for the Thorp shuffle; denominator 4^t."""
    spec = thorp(n)
    d = n.bit_length() - 1
    states = [(p, q) for p in range(n) for q in range(n) if p != q]
    idx = {s: k for k, s in enumerate(states)}
    pair_of = {}
    for i, (a, b) in enumerate(spec.pairs):
        pair_of[a] = (i, True)
        pair_of[b] = (i, False)
    def moves(p, q):
        (i, it), (j, jt) = pair_of[p], pair_of[q]
        res = []
        if i == j:      # same pair: one coin, they land at 2i, 2i+1 in one of the two orders; weight 2 each
            for bit in (0, 1):
                ft = spec.first_is_top(bit)
                np_ = 2 * i if ft == it else 2 * i + 1
                nq_ = 2 * i if ft == jt else 2 * i + 1
                res.append((idx[(np_, nq_)], 2))
        else:           # different pairs: two independent coins; weight 1 each
            for b1 in (0, 1):
                for b2 in (0, 1):
                    np_ = 2 * i if spec.first_is_top(b1) == it else 2 * i + 1
                    nq_ = 2 * j if spec.first_is_top(b2) == jt else 2 * j + 1
                    res.append((idx[(np_, nq_)], 1))
        return res
    mv = [moves(p, q) for (p, q) in states]
    N = len(states)
    cur = [[1 if k == s else 0 for k in range(N)] for s in range(N)]
    out = []
    for t in range(0, d + extra + 1):
        if t >= d:
            den = 4 ** t
            exact_uniform_rows = sum(1 for row in cur if all(c * N == den for c in row))
            worst = max(Fraction(sum(abs(c * N - den) for c in row), 2 * den * N) for row in cur)
            # each card's marginal (consistency with the one-card result)
            marg_ok = True
            if t == d:
                for row in cur:
                    m1, m2 = [0] * n, [0] * n
                    for k, c in enumerate(row):
                        m1[states[k][0]] += c
                        m2[states[k][1]] += c
                    marg_ok &= all(x * n == den for x in m1) and all(x * n == den for x in m2)
            out.append(dict(t=t, uniform_rows=exact_uniform_rows, worst=worst, marg_ok=marg_ok))
        nxt = [[0] * N for _ in range(N)]
        for s in range(N):
            row, nr = cur[s], nxt[s]
            for k in range(N):
                c = row[k]
                if c:
                    for k2, w in mv[k]:
                        nr[k2] += c * w
        cur = nxt
    return N, out

# ---------------------------------------------------------------- Monte Carlo (sanity check only)
def physical_shuffle(deck, rng):
    """Written independently of Spec: cut, pair, coin, interleave."""
    h = len(deck) // 2
    top, bottom = deck[:h], deck[h:]
    out = []
    for a, b in zip(top, bottom):
        if rng.random() < 0.5:   # tails: top-half card first
            out += (a, b)
        else:                    # heads: bottom-half card first
            out += (b, a)
    return out

# ---------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    do_mut = "--mutants" in args
    dump = args[args.index("--dump") + 1] if "--dump" in args else None
    D = {}

    print("Thorp shuffle, exact check (family 238). Convention: pair i = (pos i, pos i+n/2) -> new pos 2i, 2i+1;")
    print("tails = top-half card first, heads = bottom-half card first. Deck D[p] = card at position p, start = identity.")

    # ---- 1-3: exact full-deck laws
    full = {}
    for n, T in ((2, 4), (4, 12), (8, 12)):
        spec = thorp(n)
        print("\n[1-2] n = %d (n! = %d), exact law of t shuffles, denominator 2^(t n/2) = 2^%dt" % (n, factorial(n), n // 2))
        rows = full_deck_report(spec, T)
        print_full_table(spec, rows)
        full_deck_checks(spec, rows, "n=%d" % n)
        tm = tmix(rows)
        eq_ts = [r["t"] for r in rows if r["tv"] == r["bd"]]
        print("  exact t_mix(1/4) for n = %d: %s ; TV == bound at t = %s" % (n, tm, eq_ts))
        for r in rows:
            if r["tv"] == r["bd"]:
                print("    t=%d: support has %d = 2^(%d) distinct permutations, each of mass exactly 2^-%d (all masses equal: %s);"
                      " 2^%d %s n! = %d" % (r["t"], r["support"], r["t"] * n // 2, r["t"] * n // 2, r["equal_masses"],
                                           r["t"] * n // 2, "<=" if 2 ** (r["t"] * n // 2) <= factorial(n) else ">", factorial(n)))
        firstless = next((r for r in rows if r["support"] < 2 ** (r["t"] * n // 2)), None)
        if firstless:
            print("    first t with fewer than 2^(tn/2) distinct permutations: t=%d (%d < %d); from there TV > bound strictly"
                  % (firstless["t"], firstless["support"], 2 ** (firstless["t"] * n // 2)))
        full[n] = (spec, rows)
        D["tv_n%d" % n] = [[str(r["tv"].numerator), str(r["tv"].denominator)] for r in rows]
        D["bound_n%d" % n] = [[str(r["bd"].numerator), str(r["bd"].denominator)] for r in rows]
        D["support_n%d" % n] = [r["support"] for r in rows]
        D["tmix_n%d" % n] = tm

    # ---- convention checks
    print("\n[convention] what the interleave choice does and does not change")
    for n in (4, 8):
        spec, rows = full[n]
        T = len(rows) - 1
        alt = evolve(Spec("heads-top-first", n, heads_bottom_first=False), T)
        check(all(alt[t] == rows[t]["law"] for t in range(T + 1)),
              "n=%d: heads = top-half-card-first gives the IDENTICAL law (counts equal for every permutation, t <= %d)" % (n, T))
        nf = factorial(n)
        check(all(tv_from_uniform(inverse_law(rows[t]["law"]), rows[t]["den"], nf) == rows[t]["tv"] for t in range(T + 1)),
              "n=%d: law of the inverse permutation (position of each card) has the same TV at every t <= %d" % (n, T))
        left = evolve(spec, T, mode="left")
        check(all(left[t] == rows[t]["law"] for t in range(T + 1)),
              "n=%d: steps composed in the reversed order give the IDENTICAL law (t <= %d)" % (n, T))
        rev = evolve(spec, T, start=list(range(n))[::-1])
        check(all(tv_from_uniform(rev[t], rows[t]["den"], nf) == rows[t]["tv"] for t in range(T + 1)),
              "n=%d: starting from the reversed deck gives the same TV at every t <= %d (the law is translated)" % (n, T))

    # ---- 3: formula
    print("\n[3] t_mix lower bound ceil((2/n) log2(3 n!/4)), exact integer comparisons")
    print("   d     n   formula   2d - formula   exact t_mix")
    exact_tm = {1: full[2][1], 2: full[4][1], 3: full[8][1]}
    D["formula"] = {}
    for d in range(1, 13):
        n = 2 ** d
        f = formula_tmix_lb(n)
        D["formula"][str(d)] = f
        et = tmix(exact_tm[d]) if d in exact_tm else None
        print("  %2d  %4d   %5d      %5d        %s" % (d, n, f, 2 * d - f, et if et is not None else "-"))
        if d in exact_tm:
            check(et is not None and et >= f, "d=%d: exact t_mix = %s >= formula %d" % (d, et, f))

    # ---- 4: one card
    print("\n[4] one card: exact position law of the card from every starting position, t = 0..d+1")
    D["card"] = {}
    for n in (8, 16, 32, 64):
        spec = thorp(n)
        d = n.bit_length() - 1
        ok, laws, fu = card_checks(spec, "n=%d" % n)
        conf = all(sum(1 for c in laws[d - 1][s] if c) == n // 2 for s in range(n))
        check(conf, "n=%d: at t = d-1 every card is confined to exactly n/2 positions (one bit of its start survives)" % n)
        print("    first uniform t, over all %d starting cards: %s" % (n, sorted(set(fu))))
        for t in range(d + 2):
            nu = sum(1 for s in range(n) if row_uniform(laws[t][s], 2 ** t, n))
            sup = max(sum(1 for c in laws[t][s] if c) for s in range(n))
            print("    t=%d: cards uniform %2d/%d, largest support %2d positions, denominator 2^%d" % (t, nu, n, sup, t))
        if n in (8, 16):
            D["card"][str(n)] = [[list(r) for r in laws[t]] for t in range(d + 2)]

    print("\n[4b] two cards, n = 16: joint law over the 240 ordered pairs of distinct positions, worst over all 240 starting pairs")
    N, rep = two_card_report(16, 16)
    print("   t   rows exactly uniform   worst TV from uniform (exact -> decimal)")
    for r in rep:
        print("  %2d   %3d / %d              %.12e" % (r["t"], r["uniform_rows"], N, r["worst"].numerator / r["worst"].denominator))
    check(rep[0]["marg_ok"], "n=16, t=d=4: each card's marginal in the two-card law is uniform (consistent with [4])")
    check(all(r["uniform_rows"] == 0 for r in rep),
          "n=16: the two-card law is NEVER exactly uniform for t = 4..20 (masses are multiples of 4^-t; 1/240 is not dyadic)")
    check(all(rep[i + 1]["worst"] < rep[i]["worst"] for i in range(len(rep) - 1)),
          "n=16: the worst two-card TV strictly decreases for t = 4..20 (it converges, it never arrives)")
    D["two_card_n16"] = [[r["t"], str(r["worst"].numerator), str(r["worst"].denominator)] for r in rep]

    # ---- 5: Monte Carlo
    print("\n[5] Monte Carlo sanity check (NOT evidence): n = 8, t = 3, seed 238, 200,000 decks, independent shuffle code")
    rng = random.Random(238)
    R, n, t = 200000, 8, 3
    emp = defaultdict(int)
    for _ in range(R):
        deck = list(range(n))
        for _ in range(t):
            deck = physical_shuffle(deck, rng)
        emp[tuple(deck)] += 1
    nf = factorial(n)
    r3 = full[8][1][3]
    emp_tv = sum(max(0.0, c / R - 1 / nf) for c in emp.values())
    exact_tv = r3["tv"].numerator / r3["tv"].denominator
    tv_emp_exact = 0.5 * sum(abs(emp.get(g, 0) / R - r3["law"].get(g, 0) / r3["den"]) for g in set(emp) | set(r3["law"]))
    outside = sum(c for g, c in emp.items() if g not in r3["law"])
    print("  empirical TV from uniform %.6f  vs exact %.6f  (difference %.2e)" % (emp_tv, exact_tv, abs(emp_tv - exact_tv)))
    print("  distinct decks seen %d (exact support %d); samples outside the exact support: %d" % (len(emp), r3["support"], outside))
    print("  TV(empirical, exact law) = %.4f (sampling noise alone gives about 0.057 for 4096 equal cells and 200,000 draws)" % tv_emp_exact)
    check(outside == 0 and abs(emp_tv - exact_tv) < 0.01 and tv_emp_exact < 0.08,
          "Monte Carlo agrees with the exact n=8, t=3 law to sampling accuracy")

    real_ok = not FAILS
    if dump:
        with open(dump, "w") as fh:
            json.dump(D, fh)
        print("\n(dumped exact values to %s)" % dump)

    # ---- 6: mutants
    caught_all = True
    if do_mut:
        print("\n[6] mutants: each must make a real check FAIL (failures below are expected and are not counted)")
        saved = list(FAILS)

        def caught(label, fn):
            before = len(FAILS)
            fn()
            got = len(FAILS) > before
            del FAILS[before:]
            print("  -> mutant %s: %s" % (label, "CAUGHT" if got else "NOT CAUGHT"))
            return got

        # (i) biased coin
        def m1():
            spec = Spec("biased p(heads)=0.6", 8, w_tails=2, w_heads=3)
            rows = full_deck_report(spec, 3)
            print("  (i) coin with P(heads) = 3/5 (weights 2:3, denominator 5^(4t)), n = 8, t = 0..3")
            print("      support sizes %s = 2^(4t): the support depends only on which coin strings exist, so the"
                  " support count itself does NOT move; TV >= bound still holds (the support argument covers any coin)."
                  % [r["support"] for r in rows])
            print("      TV  %s" % ["%.9f" % (r["tv"].numerator / r["tv"].denominator) for r in rows])
            print("      bnd %s" % ["%.9f" % (r["bd"].numerator / r["bd"].denominator) for r in rows])
            full_deck_checks(spec, rows, "mutant (i) n=8", expect_tmix=False)
            alt = full_deck_report(Spec("biased, heads top first", 8, w_tails=2, w_heads=3, heads_bottom_first=False), 3)
            print("      (aside, t <= 3 only) biased coin with the OTHER heads convention: TV %s"
                  % ["%.9f" % (r["tv"].numerator / r["tv"].denominator) for r in alt])
        caught_all &= caught("(i) biased coin", m1)

        # (ii) pairing mutations (each is still a perfect matching of the two halves, so still a permutation)
        def m2a():
            for n in (8, 16, 32, 64):
                sp = Spec("cyclic off-by-one", n, partner=lambda i, n: n // 2 + (i - 1) % (n // 2))
                print("  (ii-a) halves paired off by one, cyclically: top i <-> bottom n/2 + (i-1 mod n/2), n = %d" % n)
                ok, laws, fu = card_checks(sp, "mutant (ii-a) n=%d" % n)
                d = n.bit_length() - 1
                bad = [s for s in range(n) if not row_uniform(laws[d][s], 2 ** d, n)]
                print("         cards NOT uniform at t = d: %d of %d (first few starting positions %s)" % (len(bad), n, bad[:6]))
        caught_all &= caught("(ii-a) cyclic off-by-one pairing", m2a)

        def m2b():
            for n in (8, 16, 32, 64):
                def partner(i, n):
                    j = {1: 2, 2: 1}.get(i, i)
                    return n // 2 + j
                sp = Spec("exchanged partners", n, partner=partner)
                print("  (ii-b) partners of top positions 1 and 2 exchanged (top 1 <-> bottom n/2+2, top 2 <-> bottom n/2+1),"
                      " n = %d" % n)
                card_checks(sp, "mutant (ii-b) n=%d" % n)
        caught_all &= caught("(ii-b) exchanged partners", m2b)

        # (iii) no coin
        def m3():
            spec = Spec("no coin (perfect shuffle)", 8, w_tails=1, w_heads=0)
            rows = full_deck_report(spec, 12)
            print("  (iii) deterministic perfect shuffle (always tails), n = 8: TV = %s for t = 0..12 (each = 1 - 1/8!: %s)"
                  % (sorted(set(dec(r["tv"], 9) for r in rows)), all(r["tv"] == 1 - Fraction(1, factorial(8)) for r in rows)))
            full_deck_checks(spec, rows, "mutant (iii) n=8")
            for n in (8, 16):
                card_checks(Spec("no coin", n, w_tails=1, w_heads=0), "mutant (iii) n=%d" % n)
        caught_all &= caught("(iii) no coin", m3)
        FAILS[:] = saved

    print("\nSUMMARY: real checks %s%s" % ("ALL PASS" if real_ok else "FAILED: %s" % FAILS,
          ("; mutants " + ("ALL CAUGHT" if caught_all else "NOT ALL CAUGHT")) if do_mut else ""))
    sys.exit(0 if (real_ok and caught_all) else 1)

if __name__ == "__main__":
    main()
