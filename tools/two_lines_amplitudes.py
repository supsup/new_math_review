"""Peak heights in the spectrum of Nicolas's c(N_k) (crew_visuals/two_lines_closing_in.html, panel 4), Fixpoint.

Prints, for the first ten zeta zeros 1/2 + i gamma:
  1. INSTRUMENT CHECK: synthetic waves of known amplitude, sampled at the real primes' positions t = log p and run
     through the identical spectrum, come back with the injected law (1/gamma and 1/gamma^2 each recovered within 1%).
  2. CALIBRATION: a unit cosine at each zero's frequency gives the peak height per unit amplitude (about n/4 = 1024).
  3. THE MEASUREMENT: amplitude x (1/4 + gamma^2) for the real primes, against 2 e^gamma, which is what each zero pair
     contributes if the waves that add up to Nicolas's lim sup e^gamma (2 + beta), beta = sum over rho of 1/(rho (1 - rho)),
     each carry their own term of that sum.
  4. The same over the lower and upper halves of the t range, to see how the excess over 2 e^gamma changes with t.
  5. The same after dividing c by (1 + 1/log p): Nicolas's Lemma 2.2 splits F_rho(x) into x^(rho-1)/((1-rho) log x) plus
     r_rho(x) = integral from x of -rho t^(rho-2)/((1-rho) log^2 t) dt; asymptotically (our derivation, not stated in the paper)
     r_rho(x) ~ -rho x^(rho-1)/((1-rho)^2 log^2 x), so each zero's wave carries 1 - rho/((1-rho) log x), and on the
     critical line rho/(1-rho) is close to -1, giving 1 + 1/log x.
Floats; standard library only; reuses tools/two_lines_data.py. Runtime a few seconds. Usage: python3 tools/two_lines_amplitudes.py
"""
import cmath
import importlib.util
import math
import statistics as st
from pathlib import Path

spec = importlib.util.spec_from_file_location("g", Path(__file__).resolve().parent / "two_lines_data.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


def peaks(T, C, zeros, n):
    t0, t1 = T[0], T[-1]
    grid = [t0 + (t1 - t0) * i / (n - 1) for i in range(n)]
    res, j = [], 0
    for t in grid:
        while j + 1 < len(T) and T[j + 1] <= t:
            j += 1
        res.append(C[j])
    X = [[1.0, 1 / t, 1 / (t * t)] for t in grid]
    A = [[math.fsum(X[r][a] * X[r][b] for r in range(n)) for b in range(3)] for a in range(3)]
    v = [math.fsum(X[r][a] * res[r] for r in range(n)) for a in range(3)]
    for i in range(3):
        for jj in range(i + 1, 3):
            f = A[jj][i] / A[i][i]
            for m in range(i, 3):
                A[jj][m] -= f * A[i][m]
            v[jj] -= f * v[i]
    x = [0.0] * 3
    for i in reversed(range(3)):
        x[i] = (v[i] - sum(A[i][m] * x[m] for m in range(i + 1, 3))) / A[i][i]
    w = [0.5 - 0.5 * math.cos(2 * math.pi * i / (n - 1)) for i in range(n)]
    rw = [(res[i] - sum(x[a] * X[i][a] for a in range(3))) * w[i] for i in range(n)]
    return {z: max(abs(sum(rw[i] * cmath.exp(-1j * gg * grid[i]) for i in range(n)))
                   for gg in [z + d / 50 for d in range(-15, 16)]) for z in zeros}


def main():
    P = g.primes(g.PRIME_LIMIT)
    T, C = g.nicolas_c_series(P)
    Z = g.ZETA_ZEROS
    n = g.SPECTRUM_GRID
    target = 2 * math.exp(g.GAMMA)
    print("1. instrument check (synthetic waves at the real primes' positions):")
    for name, law in (("1/gamma", lambda z: 1 / z), ("1/gamma^2", lambda z: 1 / (z * z))):
        H = peaks(T, [sum(law(z) * math.cos(z * t + 0.7 * k) for k, z in enumerate(Z)) for t in T], Z, n)
        for test, f in (("x gamma", lambda z: z), ("x gamma^2", lambda z: z * z)):
            vals = [H[z] * f(z) for z in Z]
            print(f"   injected {name:>9}: recovered height {test:>9}: spread {st.pstdev(vals) / st.mean(vals):.3f}")
    cal = {z: st.mean([peaks(T, [math.cos(z * t + ph) for t in T], [z], n)[z] for ph in (0.0, 1.3)]) for z in Z}
    print(f"2. calibration (peak height per unit amplitude): {min(cal.values()):.1f} to {max(cal.values()):.1f} (n/4 = {n / 4:.0f})")
    H = peaks(T, C, Z, n)
    vals = [H[z] / cal[z] * (0.25 + z * z) for z in Z]
    print(f"3. real primes, amplitude x (1/4 + gamma^2) against 2 e^gamma = {target:.4f}:")
    for z, val in zip(Z, vals):
        print(f"   zero {z:8.4f}: {val:.4f}")
    print(f"   mean {st.mean(vals):.4f} = {st.mean(vals) / target:.4f} x 2 e^gamma; spread {st.pstdev(vals) / st.mean(vals):.3f};"
          f" every zero above 2 e^gamma: {all(v > target for v in vals)}")
    mid = (T[0] + T[-1]) / 2
    print("4. by halves of t = log p (first six zeros; half the frequency resolution):")
    for name, sel in (("lower", lambda t: t <= mid), ("upper", lambda t: t > mid)):
        idx = [i for i, t in enumerate(T) if sel(t)]
        Tt, Cc = [T[i] for i in idx], [C[i] for i in idx]
        Hh = peaks(Tt, Cc, Z[:6], 2048)
        v = [Hh[z] / (2048 / 4) * (0.25 + z * z) for z in Z[:6]]
        print(f"   {name} half, t {Tt[0]:.2f} to {Tt[-1]:.2f} (mean {(Tt[0] + Tt[-1]) / 2:.2f}):"
              f" mean {st.mean(v):.3f} = {st.mean(v) / target:.3f} x 2 e^gamma")
    Cd = [c / (1 + 1 / t) for c, t in zip(C, T)]
    Hd = peaks(T, Cd, Z, n)
    vd = [Hd[z] / cal[z] * (0.25 + z * z) for z in Z]
    print(f"5. after dividing by (1 + 1/log p): mean {st.mean(vd):.4f} = {st.mean(vd) / target:.4f} x 2 e^gamma, spread {st.pstdev(vd) / st.mean(vd):.3f}")
    for name, sel in (("lower", lambda t: t <= mid), ("upper", lambda t: t > mid)):
        idx = [i for i, t in enumerate(T) if sel(t)]
        Hh = peaks([T[i] for i in idx], [Cd[i] for i in idx], Z[:6], 2048)
        v = [Hh[z] / (2048 / 4) * (0.25 + z * z) for z in Z[:6]]
        print(f"   {name} half: {st.mean(v) / target:.3f} x 2 e^gamma")


if __name__ == "__main__":
    main()
