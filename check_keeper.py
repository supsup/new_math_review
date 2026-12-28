"""Independent integer checks for What the keeper cannot see.

Run with Python 3.8+ and the standard library. No inputs, writes or network.
Use --nine to include 9! arrangements in the table. The two odd witnesses
are checked with or without it. Every failing check raises, also under -O.
"""

import argparse
from collections import Counter
from itertools import permutations, product
from math import factorial, gcd


A = (2, 4, 1, 3)
B = (3, 1, 4, 2)
WITNESSES = {
    4: (A, B),
    6: ((3, 1, 2, 5, 6, 4), (2, 3, 1, 6, 4, 5)),
    9: ((2, 6, 1, 9, 5, 8, 4, 7, 3), (3, 1, 8, 4, 9, 7, 5, 2, 6)),
    11: ((10, 2, 5, 6, 4, 1, 11, 9, 7, 3, 8), (3, 11, 7, 4, 2, 5, 9, 1, 10, 8, 6)),
}
# Matching diagonal books and also matching every line 2r + c = constant.
WIND = {
    10: ((5, 7, 2, 8, 10, 1, 3, 9, 4, 6),
         (6, 3, 7, 9, 1, 10, 2, 4, 8, 5)),
    11: ((7, 11, 6, 2, 9, 5, 10, 8, 3, 1, 4),
         (10, 6, 3, 7, 11, 9, 5, 1, 8, 4, 2)),
    12: ((5, 6, 2, 3, 4, 1, 12, 9, 10, 11, 7, 8),
         (6, 3, 4, 5, 1, 2, 11, 12, 8, 9, 10, 7)),
    13: ((9, 13, 8, 11, 7, 4, 2, 12, 10, 6, 3, 1, 5),
         (12, 7, 11, 8, 6, 13, 3, 10, 1, 5, 9, 4, 2)),
    14: ((7, 4, 6, 3, 5, 1, 2, 13, 14, 10, 12, 9, 11, 8),
         (6, 7, 3, 5, 2, 4, 1, 14, 11, 13, 10, 12, 8, 9)),
    15: ((6, 3, 4, 5, 1, 2, 11, 14, 8, 9, 15, 12, 7, 13, 10),
         (5, 6, 2, 3, 4, 1, 12, 9, 15, 10, 7, 13, 14, 8, 11)),
    16: ((10, 12, 9, 11, 3, 1, 4, 2, 14, 16, 13, 15, 7, 5, 8, 6),
         (11, 9, 12, 10, 2, 4, 1, 3, 15, 13, 16, 14, 6, 8, 5, 7)),
    17: ((6, 3, 8, 5, 1, 7, 2, 4, 13, 16, 10, 11, 17, 14, 9, 15, 12),
         (5, 7, 2, 8, 4, 1, 6, 3, 14, 11, 17, 12, 9, 15, 16, 10, 13)),
    18: ((6, 3, 9, 4, 1, 7, 8, 2, 5, 14, 17, 11, 12, 18, 15, 10, 16, 13),
         (5, 8, 2, 3, 9, 6, 1, 7, 4, 15, 12, 18, 13, 10, 16, 17, 11, 14)),
    19: ((6, 3, 8, 5, 1, 7, 2, 4, 17, 14, 11, 18, 12, 9, 19, 15, 16, 10, 13),
         (5, 7, 2, 8, 4, 1, 6, 3, 15, 18, 12, 13, 9, 19, 16, 10, 17, 14, 11)),
}

# Charts, distinct books, unordered matching pairs, disjoint pairs, largest family.
TABLE = [
    None, (1, 1, 0, 0, 1), (2, 2, 0, 0, 1), (6, 6, 0, 0, 1),
    (24, 23, 1, 1, 2), (120, 115, 5, 0, 2), (720, 674, 46, 16, 2),
    (5040, 4718, 322, 0, 2), (40320, 37371, 3084, 356, 6),
    (362880, 335435, 29300, 88, 12),
]


def require(test, label):
    if not test:
        raise ValueError(label)


def logbook(fleet):
    # A tuple with a repeated entry counts that diagonal more than once.
    points = tuple(enumerate(fleet, 1))
    return (sorted(r + c for r, c in points), sorted(r - c for r, c in points))


def apart(p, q):
    return len(p) == len(q) and all(x != y for x, y in zip(p, q))


def verify(pair, n, directions=()):
    p, q = pair
    for chart in pair:
        require(sorted(chart) == list(range(1, n + 1)), "not a permutation")
    require(apart(p, q), "shared occupied berth")
    require(logbook(p) == logbook(q), "different diagonal counts")
    for a, b in directions:
        def counts(chart):
            return Counter(b * r - a * c for r, c in enumerate(chart, 1))
        require(counts(p) == counts(q), ("different line counts", a, b))


def census(n):
    # Compact keys keep each multiplicity. Each chart appears once.
    books = {}
    charts = pairs = disjoint = largest = fifth = 0

    def wind(chart):
        return sorted(2 * r + c for r, c in enumerate(chart, 1))

    for p in permutations(range(1, n + 1)):
        charts += 1
        sums, diffs = logbook(p)
        key = bytes(sums) + bytes(d + n for d in diffs)
        group = books.setdefault(key, [])
        pairs += len(group)
        for q in group:
            moved = apart(p, q)
            disjoint += moved
            if wind(p) == wind(q):
                fifth += 1
                require(not moved, ("disjoint on five directions", n, p, q))
        group.append(bytes(p))
        largest = max(largest, len(group))
    result = charts, len(books), pairs, disjoint, largest
    require(charts == factorial(n) and result == TABLE[n], ("table", n, result))
    require(fifth == {7: 1, 8: 8, 9: 68}.get(n, 0), ("fifth", n, fifth))
    return result + (fifth,)


def difference(p, q):
    # x counts columns and y counts rows, starting at 0.
    d = Counter((c - 1, r) for r, c in enumerate(p))
    d.subtract((c - 1, r) for r, c in enumerate(q))
    return {k: v for k, v in d.items() if v}


def ring():
    # Each binomial is its positive term minus its negative term.
    factors = [((1, 0), (0, 0)), ((0, 1), (0, 0)),
               ((1, 0), (0, 1)), ((1, 1), (0, 0))]
    result = {(0, 0): 1}
    for positive, negative in factors:
        nxt = Counter()
        for (x, y), sign in result.items():
            for point, scale in [(positive, 1), (negative, -1)]:
                nxt[x + point[0], y + point[1]] += scale * sign
        result = {k: v for k, v in nxt.items() if v}
    require(result == difference(B, A), "orientation of the ring")
    return result


def check_signed_moves(k):
    p, q = WITNESSES[6]
    total = Counter()
    for shift in range(3):
        for (x, y), value in k.items():
            total[x + shift, y + shift] += value
    require({k: v for k, v in total.items() if v} == difference(p, q), "three rings")
    widths = [max(p[i:i+4]) - min(p[i:i+4]) + 1 for i in range(3)]
    require(widths == [5, 6, 5], "no legal first move")
    for i in range(4):
        for j in range(4 - i):
            require(sum(v * x**i * y**j for (x, y), v in k.items()) == 0, (i, j))
    require(sum(v * x * y**3 for (x, y), v in k.items()) == -6, "first fare")


def masks(k):
    # Independent of the permutation search. Enumerate the 16 ring switches
    # by Gray code, updating just the eight changed cells at each step.
    flips = [tuple((y + i, x + j) for x, y in k) for i, j in product(range(4), repeat=2)]
    board = [[0] * 7 for _ in range(7)]
    rows, cols = [0] * 7, [0] * 7
    counts = [0] * 4
    near = set()
    for step in range(1 << 16):
        if step:
            for r, c in flips[(step & -step).bit_length() - 1]:
                change = 1 - 2 * board[r][c]
                board[r][c] += change
                rows[r] += change
                cols[c] += change
        if rows != [2] * 7:
            continue
        counts[0] += 1
        for i in range(3):
            if cols[i] != 2 or cols[6 - i] != 2:
                break
            counts[i + 1] += 1
            if i == 1:
                near.add(tuple(tuple(j + 1 for j, v in enumerate(row) if v) for row in board))
    sample = ((3, 4), (3, 4), (1, 4), (2, 7), (4, 6), (1, 7), (2, 6))
    mirror = tuple((8 - b, 8 - a) for a, b in sample)
    require(counts == [156, 32, 4, 0], ("seven", counts))
    require(near == {sample, sample[::-1], mirror, mirror[::-1]}, "four reflections")
    print("Seven, successive filters", counts)


def join(p, q):
    return tuple(p) + tuple(len(p) + v for v in q)


def build(n):
    start = {0: 4, 1: 9, 2: 6, 3: 11}[n % 4]
    require(n >= start, "no witness at this size")
    p, q = WITNESSES[start]
    for _ in range((n - start) // 4):
        p, q = join(p, A), join(q, B)
    return p, q


def paired(m, gap):
    return [(base + j, base + gap + j)
            for base in range(0, m, 2 * gap) for j in range(gap)]


def new_direction(pair, a, b):
    """(a,b) measures the step along a line in rows, columns."""
    require(a > 0 and b != 0, "choose a positive row step and a nonzero column step")
    size = len(pair[0])
    m = 2 * a * abs(b) // gcd(a, abs(b))
    blocks = [None] * m
    for (i, j), (u, v) in zip(paired(m, a), paired(m, abs(b))):
        if b < 0:
            u, v = v, u
        blocks[i] = u, 0
        blocks[j] = v, 1
    return tuple(tuple(size * col + c for col, swap in blocks for c in pair[k ^ swap])
                 for k in (0, 1))


def check_wind():
    for n in range(10, 101):
        p, q = WIND[10 + n % 10]
        for _ in range(n // 10 - 1):
            p, q = join(p, WIND[10][0]), join(q, WIND[10][1])
        verify((p, q), n, [(1, -2)])
    pair = new_direction((A, B), 1, -2)
    require(pair == WIND[16], "block chart")
    verify(pair, 16, [(1, -2)])
    hits = [[(r, c) for r, c in enumerate(p, 1) if 2 * r + c == 13] for p in pair]
    require(hits == [[(5, 3), (6, 1)], [(1, 11), (2, 9)]], "wind illustration")
    print("Side 16, line 2r+c=13", hits)
    # More than one extra direction, including opposite signs and a nonunit step.
    pair = new_direction(pair, 2, 3)
    verify(pair, 192, [(1, -2), (2, 3)])
    # A control that satisfies all four original books but fails the new one.
    try:
        verify((A, B), 4, [(1, -2)])
    except ValueError as exc:
        require(exc.args == (("different line counts", 1, -2),), "unexpected refusal")
    else:
        raise ValueError("wind did not distinguish the starting pair")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nine", action="store_true", help="also group all 362,880 charts on nine")
    args = parser.parse_args()
    print("Side  Charts  Books  Pairs  Disjoint  Largest  Also-with-wind")
    for n in range(1, 10 if args.nine else 9):
        print(n, *census(n))
    for n, pair in WITNESSES.items():
        verify(pair, n)
    for n in range(8, 101):
        verify(build(n), n)
    k = ring()
    check_signed_moves(k)
    doubled = difference(join(B, A), join(A, B))
    for i in range(5):
        for j in range(5 - i):
            require(sum(v * x**i * y**j for (x, y), v in doubled.items()) == 0, (i, j))
    require(sum(v * x * y**4 for (x, y), v in doubled.items()) == 96, "next fare")
    masks(k)
    check_wind()
    print("All checks passed, including the negative control.")


if __name__ == "__main__":
    main()
