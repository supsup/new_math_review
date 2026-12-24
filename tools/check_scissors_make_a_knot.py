#!/usr/bin/env python3
"""The separate checker of scissors_make_a_knot.html (Confluence; family 306 of openai/math).

Usage:  python3 -I tools/check_scissors_make_a_knot.py                  the page's table, found by other ways
        python3 -I tools/check_scissors_make_a_knot.py --values FILE    and compared with what the page itself computed; FILE holds
                                                                        the output of  JSON.stringify(window.__card.facts)  on the open page
        (--page FILE checks another copy of the page, for trying out broken ones)

It shares no code with the page. It takes from it only the shape: the line that defines the band must be the one this program was
written for, and the width, the opening and the three heights are read from the page.

What it does differently. The page counts signed crossings in slanting pictures of polygons, takes the determinant of the knot from
such a picture, adds up solid angles for the coiling (writhe) and small turns of a drawn direction for the twisting (twist). Here:
  linking   Gauss's double integral over the two curves (1833), with exact derivatives, midpoint rule;
  coiling   the same integral with the curve against itself;
  twisting  the angle of the paper against a frame that is carried along the ring without turning;
  the knot  the number of colourings modulo 3, 5 and 7 (Fox) from one more picture, taken in another direction: p for a plain ring,
            p * p when p divides the number of half twists. It does not depend on the picture, so a ring with more is knotted;
  from above  the two strands stand over each other exactly where cos(N t / 2) = 0, which happens N times in a round; the hand of
            each of these crossings is taken from the exact derivatives.
Tolerances: linking 1e-3 to a whole number; coiling + twisting 0.01 to the linking number; against the page's own values 0.02.
Prints one line per check; exits 1 if any check fails. Standard library only."""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHAPE = ("function pt(N, t, v, tall) { var f = -N * t / 2, r = 1 + v * Math.cos(f); "
         "return [r * Math.cos(t), r * Math.sin(t), tall * v * Math.sin(f)]; }")
bad = []


def check(ok, text):
    print(("ok    " if ok else "FAIL  ") + text)
    if not ok:
        bad.append(text)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    size = math.sqrt(dot(a, a))
    return (a[0] / size, a[1] / size, a[2] / size)


def band(n, t, v, tall):
    """A point of the band, its derivative along the band, and the direction across the paper."""
    f = -n * t / 2
    c, s, ct, st = math.cos(f), math.sin(f), math.cos(t), math.sin(t)
    r, dr = 1 + v * c, v * s * n / 2
    return (r * ct, r * st, tall * v * s), (dr * ct - r * st, dr * st + r * ct, -tall * v * c * n / 2), (c * ct, c * st, tall * s)


def ring(n, v, tall, count, shift=0.5):
    """The ring at distance v from the old middle line: two rounds when the number of half twists is odd, one when it is even."""
    rounds = 2 if n % 2 else 1
    step = 2 * math.pi * rounds / (count * rounds)
    return [band(n, (k + shift) * step, v, tall) for k in range(count * rounds)], step


def gauss(first, second, step, same=False):
    total = 0.0
    for i, (a, da, _) in enumerate(first):
        ax, ay, az = a
        dx, dy, dz = da
        for j, (b, db, _) in enumerate(second):
            if same and i == j:
                continue
            x, y, z = ax - b[0], ay - b[1], az - b[2]
            q = x * x + y * y + z * z
            total += (x * (dy * db[2] - dz * db[1]) + y * (dz * db[0] - dx * db[2]) + z * (dx * db[1] - dy * db[0])) / (q * math.sqrt(q))
    return total * step * step / (4 * math.pi)


def turning(points):
    """The angle of the paper against a frame that never turns about the ring, once along the whole ring, in full turns."""
    def across(p):
        t = unit(p[1])
        k = dot(p[2], t)
        return t, unit((p[2][0] - k * t[0], p[2][1] - k * t[1], p[2][2] - k * t[2]))
    t, u = across(points[0])
    frame, total, last = u, 0.0, 0.0
    for p in points[1:] + points[:1]:
        t2, u2 = across(p)
        k = dot(frame, t2) / (1 + dot(t, t2))
        frame = (frame[0] - k * (t[0] + t2[0]), frame[1] - k * (t[1] + t2[1]), frame[2] - k * (t[2] + t2[2]))
        angle = math.atan2(dot(u2, cross(t2, frame)), dot(u2, frame))
        total += (angle - last + math.pi) % (2 * math.pi) - math.pi
        t, last = t2, angle
    return total / (2 * math.pi)


def colourings(rings, look, primes):
    """Colour the arcs of a picture so that twice the upper arc is the sum of the two lower ones, modulo p; count the ways."""
    z = unit(look)
    x = unit(cross((0.3, 0.9, -0.2), z))
    y = cross(z, x)
    flat = [[(dot(p, x), dot(p, y), dot(p, z)) for p in r] for r in rings]
    under, meets = [[] for _ in rings], []
    sides = [(r, i, flat[r][i], flat[r][(i + 1) % len(flat[r])]) for r in range(len(flat)) for i in range(len(flat[r]))]
    for a in range(len(sides)):
        ra, ia, p, q = sides[a]
        left, right, low, high = min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])
        for b in range(a + 1, len(sides)):
            rb, ib, v, w = sides[b]
            if (v[0] < left and w[0] < left) or (v[0] > right and w[0] > right) or (v[1] < low and w[1] < low) or (v[1] > high and w[1] > high):
                continue
            if ra == rb and (ib - ia in (1, len(flat[ra]) - 1)):
                continue
            det = (q[0] - p[0]) * (w[1] - v[1]) - (q[1] - p[1]) * (w[0] - v[0])
            s = ((v[0] - p[0]) * (w[1] - v[1]) - (v[1] - p[1]) * (w[0] - v[0])) / det
            u = ((v[0] - p[0]) * (q[1] - p[1]) - (v[1] - p[1]) * (q[0] - p[0])) / det
            if 0 <= s < 1 and 0 <= u < 1:
                one, two = (ra, ia + s), (rb, ib + u)
                above = p[2] + s * (q[2] - p[2]) > v[2] + u * (w[2] - v[2])
                over, below = (one, two) if above else (two, one)
                meets.append((over, below))
                under[below[0]].append(below[1])
    start, arcs = [], 0
    for passes in under:
        passes.sort()
        start.append(arcs)
        arcs += max(1, len(passes))

    def arc(place):
        passes = under[place[0]]
        return start[place[0]] + (sum(1 for s in passes if s < place[1]) % len(passes) if passes else 0)
    found = {}
    for p in primes:
        rows = []
        for over, below in meets:
            row, passes, at = [0] * arcs, under[below[0]], under[below[0]].index(below[1])
            row[arc(over)] += 2
            row[start[below[0]] + at] -= 1
            row[start[below[0]] + (at + 1) % len(passes)] -= 1
            rows.append([v % p for v in row])
        rank = 0
        for col in range(arcs):
            pick = next((r for r in range(rank, len(rows)) if rows[r][col]), None)
            if pick is None:
                continue
            rows[rank], rows[pick] = rows[pick], rows[rank]
            inverse = pow(rows[rank][col], -1, p)
            rows[rank] = [v * inverse % p for v in rows[rank]]
            for r in range(len(rows)):
                if r != rank and rows[r][col]:
                    k = rows[r][col]
                    rows[r] = [(v - k * w) % p for v, w in zip(rows[r], rows[rank])]
            rank += 1
        found[p] = p ** (arcs - rank)
    return found, len(meets)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--page", default=str(ROOT / "scissors_make_a_knot.html"))
    parser.add_argument("--values")
    args = parser.parse_args()
    page = Path(args.page).read_text(encoding="utf-8")
    check(page.count(SHAPE) == 1, "the page draws the band this program was written for")

    def read(pattern, what):
        hits = re.findall(pattern, page)
        check(len(hits) == 1, f"the page gives {what} once: {hits}")
        return hits[0] if hits else None
    half = float(read(r"HALF = ([0-9.]+)", "half the width of the band"))
    gap = float(read(r"\(0\.022 \+ \(([0-9.]+) - 0\.022\) \* smooth\(q\)\)", "how far the cut opens"))
    heights = [float(v) for v in read(r"TALL = \[([0-9., ]+)\]", "the three heights").split(",")]
    middle = float(read(r"WIDTHS = \[[0-9.]+, ([0-9.]+)\]", "the ring that is measured"))
    check(gap < middle < half, f"the measured ring, {middle}, lies in the cut paper, between {gap} and {half}")
    facts = json.loads(Path(args.values).read_text(encoding="utf-8")) if args.values else None
    if facts is not None:
        check(len(facts) == 8, "the page's values cover 0 to 7 half twists")
    for n in range(8):
        home = band(n, 2 * math.pi, half, 1)[0]
        back = [v for v in (half, -half) if math.dist(home, band(n, 0, v, 1)[0]) < 1e-9]
        rings = 2 if back == [half] else 1 if back == [-half] else 0
        check(rings == 2 - n % 2, f"{n} half twists: after one round an edge is back on {'its own' if rings == 2 else 'the other'} side, so {rings} ring(s)")
        count = 340 + 40 * n
        edges = gauss(ring(n, gap, 1, count)[0], *ring(n, half, 1, count, 0.25))
        want = 2 * n if rings == 1 else n / 2
        check(abs(edges - want) < 1e-3, f"{n} half twists: the edges of a ring link {edges:.6f} times, expected {want:g}")
        if rings == 2:
            other = gauss(ring(n, middle, 1, count)[0], *ring(n, -middle, 1, count, 0.25))
            check(abs(other - n / 2) < 1e-3, f"{n} half twists: the two rings link {other:.6f} times, expected {n / 2:g}")
        core = [band(n, (k + 0.25) * 2 * math.pi / count, 0, 1) for k in range(count)]
        around = gauss(core, *ring(n, middle, 1, count))
        turns = n if rings == 1 else n / 2
        check(abs(around - turns) < 1e-3, f"{n} half twists: a ring runs {around:.6f} times around the old middle line, expected {turns:g}")
        hands = []
        for k in range(n):
            t = (2 * k + 1) * math.pi / n
            (a, da, _), (b, db, _) = band(n, t, middle, 1), band(n, t, -middle, 1)
            top, low = (da, db) if a[2] > b[2] else (db, da)
            meet = math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-9
            hands.append((1 if top[0] * low[1] - top[1] * low[0] > 0 else -1) if meet else 0)
        check(hands == [1] * n, f"{n} half twists: from above {n} crossings, all right-handed: the closed braid of T(2, {n})")
        curves = [[p[0] for p in ring(n, middle, 1, 150)[0]]] if rings == 1 else [[p[0] for p in ring(n, v, 1, 150)[0]] for v in (middle, -middle)]
        ways, meets = colourings(curves, (0.41, -0.77, 0.52), (3, 5, 7))
        check(all(ways[p] == (p * p if n % p == 0 else p) for p in ways), f"{n} half twists: colourings {ways} from a picture with {meets} crossings")
        if facts is not None:
            f = facts[n]
            check(f["rings"] == rings and f["link"] == want and f["pair"] == (n / 2 if rings == 2 else None) and f["core"] == turns and f["det"] == n, f"{n} half twists: the page found the same whole numbers")
        for place, tall in enumerate(heights):
            points, step = ring(n, middle, tall, count)
            coil, turn = gauss(points, points, step, True), turning(ring(n, middle, tall, 2000)[0])
            check(abs(coil + turn - want) < 0.01, f"{n} half twists, height {tall:g}: coiling {coil:.3f} + twisting {turn:.3f} = {coil + turn:.4f}")
            if facts is not None:
                w, z = facts[n]["parts"][place]
                check(abs(w - coil) < 0.02 and abs(z - turn) < 0.02, f"{n} half twists, height {tall:g}: the page has {w:.3f} + {z:.3f}")
    print("all checks hold" if not bad else f"{len(bad)} check(s) FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
