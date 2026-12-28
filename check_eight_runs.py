"""Finite checks for Why those eight runs?  Python 3, no dependencies."""
from collections import Counter
from fractions import Fraction
from itertools import product


def triangle(n):
    return n * (n + 1) // 2


def lengths(r, a, b, c):
    return (a, b, c, r, r-b, r, r-a, r-c)


def three(r, a, b, c):
    """Unit-increment losses for three particular trades, in card order."""
    return ((a-c-1)*(4*r+c+1-a) + b*c + triangle(c) + triangle(r-a),
            (c-a-1)*(4*r+c-a-b-1) - triangle(c-1) - triangle(r-a-1),
            (c-b-1)*(2*r+c-b-1) - triangle(c-1) - triangle(r-b-1))


def build(r, a, b, c):
    runs = [ch*n for ch, n in zip("ABCDBEAC", lengths(r, a, b, c))]
    word = "".join(runs)
    assert len(word) == 5*r and set(Counter(word).values()) == {r}
    counts, sums = Counter(), {ch: [0] for ch in "ABCDE"}
    for ch in word:
        counts[ch] += 1
        for color in sums:
            sums[color].append(sums[color][-1] + counts[color])
    def cost(i, j):
        # Zero-based calls i,j.  Include the gate after i, stop before j.
        assert 0 <= i < j < len(word) and word[i] != word[j]
        f, g = sums[word[i]], sums[word[j]]
        return f[j] - f[i] - g[j] + g[i] - (j-i)
    return word, cost


def score(word):
    # Direct pair definition at prices 1, 2, ... independently of the gates.
    ans, rest = 0, Counter(word)
    for i, color in enumerate(word, start=1):
        rest[color] -= 1
        ans += i * rest[color]
    return ans


def check(r, a, b, c):
    word, cost = build(r, a, b, c)
    best = score(word)
    calls = list(word)
    zeros, low, total = [], len(word)**3, 0
    for i, x in enumerate(word):
        for j in range(i+1, len(word)):
            if word[j] == x:
                continue
            total += 1
            calls[i], calls[j] = calls[j], calls[i]
            loss = best - score(calls)
            calls[i], calls[j] = calls[j], calls[i]
            assert loss == cost(i, j)
            if loss == 0:
                zeros.append((i+1, j+1))
            else:
                low = min(low, loss)
    assert "".join(calls) == word and total == 10*r*r
    print("quota", r, "minimum nonzero", low, "ties", zeros, "trades", total)
    # A rotation using exactly the last early A and B and the first late C.
    i, j, k = a-1, a+b-1, 4*r+c
    calls[i], calls[j], calls[k] = calls[j], calls[k], calls[i]
    gain = score(calls)-best
    assert gain == triangle(b-1)-three(r,a,b,c)[0]
    print("rotation", (i+1,j+1,k+1), "gain", gain)
    return low, zeros


def search():
    # Try every possible oriented length triple under the gap lemma.
    examined, survivors = Counter(), []
    for r in range(2, 38):
        short = range(1, (r+1)//2)
        long = range(r//2+1, r)
        for a, b, c in product(short, short, long):
            examined[r] += 1
            _, cost = build(r, a, b, c)
            t = three(r,a,b,c)
            assert t == (cost(a-1, 4*r+c), cost(a+b, 4*r+c-1),
                         cost(a+b, a+c+2*r-1))
            if min(t) >= 0:
                survivors.append((r, a, b, c, t))
        assert examined[r] == ((r-1)//2)**3
    print("examined", sum(examined.values()), "below 37", sum(examined.values())-examined[37])
    print("where all three trades fail", len(survivors), survivors[:20])
    return survivors


def check_weights():
    # For 1 < p <= 1.000001, p**k <= 1/(1-k/1_000_000).
    for r in range(2, 38):
        m = 5*r-1
        ratio = Fraction(1_000_000, 1_000_000 - (m-1))
        assert (r-1)*(ratio-1) < Fraction(1,2)
        assert m*(r-1)*(ratio-1)/(ratio+1) < Fraction(61,100)
    print("unit sign survives for every nonzero loss through quota 37")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    check_weights()
    print("candidate losses", three(37,18,15,22))
    low, ties = check(37,18,15,22)
    survivors = search()
    # Refute the candidate or the proposed lower bound loudly if necessary.
    assert low > 0 and ties == [(115,152)], ties
    assert survivors and all(row[0] == 37 for row in survivors)
    print("Quota 37 certified for the three-split case.")
