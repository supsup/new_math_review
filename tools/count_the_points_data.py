#!/usr/bin/env python3
"""Data and figures for count_the_points.html (Confluence; family 386 of openai/math).

Usage:  python3 -I tools/count_the_points_data.py FOLDER [--print]

FOLDER holds the tables ap-<curve>.txt ("p a_p" for every prime up to 1,000,000). A table that is missing is rebuilt there by
compiling and running tools/count_points.c (about 80 seconds a curve). From the tables this script computes everything the page
shows and writes three things: the page (tools/count_the_points.template.html with every number, figure and the script's data
filled in), the picture art/count_the_points_rings.svg, and the tables cut at 100,000 in tools/count_the_points_data/.
It also reads the zeros of L(E,s) written by tools/count_the_points_zeros.py (tools/count_the_points_data/zeros-<curve>.txt and
zeros.json; it never computes zeros itself) and draws the remainder rebuilt from them. With
--print it only prints the numbers. Every number on the page sits in an element with a data-n name; the separate checker,
tools/check_count_the_points.py, works each of them out again with its own code and does not import this file.

With A(p^j) the sum of the j-th powers of the two Frobenius roots at a good prime and a_p^j at a bad one, the page's sum is
    S(T) = - sum over p^j < e^T of A(p^j) log p / p^j (T - j log p),
the paper's corollary "A weighted count over finite fields" says S(T) = (rank/2) T^2 + c T + O(1), c = log(2 pi/sqrt N) + gamma,
and R(T) = S(T) - (rank/2) T^2 - c T. If the Riemann hypothesis holds for L(E,s), the classical explicit formula gives
Z(T) = R(T) + pi^2/6 - Li2(e^-T) = sum over zeros 1 + i g, g > 0, of (4/g^2) sin^2(g T/2) >= 0, and for the order of vanishing m
at s = 1:  m <= 2 (S(T) - c T + pi^2/6 - Li2(e^-T)) / T^2.
Standard library only."""
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import count_the_points_art as art  # noqa: E402

REBUILT = 1400                             # values of T on which the rebuilt and the measured remainder are compared

ROOT = Path(__file__).resolve().parents[1]
SMALL = ROOT / "tools" / "count_the_points_data"
X, CUT, PANEL = 10 ** 6, 10 ** 5, 499
GAMMA = 0.5772156649015329
GRID = 2000                                # values of T for the bands and the fit
CURVES = [                                 # label, (a1, a2, a3, a4, a6), conductor, rank as tabulated
    ("11a1", (0, -1, 1, -10, -20), 11, 0),
    ("37a1", (0, 0, 1, -1, 0), 37, 1),
    ("389a1", (0, 1, 1, -2, 0), 389, 2),
    ("5077a1", (0, 0, 1, -7, 6), 5077, 3),
    ("234446a1", (1, -1, 0, -79, 289), 234446, 4),
]


# ---------- tables ----------
def rebuild(path, coeffs):
    with tempfile.TemporaryDirectory() as d:
        exe = str(Path(d) / "count_points")
        subprocess.run(["cc", "-O2", "-o", exe, str(ROOT / "tools" / "count_points.c")], check=True)
        print(f"counting {path.name} up to {X:,} (about 80 seconds)", file=sys.stderr)
        text = subprocess.run([exe, *map(str, coeffs), str(X)], check=True, capture_output=True, text=True).stdout
    path.write_text(text)


def load(folder, name, coeffs):
    path = Path(folder) / f"ap-{name}.txt"
    if not path.exists():
        rebuild(path, coeffs)
    table = [tuple(map(int, line.split())) for line in path.read_text().splitlines()]
    if table[-1][0] != 999983:
        sys.exit(f"REFUSING: {path} does not end at 999983, the last prime below a million")
    return path, table


# ---------- the sum ----------
def terms(table, N, limit):
    """(log p^j, A(p^j) log p / p^j) for every prime power p^j < limit, in increasing order."""
    out = []
    for p, a in table:
        if p >= limit:
            break
        lp, bad = math.log(p), N % p == 0
        before, now, j, q = 2, a, 1, p
        while q < limit:
            out.append((j * lp, now * lp / q))
            before, now = now, (now * a if bad else a * now - p * before)
            j, q = j + 1, q * p
    out.sort()
    return out


def sums(tm, Ts):
    """S(T) at the increasing values Ts."""
    out, i, w, wl = [], 0, 0.0, 0.0
    for T in Ts:
        while i < len(tm) and tm[i][0] < T:
            w += tm[i][1]
            wl += tm[i][1] * tm[i][0]
            i += 1
        out.append(wl - T * w)
    return out


def li2(x):
    s, t = 0.0, x
    for k in range(1, 5000):
        s += t / (k * k)
        t *= x
        if t < 1e-18:
            break
    return s


def slope(xs, ys):
    n, mx, my = len(xs), math.fsum(xs) / len(xs), math.fsum(ys) / len(ys)
    return math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.fsum((x - mx) ** 2 for x in xs)


def compute(folder):
    Tmax = math.log(X)
    curves = []
    for name, co, N, r in CURVES:
        path, table = load(folder, name, co)
        tm = terms(table, N, X)
        c = math.log(2 * math.pi / math.sqrt(N)) + GAMMA
        Ts = [Tmax * k / GRID for k in range(1, GRID + 1)]
        S = sums(tm, Ts)
        R = [s - r * T * T / 2 - c * T for s, T in zip(S, Ts)]
        Z = [x + math.pi ** 2 / 6 - li2(math.exp(-T)) for x, T in zip(R, Ts)]
        up = [i for i, T in enumerate(Ts) if T >= Tmax / 2]
        top = math.pi ** 2 / 6 - li2(math.exp(-Tmax))
        curves.append({
            "name": name, "co": co, "N": N, "r": r, "c": c, "tm": tm, "table": table, "path": path,
            "S_end": S[-1], "R_end": R[-1], "Zmin": min(Z), "Rmin": min(R), "Rmax": max(R),
            "read": 2 * (S[-1] - c * Tmax) / Tmax ** 2,
            "fit": slope([Ts[i] for i in up], [S[i] - r * Ts[i] ** 2 / 2 for i in up]),
            "zeros": math.fsum(R[i] for i in up) / len(up) + math.pi ** 2 / 6,     # the measured 2 * sum 1/g^2
            "bound": 2 * (S[-1] - c * Tmax + top) / Tmax ** 2,
            "span": max(R[i] for i in up) - min(R[i] for i in up),
        })
        if min(Z) <= 0:
            sys.exit(f"REFUSING: the floor is crossed for {name}")
    info = json.loads((SMALL / "zeros.json").read_text())
    for k in curves:
        z = info[k["name"]]
        if z["N"] != k["N"] or z["rank"] != k["r"]:
            sys.exit(f"REFUSING: zeros.json does not describe {k['name']}")
        k["zs"] = [float(v) for v in (SMALL / f"zeros-{k['name']}.txt").read_text().splitlines() if not v.startswith("#")]
        if len(k["zs"]) != z["zeros"]:
            sys.exit(f"REFUSING: zeros-{k['name']}.txt does not hold the {z['zeros']} zeros of zeros.json")
        k["info"], k["second"] = z, float(z["two_sum_inv_g2"])
        k["tail"] = k["second"] - math.fsum(2 / (g * g) for g in k["zs"])
        k["ceil"] = -math.pi ** 2 / 6 + 2 * k["second"]
        Ts = [Tmax * j / REBUILT for j in range(1, REBUILT + 1)]
        S = sums(k["tm"], Ts)
        k["diff"] = max(abs(s - k["r"] * T * T / 2 - k["c"] * T - rebuilt(k, T)) for s, T in zip(S, Ts) if T >= 1)
    return curves


def rebuilt(k, T):
    """The remainder from the zeros below 100, plus the mean of the others: sum (2/g^2)(1 - cos gT) + rest - pi^2/6 + Li2(e^-T)."""
    return math.fsum((2 / (g * g)) * (1 - math.cos(g * T)) for g in k["zs"]) + k["tail"] - math.pi ** 2 / 6 + li2(math.exp(-T))


# ---------- numbers on the page ----------
def fmt(v, digits):
    return f"{v:,.{digits}f}".replace("-", "\u2212")


def numbers(curves, rings):
    Tmax, last = math.log(X), curves[-1]
    n = {
        "floor": fmt(-math.pi ** 2 / 6, 4), "tmax": fmt(Tmax, 3), "grid": fmt(GRID, 0),
        "primes": fmt(len(last["table"]), 0), "powers": fmt(len(last["tm"]), 0),
        "gapabove": fmt(curves[0]["Rmin"] + math.pi ** 2 / 6, 2),
        "worstfit": fmt(max(abs(k["fit"] - k["c"]) for k in curves), 2),
        "meangap": fmt(2 * math.pi / math.log(last["N"] / (4 * math.pi ** 2)), 2),
        # two more zeros at 1 +- i g replace T^2 by (4/g^2) sin^2(g T/2), about T^2 - g^2 T^4/12; the g at which the difference
        # equals the measured level of all the other zeros together
        "near": fmt(math.sqrt(12 * last["zeros"] / Tmax ** 4), 2),
        "spanmin": fmt(min(k["span"] for k in curves), 2), "spanmax": fmt(max(k["span"] for k in curves), 2),
        "rebuiltgrid": fmt(REBUILT, 0), "zerostotal": fmt(sum(len(k["zs"]) for k in curves), 0),
        "zerobound": fmt(math.ceil(max(k["diff"] for k in curves) * 1000) / 1000, 3),
        # decimal places to which the moments of the rank 4 curve below its rank vanish, relative to the fourth: from the worst of them
        "places": str(math.floor(-max(last["info"]["vanishing_log2"].values()) * math.log10(2))),
        "L4short": fmt(float(last["info"]["L_r_over_r_factorial"]), 4),
        "realpoints": fmt(last["info"]["real_axis"]["points"], 0),
    }
    for k in curves:
        s = k["name"]
        n.update({f"{s}.N": fmt(k["N"], 0), f"{s}.rank": fmt(k["r"], 0), f"{s}.read": fmt(k["read"], 4), f"{s}.fit": fmt(k["fit"], 4),
                  f"{s}.lin": fmt(k["c"], 4), f"{s}.Rmin": fmt(k["Rmin"], 3), f"{s}.Rmax": fmt(k["Rmax"], 3),
                  f"{s}.bound": fmt(k["bound"], 4), f"{s}.zeros": fmt(k["zeros"], 3),
                  f"{s}.Lr": fmt(float(k["info"]["L_r_over_r_factorial"]), 9), f"{s}.exact": fmt(k["second"], 6), f"{s}.ceil": fmt(k["ceil"], 3),
                  f"{s}.nz": fmt(len(k["zs"]), 0), f"{s}.nzf": fmt(k["info"]["counts"][-1][2], 2), f"{s}.diff": fmt(k["diff"], 4)})
    for s, v in rings.items():
        n.update({f"rings.{s}.mean": fmt(v["mean"], 2), f"rings.{s}.more": str(v["more"]), f"rings.{s}.fewer": str(v["fewer"])})
    n["rings.primes"] = str(rings["11a1"]["primes"])
    return n


def equation(co):
    """The equation as (HTML, LaTeX, words)."""
    a1, a2, a3, a4, a6 = co

    def side(first, rest):
        h = t = w = first
        for c, m in rest:
            if c:
                k = "" if abs(c) == 1 and m else str(abs(c))
                h += (" \u2212 " if c < 0 else " + ") + k + m
                t += ("-" if c < 0 else "+") + k + m
                w += (" minus " if c < 0 else " plus ") + k + (" " if k and m else "") + m
        return h, t, w
    left, right = side("y^2", [(a1, "xy"), (a3, "y")]), side("x^3", [(a2, "x^2"), (a4, "x"), (a6, "")])
    h, t, w = (left[i] + (" = ", "=", " equals ")[i] + right[i] for i in range(3))
    h = h.replace("^2", "\u00b2").replace("^3", "\u00b3")
    t = t.replace("^2", "^{2}").replace("^3", "^{3}")
    return h, t, w.replace("^2", " squared").replace("^3", " cubed").replace("xy", "x y")


def eq_span(co):
    h, t, w = equation(co)
    return f'<span class="tex" data-say="{w}" data-tex="{t}">{h}</span>'


def table_html(curves):
    head = ("Curve", "Equation", "Conductor", "Rank", "Rank read off at a million", "Linear term: fitted / formula",
            "Band of the remainder R", "Certified: order at most")
    rows = ["<tr>" + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr>"]
    for i, k in enumerate(curves):
        s = k["name"]
        rows.append(f'<tr><th scope="row"><span class="key k{i}"></span>{s}</th><td class="eq">{eq_span(k["co"])}</td><td>{{{{n:{s}.N}}}}</td><td>{{{{n:{s}.rank}}}}</td>'
                    f'<td>{{{{n:{s}.read}}}}</td><td>{{{{n:{s}.fit}}}} / {{{{n:{s}.lin}}}}</td><td>{{{{n:{s}.Rmin}}}} to {{{{n:{s}.Rmax}}}}</td><td>{{{{n:{s}.bound}}}}</td></tr>')
    return '<div class="scroll"><table>\n' + "\n".join(rows) + "\n</table></div>"


def zeros_table(curves):
    head = ("Curve", "L<sup>(r)</sup>(E,1)/r!", "2&#8239;Σ&#8239;1/γ², exact / measured", "Ceiling", "Zeros below 100: found / formula",
            "Largest difference, rebuilt − measured")
    rows = ["<tr>" + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr>"]
    for i, k in enumerate(curves):
        s = k["name"]
        rows.append(f'<tr><th scope="row"><span class="key k{i}"></span>{s}</th><td>{{{{n:{s}.Lr}}}}</td><td>{{{{n:{s}.exact}}}} / {{{{n:{s}.zeros}}}}</td>'
                    f'<td>{{{{n:{s}.ceil}}}}</td><td>{{{{n:{s}.nz}}}} / {{{{n:{s}.nzf}}}}</td><td>{{{{n:{s}.diff}}}}</td></tr>')
    return '<div class="scroll"><table>\n' + "\n".join(rows) + "\n</table></div>"


def wobble(curves, narrow):
    """Five panels: the measured remainder, and over it in a thin dark line the remainder rebuilt from the zeros."""
    Tmax = math.log(X)
    W, ph, gap = (400, 92, 14) if narrow else (860, 100, 14)
    x0, x1 = (40, W - 28) if narrow else (56, W - 190)
    H = 10 + 5 * (ph + gap) + 36
    px = lambda T: x0 + (x1 - x0) * T / Tmax
    say = ("Five panels, one for each curve: the remainder measured from the point counts, and over it the remainder rebuilt from the zeros "
           "of the curve's L-function below height 100. In every panel the two lines lie on top of each other.")
    out = [f'<svg class="{"narrow" if narrow else "wide"}" data-fig="W" viewBox="0 0 {W} {H}" role="img" aria-label="{say}">']
    n = 420
    Ts = [Tmax * j / n for j in range(n + 1)]
    for i, k in enumerate(curves):
        y0 = 10 + i * (ph + gap) + (16 if narrow else 0)
        y1 = y0 + ph - (16 if narrow else 0)
        meas = [s - k["r"] * T * T / 2 - k["c"] * T for s, T in zip(sums(k["tm"], Ts), Ts)]
        reb = [rebuilt(k, T) if T > 0 else 0.0 for T in Ts]
        lo, hi = min(meas + reb), max(meas + reb)
        v0, v1 = lo - 0.08 * (hi - lo), hi + 0.08 * (hi - lo)
        py = lambda v: y1 - (y1 - y0) * (v - v0) / (v1 - v0)
        out.append(f'<g data-panel="{k["name"]}" data-box="{x0},{x1},{y0},{y1}" data-range="{Tmax:.9f},{v0:.9f},{v1:.9f}">')
        out.append(f'<rect class="panel" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/>')
        for v in sorted({math.ceil(lo * 2) / 2, math.floor(hi * 2) / 2}):
            if lo <= v <= hi:
                out.append(f'<line class="grid" x1="{x0}" y1="{py(v):.1f}" x2="{x1}" y2="{py(v):.1f}"/><text class="lab" x="{x0 - 6}" y="{py(v) + 4:.1f}" text-anchor="end">{fmt(v, 1)}</text>')
        out.append(f'<polyline class="c k{i}" data-curve="{k["name"]}" points="' + " ".join(f"{px(T):.2f},{py(v):.2f}" for T, v in zip(Ts, meas)) + '"/>')
        out.append(f'<polyline class="rebuilt" data-curve="{k["name"]}" points="' + " ".join(f"{px(T):.2f},{py(v):.2f}" for T, v in zip(Ts, reb)) + '"/>')
        if narrow:
            out.append(f'<text class="end k{i}" x="{x0}" y="{y0 - 4}">{k["name"]}, rank {k["r"]}: {len(k["zs"])} zeros</text>')
        else:
            out.append(f'<text class="end k{i}" x="{x1 + 12}" y="{(y0 + y1) / 2 - 4:.1f}">{k["name"]}, rank {k["r"]}</text>'
                       f'<text class="lab" x="{x1 + 12}" y="{(y0 + y1) / 2 + 13:.1f}">{len(k["zs"])} zeros below 100</text>')
        out.append("</g>")
    yb = 10 + 5 * (ph + gap) - gap
    for j in range(0, 7, 2 if narrow else 1):
        T = j * math.log(10)
        out.append(f'<line class="tick" x1="{px(T):.1f}" y1="{yb}" x2="{px(T):.1f}" y2="{yb + 5}"/><text class="lab" x="{px(T):.1f}" y="{yb + 19}" text-anchor="middle">{10 ** j:,}</text>')
    out.append(f'<text class="lab" x="{(x0 + x1) / 2:.0f}" y="{H - 4}" text-anchor="middle">primes counted up to (T is its log)</text>')
    return "".join(out) + "</svg>"


# ---------- figures ----------
def figure(curves, which, narrow):
    Tmax = math.log(X)
    W, H = (400, 400) if narrow else (860, 440)
    x0, x1, y0, y1 = (40, W - 92, 14, H - 46) if narrow else (56, W - 150, 14, H - 50)
    v0, v1 = (-20.0, 340.0) if which == "S" else (-1.9, 3.6)
    n = 140 if which == "S" else 560
    px = lambda T: x0 + (x1 - x0) * T / Tmax
    py = lambda v: y1 - (y1 - y0) * (v - v0) / (v1 - v0)
    say = ("The five weighted sums against T. The curve of rank 0 gives almost a straight line; ranks 1, 2, 3 and 4 give parabolas that bend up more and more."
           if which == "S" else
           "What is left of the five sums after the square and the linear term are taken away. All five wobble in narrow bands and none goes below the floor at minus pi squared over 6.")
    out = [f'<svg class="{"narrow" if narrow else "wide"}" data-fig="{which}" data-box="{x0},{x1},{y0},{y1}" data-range="{Tmax:.9f},{v0},{v1}" viewBox="0 0 {W} {H}" role="img" aria-label="{say}">']
    for v in ((0, 100, 200, 300) if which == "S" else (-1, 0, 1, 2, 3)):
        out.append(f'<line class="{"ax" if v == 0 else "grid"}" x1="{x0}" y1="{py(v):.1f}" x2="{x1}" y2="{py(v):.1f}"/>'
                   f'<text class="lab" x="{x0 - 7}" y="{py(v) + 4:.1f}" text-anchor="end">{str(v).replace("-", chr(0x2212))}</text>')
    for k in range(0, 7, 2 if narrow else 1):
        T = k * math.log(10)
        out.append(f'<line class="tick" x1="{px(T):.1f}" y1="{y1}" x2="{px(T):.1f}" y2="{y1 + 5}"/>'
                   f'<text class="lab" x="{px(T):.1f}" y="{y1 + 19}" text-anchor="middle">{10 ** k:,}</text>')
    out.append(f'<text class="lab" x="{(x0 + x1) / 2:.0f}" y="{H - 8}" text-anchor="middle">{"primes counted up to (T is its log)" if narrow else "primes counted up to (T is the natural logarithm of this number)"}</text>')
    if which == "R":
        f = py(-math.pi ** 2 / 6)
        words = ("the floor" if narrow else "one floor for all five") + ", \u2212\u03c0\u00b2/6"
        out.append(f'<line class="floor" data-floor="1" x1="{x0}" y1="{f:.2f}" x2="{x1}" y2="{f:.2f}"/>'
                   f'<text class="lab floorlab" x="{x0 + 6}" y="{f + 14:.1f}">{words}</text>')
    ends = []
    if which == "R":                       # each curve's ceiling: R(T) <= -pi^2/6 + 2 (log Lambda_r)''(1) + Li2(e^-T)
        for i, k in enumerate(curves):
            Tc = [Tmax * j / 140 for j in range(1, 141)]
            out.append(f'<polyline class="ceil k{i}" data-ceil="{k["name"]}" points="' + " ".join(f"{px(T):.2f},{py(k['ceil'] + li2(math.exp(-T))):.2f}" for T in Tc) + '"/>')
    for i, k in enumerate(curves):
        Ts = [Tmax * j / n for j in range(n + 1)]
        V = sums(k["tm"], Ts)
        if which == "R":
            V = [s - k["r"] * T * T / 2 - k["c"] * T for s, T in zip(V, Ts)]
        out.append(f'<polyline class="c k{i}" data-curve="{k["name"]}" points="' + " ".join(f"{px(T):.2f},{py(v):.2f}" for T, v in zip(Ts, V)) + '"/>')
        ends.append([py(V[-1]), i, k])
    # labels at the right end, pushed apart where two curves end close together
    ends.sort(key=lambda e: e[0])
    gap, ys = 17, [e[0] for e in ends]
    for _ in range(200):
        for j in range(len(ys) - 1):
            d = gap - (ys[j + 1] - ys[j])
            if d > 0:
                ys[j] -= d / 2
                ys[j + 1] += d / 2
    for y, (e, i, k) in zip(ys, ends):
        out.append(f'<line class="lead k{i}" x1="{x1 + 2}" y1="{e:.1f}" x2="{x1 + 13}" y2="{y:.1f}"/>'
                   f'<text class="end k{i}" x="{x1 + 17}" y="{y + 4:.1f}">{"" if narrow else k["name"] + ", "}rank {k["r"]}</text>')
    return "".join(out) + "</svg>"


# ---------- the script's data ----------
def panel(curves):
    T = math.log(PANEL)
    return {"curves": [{"name": k["name"], "a": list(k["co"]), "N": k["N"], "rank": k["r"],
                        "counts": [p + 1 - a for p, a in k["table"] if p <= PANEL],
                        "S499": round(sums(terms(k["table"], k["N"], PANEL + 1), [T])[0], 9)} for k in curves]}


def lean_numbers():
    """What tools/count_the_points.lean states, counted from its text (Lean is not run here)."""
    import re
    text = (ROOT / "tools" / "count_the_points.lean").read_text(encoding="utf-8")
    pts = re.findall(r"^theorem points_\w+?_(\d+) : ", text, re.M)
    deg = re.findall(r"^theorem count_\w+?_(\d+) : ", text, re.M)
    return {"lean.points": str(len(pts)), "lean.degenerate": str(len(deg)), "lean.pmax": str(max(map(int, pts + deg)))}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit("usage: python3 -I tools/count_the_points_data.py FOLDER [--print]")
    folder = Path(args[0])
    curves = compute(folder)
    rings = art.stats(folder)
    nums = numbers(curves, rings)
    nums.update(lean_numbers())
    if "--print" in sys.argv:
        for k, v in nums.items():
            print(f"{k:24s} {v}")
        return
    page = (ROOT / "tools" / "count_the_points.template.html").read_text(encoding="utf-8")
    fill = {"{{table}}": table_html(curves), "{{zerotable}}": zeros_table(curves), "{{rings}}": art.svg(folder).strip(), "{{data}}": json.dumps(panel(curves), separators=(",", ":"))}
    for which in "SR":
        fill["{{fig:%s}}" % which] = figure(curves, which, False) + figure(curves, which, True)
    fill["{{fig:W}}"] = wobble(curves, False) + wobble(curves, True)
    fill["{{eq:234446a1}}"] = eq_span(curves[-1]["co"])
    for key, text in fill.items():
        if key not in page:
            sys.exit(f"REFUSING: the template has no {key}")
        page = page.replace(key, text)
    for key, text in nums.items():
        page = page.replace("{{n:%s}}" % key, f'<span data-n="{key}">{text}</span>')
    if "{{" in page:
        i = page.index("{{")
        sys.exit("REFUSING: unfilled place in the template: " + page[i:i + 40])
    (ROOT / "count_the_points.html").write_text(page, encoding="utf-8")
    (ROOT / "art" / "count_the_points_rings.svg").write_text(art.svg(folder), encoding="utf-8")
    SMALL.mkdir(exist_ok=True)
    notes = [f'The tables behind count_the_points.html, cut at {CUT:,}: one line "p a_p" for each prime p.',
             "Written by tools/count_the_points_data.py from the full tables (every prime up to 1,000,000), which are not in the repository.",
             "Rebuild a full table with tools/count_points.c, for example:",
             "  cc -O2 -o count_points tools/count_points.c && ./count_points 0 -1 1 -10 -20 1000000 > FOLDER/ap-11a1.txt", "",
             "curve, coefficients a1 a2 a3 a4 a6, SHA-256 of its full table"]
    for k in curves:
        (SMALL / f"ap-{k['name']}.txt").write_text("".join(f"{p} {a}\n" for p, a in k["table"] if p <= CUT))
        notes.append(f"{k['name']}  {' '.join(map(str, k['co']))}  {hashlib.sha256(k['path'].read_bytes()).hexdigest()}")
    (SMALL / "README.txt").write_text("\n".join(notes) + "\n")
    print(f"wrote count_the_points.html ({len(page):,} characters, {page.count('data-n=')} numbers), art/count_the_points_rings.svg and tools/count_the_points_data/")


if __name__ == "__main__":
    main()
