#!/usr/bin/env python3
"""powerful_families.py CENSUS_OUT E OUT_JSON

Groups the evenly spaced NEIGHBOURS of the census into families, lists every family in full, and compares.

    cc -O2 -o /tmp/powerful_census tools/powerful_census.c -lm
    /tmp/powerful_census 19 512 > tools/powerful_census_1e19.txt              (three and a half minutes, one core)
    python3 -I tools/powerful_families.py tools/powerful_census_1e19.txt 19 tools/powerful_families_1e19.json

A "Q g u" line of the census is a triple u, u+g, u+2g of neighbours in the list of powerful numbers. Its SEED is the
triple divided by the largest common divisor that leaves all three powerful. Every triple with the same seed is a
multiple of it, and only finitely many multiples can be triples of neighbours (three neighbours with step g and
middle v have g^2 <= 4v, so a multiple k needs k <= 4v/g^2).

For each seed this tool compiles and runs tools/powerful_family.c, which tests every multiplier that keeps the three
numbers powerful, by listing the powerful numbers inside the interval. Below 10^E the family must hold exactly the
triples of the census with that seed: the tool REFUSES to write the file otherwise.
"""
import json, math, os, subprocess, sys, tempfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def prime_powers(n):
    f, p = [], 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            f.append((p, e))
        p += 1 if p == 2 else 2
    if n > 1:
        f.append((n, 1))
    return f


def exponent(p, n):
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e


def seed_of(u, v, w):
    """The triple divided by the largest k that leaves all three powerful. Only the primes of the common divisor can
    leave, and each may leave t times when what stays of it in every member is nothing or at least a square."""
    k = 1
    for p, eg in prime_powers(math.gcd(u, math.gcd(v, w))):
        es = [exponent(p, x) for x in (u, v, w)]
        for t in range(eg, 0, -1):
            if all(e - t == 0 or e - t >= 2 for e in es):
                k *= p ** t
                break
    return (u // k, v // k, w // k), k


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    census, E, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    N = 10 ** E
    fam = {}
    for line in open(census):
        t = line.split()
        if t[0] == "Q":
            g, u = int(t[1]), int(t[2])
            seed, k = seed_of(u, u + g, u + 2 * g)
            fam.setdefault(seed, []).append(k)
    with tempfile.TemporaryDirectory() as tmp:
        binp = os.path.join(tmp, "powerful_family")
        subprocess.run(["cc", "-O2", "-o", binp, os.path.join(ROOT, "tools", "powerful_family.c"), "-lm"], check=True)
        res = []
        for (u, v, w) in sorted(fam):
            out = subprocess.run([binp, str(u), str(v), str(w)], capture_output=True, text=True, check=True).stdout.split("\n")
            ms = [int(l.split()[1]) for l in out if l.startswith("M ")]
            B = [l for l in out if l.startswith("B ")][0].split()
            below = sorted(k for k in ms if k * w <= N)
            same = below == sorted(fam[(u, v, w)])
            res.append({"seed": [str(u), str(v), str(w)], "bound": int(B[1]), "tested": int(B[2]), "members": ms, "same_as_census_below_bound": same})
            print(f"seed {u}: step {v - u}, multipliers tested {B[2]} up to {B[1]}, members {len(ms)} ({len(below)} below 10^{E}); the census has {len(fam[(u, v, w)])}; same: {same}")
    if not all(r["same_as_census_below_bound"] for r in res):
        sys.exit("REFUSING to write: a family and the census differ below the bound")
    json.dump(res, open(outp, "w"), separators=(",", ":"))
    print(f"wrote {outp}: {len(res)} seeds, {sum(len(r['members']) for r in res)} triples, {sum(len(v) for v in fam.values())} of them in the census")


if __name__ == "__main__":
    main()
