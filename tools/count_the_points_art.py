#!/usr/bin/env python3
"""Crowded rings: the picture beside count_the_points.html (Confluence).

Usage:  python3 -I tools/count_the_points_art.py [FOLDER]        writes art/count_the_points_rings.svg

One ring for every prime p up to 400, the smallest p innermost. A curve modulo p would have p + 1 points if there were
no surplus, so every ring has p + 1 seats, handed out clockwise from twelve o'clock, and every dot is one point of the
curve modulo p (the point at infinity included). If there are more points than seats, the extra ones start a second row
just outside the ring, in gold; if there are fewer, the last seats stay empty and the ring has a gap before twelve.
Left the curve 11a1 of rank 0, right the curve 234446a1 of rank 4. Nothing is random: the counts come from the tables
ap-<curve>.txt ("p a_p", written by count_points.c) in FOLDER, by default tools/count_the_points_data, and the caption is
computed here. Each row of n dots is one arc with a dash pattern of n zero-length dashes with round caps.
Standard library only."""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 400
PAIR = (("11a1", 0), ("234446a1", 4))
BG, SEAT, EXTRA, INK, MUTED = "#12100d", "#7f93a6", "#ffc94d", "#ece7dc", "#a79f90"
W, H, R0, STEP, CY = 1400, 872, 9.0, 4.1, 432.0
CX = (356.0, 1044.0)


def load(folder, name):
    out = []
    with open(Path(folder) / f"ap-{name}.txt") as f:
        for line in f:
            p, a = map(int, line.split())
            if p > LIMIT:
                break
            out.append((p, a))
    return out


def stats(folder):
    """For each of the two curves: the counts, the mean of a_p/sqrt(p), and how many primes have a surplus."""
    out = {}
    for name, rank in PAIR:
        t = load(folder, name)
        out[name] = {"rank": rank, "table": t, "primes": len(t),
                     "mean": math.fsum(a / math.sqrt(p) for p, a in t) / len(t),
                     "more": sum(1 for _, a in t if a < 0), "fewer": sum(1 for _, a in t if a > 0)}
    return out


def minus(s):
    return s.replace("-", "\u2212")


def caption(st):
    a, b = st["11a1"], st["234446a1"]
    return (f"One ring for each of the {a['primes']} primes up to {LIMIT}, with p + 1 seats; every dot is a point of the curve modulo p, "
            f"and points beyond the seats start a gold second row.",
            f"Left, rank 0: more points than seats at {a['more']} primes, fewer at {a['fewer']}; the mean of a_p/\u221ap is {minus('%.2f' % a['mean'])}.",
            f"Right, rank 4: more at {b['more']}, fewer at {b['fewer']}; the mean is {minus('%.2f' % b['mean'])}.",
            "The picture shows a lean at small primes. It does not prove a rank: that link is a theorem's business, not a picture's.")


def row(cx, r, p, n, colour, kind, width):
    """n dots at the first n of p + 1 equal steps, clockwise from twelve o'clock, on the circle of radius r."""
    if n <= 0:
        return ""
    step = 2 * math.pi / (p + 1)
    end = (n - 0.5) * step                                  # stop half a step after the last dot: exactly n dashes begin
    x1, y1 = cx + r * math.sin(end), CY - r * math.cos(end)
    return (f'<path data-row="{kind}" data-p="{p}" data-dots="{n}" d="M{cx:.2f} {CY - r:.2f}A{r:.2f} {r:.2f} 0 {1 if end > math.pi else 0} 1 {x1:.2f} {y1:.2f}" '
            f'stroke="{colour}" stroke-width="{width}" stroke-dasharray="0 {r * step:.4f}"/>')


def svg(folder):
    st = stats(folder)
    cap = caption(st)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Crowded rings. {" ".join(cap[:3])}">',
           f'<rect width="{W}" height="{H}" fill="{BG}"/>', '<g fill="none" stroke-linecap="round">']
    for (name, _), cx in zip(PAIR, CX):
        out.append(f'<g data-curve="{name}">')
        for k, (p, a) in enumerate(st[name]["table"]):
            r, n = R0 + STEP * k, p + 1 - a
            if n > 2 * (p + 1):
                sys.exit(f"REFUSING: more than two rows at p = {p}")
            out.append(row(cx, r, p, min(n, p + 1), SEAT, "seats", 1.7))
            out.append(row(cx, r + STEP / 2, p, n - (p + 1), EXTRA, "extra", 2.3))
        out.append("</g>")
    out.append("</g>")
    text = lambda x, y, s, size, fill, extra="": f'<text x="{x:g}" y="{y:g}" font-family="Georgia, serif" font-size="{size}" fill="{fill}" text-anchor="middle"{extra}>{s}</text>'
    out.append(text(W / 2, 46, "Crowded rings", 30, INK))
    for (name, rank), cx in zip(PAIR, CX):
        out.append(text(cx, 82, f"{name}, rank {rank}", 19, INK))
    for i, line in enumerate(cap):
        out.append(text(W / 2, 788 + 22 * i, line, 15.5, MUTED))
    out.append("</svg>\n")
    return "\n".join(s for s in out if s)


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else ROOT / "tools" / "count_the_points_data"
    (ROOT / "art" / "count_the_points_rings.svg").write_text(svg(folder), encoding="utf-8")
    print("wrote art/count_the_points_rings.svg")
    print("\n".join(caption(stats(folder))))


if __name__ == "__main__":
    main()
