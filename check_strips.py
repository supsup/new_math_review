"""Verify A strip of light by completing signed intervals, without searching fleets.

From this directory run python3 -ISB check_strips.py. Standard library only.
Column 0 is at the left. A row word lists coefficients in ascending order.
"""

from itertools import combinations, product
from pathlib import Path


def require(value, why):
    if not value:
        raise ValueError(why)


def intervals(size):
    """All nonempty constant-sign strips in the given number of gap positions."""
    for start, stop in combinations(range(size + 1), 2):
        for sign in (1, -1):
            yield tuple(sign * (start <= j < stop) for j in range(size))


# Build (y-1)(x-y)(xy-1)(x^2-y) directly as a product of signed binomials.
def stencil():
    edges = (((0, 1), (0, 0)), ((1, 0), (0, 1)),
             ((1, 1), (0, 0)), ((2, 0), (0, 1)))
    out = [[0] * 5 for _ in range(5)]
    for sides in product((0, 1), repeat=4):
        cols, rows = zip(*(edge[i] for edge, i in zip(edges, sides)))
        out[sum(rows)][sum(cols)] += (-1) ** sum(sides)
    return tuple(tuple(line) for line in out)


K = stencil()
require(K[0] == (0, 0, 0, 1, 0), "leading x^3")
require(all(K[j] == K[4-j][::-1] for j in range(5)), "half-turn symmetry")


def strip(words, row):
    width = len(words[0]) + 4
    gaps = [0] * width
    for i, word in enumerate(words):
        if 0 <= row - i < len(K):
            for j, k in enumerate(K[row - i]):
                for pos, coefficient in enumerate(word):
                    gaps[j + pos] += k * coefficient
    return tuple(gaps)


def difference(gaps):
    return tuple(a - b for a, b in zip(gaps + (0,), (0,) + gaps))


def prefixes(n, depth):
    """Keep every partial Q consistent with the rows read so far."""
    width = n - 5
    edges = tuple(intervals(n - 4))
    allowed = tuple(intervals(n - 1))
    states = [(a,) for a in intervals(width) if 1 in a]
    counts = [len(states)]
    for i in range(1, depth):
        later = []
        for words in states:
            known = strip(words, i)
            for target in allowed:
                delta = tuple(t - b for t, b in zip(target, known))
                if any(delta[:3]) or delta[-1]:
                    continue
                new = words + (delta[3:-1],)
                require(strip(new, i) == target, "strip reconstruction")
                if not all(any(edge[:len(new)] == tuple(w[j] for w in new)
                               for edge in edges) for j in (0, -1)):
                    continue
                tips = [(j, x) for r in range(i + 1)
                        for j, x in enumerate(difference(strip(new, r))) if x]
                if len(set(tips)) == len(tips):
                    later.append(new)
        states = later
        counts.append(len(states))
    return counts, states


def pack(word):
    letters = {-2: "w", -1: "m", 0: "0", 1: "1", 2: "2"}
    return "".join(letters[n] for n in word)


def from_page():
    text = Path(__file__).with_name("a-strip-of-light.md").read_text(encoding="utf-8")
    data = text.split("|---:|---|---|---|---|", 1)[1].strip().split("\n\n", 1)[0]
    groups = []
    for i, line in enumerate(data.splitlines(), 1):
        fields = tuple(col.strip() for col in line.split("|")[1:-1])
        key, a, b, c, ds = fields
        require(str(i) == key, "row number")
        groups.append(((a, b, c), tuple(ds.split(", "))))
    return groups


def check_short_sides():
    """Check every possible complete Q on six and seven by its first rows."""
    for n in (6, 7):
        counts, words = prefixes(n, n - 4)
        possible = set(intervals(n - 1))
        require(not any(all(strip(q, i) in possible for i in range(n)) for q in words),
                "a short square survived all its strips")
        print("Side", n, "prefix counts", *counts, "then none.")


def check_print(middle):
    """Compare all printed gap labels and signed circles with the three joins."""
    import xml.etree.ElementTree as ET

    file = Path(__file__).with_name("art") / "a-strip-of-light.svg"
    root = ET.parse(file).getroot()
    tracks = [("Example", (0, 0, 0, -1, -1, -1, 0, 0))]
    tracks.extend((f"({i}, {j})", gaps) for i, j, _, gaps in sorted(middle))
    for i, (name, gaps) in enumerate(tracks):
        g = root.find(f'{{*}}g[@id="wake-{i}"]')
        require(g is not None, "missing strip")
        require(g.findtext('{*}text[@class="names"]') == name, "strip name")
        values = tuple(int(a.text.replace("−", "-"))
                       for a in g.findall('{*}text[@class="digit"]'))
        require(values == gaps, "printed gaps")
        marks = [(m.get("transform"), m.find("{*}path").get("d"))
                 for m in g.findall("{*}g")]
        # Gaps are 105 units apart. Each step in the running total
        # raises the beam by 43 units. The mark sits halfway up the step.
        heights = (0,) + gaps + (0,)
        y = [125 - 21.5 * (a + b) for a, b in zip(heights, heights[1:])]
        expected = [(f"translate({280 + 105 * col} {y[col]})",
                     "M-7 0H7M0-7V7" if sign == 1 else "M-7 0H7")
                    for col, sign in enumerate(difference(gaps)) if sign]
        require(marks == expected, "printed positions and signs")
        require(len(marks) == (2 if i == 0 else 4), "number of changes")
    print("Print. Four rows and their changes agree.")


def check_nine():
    counts, rows = prefixes(9, 4)
    require(counts == [10, 28, 46, 37], "prefix counts")
    page = from_page()
    indices = {letters: i for i, (letters, _) in enumerate(page, 1)}
    require(len(page) == len(indices) == 15, "one row per prefix")
    listed = [abc + (d,) for abc, ds in page for d in ds]
    require(sorted(listed) == sorted(tuple(map(pack, w)) for w in rows),
            "table differs from the complete set of feasible prefixes")
    print("Nine. Prefix counts", *counts, "in", len(page), "groups on the page.")
    ordered = set()
    middle = set()
    for q, other in product(rows, repeat=2):
        a, b, c, d = q
        aa, bb, cc, dd = other
        i, j = (indices[tuple(map(pack, v[:3]))] for v in (q, other))
        for sign in (1, -1):
            def flip(word):
                return tuple(sign * x for x in reversed(word))

            if c != flip(cc):
                continue
            ordered.add((i, j, sign, d == flip(bb), dd == flip(b)))
            if d != flip(bb) or dd != flip(b):
                continue
            gaps = strip(q + (flip(aa),), 4)
            require(gaps[0] == -1 and gaps[-1] == 1, "middle row endpoints")
            middle.add((i, j, sign, gaps))

    summary = {}
    for i, j, sign, left, right in ordered:
        if i <= j:
            u, v = summary.get((i, j, sign), (False, False))
            summary[i, j, sign] = (u or left, v or right)
    text = Path(__file__).with_name("a-strip-of-light.md").read_text(encoding="utf-8")
    table = text.split("| Table rows | s | Which side fails the D check |", 1)[1]
    lines = table.strip().split("\n\n", 1)[0].splitlines()[1:]
    calculated = []
    for (i, j, sign), (left, right) in sorted(summary.items()):
        failed = {(True, True): "neither", (False, False): "both",
                  (False, True): str(i), (True, False): str(j)}
        s = "−" if sign == -1 else "+"
        calculated.append(f"| {i} and {j} | {s} | {failed[left, right]} |")
    require(len(lines) == 8 and lines == calculated, "D compatibility table")
    require(len(middle) == 3 and {(i, j, s) for i, j, s, _ in middle}
            == {(3, 6, -1), (6, 3, -1), (5, 5, -1)}, "all ordered joins")
    check_print(middle)
    for i, j, s, gaps in sorted(middle):
        print("Top", i, "bottom", j, "sign", s, "middle gaps", *gaps)


def check_eight():
    # First check the hand table, without pruning by the column prefixes of Q.
    ab = {}
    abc = set()
    for a in intervals(3):
        if -1 in a:
            continue
        for mid in intervals(7):
            base = strip((a,), 1)
            offset = tuple(t - v for t, v in zip(mid, base))
            b = offset[3:6]
            if strip((a, b), 1) != mid:
                continue
            ab.setdefault(pack(a), set()).add(pack(b))
            for last in intervals(7):
                base = strip((a, b), 2)
                c = tuple(t - v for t, v in zip(last, base))[3:6]
                if strip((a, b, c), 2) != last:
                    continue
                endpoints = [(j, s) for line in (strip((a,), 0), mid, last)
                             for j, s in enumerate(difference(line)) if s]
                if len(set(endpoints)) == 6:
                    require(any(c), "C cannot vanish")
                    abc.add((pack(a), pack(b)))
    require(ab == {"100": {"000", "00m", "010", "110"},
                   "010": {"000", "001", "011", "111"},
                   "001": {"000", "100", "110", "111"},
                   "011": {"111"}}, "H1 options")
    require(abc == {("100", "010"), ("010", "000"), ("001", "000"),
                    ("011", "111")}, "H2 and column checks")
    # Complete Q directly, without using the half-turn or the hand argument.
    _, rows = prefixes(8, 4)
    valid = set(intervals(7))
    for q in rows:
        if all(strip(q, r) in valid for r in range(8)):
            tips = [difference(strip(q, r)) for r in range(8)]
            require(any(col.count(1) != 1 or col.count(-1) != 1
                        for col in zip(*tips)), "unexpected disjoint pair")
    print("Eight. Table agrees. No disjoint charts.")


if __name__ == "__main__":
    check_short_sides()
    check_eight()
    check_nine()
