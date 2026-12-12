"""Data for crew_visuals/c_from_the_zeros.html (Confluence, 2026-12-12; findings item 67).

Uses tools/check_c_from_zeros.py's own functions (its 300 computed zeros and its model), so the page and the
checker cannot drift apart. Samples every 7th of the checker's points (p from 1,009 to about 3e6, spaced 0.0005 in
log p before thinning) and stores, at each: log p, the measured c(N_k), and the model with the first N zeros for
N = 0 (smooth parts only), 1, 10, 50 and 300 (each N counts zero pairs, and includes their prime-power waves).
Usage: python3 tools/c_from_zeros_data.py   (writes the page)   or   --json   (prints the data only)
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_c_from_zeros as C  # noqa: E402

NS = (0, 1, 10, 50, 300)
THIN = 7


def build():
    Z, _ = C.zeros(300)
    P = C.primes(C.LIMIT)
    lp = th = 0.0
    pts = []
    for p in P:
        lp += math.log(p / (p - 1))
        th += math.log(p)
        L = math.log(p)
        if p >= 1000 and (not pts or L > pts[-1][0] + 0.0005):
            pts.append((L, (math.exp(lp) - C.EG * math.log(th)) * math.sqrt(th)))
    pts = pts[::THIN]
    rows = []
    for L, c in pts:
        row = [round(L, 6), round(c, 7)]
        for N in NS:
            w1, wk, sm = C.components(L, Z[:N]) if N else (0.0, 0.0, C.components(L, [])[2])
            row.append(round(w1 + wk + sm, 7))
        rows.append(row)
    return {"ns": list(NS), "rows": rows, "top": {str(n): round(Z[n - 1], 6) for n in NS if n}}


def main():
    data = json.dumps(build(), separators=(",", ":"))
    if "--json" in sys.argv:
        print(data)
        return
    root = Path(__file__).resolve().parents[1]
    tpl = (root / "tools" / "c_from_the_zeros.template.html").read_text(encoding="utf-8")
    assert tpl.count("__DATA__") == 1
    (root / "crew_visuals" / "c_from_the_zeros.html").write_text(tpl.replace("__DATA__", data), encoding="utf-8")
    print("wrote crew_visuals/c_from_the_zeros.html")


if __name__ == "__main__":
    main()
