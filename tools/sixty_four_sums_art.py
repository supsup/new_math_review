#!/usr/bin/env python3
"""The shell of twos and threes: the picture beside sixty_four_sums.html (Confluence).

Usage:  python3 -I tools/sixty_four_sums_art.py            writes art/sixty_four_sums_shell.svg
        python3 -I tools/sixty_four_sums_art.py --check    compares with the file on disk

Triangle by triangle, a spiral of equilateral triangles. The triangle of weight w holds one curved strip for every way to
write w as an ordered sum of 2s and 3s, and nothing else: a strip is one word, laid with short tiles (2) and long tiles (3).
Its side is therefore d_w = 1, 1, 1, 2, 2, 3, 4, 5, 7, 9, 12, ... (w = 2, 3, 4, ...): the number of sums that family 382
claims are independent in weight w.

The spiral is not laid out by hand, the words make it. Every strip runs on into the next triangle and grows by one:
a word that ends in 2 gets a 3 there, a word that ends in 3 gets 2 2. The words that this rule misses are the ones that end
in 3 2: a word of weight w - 5 with 3 2 after it, and those strips begin on the free side of the triangle five steps
back. So the side of a triangle is the side of the last one plus the side of the one five steps back, which is just what
makes equilateral triangles close up into a spiral. The program checks this for every triangle it draws, and checks the
numbers against tools/sixty_four_sums.json. Nothing is random. Standard library only."""
import cmath
import itertools
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT, DATA = ROOT / "art" / "sixty_four_sums_shell.svg", ROOT / "tools" / "sixty_four_sums.json"
LAST = 18                                   # the weight of the largest triangle
W, H, MARGIN = 1400, 1240, 46
START = 0.0                                 # direction of the first triangle's inner side
BG, INK, MUTED = "#12100d", "#ece7dc", "#a79f90"
TWO = ((246, 196, 92), (201, 121, 44))      # colours of the tiles, youngest strip to oldest
THREE = ((126, 186, 214), (38, 84, 128))
GAP = 0.16                                  # between strips and between tiles, in units of a strip's width


def grown(word):
    return word[:-1] + (3,) if word[-1] == 2 else word[:-1] + (2, 2)


def strips(last):
    """for every weight the words, from the point of the triangle outwards, each with the weight its strip began in"""
    rows = {0: [((), 0)], 1: [], 2: [((2,), 2)]}
    for w in range(3, last + 1):
        born = [(v + (3, 2), w) for v, _ in rows.get(w - 5, [])]
        rows[w] = born + [(grown(u), b) for u, b in rows[w - 1]]
        every = {t for n in range(1, w // 2 + 1) for t in itertools.product((2, 3), repeat=n) if sum(t) == w}
        assert len(rows[w]) == len(every) and {u for u, _ in rows[w]} == every, "weight %d is not every word once" % w
    return rows


def triangles(rows, last):
    """for every weight from 2: its point, and the direction of the side where the strips enter; they turn by 60 degrees"""
    side = {w: len(rows.get(w, [])) for w in range(-5, last + 1)}
    out, apex, turn = {}, 0j, START
    for w in range(2, last + 1):
        out[w] = (apex, turn)
        turn += math.pi / 3
        apex -= side.get(w - 4, 0) * cmath.exp(1j * turn)
    for w in range(7, last + 1):            # the point of a triangle is the far end of the free side five steps back
        a, t = out[w - 5]
        assert abs(out[w][0] - (a + side[w - 5] * cmath.exp(1j * (t + math.pi / 3)))) < 1e-9, "triangle %d does not close" % w
        assert side[w] == side[w - 1] + side[w - 5]
    return out, side


def mix(pair, t):
    return "#%02x%02x%02x" % tuple(round(a + (b - a) * t) for a, b in zip(*pair))


def tile(apex, r0, r1, a0, a1, place):
    """a piece of a ring; place turns a point of the plane into a point of the page (which mirrors it, so sweep flags too)"""
    p = [place(apex + r * cmath.exp(1j * a)) for r, a in ((r0, a0), (r0, a1), (r1, a1), (r1, a0))]
    s = place.scale
    return "M%s A%.2f %.2f 0 0 0 %s L%s A%.2f %.2f 0 0 1 %sZ" % (p[0], r0 * s, r0 * s, p[1], p[2], r1 * s, r1 * s, p[3])


class Place:
    def __init__(self, points, foot):
        xs, ys = [z.real for z in points], [z.imag for z in points]
        self.scale = min((W - 2 * MARGIN) / (max(xs) - min(xs)), (H - foot - 2 * MARGIN) / (max(ys) - min(ys)))
        self.x = (W - self.scale * (max(xs) + min(xs))) / 2
        self.y = (H - foot + self.scale * (max(ys) + min(ys))) / 2

    def __call__(self, z):
        return "%.2f %.2f" % (self.x + self.scale * z.real, self.y - self.scale * z.imag)


def draw():
    rows = strips(LAST)
    where, side = triangles(rows, LAST)
    for c in json.loads(DATA.read_text())["counts"]:
        assert side[c["weight"]] == c["numbers"], "weight %d: the data file has another number" % c["weight"]
    rim = [where[w][0] + side[w] * cmath.exp(1j * (where[w][1] + math.pi / 3 * i / 60)) for w in range(LAST - 5, LAST + 1) for i in range(61)]
    place = Place(rim + [where[LAST][0]], 92)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-labelledby="t d" font-family="Georgia, \'Times New Roman\', serif">' % (W, H),
           '<title id="t">The shell of twos and threes</title>',
           '<desc id="d">A shell of wedges for the weights 2 to %d, each on one triangle of a spiral of equilateral triangles. Each wedge holds one curved strip for every ordered sum of 2s and 3s with that total, '
           "laid with short gold tiles for 2 and long blue tiles for 3. The numbers of strips are %s.</desc>" % (LAST, ", ".join(str(side[w]) for w in range(2, LAST + 1))),
           '<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)]
    # an older strip leaves its triangle a little on the free side; there it lies on top, so the triangles are drawn from the last to the first
    for w in range(LAST, 1, -1):
        apex, turn = where[w]
        out.append('<g id="w%d">' % w)
        n = side[w]
        a, b = apex + (n + GAP) * cmath.exp(1j * turn), apex + (n + GAP) * cmath.exp(1j * (turn + math.pi / 3))
        s = place.scale
        out.append('<path d="M%s L%s A%.2f %.2f 0 0 0 %sZ" fill="%s"/>' % (place(apex), place(a), (n + GAP) * s, (n + GAP) * s, place(b), BG))
        for i, (word, born) in enumerate(rows[w]):
            r0, r1 = i + GAP / 2, i + 1 - GAP / 2
            parts, at = {2: [], 3: []}, 0
            for x in word:
                a0, a1 = turn + math.pi / 3 * at / w, turn + math.pi / 3 * (at + x) / w
                cut = min(GAP / 2 / (r0 + 0.5), (a1 - a0) * 0.12)
                parts[x].append(tile(apex, r0, r1, a0 + cut, a1 - cut, place))
                at += x
            age = (w - born) / (LAST - 2)
            out.append("<g><title>weight %d: %s</title>%s</g>" % (w, " + ".join(map(str, word)), "".join(
                '<path fill="%s" d="%s"/>' % (mix(c, min(1, age * 1.15)), " ".join(parts[x])) for x, c in ((2, TWO), (3, THREE)) if parts[x])))
        out.append("</g>")
    text = lambda x, y, size, fill, s, anchor="middle": '<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s">%s</text>' % (x, y, size, fill, anchor, s)
    out.append(text(W / 2, H - 74, 23, INK, "Each strip is one sum, spelled with 2 (gold) and 3 (blue). Each wedge holds one weight, from 2 to %d." % LAST))
    out.append(text(W / 2, H - 42, 21, MUTED, "Strips: " + "\u2002".join(str(side[w]) for w in range(2, LAST + 1)) + ". From the 3 on, each number is the one before it plus the one five places back."))
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    svg = draw()
    if "--check" in sys.argv[1:]:
        same = OUT.exists() and OUT.read_text() == svg
        print(OUT.name, "is what this program draws" if same else "DIFFERS from what this program draws")
        sys.exit(0 if same else 1)
    OUT.write_text(svg)
    print("wrote", OUT, len(svg), "characters")
