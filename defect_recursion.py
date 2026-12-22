"""
Avenue 1: the coarse-graining defect D = R(F_k c) - F_{k-1}(R c)  (2026-10-09).

R(c) = min over the top ternary digit (= cbar, a vector on level k-1; NOT renormalised here).
Lemma (exact, checked below).  For row r of level k-1 with lifts i_t = r + t N/3 (t = 0, 1, 2):
  { 4 i_t + 2 mod N }  = the three lifts of (4r + 2 mod N/3),
  { aux_k(i_t) }        = the three lifts of aux_{k-1}(r)       (class type i mod 3 is the same for all lifts),
so with A_t = lam^-2 c[4 i_t + 2] and B_t = w cbar[aux_k(i_t)]:
  R(F_k c)_r = min_t (A_t + B_t),   F_{k-1}(R c)_r = min_t A_t + min_t B_t,
  D_r = min_t (A_t + B_t) - min_t A_t - min_t B_t  >= 0     (0 on rows m = 5 mod 9, which have no B).
Pairing: A_t and B_t are the lifts (a0 + t) and (b0 + t) mod 3 of their bases, so a row's alignment is the
fixed phase b0 - a0 mod 3; D_r = 0 iff the argmins of A and B over t meet.
Means (i -> 4i + 2 and the aux maps are bijections): mean F_l(v) = lam^-2 mean v + s mean R v, s = (w0 + w2)/3.
For the eigenvector F_k c = r c:
  r - lam^-2 = s rho1                                   (rho1 = rho_k = mean Rc / mean c)
  r - lam^-2 = s rho2 + mean D / mean Rc                (rho2 = mean R^2 c / mean Rc)
  =>  s (rho1 - rho2) = delta := mean D / mean Rc  >= 0,  and by induction (R^j F_k >= F_{k-j} R^j)
      rho_j := mean R^j c / mean R^(j-1) c  <=  rho1  for every j,   so  (min c / mean c) <= rho_k^(k-1).
Level step:  rho_k - rho_{k-1} = delta_k / s + (rho2_k - rho_{k-1}).  If the second term is small, the ratio of
1 - rho_k is 1 - delta_k / (s (1 - rho_{k-1})): rho_k -> 1 geometrically iff the NORMALISED defect
delta_k / (1 - rho_k) stays bounded away from 0.

  python defect_recursion.py [KMIN] [KMAX]     (default 6 15; eigenvectors by power iteration at the numerical lambda_k)
"""
import sys

import numpy as np

import kl
from boundary_layer import load as load_cert

ALPHA = np.log2(3.0)
LAM = {5: 1.6627590, 6: 1.6944520, 7: 1.7201900, 8: 1.7449630, 9: 1.7615320, 10: 1.7771270, 11: 1.7922310,
       12: 1.8064236, 13: 1.8188237, 14: 1.8307723, 15: 1.8419687, 16: 1.8522346, 17: 1.8616888}


def eigvec(k, prev):
    S = kl.structure(k)
    if k >= 12:
        c0 = load_cert(k, None)                # certified vector at lambda_cert: a close start
    else:
        c0 = None if prev is None else np.tile(prev, 3)
    lo, hi, c = kl.growth(LAM[k], S, iters=20000, tol=1e-11 if k < 14 else 3e-9, c0=c0)
    return c / c.mean(), 0.5 * (lo + hi), hi - lo, S


def R(v):
    n = v.size // 3
    return v.reshape(3, n).min(axis=0)


def parts(c, lam, S):
    """A, B as (3, N/3) arrays over the lifts of each level-(k-1) row."""
    N = S["N"]
    n3 = N // 3
    cbar = R(c)
    A = c[S["nxt"]] / lam ** 2
    B = np.zeros(N)
    w = {2: lam ** (ALPHA - 2), 8: lam ** (ALPHA - 1)}
    for cl, wt in w.items():
        s = S["cls"] == cl
        B[s] = wt * cbar[S["aux"][s]]
    return A.reshape(3, n3), B.reshape(3, n3)


def check_lemma(c, lam, k):
    """min_t A_t and min_t B_t equal the level-(k-1) terms of F_{k-1}(R c), and F_{k-1}(Rc) = minA + minB."""
    A, B = parts(c, lam, kl.structure(k))
    Rc = R(c)
    Fk1 = kl.F(Rc, lam, kl.structure(k - 1))
    return np.abs(A.min(0) + B.min(0) - Fk1).max() / Fk1.max()


def main(kmin, kmax):
    rho, prev = {}, None
    print(" k  r-1       rho_k    rho2     delta/s   eps=rho2-rho_k-1  n, e, q = u_k/u_k-1 = (1+e)/(1+n)  "
          "rand.pairing  rho_j<=rho1  lemma")
    for k in range(kmin, kmax + 1):
        c, r, gap, S = eigvec(k, prev)
        prev = c
        lam = LAM[k]
        s = (lam ** (ALPHA - 1) + lam ** (ALPHA - 2)) / 3
        A, B = parts(c, lam, S)
        D = (A + B).min(0) - A.min(0) - B.min(0)
        Rc = R(c)
        means = [c.mean()]
        v = c
        while v.size > 1:
            v = R(v)
            means.append(v.mean())
        rj = np.array(means[1:]) / np.array(means[:-1])          # rho_1 .. rho_{k-1}
        rho[k] = rj[0]
        delta = D.mean() / Rc.mean()
        # control: same A, B but each row's phase b0 - a0 replaced by a uniformly random one
        rng = np.random.default_rng(0)
        sh = rng.integers(0, 3, size=A.shape[1])
        Bs = np.take_along_axis(B, (np.arange(3)[:, None] + sh[None, :]) % 3, axis=0)
        Dr = (A + Bs).min(0) - A.min(0) - Bs.min(0)
        eps = rj[1] - rho[k - 1] if k - 1 in rho else np.nan
        n = delta / (s * (1 - rj[0]))
        e = -eps / (1 - rho[k - 1]) if k - 1 in rho else np.nan
        q = (1 - rj[0]) / (1 - rho[k - 1]) if k - 1 in rho else np.nan
        ident = s * (rj[0] - rj[1]) - delta                      # exact identity up to eigen error
        print(f"{k:2d} {r - 1:+.1e} {rj[0]:.6f} {rj[1]:.6f} {delta / s:.6f}  {eps:+.6f}  n={n:.4f} e={e:.4f} "
              f"n-e={n - e:.4f} q={q:.4f} pred={(1 + e) / (1 + n):.4f}  rand/actual {Dr.mean() / D.mean():.3f}  "
              f"{rj[1:].max() <= rj[0] + 1e-9!s:5}  {check_lemma(c, lam, k):.0e}  (identity {ident:+.0e},"
              f" gap {gap:.0e})")


if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:]]
    main(*(a + [6, 15][len(a):]))
