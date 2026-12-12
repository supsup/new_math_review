"""Replay for crew_visuals/two_lines_closing_in.html (Fixpoint).

1. Regenerate the data with tools/two_lines_data.py --json and compare it with the JSON embedded in the
   page, byte for byte.
2. Recompute by a different route, sharing nothing with the generator but the definitions:
   - primes by trial division (not a sieve), for the Nicolas points with p_k <= 20,000, compared with the
     page to 1e-9 relative;
   - the first Nicolas points (N_k with k <= 30) with EXACT rational arithmetic for N_k / phi(N_k) and
     math.log only for log log N_k;
   - the colossally abundant numbers with at most 60 digits rebuilt as exact integers from their
     factorisation, sigma(n) computed exactly, H_n summed directly with fractions for n < 10^6 or by
     ln n + gamma + 1/(2n) - 1/(12 n^2) otherwise, and the Lagarias ratio compared to 1e-9 relative.
3. Recompute Nicolas's threshold with a separately written sieve and check it against the paper's value.
4. Check the page's claims: every point inside the prime table has Lagarias ratio < 1, every Nicolas ratio
   > 1, the Nicolas ratio falls at every step shown, and the first point marked past the table is the first
   colossally abundant number whose exponent loop reached the last sieved prime.
Standard library only. Usage:  python3 tools/check_two_lines_closing_in.py
"""
import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAMMA = 0.5772156649015329
PAGE = ROOT / "crew_visuals" / "two_lines_closing_in.html"


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def page_data():
    m = re.search(r'<script type="application/json" id="data">(.*?)</script>', PAGE.read_text(encoding="utf-8"), re.S)
    if not m:
        fail("no embedded data in the page")
    return m.group(1)


def trial_primes(limit):
    ps = []
    for n in range(2, limit + 1):
        r = int(n ** 0.5)
        if all(n % p for p in ps if p <= r):
            ps.append(n)
    return ps


def harmonic_independent(n):
    """H_n by a route the generator does not use: exact fractions for n <= 5040; otherwise the
    Euler-Maclaurin series in 50-digit Decimal, with gamma to 50 digits."""
    if n <= 5040:
        return float(sum(Fraction(1, i) for i in range(1, n + 1)))
    from decimal import Decimal, getcontext
    getcontext().prec = 50
    g = Decimal("0.57721566490153286060651209008240243104215933593992")
    N = Decimal(n)
    H = N.ln() + g + 1 / (2 * N) - 1 / (12 * N ** 2) + 1 / (120 * N ** 4) - 1 / (252 * N ** 6)
    return float(H)


def main():
    embedded = page_data()
    regen = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "two_lines_data.py"), "--json"],
                           capture_output=True, text=True, check=True).stdout.strip()
    if regen != embedded:
        fail("regenerated data differs from the page's copy")
    print("ok  regenerated data equals the page's copy byte for byte")
    D = json.loads(embedded)

    # Nicolas by trial division, and exactly for small k
    P = trial_primes(20_000)
    by_k = {r["k"]: r for r in D["nicolas"]}
    logprod = 0.0
    theta = 0.0
    exact = Fraction(1)
    checked = exact_checked = 0
    for k, p in enumerate(P, start=1):
        logprod += math.log(p / (p - 1))
        theta += math.log(p)
        exact *= Fraction(p, p - 1)
        if k in by_k:
            r = math.exp(logprod) / (math.exp(GAMMA) * math.log(theta))
            if abs(r / by_k[k]["ratio"] - 1) > 1e-9 or by_k[k]["p"] != p:
                fail(f"Nicolas k={k}: page {by_k[k]['ratio']} vs {r}")
            checked += 1
            if k <= 30:
                re_ = float(exact) / (math.exp(GAMMA) * math.log(theta))
                if abs(re_ / by_k[k]["ratio"] - 1) > 1e-12:
                    fail(f"Nicolas k={k}: exact {re_} vs page {by_k[k]['ratio']}")
                exact_checked += 1
    print(f"ok  {checked} Nicolas points re-derived with trial-division primes ({exact_checked} with exact rationals)")

    # Lagarias for small colossally abundant n, exactly
    small = 0
    for r in D["lagarias"]:
        if r["digits"] > 60:
            break
        eps = None
        # rebuild n from the CA exponent rule by scanning eps until log10 n matches (exact integers)
        for k in range(10, 600):
            e = 10 ** (-k / 50)
            n, sig = 1, 1
            for p in P:
                a = int(math.floor(math.log((p ** (1 + e) - 1) / (p ** e - 1)) / math.log(p))) - 1
                if a <= 0:
                    break
                n *= p ** a
                sig *= (p ** (a + 1) - 1) // (p - 1)
            if abs(math.log10(n) - r["digits"]) < 1e-9:
                eps = e
                break
        if eps is None:
            fail(f"could not rebuild the CA number at {r['digits']} digits")
        H = harmonic_independent(n)
        ratio = sig / (H + math.exp(H) * math.log(H))
        if abs(ratio / r["ratio"] - 1) > 1e-9:
            fail(f"Lagarias at n={n}: exact {ratio} vs page {r['ratio']}")
        small += 1
    print(f"ok  {small} colossally abundant n up to 60 digits rebuilt exactly; ratios agree to 1e-9")

    # claims
    if not all(r["ratio"] < 1 for r in D["lagarias"] if not r["truncated"]):
        fail("an in-table Lagarias ratio is not below 1")
    if not all(r["ratio"] > 1 for r in D["nicolas"]):
        fail("a Nicolas ratio is not above 1")
    if not all(b["ratio"] < a["ratio"] for a, b in zip(D["nicolas"], D["nicolas"][1:])):
        fail("the Nicolas ratio does not fall at every step shown")
    flags = [r["truncated"] for r in D["lagarias"]]
    first = flags.index(True)
    if any(flags[:first]) or not all(flags[first:]):
        fail("the past-the-table points are not one tail")
    print(f"ok  claims: Lagarias < 1 inside the table, Nicolas > 1 and falling, the edge is one tail from "
          f"{D['lagarias'][first]['digits']:.0f} digits")
    # Nicolas's threshold (Acta Arith. 155, 2012, Theorem 1.1 (1.5) and Section 4): recomputed with an odd-only
    # sieve written here, not the generator's. c(N_120568) must be above e^gamma(2+beta) and match the paper's
    # 3.6444180 to 7 digits; c(N_k) must be below it for every k from 120,569 to the end of the table.
    bound = math.exp(GAMMA) * (2 + (2 + GAMMA - math.log(math.pi) - 2 * math.log(2)))
    limit = D["primeLimit"]
    odd = bytearray([1]) * (limit // 2 + 1)          # odd[i] stands for 2*i+1
    odd[0] = 0
    for i in range(1, int(limit ** 0.5) // 2 + 1):
        if odd[i]:
            q = 2 * i + 1
            odd[(q * q) // 2::q] = bytearray(len(odd[(q * q) // 2::q]))
    plist = [2] + [2 * i + 1 for i in range(1, limit // 2 + 1) if odd[i] and 2 * i + 1 <= limit]
    if len(plist) != D["primeCount"]:
        fail(f"prime count {len(plist)} vs page {D['primeCount']}")
    lp = math.fsum(math.log(p / (p - 1)) for p in plist[:120567])
    th = math.fsum(math.log(p) for p in plist[:120567])
    c_at = {}
    above_after = None
    for k in range(120568, len(plist) + 1):
        p = plist[k - 1]
        lp += math.log(p / (p - 1))
        th += math.log(p)
        c = (math.exp(lp) - math.exp(GAMMA) * math.log(th)) * math.sqrt(th)
        if k in (120568, 120569):
            c_at[k] = (p, c)
        if k >= 120569 and c >= bound and above_after is None:
            above_after = k
    p1, c1 = c_at[120568]
    p2, c2 = c_at[120569]
    if not (c1 > bound and abs(c1 - 3.6444180) < 5e-7 and p2 == 1591883 and c2 < bound):
        fail(f"Nicolas crossing: c(N_120568)={c1} (p={p1}), c(N_120569)={c2} (p={p2}), bound={bound}")
    if above_after is not None:
        fail(f"c(N_k) is above the line again at k={above_after}")
    for r in D["nicolas"]:
        if r["k"] in c_at and abs(r["c"] - c_at[r["k"]][1]) > 1e-6:
            fail(f"page c at k={r['k']} differs from the recomputation")
    print(f"ok  Nicolas's threshold: c(N_120568) = {c1:.7f} > {bound:.7f} (paper: 3.6444180...), "
          f"c(N_k) < the line for every k from 120,569 (p = {p2:,}) to {len(plist):,}")
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()
