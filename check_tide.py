"""Check the puzzles in Turn of the tide. Run python3 -ISB check_tide.py.

Keep the two Markdown pages, art and check_strips.py next to this file.
All chart coordinates are zero-based here, one-based on the page and print.
"""

from collections import defaultdict
from pathlib import Path
import runpy
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent


def require(value, why):
    if not value:
        raise ValueError(why)


def check(pair):
    a, b = pair
    n = len(a)
    for v in pair:
        require(sorted(v) == list(range(n)), "permutation")
    require(all(x != y for x, y in zip(a, b)), "disjoint")
    for k in (-1, 1, 2):
        def tally(p):
            return sorted(k*r + c for r, c in enumerate(p))

        require(tally(a) == tally(b), f"line with row weight {k}")


def turn(p):
    return tuple(len(p) - 1 - x for x in reversed(p))


def direct(n, exchanged=False):
    """Fill rows, closing each named line at its last possible berth.

    If exchanged, require the half-turn to exchange the charts, so each
    choice also fills the opposite row. No polynomial calculation here.
    """
    end = n - 1
    sums, diffs, wind = [0]*(2*n), [0]*(2*n), [0]*(3*n)
    a, b = [None]*n, [None]*n
    answers = set()
    visits = 0

    def mark(r, c, sign):
        sums[r + c] += sign
        diffs[r - c + end] += sign
        wind[2*r + c] += sign

    def fill(r, left, right):
        nonlocal visits
        visits += 1
        if not left:
            if not (any(sums) or any(diffs) or any(wind)):
                pair = tuple(a), tuple(b)
                check(pair)
                require(not exchanged or turn(pair[0]) == pair[1], "half-turn")
                require(pair not in answers, "duplicate pair")
                answers.add(pair)
            return

        # At column c a positive imbalance needs the second chart here.
        # A zero needs neither chart, because they may never share a berth.
        xs, ys = left, right
        for c, value in ((0, sums[r]), (end, diffs[r]),
                         (0, wind[2*r]), (1, wind[2*r+1])):
            if abs(value) > 1:
                return
            xs = xs & {c} if value == -1 else xs - {c}
            ys = ys & {c} if value == 1 else ys - {c}
            if not xs or not ys:
                return
        for x in xs:
            for y in ys:
                if x == y or (r == 0 and x > y):
                    continue
                slots = [(r, x, y)]
                if exchanged:
                    u, v = end - y, end - x
                    if r == end - r:
                        if x != u:
                            continue
                    elif u == x or u not in left or v not in right:
                        continue
                    else:
                        slots.append((end-r, u, v))
                for i, j, k in slots:
                    a[i], b[i] = j, k
                    mark(i, j, 1)
                    mark(i, k, -1)
                fill(r+1, left - {j for _, j, _ in slots},
                     right - {k for _, _, k in slots})
                for i, j, k in slots:
                    mark(i, j, -1)
                    mark(i, k, 1)

    fill(0, set(range(n)), set(range(n)))
    return visits, answers


def by_strips(n):
    """Join two normalized prefixes. Their common words must agree."""
    tools = runpy.run_path(str(HERE / "check_strips.py"))
    depth = n - 6
    common = 2*depth - (n-4)
    counts, halves = tools["prefixes"](n, depth)
    strips = set(tools["intervals"](n-1))
    endings = defaultdict(list)
    for front in halves:
        for sign in (-1, 1):
            rear = tuple(tuple(sign*x for x in reversed(word))
                         for word in reversed(front))
            endings[rear[:common]].append(rear[common:])
    matches = 0
    answers = set()
    for front in halves:
        for tail in endings[front[-common:]]:
            matches += 1
            q = front + tail
            rows = [tools["strip"](q, i) for i in range(n)]
            if not all(row in strips for row in rows):
                continue
            marks = [tools["difference"](row) for row in rows]
            a, b = (tuple(row.index(sign) for row in marks) for sign in (1, -1))
            if len(set(a)) == n and len(set(b)) == n:
                check((a, b))
                require(a[0] < b[0] and (a, b) not in answers, "normalization")
                answers.add((a, b))
    return counts, matches, answers


def changes(line):
    return sum((a > 0) != (b > 0) for a, b in zip(line, line[1:]))


def rims(pair):
    def inverse(p):
        return tuple(p.index(i) for i in range(len(p)))

    a, b = pair
    d = [x-y for x, y in zip(a, b)]
    e = [x-y for x, y in zip(inverse(a), inverse(b))]
    for values in (d, e):
        require(changes(values) >= 4, "too few changes")
        for degree in range(4):
            require(sum(i**degree*v for i, v in enumerate(values)) == 0, "moment")
    require(sum(e[::2]) == sum(e[1::2]) == 0, "even and odd columns")
    return d, e


def check_board(g, letter, pair):
    """Read the print itself, even the small symbols outside the board."""
    a, b = pair
    d, e = rims(pair)
    n = len(a)
    step = {10: 34, 11: 31}[n]
    labels = [t.text for t in g.findall("{*}text")]
    require(labels == [letter, f"{n} × {n}",
                       f"{changes(d)} DOWN   {changes(e)} ACROSS"], "rim caption")
    marks = g.find("{*}g").findall("{*}g")
    require(len(marks) == 4*n, "mark count")

    def verify(i, x, y, sign, scale):
        mark = marks[i]
        pos = f"translate({x} {y}) scale({scale})"
        require(mark.get("transform") == pos, "mark position")
        glyph = mark[0]
        if sign > 0:
            require(glyph.tag.endswith("}circle") and glyph.get("fill") == "#93f1d7",
                    "missing circle")
        else:
            require(glyph.get("d") == "M0-13L12 0 0 13 -12 0Z" and
                    glyph.get("fill") == "#ffab6d", "missing diamond")

    for r in range(n):
        def centre(i):
            return f"{(i+0.5)*step:g}"

        edge = step*n+19
        verify(2*r, centre(a[r]), centre(r), 1, 1)
        verify(2*r+1, centre(b[r]), centre(r), -1, 1)
        verify(2*(n+r), edge, centre(r), d[r], 0.55)
        verify(2*(n+r)+1, centre(r), edge, e[r], 0.55)
    print(letter, changes(d), "down", changes(e), "across")


def read_examples():
    text = (HERE / "turn-of-the-tide.md").read_text(encoding="utf-8")
    lines = text.split("| Pair | Circles | Diamonds |", 1)[1]
    result = {}
    for line in lines.strip().split("\n\n", 1)[0].splitlines()[1:]:
        label, *charts = [s.strip() for s in line.split("|")[1:-1]]
        require(label not in result, "duplicate label")
        pair = tuple(tuple(int(i)-1 for i in v.split()) for v in charts)
        check(pair)
        result[label] = pair
    require(list(result) == list("ABCDEFG") + ["12", "15"], "labels")
    return result, text


def main():
    examples, page = read_examples()
    root = ET.parse(HERE / "art" / "turn-of-the-tide.svg").getroot()
    for x, y in zip("ABCDEFG", "ACBDEGF"):
        pair = examples[x]
        g = root.find(f'{{*}}g[@id="chart-{x}"]')
        check_board(g, x, pair)
        turned = tuple(map(turn, pair))
        require(turned == (examples[y][::-1] if x in "BC" else examples[y]),
                "rotation key")

    for n, letters, sizes, joins in (
        (10, "ABCDE", [15, 82, 193, 232], 91),
        (11, "FG", [21, 209, 701, 1331, 1316], 32)
    ):
        counts, matches, found = by_strips(n)
        require(counts == sizes and matches == joins, "join counts")
        calls, other = direct(n)
        require(len(found) == len(letters) and
                found == other == {examples[x] for x in letters}, "pair census")
        values = ", ".join(map(str, counts))
        line = f"| {n} | {values} | {matches} | {len(found)} |"
        require(page.splitlines().count(line) == 1, "prefix counts on page")
        require(f"{calls:,}" in page, "direct count on page")
        print(n, "prefixes", *counts, "joins", matches, "row calls", calls,
              "pairs", len(found))

    # On smaller sides use the lower bound from A strip of light.
    for n in (12, 15):
        a, b = examples[str(n)]
        require(len(a) == n and turn(a) == b, "half-turn example")
        rims((a, b))
    visits, possible = direct(13, exchanged=True)
    require(not possible, "unexpected exchange on thirteen")
    require(f"{visits:,}" in page, "half-turn count on page")
    print("Thirteen.", visits, "row calls, no half-turn exchange.")
    print("Twelve and fifteen. Both exchanges verified.")


if __name__ == "__main__":
    main()
