"""Rescore all unlike exchanges in the two examples using integers.

Use Python 3.9 or later, with the card beside this file or its path as the only argument.
"""
import itertools as it
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def prices(n, geometric):
    # The common scale on the increments is 10^6 ** (n-2) in geometric mode.
    d = 1_000_000 if geometric else 1
    a = d + int(geometric)
    delta = d ** (n - 2)
    values = [0]
    for _ in range(n - 1):
        values.append(values[-1] + delta)
        delta = delta * a // d
    return values


def score(word, w):
    # The earlier visit earns its price once for every later visit of its color.
    later = [0] * 5
    total = 0
    for i in range(len(word) - 1, -1, -1):
        c = word[i]
        total += w[i] * later[c]
        later[c] += 1
    return total


def pairs(word, w):
    return sum(w[i] for i, j in it.combinations(range(len(word)), 2) if word[i] == word[j])


def cells(row):
    return [x.strip().replace('**', '').replace(',', '') for x in row.strip('|').split('|')]


def tables(text):
    labels = ['A₁', 'B₁', 'C₁', 'D', 'B₂', 'E', 'A₂', 'C₂']
    rows = text.splitlines()
    found = []
    for line, header in enumerate(rows):
        if not header.startswith('| Earlier run'):
            continue
        require(cells(header)[1:] == labels[1:], 'heading')
        costs = {}
        for i in range(7):
            row = cells(rows[line + 2 + i])
            require(len(row) == 8 and row[0] == labels[i], ('row', i))
            for j in range(1, 8):
                if j <= i:
                    require(not row[j], ('expected blank', i, j))
                elif labels[i][0] == labels[j][0]:
                    require(row[j] == '–', ('same color', i, j))
                else:
                    costs[i, j] = int(row[j])
        require(len(costs) == 25, 'expected 25 unlike run pairs')
        found.append(costs)
    require(len(found) == 2, 'two cost tables')
    return found


def verify(lengths, table, geometric):
    colors = [ord(c) - 65 for c in 'ABCDBEAC']
    edges = [tuple(sorted(e)) for e in zip(colors, colors[1:])]
    require(len(set(edges)) == len(edges) == 7, 'trail')
    runs = [k for k, n in enumerate(lengths) for _ in range(n)]
    word = [colors[k] for k in runs]
    r = lengths[3]
    require(Counter(word) == {k: r for k in range(5)}, 'equal quotas')
    w = prices(len(word), geometric)
    base = score(word, w)
    require(base == pairs(word, w) < score(sorted(word), w), 'suboptimal starting score')
    last = it.accumulate(lengths)
    ends = [{hi - n, hi - 1} for hi, n in zip(last, lengths)]
    minima = {}
    corners = defaultdict(list)
    checked = 0
    ties = []
    for i, j in it.combinations(range(len(word)), 2):
        if word[i] == word[j]:
            continue
        key = (runs[i], runs[j])
        checked += 1
        word[i], word[j] = word[j], word[i]
        loss = base - score(word, w)
        word[i], word[j] = word[j], word[i]
        require(loss >= 0, ('profitable swap', i + 1, j + 1))
        if loss == 0:
            ties.append((i + 1, j + 1))
        if i in ends[key[0]] and j in ends[key[1]]:
            corners[key].append(loss)
        minima[key] = min(loss, minima.get(key, loss))
    require(checked == 10*r*r, 'exhaustive exchange count')
    require(ties == ([(134, 177)] if r == 43 and not geometric else []),
            ('unexpected ties', ties[:10]))
    require(len(corners) == 25 and all(len(x) == 4 for x in corners.values()), 'corners')
    require(minima == {k: min(v) for k, v in corners.items()}, 'corner rule')
    if not geometric:
        require(minima == table, 'printed minima')
        if r == 48:
            require(sorted(corners[1, 2]) == [17, 98, 153, 234], 'B1 to C1')
        else:
            require(sorted(corners[5, 6]) == [0, 21, 210, 231], 'E to A2')

    i, j, k = [v - 1 for v in ((23, 41, 221) if r == 48 else (21, 39, 199))]
    require([word[x] for x in (i, j, k)] == [0, 1, 2], 'rotation source')
    word[i], word[k] = word[k], word[i]
    first = score(word, w)
    word[i], word[j] = word[j], word[i]
    final = score(word, w)
    require([word[x] for x in (i, j, k)] == [1, 2, 0], 'rotation target')
    require(final == pairs(word, w) and final > base, 'escape')
    if not geometric:
        require((base - first, final - first) == ((47, 153) if r == 48 else (4, 153)), 'two moves')
    print('quota', r, 'p=1.000001' if geometric else 'unit increments',
          'exchanges', checked, 'ties', len(ties), 'winning rotation',
          'yes' if geometric else final - base)


def check_tenth(text):
    """Check the finite bounds in the proof independently with rational arithmetic."""
    from fractions import Fraction as F

    def mu(q, n):
        weights = [q**i for i in range(n)]
        return sum(i * v for i, v in enumerate(weights)) / sum(weights)

    def nu(q, n):
        return sum(q**i for i in range(1, n))

    def table(heading, count):
        start = next(i for i, line in enumerate(lines) if line.startswith(heading))
        return [[v.strip() for v in line.strip('|').split('|')]
                for line in lines[start+2:start+count+2]]

    lines = text.splitlines()
    Q = F(10, 11)
    require(Q / (1-Q) == 10, 'ratio cap')
    remaining = []
    for row, b in zip(table('| b | Lower bound', 6), range(4, 10)):
        d = F(b, b+1)
        # a > mu+1 and a < nu. Keep both endpoints strict.
        lo = int(mu(d, b)) + 2
        v = nu(Q, b)
        hi = min(b-2, (v.numerator - 1)//v.denominator)
        pairs = [(a, b) for a in range(lo, hi+1)]
        names = ', '.join(f'({a},{nb})' for a, nb in pairs) or 'none'
        require(row == [str(b), str(lo), str(hi), names], ('first return table', b, row, lo, hi, names))
        remaining.extend(pairs)
    require(remaining == [(3, 5), (4, 7), (4, 8), (5, 9)], 'possible run lengths')
    require(mu(F(4, 5), 4) > 1 and mu(F(6, 7), 6) > 2 and mu(F(9, 10), 9) > 3,
            'monotone lower bounds')

    limit = sum((1/Q)**i for i in range(19))
    require(limit == 10*((1/Q)**19-1) > 51, 'backwards sum')
    for (a, b), low, row in zip(remaining, [7, 7, 6, 8], table('| (a,b) | Cost', 4)):
        k = b-a
        d = F(b, b+1)
        early = sum((b-i) * d**i for i in range(1, b))
        require(early == b * (b-1-nu(d, b)) and early / (k-1) > low, ('early', a, b))
        # Directly sum every short B for which m>=b, independently of the closed form.
        for m in range(b, 19):
            total = sum((min(i, b)-a-1) * Q**(i-1) for i in range(1, m+1))
            require((1-Q)*total == nu(Q, b)-a-(k-1)*Q**m, ('capped mean', a, b, m))
            require(total < 0 or (b == 8 and m > b and mu(Q, m-b) < a),
                    ('short B', a, b, m))
        cost = 51*(2-F(a-1, 6))
        tail = Q/(1-Q)**2 - (k+1)*Q/(1-Q)
        require(tail == 10*(10-k) and cost > tail > 0, ('tail', a, b))
        require(len(row) == 3 and row[0] == f'({a},{b})' and F(row[1]) == cost and F(row[2]) == tail,
                ('tail table', a, b, row))
    require(mu(Q, 10) < 4 and mu(1/Q, 8) < 4, 'window and quota')
    print('Ten percent guarantee, four pairs, both tables and the short windows checked.')


def main():
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name('the-fifth-ferry.md')
    text = path.read_text(encoding='utf-8')
    check_tenth(text)
    cases = [[23, 18, 28, 48, 30, 48, 25, 20], [21, 18, 26, 43, 25, 43, 22, 17]]
    row = next(line for line in text.splitlines() if line.startswith('| Length '))
    require([int(v) for v in re.findall(r'[0-9]+', row)] == cases[0], '48-visit lengths')
    require(', '.join(map(str, cases[1])) in text, '43-visit lengths')
    for lengths, table in zip(cases, tables(text)):
        for geometric in (False, True):
            verify(lengths, table, geometric)
    require(239*49*238 < 3*999762 and 214*44*213*100 < 201*999787, 'two error bounds')
    print('Both tables and both integer bounds checked.')


if __name__ == '__main__':
    main()
