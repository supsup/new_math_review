#!/usr/bin/env python3
"""check_last_light.py [--plant NAME | --control] [--page PAGE.html] [--fill PAGE.html] [--expect OUT.json]

The separate program behind last_light_on_the_pier.html.

THE RULE: n lamps v_0 ... v_(n-1) anywhere in space. One step moves every lamp, all at once, halfway to the next one:
    v_j  <-  (v_j + v_(j+1)) / 2        (indices around the loop)

THE CLAIM that is tested here. Write the start as a sum of waves around the loop,
    v_j = c_0 + sum over k of c_k w^(jk),   w = exp(2 pi i / n),   c_k = (1/n) sum_j v_j w^(-jk)   (a complex vector).
One step multiplies wave k by (1 + w^k)/2 = cos(pi k/n) exp(i pi k/n). So after t steps
    v_j(t) = c_0 + cos(pi k/n)^t * ( A_k cos(th) + B_k sin(th) ) summed over the wave pairs k,
    th = 2 pi k (j + t/2) / n,   A_k = (2/n) sum_j v_j cos(2 pi k j/n),   B_k = (2/n) sum_j v_j sin(2 pi k j/n),
and wave 1 shrinks slowest: seen from the middle and magnified by 1/cos(pi/n)^t, the lamps sit on the FLAT ellipse
A cos(th) + B sin(th), half a place further around it at every step, whatever knot they started as.

HOW IT IS TESTED. The lamps are moved by the rule itself, in exact fractions (no rounding at all). The prediction is
computed apart from that, from the start alone, in floating point. The two must agree up to the size of the waves that
the prediction leaves out, which is known in advance: sum over the other k of |cos(pi k/n)|^t * |c_k|. That is a
bound that a wrong formula breaks. Three wrong formulas are kept on purpose (--plant, --control) to show that it does.

Standard library only. No network. Writes nothing unless --expect (a file of the three fixed starts and their numbers)
or --fill (the same, into the page's own block, which the page tests itself against) is given."""
import cmath, html, json, math, random, re, sys
from fractions import Fraction as F

PLANTS = ("whole-place", "wrong-shrink", "wrong-sign")


def step(v):
    """The rule itself, on exact fractions: every lamp halfway to the next one, all at once."""
    n = len(v)
    return [tuple((v[j][d] + v[(j + 1) % n][d]) / 2 for d in range(3)) for j in range(n)]


def centre(v):
    n = len(v)
    return tuple(sum(p[d] for p in v) / n for d in range(3))


def waves(v):
    """c_k for k = 0 .. n-1, each a list of three complex numbers (floating point, from the start alone)."""
    n = len(v)
    return [[sum(complex(float(v[j][d])) * cmath.exp(-2j * cmath.pi * j * k / n) for j in range(n)) / n for d in range(3)] for k in range(n)]


def size(c):
    return math.sqrt(sum(abs(x) ** 2 for x in c))


def predict(v0, k, j, t, plant=None):
    """Where wave pair k alone puts lamp j after t steps: c_0 + cos(pi k/n)^t (A cos th + B sin th)."""
    n = len(v0)
    c0 = [sum(float(p[d]) for p in v0) / n for d in range(3)]
    A = [2.0 / n * sum(float(v0[i][d]) * math.cos(2 * math.pi * k * i / n) for i in range(n)) for d in range(3)]
    B = [2.0 / n * sum(float(v0[i][d]) * math.sin(2 * math.pi * k * i / n) for i in range(n)) for d in range(3)]
    shrink = math.cos(math.pi * k / n)
    th = 2 * math.pi * k * (j + t / 2.0) / n
    if plant == "whole-place": th = 2 * math.pi * k * (j + t) / n          # a whole place a step, not half a place
    if plant == "wrong-shrink": shrink = math.cos(2 * math.pi * k / n)      # the shrink of the next wave
    if plant == "wrong-sign": B = [-x for x in B]                          # the ellipse run the other way round
    return [c0[d] + shrink ** t * (A[d] * math.cos(th) + B[d] * math.sin(th)) for d in range(3)]


def left_out(c, k, t):
    """The size of everything the prediction for wave k leaves out, after t steps: known before a lamp has moved."""
    n = len(c)
    return sum(abs(math.cos(math.pi * m / n)) ** t * size(c[m]) for m in range(1, n) if m not in (k, n - k))


def ragged(rng, n):
    return [tuple(F(rng.randint(-40, 40), rng.randint(1, 9)) for _ in range(3)) for _ in range(n)]


def no_first_wave_6(rng):
    """Six lamps, exact fractions, with NO first wave and not a triangle walked twice."""
    out = [[None] * 3 for _ in range(6)]
    for d in range(3):
        a = [F(rng.randint(-40, 40), rng.randint(1, 9)) for _ in range(4)]
        s = a[1] + a[2]
        q = a[0] + a[1] / 2 - a[2] / 2 - a[3]
        col = a + [(s + 2 * q) / 2, (s - 2 * q) / 2]
        for j in range(6): out[j][d] = col[j]
    return [tuple(p) for p in out]


def run(plant=None, quiet=False):
    rows = []; FACTS.clear()

    def row(name, ok, text):
        rows.append(ok)
        if not quiet: print("%-4s %-4s %s" % (name, "ok" if ok else "FAIL", text))

    rng = random.Random(20261228)

    # ---- exact rows: fractions only, equality asked, no tolerance -----------------------------------------------
    ok = True; cases = 0
    for n in range(3, 25):
        v = ragged(rng, n); c = centre(v)
        for _ in range(12):
            v = step(v); cases += 1
            ok = ok and centre(v) == c
    row("E1", ok, "the middle of the lamps never moves: %d steps over n = 3..24, exact" % cases)
    FACTS["E1 steps"] = cases

    ok = True
    for _ in range(40):
        v = ragged(rng, 3); c = centre(v); w = step(v)
        ok = ok and all(tuple(w[j][d] - c[d] for d in range(3)) == tuple(-(v[(j + 2) % 3][d] - c[d]) / 2 for d in range(3)) for j in range(3))
    row("E2", ok, "three lamps: one step is the same triangle at half size, turned over through the middle (40 triangles, exact)")

    ok = True; skew = 0
    for _ in range(40):
        v = ragged(rng, 4); c = centre(v)
        e = [tuple(v[i][d] - v[0][d] for d in range(3)) for i in (1, 2, 3)]
        volume = (e[0][0] * (e[1][1] * e[2][2] - e[1][2] * e[2][1]) - e[0][1] * (e[1][0] * e[2][2] - e[1][2] * e[2][0]) + e[0][2] * (e[1][0] * e[2][1] - e[1][1] * e[2][0]))
        if volume != 0: skew += 1                                                                     # the four lamps span a solid: not in one plane
        w = step(v)
        ok = ok and tuple(w[0][d] - w[1][d] + w[2][d] - w[3][d] for d in range(3)) == (0, 0, 0)       # a parallelogram, so in one plane
        w2 = step(step(w))
        ok = ok and all(tuple(w2[j][d] - c[d] for d in range(3)) == tuple((w[(j + 1) % 4][d] - c[d]) / 2 for d in range(3)) for j in range(4))
    row("E3", ok and skew == 40, "four lamps not in one plane are a flat parallelogram after ONE step (Varignon), and two steps later the same one at half size, one place on (40 starts; %d of them span a solid before the step; exact)" % skew)
    FACTS["E3 solid"] = skew

    ok = True; cases = 0
    for n in range(4, 25, 2):
        v = ragged(rng, n); z = tuple(F(rng.randint(1, 30), rng.randint(1, 7)) for _ in range(3))
        zig = [tuple(v[j][d] + (1 if j % 2 == 0 else -1) * z[d] for d in range(3)) for j in range(n)]
        ok = ok and step(zig) == step(v); cases += 1                                                    # the zigzag is gone after one step
        c = tuple(F(rng.randint(-9, 9)) for _ in range(3))
        only = [tuple(c[d] + (1 if j % 2 == 0 else -1) * z[d] for d in range(3)) for j in range(n)]
        ok = ok and step(only) == [c] * n
    row("E4", ok, "even n: a zigzag laid over any start is gone after one step, and a pure zigzag puts every lamp in the middle at once (%d sizes, exact)" % cases)
    FACTS["E4 sizes"] = cases

    # ---- the prediction against the rule, for every wave, with the bound known in advance --------------------------
    worst = 0.0; cases = 0; broke = []
    for n in range(3, 25):
        for trial in range(3):
            v0 = ragged(rng, n); c = waves(v0); scale = max(1.0, max(size(x) for x in c))
            v = v0
            for t in range(0, 61):
                if t in (0, 1, 2, 3, 5, 8, 13, 21, 34, 60):
                    for k in range(1, (n - 1) // 2 + 1):
                        allowed = left_out(c, k, t) + 1e-9 * scale
                        for j in range(n):
                            p = predict(v0, k, j, t, plant)
                            off = math.sqrt(sum((float(v[j][d]) - p[d]) ** 2 for d in range(3)))
                            cases += 1
                            if off > allowed: broke.append((n, k, t, j, off, allowed))
                            elif allowed > 0: worst = max(worst, off / allowed)
                v = step(v)
    row("P1", not broke, "every wave k of every start: the lamps moved by the rule (exact fractions) lie where the formula says, up to the waves it leaves out: %d comparisons, n = 3..24, t up to 60%s" % (cases, "" if not broke else "; BROKEN %d times, first at n=%d k=%d t=%d lamp %d: off %.3g, allowed %.3g" % ((len(broke),) + broke[0])))
    FACTS["P1 comparisons"] = cases

    # ---- flat: what is left of everything but wave 1, after magnifying ------------------------------------------
    # The largest distance of the magnified lamps from the plane of A and B. It does NOT fall by one fixed factor at
    # every step (Marlow's finding, row P2b): the lamps sample the second wave at other angles on odd steps than on
    # even ones. Between two steps of the SAME parity the lamps sit at the same angles, one place on, and there the
    # fall APPROACHES cos(2 pi/n)/cos(pi/n) a step, as long as the second wave has a part off the plane. It is a
    # late-time rate, not an exact one (Lattice's example: eight lamps, z = cos(pi j/2) + cos(3 pi j/4); magnified,
    # the largest height at every even t is q2^t + q3^t with qk = cos(pi k/8)/cos(pi/8), so the two-step factor is
    # below q2^2 on every even-to-even pair and tends to it; a third wave that lies in the plane changes nothing). What is measured here is that rate at late steps. The first step t1 is
    # late enough that the third wave's factor raised to t1 is at most a millionth of the second's (the multipliers
    # are compared, not the amplitudes of a start); the last step t2 early enough that the
    # distance is still a billion times the rounding of this comparison.
    ok = True; lines = []; precision = 0.0
    for n in range(5, 25):
        v0 = ragged(rng, n); c = waves(v0); c0 = centre(v0)
        A = [2 * c[1][d].real for d in range(3)]; B = [-2 * c[1][d].imag for d in range(3)]
        nx = [A[1] * B[2] - A[2] * B[1], A[2] * B[0] - A[0] * B[2], A[0] * B[1] - A[1] * B[0]]; nn = math.sqrt(sum(x * x for x in nx))
        want = math.cos(2 * math.pi / n) / math.cos(math.pi / n)
        third = abs(math.cos(3 * math.pi / n)) / math.cos(2 * math.pi / n) if n >= 7 else 0.0
        t1 = 2
        while third ** t1 > 1e-6: t1 += 2
        t2 = t1 + 2
        while want ** (t2 + 2) >= 1e-9 and t2 - t1 < 400: t2 += 2
        v = v0; dist = {}
        for t in range(0, t2 + 1):
            if t in (t1, t2):
                mag = math.cos(math.pi / n) ** t
                dist[t] = max(abs(sum((float(v[j][d] - c0[d]) / mag) * nx[d] for d in range(3))) / nn for j in range(n))
                ok = ok and dist[t] <= left_out(c, 1, t) / mag + 1e-9
            v = step(v)
        rate = (dist[t2] / dist[t1]) ** (1.0 / (t2 - t1))
        precision = max(precision, abs(rate / want - 1))
        lines.append("%d: steps %d to %d" % (n, t1, t2))
    ok = ok and precision < 1e-5
    row("P2", ok, "at late steps of the same parity the largest distance of the magnified lamps from the plane of A and B falls by cos(2pi/n)/cos(pi/n) a step, to the tolerance stated (a rate that is approached, not an exact one), and lies under the bound: every n from 5 to 24, one tangle each; largest difference between the measured and the stated rate %.1e of the rate (accepted: up to 1e-05); n and the two steps: %s" % (precision, "; ".join(lines)))
    FACTS["P2 precision"] = precision

    # Marlow's example that the fall is not step for step: 8 lamps, a first wave in the plane z = 0, and the second
    # wave straight up, z = cos(pi j/2). Magnified, the largest height is rate^t on even steps and rate^t/sqrt(2) on odd ones.
    v0 = [tuple(F(x) for x in (math.cos(2 * math.pi * j / 8), math.sin(2 * math.pi * j / 8), (1, 0, -1, 0)[j % 4])) for j in range(8)]
    want = math.cos(2 * math.pi / 8) / math.cos(math.pi / 8); v = v0; worst = 0.0
    for t in range(0, 13):
        h = max(abs(float(p[2])) for p in v) / math.cos(math.pi / 8) ** t
        worst = max(worst, abs(h / want ** t - (1.0 if t % 2 == 0 else math.sqrt(0.5))))
        v = step(v)
    row("P2b", worst < 1e-9, "the fall is NOT step for step (Marlow's example, 8 lamps, the second wave straight up): the largest height over rate^t is 1 on even steps and 1/sqrt(2) on odd steps, steps 0 to 12, largest difference %.1e" % worst)
    FACTS["P2b worst"] = worst

    # ---- no first wave: the second wave is the last light, wound twice ---------------------------------------------
    ok = True; cases = 0
    for trial in range(6):
        v0 = no_first_wave_6(rng); c = waves(v0); scale = max(1.0, max(size(x) for x in c))
        ok = ok and size(c[1]) < 1e-12 * scale and size(c[2]) > 1e-6          # really no first wave, really a second one
        tri = all(v0[j] == v0[j + 3] for j in range(3))                       # and not just a triangle walked twice
        ok = ok and not tri
        v = v0
        for t in range(0, 31):
            for j in range(6):
                p = predict(v0, 2, j, t, plant)
                off = math.sqrt(sum((float(v[j][d]) - p[d]) ** 2 for d in range(3)))
                cases += 1
                ok = ok and off <= left_out(c, 2, t) + 1e-9 * scale
            v = step(v)
    for m in (4, 5, 7):                                                       # a loop of m lamps walked twice: n = 2m
        w0 = ragged(rng, m); v0 = w0 + w0; c = waves(v0); scale = max(1.0, max(size(x) for x in c))
        ok = ok and size(c[1]) < 1e-12 * scale
        v = v0
        for t in range(0, 31):
            for j in range(2 * m):
                p = predict(v0, 2, j, t, plant)
                cases += 1
                ok = ok and math.sqrt(sum((float(v[j][d]) - p[d]) ** 2 for d in range(3))) <= left_out(c, 2, t) + 1e-9 * scale
            v = step(v)
    row("P3", ok, "starts with no first wave (six lamps that are not a triangle walked twice; loops walked twice): the second wave is what stays, shrinking by cos(2pi/n) a step and wound twice (%d comparisons)" % cases)

    # ---- stepping the waves (what the page does) is stepping the lamps (the rule) ----------------------------------
    worst = 0.0
    for n in (3, 4, 6, 9, 16, 24):
        v0 = ragged(rng, n); c = waves(v0); v = v0
        for t in range(0, 51):
            for j in range(n):
                q = [sum((c[k][d] * (math.cos(math.pi * k / n) * cmath.exp(1j * math.pi * k / n)) ** t * cmath.exp(2j * cmath.pi * j * k / n)) for k in range(n)).real for d in range(3)]
                worst = max(worst, math.sqrt(sum((float(v[j][d]) - q[d]) ** 2 for d in range(3))))
            v = step(v)
    row("P4", worst < 1e-9, "moving the waves by their factors (the mathematics the page uses; the page's own script is tested in the page) gives the lamps the rule gives: largest distance %.2g over 50 steps, n = 3, 4, 6, 9, 16, 24" % worst)
    FACTS["P4 worst"] = worst
    return rows


FACTS = {}       # what the last run measured, by row: the numbers that the page's table states (row X2 compares them)
WORDS = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15}


def plain(cell):
    """The text of a piece of the page as a reader sees it: powers written with ^, no tags, no entities."""
    t = re.sub(r"<sup>(.*?)</sup>", r"^\1", cell, flags=re.S); t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\u2212", "-").replace("\u00d7", "x")
    return re.sub(r"\s+", " ", t)


def table_cells(text):
    cells = {name: plain(rest) for name, rest in re.findall(r"<tr><td>([EPX]\d[a-z]?)</td>(.*?)</tr>", text, re.S)}
    m = re.search(r"agree to (\w+) decimal places over (\d+) steps", plain(text))
    cells["prose"] = m.group(0) if m else ""
    return cells


def table_faults(cells, facts):
    """Row X2. THESE numbers of the page are held to what this run measured, and no others: the counts of rows E1, E3, E4
    and P1, the largest differences of rows P2, P2b and P4, the 50 steps of row P4, and the decimal places and the
    steps of the sentence above the table. (It said "every number" until Lattice showed that 41 triangles in row E2,
    13 steps in row P2b or 99 steps in that sentence would have passed.) A COUNT must be equal.
    A stated LARGEST DIFFERENCE is an upper bound: it must not lie below the measured one (the table said 'at most 1
    part in 10^8' where the program measured 1.006: found on 29 December 2026 by reading the two side by side), and it
    must not lie more than `slack` times above it (a bound that says nothing is no statement either)."""
    bad = []

    def count(name, pattern, want):
        m = re.search(pattern, cells.get(name, "")); got = int(m.group(1).replace(",", "")) if m else None
        if got != want: bad.append("%s: the page has %s where the program has %s" % (name, got, want))

    def bound(name, pattern, measured, slack):
        m = re.search(pattern, cells.get(name, ""))
        if not m: bad.append("%s: the page has no number of the form %s" % (name, pattern)); return
        said = float(m.group(1)) * 10.0 ** (-int(m.group(2)))
        if said < measured: bad.append("%s: the page says at most %.3g and the program measured %.6g" % (name, said, measured))
        elif said > slack * measured: bad.append("%s: the page says %.3g, more than %g times what the program measured (%.6g)" % (name, said, slack, measured))

    count("E1", r"([\d,]+) steps", facts["E1 steps"])
    count("E3", r"([\d,]+) starts", facts["E3 solid"])
    count("E4", r"([\d,]+) sizes", facts["E4 sizes"])
    count("P1", r"([\d,]+) comparisons", facts["P1 comparisons"])
    bound("P2", r"by at most ([\d.]+) parts? in 10\^(\d+)", facts["P2 precision"], 2)
    bound("P2b", r"to ([\d.]+) parts? in 10\^(\d+)", facts["P2b worst"], 100)
    bound("P4", r"([\d.]+) x 10\^-(\d+)", facts["P4 worst"], 2)
    count("P4", r"([\d,]+) steps each", 50)
    m = re.search(r"agree to (\w+) decimal places over (\d+) steps", cells.get("prose", ""))
    places = WORDS.get(m.group(1)) if m else None
    if places is None: bad.append("prose: the sentence on how far moving the waves and moving the lamps agree is not there, or its number is not a word this program knows")
    elif not (10.0 ** -places >= facts["P4 worst"] > 10.0 ** -(places + 1)): bad.append("prose: 'agree to %s decimal places' does not fit the measured %.3g" % (m.group(1), facts["P4 worst"]))
    if m and int(m.group(2)) != 50: bad.append("prose: the sentence says %s steps where row P4 ran 50" % m.group(2))
    return bad


def expect():
    """Three fixed starts and what the page must say about each, for the page's own self-test and for a second rig."""
    rng = random.Random(1228)
    out = []
    for name, v0 in (("ragged-7", ragged(rng, 7)), ("ragged-12", ragged(rng, 12)), ("no-first-wave-6", no_first_wave_6(rng))):
        n = len(v0); c = waves(v0); scale = max(1.0, max(size(x) for x in c))
        k = next(m for m in range(1, n) if size(c[m]) > 1e-12 * scale)
        A = [2 * c[k][d].real for d in range(3)]; B = [-2 * c[k][d].imag for d in range(3)]
        aa = sum(x * x for x in A); bb = sum(x * x for x in B); ab = sum(x * y for x, y in zip(A, B))
        root = math.sqrt((aa - bb) ** 2 + 4 * ab * ab)
        v = v0
        for _ in range(10): v = step(v)
        mag = math.cos(math.pi * k / n) ** 10; c0 = centre(v0)
        out.append({"name": name, "n": n, "lamps": [[float(x) for x in p] for p in v0], "wave": k,
                    "middle": [float(x) for x in c0], "A": A, "B": B,
                    "longHalfAxis": math.sqrt((aa + bb + root) / 2), "shortHalfAxis": math.sqrt(max(0.0, (aa + bb - root) / 2)),
                    "shrinkPerStep": math.cos(math.pi * k / n),
                    "after10Magnified": [[(float(p[d]) - float(c0[d])) / mag for d in range(3)] for p in v]})
    return out


def rounded(x):
    """Nine places for what is compared. The lamps of a start are NOT rounded: rounding a start that has no first wave
    gives it one (a ten-billionth of a wave, which ten steps magnify 243 times; found when the page first tested itself)."""
    if isinstance(x, float): return round(x, 9) + 0.0
    if isinstance(x, list): return [rounded(y) for y in x]
    if isinstance(x, dict): return {k: (v if k == "lamps" else rounded(v)) for k, v in x.items()}
    return x


def main(argv):
    if "--control" in argv:
        caught = 0
        for name in PLANTS:
            rows = run(plant=name, quiet=True)
            bad = rows.count(False)
            print("planted %-13s %s (%d of %d rows fail)" % (name + ":", "CAUGHT" if bad else "NOT CAUGHT", bad, len(rows)))
            caught += 1 if bad else 0
        print("CONTROL: %d wrong formulas planted, %d caught" % (len(PLANTS), caught))
        return 0 if caught == len(PLANTS) else 1
    plant = None
    if "--plant" in argv:
        plant = argv[argv.index("--plant") + 1]
        if plant not in PLANTS: print("the planted formulas are: " + ", ".join(PLANTS)); return 2
        print("PLANTED ON PURPOSE: " + plant + " (this run must fail)")
    rows = run(plant)
    e = rounded(expect())
    if "--expect" in argv:
        json.dump(e, open(argv[argv.index("--expect") + 1], "w"), indent=1)
        print("the three starts and their numbers are written to " + argv[argv.index("--expect") + 1])
    if "--fill" in argv:                                    # write the three starts into the page's own block
        path = argv[argv.index("--fill") + 1]; text = open(path, encoding="utf-8").read()
        block = re.compile(r'(<script type="application/json" id="expect">)(.*?)(</script>)', re.S)
        if len(block.findall(text)) != 1: print("the page has no block for the three starts, or more than one"); return 2
        open(path, "w", encoding="utf-8").write(block.sub(lambda m: m.group(1) + json.dumps(e, separators=(",", ":")) + m.group(3), text))
        print("the three starts and their numbers are written into " + path)
    if "--page" in argv:
        text = open(argv[argv.index("--page") + 1], encoding="utf-8").read()
        m = re.search(r'<script type="application/json" id="expect">(.*?)</script>', text, re.S)
        same = bool(m) and rounded(json.loads(m.group(1))) == e
        rows.append(same)
        print("%-4s %-4s %s" % ("X1", "ok" if same else "FAIL", "the three starts and their numbers inside the page are the ones this program computes"))
        cells = table_cells(text); faults = table_faults(cells, FACTS)
        rows.append(not faults)
        print("%-4s %-4s %s" % ("X2", "ok" if not faults else "FAIL", "the page's counts of rows E1, E3, E4 and P1, its largest differences of rows P2, P2b and P4, the 50 steps of row P4 and the places and steps of the sentence above the table are the ones this run measured (a count is equal; a stated largest difference is not below the measured one and close to it); the table's other numbers are not compared" + ("" if not faults else ": " + "; ".join(faults))))
        # the comparison is itself tried: a count changed by one and a bound cut in half must both be found
        one = dict(cells); one["P1"] = re.sub(r"[\d,]+ comparisons", "%d comparisons" % (FACTS["P1 comparisons"] + 1), one.get("P1", ""))
        two = dict(cells); two["P4"] = re.sub(r"([\d.]+) x 10\^-(\d+)", lambda m: "%.2g x 10^-%s" % (float(m.group(1)) / 2, m.group(2)), two.get("P4", ""))
        found = (1 if table_faults(one, FACTS) else 0) + (1 if table_faults(two, FACTS) else 0)
        rows.append(found == 2)
        print("%-4s %-4s %s" % ("X2c", "ok" if found == 2 else "FAIL", "the comparison of the table finds a count changed by one and a bound cut in half (%d of 2 found)" % found))
    print("LAST LIGHT: %d rows, %d failed" % (len(rows), rows.count(False)))
    return 1 if False in rows else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
