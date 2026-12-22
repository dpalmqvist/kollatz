"""
Avenue 30 step 2 (2026-12-22): Fourier coefficients of the Syracuse measure nu_p at 2-power characters, any level n.

X = sum_{i>=1} 3^(i-1) 2^-s_i, s_i = a_1 + ... + a_i, a_i i.i.d. with P(a = k) = p (1-p)^(k-1) (p = 1/2: Tao's
Syracuse random variable; p = 1/4: the tree weighting of avenue 28). For xi = 2^L (L any integer, negative = inverse)

    nu^_n(2^L) = E e( sum_{i=1}^n <2^(L - s_i)>_(n-i+1) ),     <y>_m = (y mod 3^m) / 3^m,

because 3^(i-1) 2^-s_i xi / 3^n = 2^(L-s_i) / 3^(n-i+1). The i-th phase depends on the path only through s_i, so a
dynamic program over s in [0, S] gives the coefficient exactly up to the truncation: paths with s_n <= S are
computed exactly, the rest have total probability P(s_n > S) = P(Bin(S, p) < n) =: tail, so
|computed - true| <= tail (+ float rounding, ~1e-15 here). Cost O(n S) per character, vectorised over L.

Since 2 is a primitive root mod 3^n, every primitive character is +-2^L; nu is real, so |nu^(-xi)| = |nu^(xi)|
and only +2^L is needed. The scan covers L in [-W, ceil(n log2 3) + W]: the characters that are small integers
(L >= 0) or near dyadic rationals (L < 0). For n <= 17 the FFT maximiser was always of this form.

  python syracuse_chain.py validate NMAX [p]        compare with the full FFT (n <= 13: a few seconds)
  python syracuse_chain.py scan NMIN NMAX [p] [W]    max over the scanned window per n -> syracuse_chain.json
"""
import json
import math
import sys

import numpy as np
from scipy.signal import lfilter
from scipy.stats import binom

LOG2_3 = math.log2(3)


def choose_S(n, p, tol=1e-16):
    """Smallest S >= n with P(s_n > S) = P(Bin(S, p) < n) <= tol."""
    S = int(n / p) + 10
    while binom.cdf(n - 1, S, p) > tol:
        S += max(1, S // 50)
    return S, float(binom.cdf(n - 1, S, p))


def phase_tables(n, jmin, jmax):
    """T[m][j - jmin] = <2^j>_m for m = 1..n and j in [jmin, jmax] (exact integer arithmetic, then one rounding)."""
    T = np.empty((n + 1, jmax - jmin + 1))
    for m in range(1, n + 1):
        M = 3 ** m
        v = pow(2, jmin, M)                                           # negative exponent = modular inverse
        row = []
        for _ in range(jmax - jmin + 1):
            row.append(v / M)                                         # int / int is correctly rounded
            v = 2 * v % M
        T[m] = row
    return T


def coeffs(n, p, Ls):
    """nu^_n(2^L) for L in Ls (complex array) and the truncation bound."""
    Ls = np.asarray(Ls, dtype=np.int64)
    S, tail = choose_S(n, p)
    jmin, jmax = int(Ls.min()) - S, int(Ls.max())
    T = phase_tables(n, jmin, jmax)
    idx = Ls[:, None] - np.arange(S + 1)[None, :] - jmin              # position of L - s in the tables
    amp = np.zeros((len(Ls), S + 1), dtype=np.complex128)
    amp[:, 0] = 1.0
    q = 1.0 - p
    for i in range(1, n + 1):
        amp = lfilter([0.0, p], [1.0, -q], amp, axis=1)               # sum_a p q^(a-1) amp(s - a)
        amp *= np.exp(2j * np.pi * T[n - i + 1][idx])
    return amp.sum(axis=1), tail


def fft_spectrum(n, p):
    from syracuse_measure import marginals
    for r, h in marginals(n, p):
        if r == n:
            nu = h / (h > 0).sum()
            return np.fft.ifft(nu) * 3 ** n                           # sum_y nu(y) e(+xi y / 3^n)


def validate(nmax, p):
    for n in range(2, nmax + 1):
        M = 3 ** n
        F = fft_spectrum(n, p)
        absF = np.abs(F)
        absF[np.arange(M) % 3 == 0] = 0.0
        W = 3 * n + 10
        Ls = np.arange(-W, math.ceil(n * LOG2_3) + W + 1)
        c, tail = coeffs(n, p, Ls)
        xis = np.array([pow(2, int(L), M) for L in Ls])
        err = np.abs(c - F[xis]).max()
        gmax, smax = absF.max(), np.abs(c).max()
        top = np.argsort(absF)[::-1][:10]                             # are the top-10 all 2-power characters?
        in_scan = np.isin(top, xis) | np.isin((M - top) % M, xis)
        print(f"n={n:2d}  max|DP - FFT| = {err:.1e} (tail {tail:.0e})  global max {gmax:.6e}  scan max {smax:.6e}"
              f"  top-10 in scan: {int(in_scan.sum())}/10", flush=True)


def scan(nmin, nmax, p, W, out="syracuse_chain.json"):
    try:
        with open(out) as f:
            data = json.load(f)
    except FileNotFoundError:
        data = {}
    key = f"p={p}"
    rows = data.get(key, {})
    prev = None
    for n in range(nmin, nmax + 1):
        Lc = math.ceil(n * LOG2_3)
        Ls = np.arange(-W, Lc + W + 1)
        c, tail = coeffs(n, p, Ls)
        a = np.abs(c)
        k = int(a.argmax())
        L = int(Ls[k])
        # second-best L and the best negative L, to see whether the maximiser is isolated
        a2 = a.copy()
        a2[k] = 0
        neg = a[Ls < 0].max()
        row = dict(n=n, max=float(a[k]), L=L, log2_ratio=L - n * LOG2_3, second=float(a2.max()),
                   best_negative_L=float(neg), tail=tail)
        if prev is not None:
            row["ratio"] = row["max"] / prev
        prev = row["max"]
        rows[str(n)] = row
        print(f"n={n:3d}  max|nu^(2^L)| = {row['max']:.5e}  L = {L} (2^L/3^n = 2^{row['log2_ratio']:+.2f})"
              + (f"  ratio {row['ratio']:.4f}" if 'ratio' in row else "")
              + f"  2nd {row['second']:.3e}  best L<0 {neg:.3e}", flush=True)
        data[key] = rows
        with open(out, "w") as f:
            json.dump(data, f, indent=1)


def main():
    cmd = sys.argv[1]
    if cmd == "validate":
        nmax = int(sys.argv[2])
        p = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
        validate(nmax, p)
    elif cmd == "scan":
        nmin, nmax = int(sys.argv[2]), int(sys.argv[3])
        p = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
        W = int(sys.argv[5]) if len(sys.argv) > 5 else 40
        scan(nmin, nmax, p, W)


if __name__ == "__main__":
    main()
