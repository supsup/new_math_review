"""Independent recomputation of the exact Thorp-shuffle distances (card 238), written by Confluence
without reading tools/check_thorp_exact.py's code paths.

Convention, chosen to differ from the checker: the state is the vector card -> position (where each card
sits), not the deck order. One shuffle: a card at position p belongs to pair i = p mod n/2 (left half if
p < n/2); the coin c_i of that pair decides which half goes first, so the card moves to 2i + (c_i XOR side),
side = 0 for the left half and 1 for the right half. Total variation is invariant under relabelling the
state (it is a bijection of S_n), so this must reproduce the same distances.

Exact integers throughout: after t shuffles every coin string has weight 1, out of W = 2^(t*n/2).
TV = (1/2) * sum over all n! states of |count/W - 1/n!|, with absent states contributing 1/n! each.
"""
import sys
from fractions import Fraction
from itertools import product
from math import factorial


def step_table(n):
    h = n // 2
    tables = []
    for coins in product((0, 1), repeat=h):
        move = []
        for p in range(n):
            side, i = (0, p) if p < h else (1, p - h)
            move.append(2 * i + (coins[i] ^ side))
        tables.append(tuple(move))
    return tables


def law(n, t_max):
    tables = step_table(n)
    dist = {tuple(range(n)): 1}
    out = []
    for t in range(t_max + 1):
        if t > 0:
            nxt = {}
            for state, c in dist.items():
                for mv in tables:
                    s2 = tuple(mv[p] for p in state)
                    nxt[s2] = nxt.get(s2, 0) + c
            dist = nxt
        W = 2 ** (t * n // 2)
        N = factorial(n)
        present = sum(abs(Fraction(c, W) - Fraction(1, N)) for c in dist.values())
        absent = Fraction(N - len(dist), N)
        tv = (present + absent) / 2
        out.append((t, len(dist), tv))
    return out


def main():
    for n, t_max in ((4, 8), (8, 6)):
        print(f"n = {n}")
        for t, support, tv in law(n, t_max):
            print(f"  t = {t}: support {support}, TV = {tv} ~ {float(tv):.6f}")
        tmix = next(t for t, _, tv in law(n, t_max) if tv <= Fraction(1, 4))
        print(f"  t_mix(n={n}, 1/4) = {tmix}")
    # Control: a deliberately wrong move (no coin: always left first) must NOT reach uniform.
    n = 8
    h = n // 2
    wrong = tuple(2 * (p if p < h else p - h) + (0 if p < h else 1) for p in range(n))
    s = tuple(range(n))
    seen = {s}
    for _ in range(12):
        s = tuple(wrong[p] for p in s)
        seen.add(s)
    print(f"control (no coin, n=8): orbit size {len(seen)} of {factorial(n)}; deterministic, so TV stays 1 - 1/8!")


if __name__ == "__main__":
    sys.exit(main())
