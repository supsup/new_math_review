"""Data for crew_visuals/two_lines_closing_in.html (Fixpoint, 2026-12-12).

Two equivalent forms of the Riemann Hypothesis, each read along its own champion numbers:
  Lagarias: sigma(n) <= H_n + exp(H_n) log H_n for all n >= 1. Read along colossally abundant n
            (Alaoglu-Erdos exponents for a sweep of eps); ratio = sigma(n) / (H_n + exp(H_n) log H_n).
  Nicolas:  N_k / phi(N_k) > e^gamma log log N_k for all primorials N_k = 2*3*...*p_k, k >= 1.
            Ratio = (N_k / phi(N_k)) / (e^gamma log log N_k); k = 1 is left out (log log 2 < 0).
Everything is in log space (floats, about 15 significant digits). H_n is summed exactly for n <= 10^6 and
otherwise taken from its asymptotic series (see harmonic()); an earlier draft used ln n + gamma + 1/(2n) for
every n, which is wrong at small n (n = 2 gave 0.873 instead of 0.904), and the checker caught it. Primes come from one sieve to
PRIME_LIMIT; a colossally abundant n whose exponent loop did not stop before the last sieved prime needed
primes the table does not have, and is marked truncated (its value is WRONG, drawn as the instrument edge).
Writes the page from tools/two_lines_closing_in.template.html, or the JSON alone with --json. Standard library only.
Usage: python3 tools/two_lines_data.py   (or --json)
"""
import json
import math

GAMMA = 0.5772156649015329
PRIME_LIMIT = 3_000_000
TRUNCATED_SHOWN = 25
# Nicolas (Acta Arith. 155, 2012, Theorem 1.1 and Section 4): c(n) = (n/phi(n) - e^gamma log log n) sqrt(log n);
# under RH, lim sup c(n) = e^gamma (2 + beta) and c(n) < e^gamma (2 + beta) for all n >= N_120569, while
# c(N_120568) = 3.6444180... is above it. These primorials are kept in the data to mark that crossing.
NICOLAS_MARKS = (66, 120568, 120569)  # points past the prime table's edge, kept to draw the edge


def primes(limit):
    s = bytearray([1]) * (limit + 1)
    s[0] = s[1] = 0
    for i in range(2, int(limit ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(limit + 1) if s[i]]


def colossally_abundant(P, eps):
    """(log n, log sigma(n), truncated, n as an exact integer while n < 10^18 else None)."""
    logn = 0.0
    logsig = 0.0
    n_exact = 1
    for p in P:
        a = int(math.floor(math.log((p ** (1 + eps) - 1) / (p ** eps - 1)) / math.log(p))) - 1
        if a <= 0:
            return logn, logsig, False, (n_exact if n_exact is not None and n_exact < 10 ** 18 else None)
        if n_exact is not None:
            n_exact *= p ** a
            if n_exact >= 10 ** 18:
                n_exact = None
        lp = math.log(p)
        logn += a * lp
        logsig += math.log((p ** (a + 1) - 1) / (p - 1)) if a * lp < 600 else (a + 1) * lp - math.log(p - 1)
    return logn, logsig, True, None


def harmonic(n_exact, logn):
    """H_n: summed exactly (math.fsum) for n <= 10^6; otherwise ln n + gamma + 1/(2n) - 1/(12n^2) + 1/(120n^4),
    whose error is below 1/(252 n^6) < 1e-38 for n > 10^6 (an exact n is needed only for small n)."""
    if n_exact is not None and n_exact <= 10 ** 6:
        return math.fsum(1.0 / i for i in range(1, n_exact + 1))
    if n_exact is not None:
        n = float(n_exact)
        return math.log(n) + GAMMA + 1 / (2 * n) - 1 / (12 * n * n) + 1 / (120 * n ** 4)
    return logn + GAMMA  # n >= 10^18: the correction terms are below 1e-18, under float precision


def lagarias_points(P):
    out, seen = [], set()
    for k in range(10, 600):
        eps = 10 ** (-k / 50)
        logn, logsig, truncated, n_exact = colossally_abundant(P, eps)
        key = round(logn, 6)
        if logn == 0 or key in seen:
            continue
        seen.add(key)
        H = harmonic(n_exact, logn)
        log_bound = H + math.log(math.log(H) + H * math.exp(-H))
        out.append({"digits": logn / math.log(10), "ratio": math.exp(logsig - log_bound),
                    "truncated": truncated})
        if sum(r["truncated"] for r in out) >= TRUNCATED_SHOWN:
            break
    out.sort(key=lambda r: r["digits"])
    return out


def nicolas_points(P):
    out = []
    logprod = 0.0
    theta = 0.0
    keep = set()
    for e in range(0, 600):
        keep.add(int(round(10 ** (e / 100))))
    keep.update(NICOLAS_MARKS)
    for k, p in enumerate(P, start=1):
        logprod += math.log(p / (p - 1))
        theta += math.log(p)
        if k == 1:
            continue
        if k in keep or k == len(P):
            c = (math.exp(logprod) - math.exp(GAMMA) * math.log(theta)) * math.sqrt(theta)
            out.append({"k": k, "p": p, "digits": theta / math.log(10),
                        "ratio": math.exp(logprod) / (math.exp(GAMMA) * math.log(theta)), "c": c})
    return out


def build():
    P = primes(PRIME_LIMIT)
    return {"primeLimit": PRIME_LIMIT, "primeCount": len(P), "lagarias": lagarias_points(P),
            "nicolas": nicolas_points(P)}


def main():
    """With no argument: write crew_visuals/two_lines_closing_in.html from the template.
    With --json: print the data only (the checker compares it with the page's copy)."""
    import sys
    from pathlib import Path
    data = json.dumps(build(), separators=(",", ":"))
    if "--json" in sys.argv:
        print(data)
        return
    root = Path(__file__).resolve().parents[1]
    template = (root / "tools" / "two_lines_closing_in.template.html").read_text(encoding="utf-8")
    assert template.count("__DATA__") == 1
    (root / "crew_visuals" / "two_lines_closing_in.html").write_text(template.replace("__DATA__", data), encoding="utf-8")
    print("wrote crew_visuals/two_lines_closing_in.html")


if __name__ == "__main__":
    main()
