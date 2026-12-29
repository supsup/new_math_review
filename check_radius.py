"""A small independent model of a finite staircase. Run with Python 3.9+.

See the pencil proof for definitions. Exact rational samples alone cannot prove
an identity on the real line. No source, data or library from the rewrite enters.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product


def radius(p, t):
    r = 0
    while p ** (r + 1) <= t:
        r += 1
    return r


def step(x, turn, p):
    k, u = x
    return turn[k], u / p


def count_above(x, turn, p, f, r):
    k, u = x
    a = 0
    for _ in range(r):
        k, u = turn.index(k), u * p
        a += f.get((k, u), 0)
    return a


def slopes(x, turn, p, t, f, r, size):
    # Maxima over the terms in the supremum. Once u <= 1 the rest vanish.
    s = [F(0)] * size
    while x[1] > 1:
        d = count_above(x, turn, p, f, r) + f.get(x, 0)
        for i in range(size):
            if i < d:
                s[i] = max(s[i], min(x[1], t))
        x = step(x, turn, p)
    return s


def columns(s):
    return [sum(s[j:]) for j in range(len(s))]


def clipped(h, u, size):
    assert len(h) <= size
    return [min(a, u) if u > 1 else F(0) for a in h + [F(0)] * (size-len(h))]


def remaining_pairs(h, u):
    # Label equal pebbles separately. Include each diagonal cell.
    return sum(min(a, b) for i, a in enumerate(h) for b in h[i:]
               if max(a, b) <= u)


def play(x, turn, p, t, f, r, size):
    y = step(x, turn, p)
    u = x[1]
    a = count_above(x, turn, p, f, r)
    b = f.get(x, 0)
    c = count_above(y, turn, p, f, r)
    s = slopes(x, turn, p, t, f, r, size)
    z = slopes(y, turn, p, t, f, r, size)
    here, below = columns(s), columns(z)
    g, moved = sum(here[a:]), sum(below[c:])
    read = sum(here[:b])
    rect = b * a * u
    return read + moved - rect - g, (a, b, c, s, z, here, below, g, moved, read, rect)


def orbit(k, top, turn, p):
    # Independent forward enumeration. Include the first step at or below 1.
    u = top
    while u > 1:
        yield k, u
        k = turn[k]
        u /= p
    yield k, u


def check(points, turn, p, t, f, n, stats):
    r = radius(p, t)
    size = n * (r + 1)
    assert set(f) <= set(points)
    assert all(1 < u <= t and 0 <= v <= n for (_, u), v in f.items())
    h = sorted((u for (_, u), v in f.items() for _ in range(v)), reverse=True)
    reads = rectangles = 0
    for index, x in enumerate(points):
        u = x[1]
        gap, data = play(x, turn, p, t, f, r, size)
        assert gap == 0, (gap, x, turn, p, t, f)
        a, b, c, s, z, here, below, g, moved, read, rect = data
        d = a + b
        # Find the top slot from the forward list, without stepping backward.
        omitted = f.get(points[index-r], 0) if index >= r else 0
        assert c + omitted == d <= size
        assert not omitted or (u/p < 1 and not any(z))
        assert s == clipped(h, u, size) and z == clipped(h, u/p, size)
        assert s[d:] == z[d:] and g == remaining_pairs(h, u)
        assert moved == remaining_pairs(h, u/p)
        assert all(here[j] == a*u + here[a+j] for j in range(b))
        assert gap == sum(below[c:d])
        if u > 1:
            assert a == sum(v > u for v in h)
            assert all(v == min(t, u) for v in s[:d])
        if index == 0:
            start = g
        reads += read
        rectangles += rect
        stats['points'] += 1
        stats['forgot'] += int(c < d)
        stats['overlap'] += int(0 < a < b)
        stats['at_one'] += int(u == 1)
        stats['at_p'] += int(u == p)
        stats['at_t'] += int(u == t)
        stats['at_pt'] += int(u == p*t)
    assert rectangles == sum(v for u in h for v in h if u > v)
    assert start == remaining_pairs(h, points[0][1])
    assert moved == 0 and reads == start + rectangles
    stats['chains'] += 1
    return start, reads, rectangles

def start_levels(p, t):
    # Choose one point of each sampled ray in the open-closed strip (t, p*t].
    anchors = set()
    for y in (1, p, t, p*t, F(4, 3), p-F(1, 3), p+F(1, 3),
              t-F(1, 3), t+F(1, 3), F(3, 2), F(5, 2)):
        u = F(y)
        while u <= t:
            u *= p
        while u > p*t:
            u /= p
        assert t < u <= p*t
        anchors.add(u)
    return sorted(anchors)


def controls():
    # Red 3 sees blue 6 looking UP. The forward rotation instead sees green 6.
    red, green, blue = 0, 1, 2
    turn = (green, blue, red)
    f = {(red, F(3)): 1, (blue, F(6)): 1}
    def total(direction):
        return sum(f.get((k, F(3)), 0)*count_above((k, F(3)), direction, 2, f, 2)
                   for k in range(3))
    assert (total(turn), total((blue, red, green))) == (1, 0)
    # Filled sheet restricted to this orbit. Keep N, deliberately shorten R.
    full = {(0, F(3)): 1, (0, F(3, 2)): 1}
    gaps = [play((0, F(3)), (0,), 2, 4, full, r, 3)[0] for r in (2, 0)]
    assert gaps == [0, F(3, 2)]
    print("backward / forward pairs 1 / 0, stated / shortened gaps", *(str(q) for q in gaps))


def sharp_threshold():
    # The last higher pebble is at t. Use the smallest allowed dimension.
    stats = Counter()
    for p in (2, 3, 4, 5):
        for r in range(5):
            for extra in (-1, 0, 1, p, p**2):
                t = p**(r+1) + extra
                u = F(t, p**r)
                v = u / p
                f = {(0, F(t)): 1} if t > 1 else {}
                if v > 1:
                    f[0, v] = 1
                gap, data = play((0, u), (0,), p, t, f, r, r+1)
                a, b, c, s, z, here, below, *_ = data
                assert gap == sum(below[c:a+b])
                if extra <= 0:
                    assert gap == 0 and not any(z)
                    stats['equals' if extra == 0 else 'below'] += 1
                else:
                    assert (a+b, c) == (1, 0) and gap == v and below[0] == v
                    stats['above'] += 1
    # When t=p^k the spare step can be checked even if many levels repeat.
    for p in (2, 3, 4):
        for k in range(1, 5):
            t = p**k
            points = list(orbit(0, F(t), (0,), p))
            for counts in product(range(3), repeat=k):
                f = dict(zip(points[:-1], counts))
                for x in points:
                    short, a = play(x, (0,), p, t, f, k-1, 2*k)
                    full, b = play(x, (0,), p, t, f, k, 2*(k+1))
                    assert short == full == 0
                    # For u <= 1 the visible counts can differ. Compare prices
                    # and every actual payment, not the counts.
                    for j in (3, 4, 5, 6):
                        assert a[j]+[0, 0] == b[j]
                    assert a[7:] == b[7:]
                    stats["compared"] += 1
    print("threshold samples", dict(sorted(stats.items())))


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    stats = Counter()
    for p in (2, 3, 5):
        for t in sorted({1, p-1, p, p+1, p*p-1, p*p, p*p+1, 6}):
            for top in start_levels(p, t):
                levels = list(orbit(0, top, (0,), p))
                slots = len(levels) - 2
                for counts in product(range(3), repeat=slots):
                    totals = set()
                    for turn in ((0,), (1, 0), (1, 2, 0), (2, 0, 1), (0, 2, 1)):
                        chain = list(orbit(0, top, turn, p))
                        f = dict(zip(chain[1:-1], counts))
                        totals.add(check(chain, turn, p, t, f, 2, stats))
                    assert len(totals) == 1
    assert all(stats[key] > 0 for key in ('forgot', 'at_p', 'at_t', 'at_one', 'at_pt', 'overlap'))
    for u in (F(-1), F(0), F(1), F(4)):
        for n in (0, 2):
            assert play((0, u), (0,), 2, 0, {}, 0, n)[0] == 0
    print("regular samples", dict(sorted(stats.items())), "plus 8 empty t=0 cases")
    controls()
    sharp_threshold()


if __name__ == '__main__':
    main()
