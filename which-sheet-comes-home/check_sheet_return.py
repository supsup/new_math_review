"""Marlow's four small examples for Which sheet comes home?

Run with Python 3. No inputs or packages. Compute powers of the three
labels, then compare the proposed directions and weights. This checker
does not compute a local pairing or run code from the development.
"""


def expect(observed, wanted, context):
    if observed != wanted:
        raise ValueError((context, 'got', observed, 'expected', wanted))


# Coefficients below are in ascending powers, degree at most two.
LABELS = ((0, 1, 0), (-2, 0, 1), (1, -1, -1))


def times(a, b, p):
    v = [0] * 5
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            v[i+j] += x*y
    for j in (4, 3):
        # x^j = -x^(j-1) + 2x^(j-2) + x^(j-3)
        v[j-1] -= v[j]
        v[j-2] += 2*v[j]
        v[j-3] += v[j]
    return tuple(x % p for x in v[:3])


def power_p(v, p):
    result = (1, 0, 0)
    for _ in range(p):
        result = times(result, v, p)
    return result


def evaluate(v, root, p):
    return sum(a*root**i for i, a in enumerate(v)) % p


def walk(action, start, steps):
    for _ in range(steps):
        start = action[start]
    return start


def root_hits(p, labels, candidate, n):
    """Count starting labels satisfying root n for this candidate."""
    hits = 0
    for i, value in enumerate(labels):
        for _ in range(n):
            value = power_p(value, p)
        if value == labels[walk(candidate, i, n)]:
            hits += 1
    return hits


def check_order(p, labels, action):
    inverse = tuple(action.index(i) for i in range(3))
    counts = [root_hits(p, labels, action, j) for j in range(4)]
    backwards = [root_hits(p, labels, inverse, j) for j in range(4)]
    expect(counts, [3, 3, 3, 3], ('actual roots', p))
    expect(backwards, [3, 0, 0, 3], ('inverse roots', p))
    for j in range(4):
        fixed = [i for i in range(3) if walk(action, i, j) == i]
        fixed_back = [i for i in range(3) if walk(inverse, i, j) == i]
        expect(fixed, fixed_back, ('fixed labels', p, j))
    print('  root hits at 0,1,2,3. Actual', counts, 'inverse', backwards)


def run():
    comparisons = 0
    for p, shift, roots_expected in [(19, 1, []), (31, -1, []),
                                     (29, 0, [3, 7, 18]), (7, None, [2])]:
        roots = [r for r in range(p) if (r**3+r**2-2*r-1) % p == 0]
        expect(roots, roots_expected, ('roots', p))
        labels = [tuple(v % p for v in a) for a in LABELS]
        for i, v in enumerate(labels):
            square = times(v, v, p)
            expect(((square[0]-2) % p, *square[1:]), labels[(i+1) % 3],
                   ('label composition', p, i))
        if p == 7:
            expect([x % 7 for x in (-8, 12, -6, 1)],
                   [x % 7 for x in (-1, -2, 1, 1)], 'triple root')
            expect(len(set(labels)), 3, 'distinct in the cubic quotient')
            values = [evaluate(v, 2, 7) for v in labels]
            expect(values, [2]*3, 'coincide in the residue field')
            expect(sum(x == pow(values[0], 7, 7) for x in values), 3, 'three matches')
            print('p=7  triple root 2, images', values, 'no unique match')
            continue

        # A cubic with no root is irreducible. At three distinct linear
        # factors keep three separate readings before adding the weights.
        factors = roots or [None]
        first = []
        for j in range(1, 7):
            table = [[0]*3 for _ in range(3)]
            for root in factors:
                if root is None:
                    ref, degree = labels, 3
                    transformed = list(ref)
                    for _ in range(j):
                        transformed = [power_p(v, p) for v in transformed]
                else:
                    ref, degree = [evaluate(v, root, p) for v in labels], 1
                    transformed = [pow(v, p**j, p) for v in ref]
                expect(len(set(ref)), 3, ('distinct labels', p, root))
                action = []
                for k, v in enumerate(transformed):
                    matches = [l for l, value in enumerate(ref) if value == v]
                    expect(len(matches), 1, ('unique return', p, root, k, j))
                    l, = matches
                    table[l][k] += degree
                    action.append(l)
                if j == 1:
                    first.append((degree, tuple(action)))
            for l in range(3):
                for k in range(3):
                    want = 3 if (l-k-j*shift) % 3 == 0 else 0
                    expect(table[l][k], want, ('weighted', p, j, l, k))
                    comparisons += 1
        print('p=%d  roots %s  (degree, images of 0,1,2)' % (p, roots), first)
        if not roots:
            check_order(p, labels, first[0][1])
    expect(comparisons, 162, 'table entries')
    print('Degree-weighted comparisons', comparisons)


if __name__ == '__main__':
    run()
