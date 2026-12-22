"""
Avenue 1/8: the coarse-graining defect for 5x+1 (same identity as defect_recursion.py, minimum over 5 lifts).
D = R(F_k c) - F_{k-1}(R c) computed directly (no index lemma needed); s = (1/5) sum of aux weights.
Eigenvector F c = r c at the numerical lambda_k(5) from kl5.json:
  s (rho1 - rho2) = mean D / mean Rc,   u_k / u_{k-1} = (1 + e_k) / (1 + n_k),
  u = 1 - rho, n_k = delta_k / (s u_k), e_k = (rho_{k-1} - rho2_k) / u_{k-1}.
  python defect5.py [KMIN] [KMAX]   (default 4 11)
"""
import json
import sys

import numpy as np

from kl5 import BETA, F5, growth5, structure5, weights5


def R(v):
    return v.reshape(5, -1).min(axis=0)


def main(kmin, kmax):
    lam_k = {int(k): v["lam"] for k, v in json.load(open("kl5.json")).items()}
    rho, prev = {}, None
    print(" k  rho_k    rho2     n_k     e_k     n-e     u_k/u_k-1  pred   identity")
    for k in range(kmin, kmax + 1):
        lam, S = lam_k[k], structure5(k)
        lo, hi, c = growth5(lam, S, c0=None if prev is None else np.tile(prev, 5))
        prev = c = c / c.mean()
        r = 0.5 * (lo + hi)
        s = sum(weights5(lam).values()) / 5
        Rc = R(c)
        D = R(F5(c, lam, S)) - F5(Rc, lam, structure5(k - 1))
        rho1, rho2 = Rc.mean() / c.mean(), R(Rc).mean() / Rc.mean()
        rho[k] = rho1
        delta = D.mean() / Rc.mean()
        ident = (r - lam ** -4) - s * rho1                       # first identity
        ident2 = s * (rho1 - rho2) - (delta - (r * Rc.mean() - R(F5(c, lam, S)).mean()) / Rc.mean())
        n = delta / (s * (1 - rho1))
        if k - 1 in rho:
            u0 = 1 - rho[k - 1]
            e = (rho[k - 1] - rho2) / u0
            print(f"{k:2d} {rho1:.6f} {rho2:.6f} {n:.4f}  {e:+.4f} {n - e:.4f}   {(1 - rho1) / u0:.4f}   "
                  f"{(1 + e) / (1 + n):.4f}  {ident:+.0e} {ident2:+.0e}  D>=0: {D.min() >= -1e-12}")
        else:
            print(f"{k:2d} {rho1:.6f} {rho2:.6f} {n:.4f}")


if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:]]
    main(*(a + [4, 11][len(a):]))
