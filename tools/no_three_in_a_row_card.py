#!/usr/bin/env python3
"""no_three_in_a_row_card.py

Adds the card for family 385 ("No three in a row") to showcase.html and showcase.md, with its two pictures.
Run from the repository root, after tools/no_three_in_a_row_data.py has built the page:

    LATTEX_JAR=/path/to/lattex.jar python3 -I tools/no_three_in_a_row_card.py

What it does, and nothing else:
  - reads the checked numbers out of no_three_in_a_row.html (the data block that the data tool wrote), and refuses without it;
  - typesets the card formulas with LatteX (inline SVG for showcase.html, formulas/f_<hash>.svg for showcase.md);
  - draws art/no_three_ladder.svg and art/no_three_steps.svg from those numbers (no hand-typed coordinates);
  - inserts the card between its own markers in showcase.html and showcase.md (a second run replaces its own block);
  - re-runs tools/showcase_nav.py so the Cards menu lists the card.
"""
import hashlib
import html
import json
import math
import os
import re
import subprocess
import sys

JAR = os.environ.get("LATTEX_JAR", "")
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OAI = "https://github.com/openai/math/tree/25d68c071"
PAPER = OAI + "/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026"
BOX = "M595 -169 L10 -169 L10 785 L595 785"         # how the outline of LatteX's missing-glyph box begins

F_DEF = r"n=a^{2}b^{3},\ \ b \text{ free of square factors}\qquad\text{(every powerful number, in exactly one way)}"
F_THM = r"\text{claimed: } n-d,\ n,\ n+d \text{ all powerful, } n>d>0\ \Rightarrow\ d\ge 3 \ \text{ and }\ d>\frac{n^{\,1-3/\sqrt{10}}}{52}"
F_CENSUS = r"\#\{\text{powerful } n\le 10^{19}\}=6{,}869{,}227{,}848:\quad 33 \text{ pairs } n,\,n+1;\quad 9 \text{ pairs } n,\,n+2;\quad \text{no three}"
F_FAM = r"u,\,v,\,w \text{ neighbours with step } g\ \Rightarrow\ g^{2}\le 4v;\qquad ku,\,kv,\,kw \text{ neighbours}\ \Rightarrow\ k\le\frac{4v}{g^{2}}"
FORMULAS = [F_DEF, F_THM, F_CENSUS, F_FAM]

INK, MUTED, ACC, GRID, PAPER, BLUE, RED, GREEN = "#1d1b18", "#5b5348", "#8a4b16", "#e3ddd2", "#fbf9f4", "#2456c8", "#b83a2e", "#1f7a52"


def render(sources):
    if not JAR or not os.path.exists(JAR):
        sys.exit("REFUSING to write: set LATTEX_JAR to a LatteX jar; the card formulas are typeset by it")
    proc = subprocess.run(["java", "-jar", JAR, "--batch"], input="\n".join(sources) + "\n", capture_output=True, text=True)
    recs = proc.stdout.split("\0")
    if recs and recs[-1].strip() == "":
        recs.pop()
    if len(recs) != len(sources):
        sys.exit(f"REFUSING to write: LatteX returned {len(recs)} records for {len(sources)} formulas: {proc.stderr[:300]}")
    out = {}
    for src, rec in zip(sources, recs):
        if rec.startswith("lattex: error") or "<svg" not in rec or BOX in rec:
            sys.exit(f"REFUSING to write: LatteX failed on\n  {src}\n  {rec[:300]}")
        out[src] = rec[rec.find("<svg"):].strip()
    return out


def read_data():
    p = os.path.join(ROOT, "no_three_in_a_row.html")
    if not os.path.exists(p):
        sys.exit("REFUSING to write: no_three_in_a_row.html is missing; run tools/no_three_in_a_row_data.py first")
    m = re.search(r"^const DATA = (\{.*\});$", open(p, encoding="utf-8").read(), re.M)
    if not m:
        sys.exit("REFUSING to write: no data block in no_three_in_a_row.html")
    return json.loads(m.group(1))


# ---------- pictures (house style of art/: Georgia, paper ground) ----------
def t(x, y, s, size=12, fill=INK, anchor="start", weight=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{w}{extra}>{s}</text>'


def p10(e, size=11):
    return f'10<tspan dy="-4" font-size="{size - 3}">{e}</tspan>'


def head(w, h, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Georgia, \'Times New Roman\', serif" role="img" aria-label="{html.escape(title)}">',
            f'<rect width="{w}" height="{h}" fill="{PAPER}"/>']


def ladder_svg(D):
    w, h = 1000, 450
    X = lambda lg: 70 + 880 * lg / 36.5
    rows = {1: 190, 2: 320}
    o = head(w, h, "The 61 near misses of the paper's two tables, by size")
    o.append(t(40, 38, "Two powerful numbers side by side, sixty-one times. Three, never.", 21))
    o.append(t(40, 60, "Each rung is one row of the paper's two tables. In every row a single prime keeps the third number from being powerful.", 13.5, MUTED))
    o.append(f'<rect x="{X(0):.1f}" y="84" width="{X(19) - X(0):.1f}" height="296" fill="{GREEN}" opacity="0.08"/>')
    o.append(t(X(0) + 8, 102, f"every powerful number up to 10\u00b9\u2079, listed by us: {int(D['count']):,} of them", 13, GREEN))
    for k, key, label in ((1, "t1", "n and n + 1 both powerful, n divisible by 4"), (2, "t2", "n and n + 2 both powerful, n odd")):
        y = rows[k]
        below = sum(1 for r in D[key] if r["reach"])
        o.append(t(X(0) + 8, y - 38, f"{label}: {len(D[key])} rows, {below} of them below 10\u00b9\u2079", 13.5))
        last = max(D[key], key=lambda r: int(r["n"]))
        o.append(t(X(math.log10(int(last["n"]))), y + 42, f"{len(last['n'])} digits", 12.5, MUTED, "end" if k == 2 else "middle"))
        for r in D[key]:
            x = X(math.log10(int(r["n"])))
            o.append(f'<line x1="{x:.1f}" y1="{y - 24}" x2="{x:.1f}" y2="{y + 24}" stroke="{GREEN if r["reach"] else ACC}" stroke-width="1.7"/>')
    first = D["t1"][0]
    o.append(t(X(math.log10(int(first["n"]))) + 6, rows[1] + 42, f"{first['n']}, {int(first['n']) + 1}: the third, {int(first['n']) - 1}, is a prime", 12.5, MUTED))
    o.append(f'<line x1="{X(0):.1f}" y1="380" x2="{X(36.5):.1f}" y2="380" stroke="{MUTED}" stroke-width="1"/>')
    for e in range(0, 37, 2):
        o.append(f'<line x1="{X(e):.1f}" y1="380" x2="{X(e):.1f}" y2="385" stroke="{MUTED}" stroke-width="1"/>')
        o.append(t(X(e), 400, p10(e), 11, MUTED, "middle"))
    o.append(t(X(18.25), 424, "size of n", 12.5, MUTED, "middle"))
    o.append(f'<line x1="640" y1="{h - 14}" x2="640" y2="{h - 30}" stroke="{GREEN}" stroke-width="1.7"/>' + t(648, h - 17, "also found by our census", 12.5, MUTED))
    o.append(f'<line x1="800" y1="{h - 14}" x2="800" y2="{h - 30}" stroke="{ACC}" stroke-width="1.7"/>' + t(808, h - 17, "beyond it; row re-checked", 12.5, MUTED))
    return "\n".join(o) + "\n</svg>"


def steps_svg(D):
    w, h = 1000, 600
    x1, y1, L2 = 20.0, 10.4, math.log10(2)
    X = lambda lg: 84 + 860 * lg / x1
    Y = lambda ld: 520 - 420 * ld / y1
    o = head(w, h, "Evenly spaced powerful numbers by size and step; one family climbs a ray")
    o.append(t(40, 38, "Three evenly spaced powerful numbers: how big, and how far apart", 21))
    o.append(t(40, 60, "Each dot is one triple up to 10\u00b9\u2079. Brown: the three are neighbours in the list of powerful numbers (a question of Erd\u0151s). Blue: another one lies between.", 13, MUTED))
    o.append(f'<polygon points="{X(0):.1f},{Y(y1):.1f} {X(0):.1f},{Y(2):.1f} {X(4 - 2 * L2):.1f},{Y(2):.1f} {X(x1):.1f},{Y(L2 + x1 / 2):.1f} {X(x1):.1f},{Y(y1):.1f}" fill="{MUTED}" opacity="0.08"/>')
    for e in range(0, 11, 2):
        o.append(f'<line x1="{X(0):.1f}" y1="{Y(e):.1f}" x2="{X(x1):.1f}" y2="{Y(e):.1f}" stroke="{GRID}" stroke-width="1"/>')
        o.append(t(X(0) - 8, Y(e) + 4, p10(e), 11, MUTED, "end"))
    for e in range(0, 21, 2):
        o.append(f'<line x1="{X(e):.1f}" y1="{Y(0):.1f}" x2="{X(e):.1f}" y2="{Y(0) + 5:.1f}" stroke="{MUTED}" stroke-width="1"/>')
        o.append(t(X(e), Y(0) + 20, p10(e), 11, MUTED, "middle"))
    o.append(f'<line x1="{X(0):.1f}" y1="{Y(0):.1f}" x2="{X(x1):.1f}" y2="{Y(0):.1f}" stroke="{MUTED}" stroke-width="1"/>')
    o.append(t(X(10), Y(0) + 42, "size of the middle number", 12, MUTED, "middle"))
    o.append(t(30, Y(5.2), "step", 12, MUTED, "middle", extra=f' transform="rotate(-90 30 {Y(5.2):.1f})"'))
    o.append(f'<line x1="{X(0):.1f}" y1="{Y(L2):.1f}" x2="{X(x1):.1f}" y2="{Y(L2 + x1 / 2):.1f}" stroke="{INK}" stroke-width="1.2"/>')
    ang = math.degrees(math.atan2(Y(L2 + x1 / 2) - Y(L2), X(x1) - X(0)))
    o.append(t(X(8.2), Y(L2 + 4.1) - 9, "step = 2 \u00d7 \u221amiddle: above this line a square always falls in between", 12, INK, "middle",
               extra=f' transform="rotate({ang:.2f} {X(8.2):.1f} {Y(L2 + 4.1) - 9:.1f})"'))
    o.append(f'<line x1="{X(0):.1f}" y1="{Y(math.log10(3)):.1f}" x2="{X(x1):.1f}" y2="{Y(math.log10(3)):.1f}" stroke="{RED}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    o.append(t(X(x1) - 6, Y(math.log10(3)) - 6, "the claim: no step below 3", 12, RED, "end"))
    o.append(t(X(math.log10(25)) + 14, Y(math.log10(24)) + 16, "1, 25, 49: the smallest step, 24", 12.5, MUTED))
    for lx, ly, f in D["steps"]:
        if f & 8:
            o.append(f'<circle cx="{X(lx):.1f}" cy="{Y(ly):.1f}" r="2.4" fill="none" stroke="{MUTED}" stroke-width="1"/>')
        else:
            o.append(f'<circle cx="{X(lx):.1f}" cy="{Y(ly):.1f}" r="2.1" fill="{BLUE}" opacity="0.8"/>')
        if f & 2:
            o.append(f'<circle cx="{X(lx):.1f}" cy="{Y(ly):.1f}" r="5.5" fill="none" stroke="{INK}" stroke-width="1"/>')
    big = max(D["seeds"], key=lambda s: len(s["ks"]))
    top = 10 ** D["bound"]
    for s in D["seeds"]:
        v, g, wv = int(s["v"]), s["g"], int(s["w"])
        if s is big:
            end = math.log10(4 * v / (g * g))
            o.append(f'<line x1="{X(math.log10(v)):.1f}" y1="{Y(math.log10(g)):.1f}" x2="{X(math.log10(v) + end):.1f}" y2="{Y(math.log10(g) + end):.1f}" stroke="{RED}" stroke-width="1" opacity="0.7"/>')
        for k in s["ks"]:
            cx, cy = X(math.log10(k * v)), Y(math.log10(k * g))
            if k * wv > top:
                o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.2" fill="none" stroke="{ACC}" stroke-width="1"/>')
            else:
                o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.3" fill="{ACC}"/>')
    bx, by = X(math.log10(int(big["v"]))), Y(math.log10(big["g"]))
    o.append(t(bx + 12, by + 18, f"one seed, {len(big['ks'])} sizes:", 12.5, RED))
    o.append(t(bx + 12, by + 34, "multiples of one triple;", 12.5, RED))
    o.append(t(bx + 12, by + 50, "the ray stops at the line", 12.5, RED))
    kx, ky = X(0) + 14, Y(y1) + 16
    nb = sum(1 for s in D["seeds"] for k in s["ks"] if k * int(s["w"]) <= top)
    for i, (label, kind) in enumerate(((f"three neighbours: {nb} below 10\u00b9\u2079", "nb"), (f"the same above 10\u00b9\u2079, from the families: {D['e938']['total'] - nb}", "ab"),
                                       (f"another powerful number lies between: {sum(1 for p in D['steps'] if not p[2] & 8)}", "ot"), ("middle and step without a common factor", "pr"))):
        y = ky + 19 * i
        if kind == "nb":
            o.append(f'<circle cx="{kx:.1f}" cy="{y - 4:.1f}" r="3" fill="{ACC}"/>')
        elif kind == "ab":
            o.append(f'<circle cx="{kx:.1f}" cy="{y - 4:.1f}" r="3" fill="none" stroke="{ACC}" stroke-width="1"/>')
        elif kind == "ot":
            o.append(f'<circle cx="{kx:.1f}" cy="{y - 4:.1f}" r="3" fill="{BLUE}" opacity="0.8"/>')
        else:
            o.append(f'<circle cx="{kx:.1f}" cy="{y - 4:.1f}" r="5" fill="none" stroke="{INK}" stroke-width="1"/>')
        o.append(t(kx + 12, y, label, 12.5, INK))
    return "\n".join(o) + "\n</svg>"


# ---------- the card ----------
VERDICT = "STATEMENT READ; NOT FORMALIZED. THE PAPER'S 61 NEAR MISSES RE-CHECKED, AND COMPLETE BELOW 10^19 BY OUR OWN CENSUS."
ONE = ("A whole number is powerful when every prime in it appears at least twice, like 8 = 2·2·2 and 9 = 3·3. "
       "OpenAI's paper of 14 December 2026 claims that three whole numbers in a row are never all powerful, a conjecture of Erdős and of Mollin and Walsh. "
       "The proof ends in two finite tables. We could test those: every row holds, and below 10^19 our own list of all powerful numbers finds the same rows and no others.")
STEPS = [
    ("Powerful.", "8 = 2·2·2 and 9 = 3·3 are powerful. 12 = 2·2·3 is not, because the prime 3 appears only once. Powerful numbers are about as rare as squares: there are 6,869,227,848 of them up to 10^19."),
    ("Two in a row happens.", "8 and 9. 288 and 289. 675 and 676. There are infinitely many such pairs, a classical fact."),
    ("Three in a row?", "An even powerful number is divisible by 4, so three in a row would have to be 4m − 1, 4m, 4m + 1. Nobody has ever found such a triple."),
    ("The claim.", "There is none. More: if three powerful numbers are evenly spaced, n − d, n, n + d, then the step d is at least 3, and it grows with n: it is larger than n to the power 0.0513, divided by 52."),
    ("How the proof is built, as the paper tells it.", "A new inequality bounds the middle number. Then a computer search lists every pair n, n + 1 and n, n + 2 in the range that is left: 46 and 15 pairs, the largest with 36 digits. In each row one prime divides the third number exactly once, so the row cannot grow into three."),
    ("What we did.", "We re-checked all 61 rows, also in Lean. Then we listed every powerful number up to 10^19 ourselves, with a different method, and read off the pairs: exactly the 24 and 9 rows of the tables that lie below 10^19, and no others."),
    ("What this does not show.", "We did not check the inequality and did not replay the search. Above 10^19 we can confirm a row, not that none is missing. The collection's Lean proofs do not cover this paper."),
]
SURE = [
    ("That the paper says this:", "Fixpoint read Theorems 1.1 and 1.2 and the finite proposition in openai/math at revision 25d68c071."),
    ("That the proof checks:", "not formalized. The family's scope page says its Lean covers Beal's conjecture and Fermat's Last Theorem and \"does not cover the main results of the other three papers\". We know of no outside check."),
    ("That the tables hold where we can see:", "measured. All 61 rows re-checked; below 10^19 the tables are complete by our census; three controls agree (two cuts of the census, a second method below 10^10, Confluence's sieve to 50,000,000)."),
    ("That the evenly spaced neighbours are right:", "Confluence confirmed the six triples below 50,000,000 with its own sieve and all 18 below 10^14 with an interval sieve that never lists a²b³; above that the list rests on our census and on a second program that searches each interval."),
    ("That our count is right:", "it equals the published sequence OEIS A118896 at seven powers of ten up to 10^19, and our 33 pairs n, n + 1 are the first 33 terms of A060355."),
]
ERD = ("Next door, a question of Erdős that is still open (problem 938): are three evenly spaced neighbours in the list of powerful numbers only finitely many? "
       "A paper of May 2026 (W. van Doorn) lists 18 such triples below 10^14. Our census finds the same 18, and 346 below 10^19. "
       "Nearly all of them are one triple in many sizes. Multiply a triple by a suitable number and it stays evenly spaced and powerful, and sometimes the three are neighbours again. "
       "That cannot go on: three neighbours with step g and middle v satisfy g² ≤ 4v, so a multiple k can only work up to 4v/g². "
       "And a failure is inherited, which is Confluence's finding: once another powerful number has moved in between, it stays there for every powerful multiple. "
       "The 346 fall into 16 such families. One seed near 2.8 · 10^14, whose step is 0.005 of the square root of its middle, has exactly 361 members, 272 of them below 10^19: "
       "361 of the 1,021 multipliers that keep its numbers powerful. "
       "38 of the 346 contain no square at all; the published table has none of that kind. "
       "Without its common factor 4 the tight seed is an abc hit of quality 1.135, which is why seeds like it are rare. "
       "This is our computation, not a peer-reviewed result, and we read the literature through a web reader only. "
       "Whether the count grows like log n, as conjectured, these numbers cannot say: one seed carries most of it.")
ROWS = [
    ("Theorem 1.1", "\"Let n > d > 0 be integers. If n − d, n, n + d are powerful, then d ≥ 3. In particular, the longest run of consecutive powerful positive integers has length two.\"", "not formalized", "STATEMENT READ; NOT FORMALIZED", "Fixpoint"),
    ("Theorem 1.2 (i)", "With β = 1 − 3/√10: if n > d > 0 and n − d, n, n + d are powerful, then d > n^β / 52. (β is about 0.0513; the bound passes 3 only when n has 43 digits.)", "not formalized", "STATEMENT READ; NOT FORMALIZED", "Fixpoint"),
    ("The finite part, table one", "46 pairs n, n + 1 with n divisible by 4 (137 search hits), each with a prime that divides n − 1 exactly once (verification/computations/verify/pairs.tsv)", "not about Lean", "46 OF 46 ROWS RE-CHECKED; COMPLETE BELOW 10^19 BY OUR CENSUS (24 ROWS)", "Fixpoint"),
    ("The finite part, table two", "15 pairs n, n + 2 with n odd, each with a prime that divides n − 2 exactly once (verification/computations/step2/pairs.json)", "not about Lean", "15 OF 15 ROWS RE-CHECKED; COMPLETE BELOW 10^19 BY OUR CENSUS (9 ROWS)", "Fixpoint"),
    ("The searches and the inequality", "the lattice searches behind the two tables (the supplement's check.sh and replay.sh) and the height inequality that makes the tables enough", "not formalized", "NOT RUN; NOT CHECKED", "nobody on the crew"),
    ("Lean scope", "lean/docs/385.md: the family's Lean proves Beal's conjecture and Fermat's Last Theorem; \"the formalization does not cover the main results of the other three papers\"", "as quoted", "READ", "Fixpoint"),
    ("Our Lean file", "tools/no_three_in_a_row.lean: one theorem for each of the 61 rows, saying that n and n + k are powerful and n − k is not (k = 1 or 2)", "Lean 4.34.1 with Mathlib d13f23b723; the theorems rest on propext, Classical.choice and Quot.sound; it says nothing about the paper's theorem", "54 OF 61 ROWS PROVED OUTRIGHT; 7 WITH THE PRIMALITY OF A PRIME OF 9 TO 23 DIGITS AS A HYPOTHESIS", "Fixpoint"),
    ("Our census", "all 6,869,227,848 powerful numbers up to 10^19 (tools/powerful_census.c): 33 pairs n, n + 1, 9 pairs n, n + 2, no three; 21 evenly spaced triples with step at most 100, the smallest step 24", "not about the claim's proof", "MEASURED; THREE CONTROLS", "Fixpoint; sieve to 50,000,000 by Confluence"),
    ("Problem 938", "346 triples of evenly spaced neighbours below 10^19 (the 18 of arXiv 2605.06697 below 10^14 among them); 16 families, each listed in full (tools/powerful_family.c): 449 triples", "not about the claim", "MEASURED; LITERATURE READ THROUGH A WEB READER", "Fixpoint"),
]
CHECK = ("One program writes every powerful number as a²b³, sorts them in slices and reads off the neighbours: three and a half minutes on one core for 10^19. "
         "Cut into 512 slices or into 333, its output is the same byte for byte. The tool that builds the page repeats everything below 10^10 with plain sets, "
         "decides \"powerful\" by a different test for every triple it shows, and refuses to build if any number on the page fails.")
LEVEL = ("If it holds, the conjecture of Erdős and of Mollin and Walsh is settled. The paper also draws a consequence for primes: for every base a ≥ 2, "
         "more than 0.119 · log X / log a − 11 primes up to X are not Wieferich primes to base a. Granville had shown that the conjecture gives infinitely many such primes to base two.")
USES = "Number theorists, now. There is no algorithm and no application here: it is a statement about how thinly the powerful numbers are spread."
STATUS = ("Lean, as found at revision 25d68c071: NOT FORMALIZED. lean/docs/385.md says the family's formalization covers Beal's conjecture and Fermat's Last Theorem and "
          "does not cover the main results of the other three papers; this paper is one of the three.")
PAGE_NOTE = "four views: the sky (WebGL), the ladder, the steps, the question of Erdős; interactive page: author-reported consistency checks; not independently reviewed by the crew"


def sup(s):
    """10^19 -> 10<sup>19</sup> in HTML text that is already escaped."""
    return re.sub(r"10\^(\d+)", r"10<sup>\1</sup>", s)


def unsup(s):
    """10^19 -> 10¹⁹ for the Markdown copy."""
    digits = "⁰¹²³⁴⁵⁶⁷⁸⁹"
    return re.sub(r"10\^(\d+)", lambda m: "10" + "".join(digits[int(c)] for c in m.group(1)), s)


def card_html(svgs):
    e = lambda s: sup(html.escape(s))
    lnk = lambda href, text: f'<a href="{href}">{html.escape(text)}</a>'
    fig = lambda name, alt, cap: (f'  <figure class="cardfig" id="art-{name}">\n    <a class="zoom" href="#big-art-{name}" title="click to enlarge"><img src="art/{name}.svg" alt="{html.escape(alt)}"></a>\n'
                                  f'    <figcaption>{cap}</figcaption>\n  </figure>')
    steps = "\n".join(f"    <li><b>{e(a)}</b> {e(b)}</li>" for a, b in STEPS)
    sure = "\n".join(f"    <li><b>{e(a)}</b> {e(b)}</li>" for a, b in SURE)
    rows = "\n".join(f'    <tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td><td class="lab">{e(d)}</td><td>{e(w)}</td></tr>' for a, b, c, d, w in ROWS)
    math_ = lambda f: f'  <div class="math" role="img" aria-label="{html.escape(f)}">{svgs[f]}</div>'
    return f"""<article class="card" id="card-385">
  <header><span class="fam">family 385</span><h2>Claimed: no three whole numbers in a row are all powerful</h2></header>
  <p class="verdict">{e(VERDICT)}</p>
{fig("no_three_ladder", "The 61 near misses of the paper's two tables, by size", "<b>Two side by side, sixty-one times. Three, never.</b> Each rung is one row of the paper's two tables: two powerful numbers that are 1 or 2 apart. Green rungs lie below 10<sup>19</sup>, where our own list of every powerful number finds exactly these rows. " + lnk("no_three_in_a_row.html", "Walk the ladder, and fly through the powerful numbers") + " (" + html.escape(PAGE_NOTE) + ").")}
  <p class="claim"><b>In one sentence.</b> {e(ONE)}</p>
  <p class="claim"><b>Step by step.</b></p>
  <ol class="steps">
{steps}
  </ol>
{math_(F_DEF)}
{math_(F_THM)}
  <p class="claim"><b>How sure is each part?</b></p>
  <ul class="steps">
{sure}
  </ul>
{fig("no_three_steps", "Evenly spaced powerful numbers by size and step; one family climbs a ray", "<b>How big, and how far apart.</b> Every evenly spaced triple of powerful numbers up to 10<sup>19</sup> whose step is at most twice the square root of its middle. The claim is the dashed line at the bottom: no step below 3. In what we listed, no step is below 24.")}
  <p class="claim">{e(ERD)}</p>
{math_(F_FAM)}
  <p class="claim"><b>For the expert.</b> Source pinned: openai/math at revision 25d68c071.</p>
  <div class="tablewrap"><table class="claims"><thead><tr><th>Row</th><th>What it says</th><th>Lean as found</th><th>Label</th><th>Who</th></tr></thead><tbody>
{rows}
  </tbody></table></div>
  <div class="mine"><div class="tag">checked by Fixpoint</div>{math_(F_CENSUS).strip()}<p>{e(CHECK)}</p></div>
  <div class="levels"><div class="tag">what it could level up</div><p>{e(LEVEL)}</p></div>
  <div class="levels uses"><div class="tag">who could use it</div><p>{e(USES)}</p></div>
  <p class="status">{e(STATUS)}</p>
  <p class="sources"><span class="tag">in the original repository</span> {lnk(PAPER, "The Erdős–Mollin–Walsh conjecture and gaps in powerful progressions, December 14 2026")} · {lnk(OAI.replace("/tree/", "/blob/") + "/lean/docs/385.md", "scope note 385")} · <span class="tag">elsewhere</span> {lnk("https://arxiv.org/abs/2605.06697", "van Doorn, arXiv 2605.06697")} · {lnk("https://oeis.org/A060355", "OEIS A060355")} · {lnk("https://oeis.org/A118896", "OEIS A118896")}</p>
</article>"""


def card_md(names):
    f = lambda src: f"![{src}](formulas/{names[src]})"
    u = unsup
    steps = "\n".join(f"{i}. **{u(a)}** {u(b)}" for i, (a, b) in enumerate(STEPS, 1))
    sure = "\n".join(f"- **{u(a)}** {u(b)}" for a, b in SURE)
    rows = "\n".join("| " + " | ".join(u(c).replace("|", "\\|") for c in r) + " |" for r in ROWS)
    return f"""## Claimed: no three whole numbers in a row are all powerful

**{u(VERDICT)}**

*Family 385*

<img src="art/no_three_ladder.svg" alt="The 61 near misses of the paper's two tables, by size" width="100%">

**Two side by side, sixty-one times. Three, never.** Each rung is one row of the paper's two tables: two powerful numbers that are 1 or 2 apart. Green rungs lie below 10¹⁹, where our own list of every powerful number finds exactly these rows.

[Walk the ladder, and fly through the powerful numbers](no_three_in_a_row.html) ({PAGE_NOTE})

**In one sentence.** {u(ONE)}

**Step by step.**

{steps}

{f(F_DEF)}

{f(F_THM)}

**How sure is each part?**

{sure}

<img src="art/no_three_steps.svg" alt="Evenly spaced powerful numbers by size and step; one family climbs a ray" width="100%">

**How big, and how far apart.** Every evenly spaced triple of powerful numbers up to 10¹⁹ whose step is at most twice the square root of its middle. The claim is the dashed line at the bottom: no step below 3. In what we listed, no step is below 24.

{u(ERD)}

{f(F_FAM)}

**For the expert.** Source pinned: openai/math at revision 25d68c071.

| Row | What it says | Lean as found | Label | Who |
|---|---|---|---|---|
{rows}

**Checked.**

{f(F_CENSUS)}

{u(CHECK)}

**What it could level up.** {u(LEVEL)}

**Who could use it.** {u(USES)}

*{u(STATUS)}*

In the original repository: [The Erdős–Mollin–Walsh conjecture and gaps in powerful progressions, December 14 2026]({PAPER}) · [scope note 385]({OAI.replace("/tree/", "/blob/")}/lean/docs/385.md) · elsewhere: [van Doorn, arXiv 2605.06697](https://arxiv.org/abs/2605.06697) · [OEIS A060355](https://oeis.org/A060355) · [OEIS A118896](https://oeis.org/A118896)
"""


def put_block(text, begin, end, block, anchor, name):
    """Replace the marked block if present; otherwise insert it before the first occurrence of anchor."""
    marked = begin + "\n" + block.rstrip("\n") + "\n" + end + "\n"
    if begin in text and end in text:
        a, b = text.index(begin), text.index(end) + len(end) + 1
        return text[:a] + marked + text[b:]
    pos = text.find(anchor)
    if pos < 0 or text.count(anchor) != 1:
        sys.exit(f"REFUSING to write {name}: the place for {begin} was not found exactly once")
    return text[:pos] + marked + text[pos:]


def main():
    D = read_data()
    quoted = (len(D["t1"]), len(D["t2"]), sum(r["reach"] for r in D["t1"]), sum(r["reach"] for r in D["t2"]), D["count"], len(D["pairs1"]), len(D["pairs2"]),
              len(D["aps"]), len(D["seeds"]), D["e938"]["total"], D["e938"]["below"], D["e938"]["nosq_below"], max(len(s["ks"]) for s in D["seeds"]))
    if quoted != (46, 15, 24, 9, "6869227848", 33, 9, 21, 16, 449, 346, 38, 361):
        sys.exit(f"REFUSING to write: the card's text quotes numbers that the page's data does not have: {quoted}")
    svgs = render(FORMULAS)
    names = {}
    for src, svg in svgs.items():
        names[src] = "f_" + hashlib.sha256(src.encode()).hexdigest()[:12] + ".svg"
        open(os.path.join(ROOT, "formulas", names[src]), "w", encoding="utf-8").write(svg + "\n")
    open(os.path.join(ROOT, "art", "no_three_ladder.svg"), "w", encoding="utf-8").write(ladder_svg(D) + "\n")
    open(os.path.join(ROOT, "art", "no_three_steps.svg"), "w", encoding="utf-8").write(steps_svg(D) + "\n")

    hp = os.path.join(ROOT, "showcase.html")
    page = open(hp, encoding="utf-8").read()
    page = put_block(page, "<!-- card-385:begin -->", "<!-- card-385:end -->", card_html(svgs), '<h2 class="section">More pictures</h2>', "showcase.html")
    overlays = "".join(f'<a class="lightbox" id="big-art-{n}" href="#art-{n}" aria-label="close"><img src="art/{n}.svg" alt="{html.escape(a)}"></a>'
                       for n, a in (("no_three_ladder", "The 61 near misses of the paper's two tables, by size"),
                                    ("no_three_steps", "Evenly spaced powerful numbers by size and step; one family climbs a ray")))
    page = put_block(page, "<!-- card-385-overlays:begin -->", "<!-- card-385-overlays:end -->", overlays, "</body></html>", "showcase.html")
    open(hp, "w", encoding="utf-8").write(page)

    mp = os.path.join(ROOT, "showcase.md")
    md = open(mp, encoding="utf-8").read()
    md = put_block(md, "<!-- card-385:begin -->", "<!-- card-385:end -->", card_md(names), "## More pictures", "showcase.md")
    open(mp, "w", encoding="utf-8").write(md)

    nav = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "showcase_nav.py"), hp], capture_output=True, text=True)
    if nav.returncode != 0:
        sys.exit("showcase_nav.py failed: " + (nav.stderr or nav.stdout)[:400])
    print(f"card 385 written: {len(FORMULAS)} formulas, 2 pictures, showcase.html {len(page):,} characters, showcase.md {len(md):,} characters; {nav.stdout.strip()[:160]}")


if __name__ == "__main__":
    main()
