"""Deterministic enclosures of CDFs of two-term weighted sums of folded S1 stable risks.

Method (angular-endpoint method; see certificate.md): the Chambers-Mallows-Stuck representation
X = g(U) E^{-(1-alpha)/alpha}, U uniform on (-pi/2, pi/2), E standard exponential, with g strictly
increasing. The (U, V = exp(-E)) square is cut into rectangles of exactly known rational mass; on each
rectangle |X| is bounded by endpoint values computed in mpmath interval arithmetic (45 digits) and rounded
outwards. Histograms of the bounds give integer-count lower and upper bounds for every CDF value.

Cases:
  chen  alpha=99/100, beta=3/10, weights 3:2 versus 4:1 (Chen et al.'s simulated allocations),
        thresholds 31/2 and 21.
  low   alpha=49/50,  beta=3/5,  weights 1:1 versus 1:3, thresholds 59/4 and 19.
Usage: python3 finite_witness.py --case chen|low [--angles N] [--exp-bins E] [--output results.json]
Every check raises SystemExit on failure (no reliance on assert), so the script is valid under python -O.
"""
import argparse
import json
import sys
from fractions import Fraction

import numpy as np
from mpmath import iv

Q = 10**6                     # outward rounding for factors (one part in a million)
SPATIAL = 1000                # folded risk rounded to multiples of 1/SPATIAL
CAP = 110 * SPATIAL           # sentinel cell: every value that could not be bounded more closely
FACTOR_CAP = 1000 * Q
iv.dps = 45

CASES = {
    "chen": dict(alpha=Fraction(99, 100), beta=Fraction(3, 10), balanced=(3, 2), uneven=(4, 1),
                 low=Fraction(31, 2), high=Fraction(21), angles=32768),
    "low": dict(alpha=Fraction(49, 50), beta=Fraction(3, 5), balanced=(1, 1), uneven=(1, 3),
                low=Fraction(59, 4), high=Fraction(19), angles=65536),
}


def check(condition, message):
    if not condition:
        sys.exit("CHECK FAILED: " + message)


class Law:
    def __init__(self, alpha, beta):
        one = iv.mpf(1)
        self.alpha = iv.mpf(alpha.numerator) / alpha.denominator
        self.beta = iv.mpf(beta.numerator) / beta.denominator
        self.m = self.beta * iv.tan(iv.pi * self.alpha / 2)
        self.phase = iv.atan2(self.m, one)
        self.amplitude = (1 + self.m * self.m) ** (one / (2 * self.alpha))


def outward(x):
    """Lower and upper integer bounds of |x|*Q; -1 encodes +infinity."""
    v = abs(x) * Q
    a, b = int(v.a), int(v.b) + 1
    return min(a, FACTOR_CAP), b if b < FACTOR_CAP else -1


def angle_bins(law, n):
    one = iv.mpf(1)
    alpha = law.alpha
    signed_side, lo, hi = [-1], [FACTOR_CAP], [-1]
    for j in range(1, n):
        u = iv.pi * (iv.mpf(j) / n - one / 2)
        theta = alpha * u + law.phase
        value = law.amplitude * iv.sin(theta) * iv.cos(u) ** (-one / alpha) * iv.cos(u - theta) ** (one / alpha - 1)
        l, h = outward(value)
        signed_side.append(1 if value.a > 0 else -1 if value.b < 0 else 0)
        lo.append(l)
        hi.append(h)
    signed_side.append(1)
    lo.append(FACTOR_CAP)
    hi.append(-1)
    a, b = [], []
    for j in range(n):
        # g is strictly increasing, so |g| on a cell is bounded by its endpoint values,
        # and by zero from below when the cell may contain the sign change.
        a.append(min(lo[j:j + 2]) if signed_side[j] * signed_side[j + 1] == 1 else 0)
        b.append(-1 if -1 in hi[j:j + 2] else max(hi[j:j + 2]))
    return np.array(a, dtype=np.int64), np.array(b, dtype=np.int64)


def exponential_bins(law, n):
    one = iv.mpf(1)
    refinement = 2**14
    den = n * refinement
    edges = {i * refinement for i in range(n + 1)}
    for j in range(15):
        edges.update([2**j, den - 2**j])
    edges = sorted(edges)
    vals = [(0, 0)]
    for k in edges[1:-1]:
        t = iv.mpf(k) / den
        vals.append(outward((-iv.ln(t)) ** (1 - one / law.alpha)))
    vals.append((FACTOR_CAP, -1))
    return [(vals[i][0], vals[i + 1][1], edges[i + 1] - edges[i]) for i in range(len(edges) - 1)], den


def histograms(law, n, e):
    a, b = angle_bins(law, n)
    e_bins, den = exponential_bins(law, e)
    lower, upper = np.zeros(CAP + 1, dtype=np.int64), np.zeros(CAP + 1, dtype=np.int64)
    divisor = Q * Q // SPATIAL
    check(Q * Q % SPATIAL == 0 and FACTOR_CAP**2 + divisor < 2**63, "integer range")
    check(n * den < 2**63, "count range")
    for l, h, mass in e_bins:
        i = np.minimum(a * l // divisor, CAP)
        lower += mass * np.bincount(i, minlength=CAP + 1)
        if h < 0:
            upper[CAP] += mass * n
        else:
            j = np.where(b < 0, CAP, np.minimum((b * h + divisor - 1) // divisor, CAP))
            upper += mass * np.bincount(j, minlength=CAP + 1)
    check(int(lower.sum()) == int(upper.sum()) == n * den, "histogram masses")
    return lower, upper, n * den


def count(hist, r, s, threshold):
    """Number of (cell, cell) pairs with r*y1 + s*y2 <= threshold*(r+s), using the given histogram."""
    cumulative = np.cumsum(hist)
    t = threshold * SPATIAL * (r + s)
    check(t.denominator == 1 and t < min(r, s) * CAP, "threshold below the sentinel cell")
    total = 0
    for i in np.flatnonzero(hist):
        j = (t.numerator - r * int(i)) // s
        if j < 0:
            break
        total += int(hist[i]) * int(cumulative[j])
    return total


def run(case, angles, exp_bins):
    c = CASES[case]
    law = Law(c["alpha"], c["beta"])
    lower, upper, total = histograms(law, angles, exp_bins)
    den = total**2
    print(f"case={case} alpha={c['alpha']} beta={c['beta']} angles={angles} exp_bins={exp_bins} denominator={den}")
    rows = []
    for t in (c["low"], c["high"]):
        pair = {}
        for name in ("balanced", "uneven"):
            r, s = c[name]
            lo, hi = count(upper, r, s, t), count(lower, r, s, t)
            scaled = [lo * 10**7 // den, -(-hi * 10**7 // den)]
            print(f"t={t} weights={r}:{s} ({name}) CDF x 10^7 in [{scaled[0]}, {scaled[1]}]")
            pair[name] = (lo, hi, scaled)
        rows.append((t, pair))
    (tl, pl), (th, ph) = rows
    # Lower threshold: balanced CDF strictly above uneven CDF (reversal of the conjectured order).
    check(pl["balanced"][0] > pl["uneven"][1], f"strict reversal at t={tl}")
    # Upper threshold: balanced CDF strictly below uneven CDF.
    check(ph["balanced"][1] < ph["uneven"][0], f"strict order at t={th}")
    print("Certified: F_balanced > F_uneven at the lower threshold and F_balanced < F_uneven at the upper one.")
    return {
        "case": case, "alpha": str(c["alpha"]), "beta": str(c["beta"]),
        "balanced_weights": list(c["balanced"]), "uneven_weights": list(c["uneven"]),
        "angles": angles, "exp_bins": exp_bins, "denominator": str(den),
        "enclosures_times_1e7": {str(t): {k: v[2] for k, v in p.items()} for t, p in rows},
        "numerators": {str(t): {k: [str(v[0]), str(v[1])] for k, v in p.items()} for t, p in rows},
        "certified": True,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--case", choices=sorted(CASES), default="chen")
    p.add_argument("--angles", type=int)
    p.add_argument("--exp-bins", type=int, default=1024)
    p.add_argument("--output")
    args = p.parse_args()
    out = run(args.case, args.angles or CASES[args.case]["angles"], args.exp_bins)
    if args.output:
        with open(args.output, "w") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
