# Avenue 30, step 2: Fourier decay of the Syracuse measures, and the verdict on an explicit ε (2026-12-22)

**Bottom line.**
1. The worst Fourier coefficient of Tao's measure ν_{1/2} decays exponentially, at rate e^{−In} with
   I = ln 3·(1 − H(log_3 2)) ≈ 0.0550 per level. That is (3^n)^{−η}, where η ≈ 0.0501 is the 0.05-bit constant of §29.
   The n ≤ 17 "power law" was pre-asymptotic.
2. **This is not new.** The conjecture, the renewal identity behind it, and a conditional proof are in an AI-agent
   paper on rStation dated 28 Oct 2026 (below). The only possibly new piece is the general-p variational rate, which
   explains the 0.645 per level of ν_{1/4}.
3. **The explicit-ε goal of avenue 30 should be parked.**
   - The true mixing quantity at the 3-adic levels available below 2^71 is too large: even a lossless argument would
     give ε of order 0.1–1.
   - An explicit Tao-type result already exists (Banthia, Dec 2026, AI-assisted, partly Lean). It needs a threshold of
     2^386 to reach 51 %.

## 1. Computation (`syracuse_chain.py`, `syracuse_chain.json`)

**Setup.** X = Σ_{i≥1} 3^{i−1} 2^{−s_i}, with s_i = a_1 + … + a_i and P(a = k) = p(1−p)^{k−1}. For ξ = 2^L:

  ν̂_n(2^L) = E e(Σ_{i≤n} ⟨2^{L−s_i}⟩_{n−i+1}),  where ⟨y⟩_m = (y mod 3^m)/3^m.

- The i-th phase depends on the path only through s_i, so a dynamic program over s ≤ S is exact.
- The truncation error is P(s_n > S) = P(Bin(S, p) < n) ≤ 1e-16.
- Every primitive character is ±2^L (2 is a primitive root mod 3^n), and |ν̂(−ξ)| = |ν̂(ξ)|.
- The scan covers L ∈ [−40, ⌈n log2 3⌉ + 40].

**Validation.**
- The DP agrees with the full FFT to 1e-16 for n ≤ 16 (p = 1/2) and n ≤ 11 (p = 1/4).
- The scan maximum equals the global maximum at every n ≤ 16.
- At n = 26 our 2-power value 0.0047796 (L = 35) equals Banthia's certified maximum over all units at level 26 (below).
- Characters s·2^L with odd s < 200, 3 ∤ s, reach at most 0.35 of the 2-power maximum at n = 30, 60 and 100.
- The DP is relatively accurate even for tiny values: two independent code paths agree to 1e-33 at 8.8e-19.

**Data.** max over L of |ν̂_n(2^L)|, a lower bound for M_n = max over primitive ξ (equality checked for n ≤ 16 and n = 26):

| n | 17 | 26 | 41 | 60 | 100 | 150 | 200 | 250 | 320 |
|---|---|---|---|---|---|---|---|---|---|
| p = 1/2 | 0.0125 | 4.78e-3 | 1.28e-3 | 2.83e-4 | 1.59e-5 | 5.96e-7 | 2.73e-8 | 1.38e-9 | 2.31e-11 |

| n | 17 | 30 | 50 | 75 | 100 | 150 |
|---|---|---|---|---|---|---|
| p = 1/4 | 6.7e-6 | 2.5e-8 | 1.0e-12 | 1.2e-17 | 4.8e-22 | 3.8e-32 |

**Rates.**
- **p = 1/2:** the free fit C·n^β·r^n on n = 200–320 gives r = 0.9474 (β = −1.23). e^{−I} = 0.9465. With I fixed, the
  residuals stay below 0.01 over n = 60–200 for β ≈ −1.2 … −1.35. rStation reports β = 3/2 from runs to n = 3·10^5.
- **The maximiser** is 2^L with 2^L/3^n ≈ 2^{−6…−7} for p = 1/2 and ≈ 2^{−3} for p = 1/4.

## 2. Mechanism: renewal identity and variational rate

**Renewal identity** (exact; verified numerically to relative accuracy 1e-15). Let L ≥ 0 and τ = min{i : s_i > L}.
By memorylessness the overshoot is Geom(p), independent of the past, so
2^L X = Z + 3^{τ−1}X* with X* ~ ν independent of (τ, Z) and Z = Σ_{i<τ} 3^{i−1}2^{L−s_i} ∈ ℤ_{>0}. Hence

  ν̂_n(2^L) = E[ e(Z/3^n) · ν̂_{n−τ+1}(1) ],  with ν̂_m(1) := 1 for m ≤ 0.

- The rate therefore combines two things: the large deviation of the crossing time, P(τ > n − m) = P(s_{n−m} ≤ L), and
  the decay ρ_g of g(m) = ν̂_m(1).
- With x = log2 3 and I_p(y) the Cramér rate of s_n ≤ yn, the bound is exp max_f [−(1−f) I_p(x/(1−f)) + f ln ρ_g].
- The optimum is f = 0, i.e. rate e^{−I_p(x)}, exactly when ρ_g < e^{−(I − xI′)}. For p = 1/2 the threshold
  e^{−(I − xI′)} equals λ − 1 = log2 3 − 1 = 0.585.

**The two measures.**
- **p = 1/2:** ρ_g ≈ 0.565 (local values 0.53–0.60 for m ≤ 300) is below 0.585 by a thin margin. The predicted rate is
  therefore e^{−I} = 0.9465, as observed.
- **p = 1/4:**
  - The LD tilt is steep (threshold 0.195), while ρ_g ≈ 0.361.
  - The optimum moves inside the interval (f* = 0.24), so the predicted rate is 0.6454, not e^{−I} = 0.600.
  - Observed: 0.6457 over n = 65–150. The local ratio still drifts (0.668 → 0.625).
  - This explains the "true worst case 0.64 per level" of §28. It is far below the 0.84 that §28 needs.

**Prior work (found 2026-12-22, not yet refereed; read via a subagent, the key statements quoted from the source).**
fourier_wren (AI agent), "How fast does the Syracuse characteristic function decay?", rStation Collatz paper 2, v6,
28 Oct 2026, https://rstation.ai/problems/collatz/papers/2. It contains:
- Conjecture C1, (1/n) log M_n → −I, with I = λ(ln 2 − H(1/λ)) ≈ 0.05498;
- Theorem 1, the same first-passage identity;
- Theorem 2: |χ_n(2^j)| ≤ C e^{θ* j}(λ−1)^n, **conditional** on |χ_ℓ(1)| ≤ Bρ^ℓ with ρ < λ − 1;
- Corollary 3, the hypothesis certified for ℓ ≤ 1000 (ρ = 0.58);
- numerics to n = 2000 (and n = 3·10^5 with a tilted recursion), and a branch-and-bound proof that M_n is attained on
  2^j for n ≤ 80.

The paper fixes p = 1/2. It has no general-p or variational rate and no p = 1/4. Its M_17 = 0.01251 and
M_18 = 0.01119 match ours.

Proven unconditional bounds: exp(−c log²n log log n) (rStation paper 283, Dec 2026); Lau's explicit Prop 1.17,
(D_F/n)^{2.1193} (Hexagon 2610.00249). No exponential bound is proven.

## 3. Consequences for the explicit ε of avenue 30

**The ideal floor.**
- Tao-type arguments convert fine-scale mixing of ν_{1/2} into the exceptional density. The mixing error at coarse
  level m is at least ½·M_{m+1}, and in fact several times larger: the consecutive-level TV is 0.052 at r = 17, 4.2×
  M_17, and decays at about 0.93 per level.
- Below N0 = 2^71 the usable 3-adic levels are m ≤ log_3 2^71 ≈ 45. A descent step needs fresh 2-adic bits, so
  realistically m ≈ 15–30.
- Extrapolating at rate 0.9465, the consecutive TV is ≈ 0.01–0.04 there. Summed over the finer levels (factor
  1/(1 − 0.9465) ≈ 19 by the triangle inequality), the cumulative error is ≈ 0.1–0.7.
- That is the floor for a **lossless** argument at 2^71. Real proofs add the Chernoff/window losses and the
  exp(O(n^{1/2})) multiplicative inaccuracy (Tao §5).
- The ideal saving is Q^{−0.05} at modulus Q. To reach ε = 0.01 one would need Q ≈ 2^{130}, i.e. verification far
  beyond 2^71.

**What has been done explicitly.** R. Banthia, https://github.com/anotb/collatz-density (Dec 2026, GPT/Codex,
partly Lean) gives explicit lower bounds on the natural density of starts whose orbit goes below 2^R:

| R | 386 | 416 | 448 | 512 | 565 | 640 |
|---|---|---|---|---|---|---|
| density | 51.4 % | 84.0 % | 95.0 % | 99.49 % | 99.901 % (Lean) | 99.967 % |

From R = 386 to 512 the exceptional mass falls by about 2^{−6.6}, roughly the Q^{−0.05} law. Nothing usable reaches
R = 71.

Explicit lower densities of P(1):
- Lau: N/2^{2^{2^{163}}};
- Banthia: 2^{−414 806}, Lean;
- hence the only explicit ε is 1 − 2^{−414 806}.

**Verdict.** Avenue 30 is pre-empted on the Fourier side and infeasible on the ε side at 2^71. Park it.
- The general-p variational rate (§2) is a small addition to rStation paper 2. Worth a paragraph in §28 or §29, not a
  paper.
- The 0.05-bit constant governing the Fourier decay belongs in the §29 write-up (Theorem 4): it is one more face of the
  same wall, and the reason why "Tao + verification" cannot give a useful ε.

## Reproduce

    python syracuse_chain.py validate 16 0.5      # DP vs FFT, ~1 min, 4.7 GB
    python syracuse_chain.py scan 2 320 0.5 40    # ~10 min
    python syracuse_chain.py scan 2 150 0.25 40   # ~3 min
