"""Floating-point (NOT certified) exploration of where two-term folded S1 stable portfolios cross.

For each case the folded density g and folded CDF G are computed by Fourier quadrature of the S1
characteristic function exp(-t^alpha (1 - i beta tan(pi alpha/2))) (scipy.integrate.quad, oscillatory
weights), tabulated on a grid and splined; the CDF of w1|X1| + w2|X2| is then computed by Gauss-Legendre
quadrature of g(y) G((x - w1 y)/w2). The script reports the largest value of F_balanced - F_uneven on a
threshold grid (a positive value is a numerically observed reversal of the conjectured order), and the
normalised tail gaps pi m^alpha (F_a - F_b) that Theorem 2.1 says converge.
These are diagnostics only; the paper's proofs and the interval certificates do not depend on them.
Tolerance: values are reported to 4 significant figures; agreement across platforms to ~1e-6 absolute
in CDF values is expected (quadrature error), so a reversal is reported only if the maximum exceeds 1e-5.
Usage: python3 onset_scan.py --output results/onset_scan.json
"""
import argparse
import json
import time

import numpy as np
from scipy import integrate, interpolate

CASES = [  # alpha, beta, balanced weights, uneven weights
    (0.90, 0.3, (0.6, 0.4), (0.8, 0.2)),
    (0.95, 0.3, (0.6, 0.4), (0.8, 0.2)),
    (0.98, 0.3, (0.6, 0.4), (0.8, 0.2)),
    (0.985, 0.3, (0.6, 0.4), (0.8, 0.2)),
    (0.99, 0.3, (0.6, 0.4), (0.8, 0.2)),
    (0.90, 0.6, (0.5, 0.5), (0.25, 0.75)),
    (0.97, 0.6, (0.5, 0.5), (0.25, 0.75)),
    (0.98, 0.6, (0.5, 0.5), (0.25, 0.75)),
    (0.90, 0.9, (0.5, 0.5), (0.25, 0.75)),
    (0.97, 0.9, (0.5, 0.5), (0.25, 0.75)),
    (0.98, 0.9, (0.5, 0.5), (0.25, 0.75)),
]
GAP_CASES = [0.99, 0.995, 0.998]  # beta = 0.3, weights (1/2,1/2) v (1/4,3/4), u = 1/5
REVERSAL_TOL = 1e-5


class Folded:
    def __init__(self, alpha, beta, xmax, step=0.01):
        self.alpha, self.m = alpha, beta * np.tan(np.pi * alpha / 2)
        tmax = 80.0 ** (1 / alpha)
        kern = lambda t: np.exp(-t**alpha) * np.cos(self.m * t**alpha)

        def g(z):
            a = integrate.quad(kern, 0, 1, weight="cos", wvar=z, limit=500)[0]
            b = integrate.quad(kern, 1, tmax, weight="cos", wvar=z, limit=2000)[0]
            return 2 / np.pi * (a + b)

        def G(z):
            if z == 0:
                return 0.0
            a = integrate.quad(lambda t: kern(t) * np.sin(z * t) / t, 0, 1, limit=500)[0]
            b = integrate.quad(lambda t: kern(t) / t, 1, tmax, weight="sin", wvar=z, limit=2000)[0]
            return 2 / np.pi * (a + b)

        grid = np.linspace(0, xmax, int(xmax / step) + 1)
        self.g = interpolate.CubicSpline(grid, [g(z) for z in grid])
        self.G = interpolate.CubicSpline(grid, [G(z) for z in grid])
        self.nodes, self.weights = np.polynomial.legendre.leggauss(64)

    def cdf(self, w1, w2, x):
        top = x / w1
        k = int(np.ceil(top / 0.1))
        tot = 0.0
        for j in range(k):
            lo, hi = top * j / k, top * (j + 1) / k
            y = (hi - lo) / 2 * self.nodes + (hi + lo) / 2
            tot += np.sum(self.weights * self.g(y) * self.G((x - w1 * y) / w2)) * (hi - lo) / 2
        return tot


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output")
    args = p.parse_args()
    out = {"note": "floating-point diagnostics, not certified", "scans": [], "normalised_gaps": []}
    for alpha, beta, a, b in CASES:
        t0 = time.time()
        m = beta * np.tan(np.pi * alpha / 2)
        xs = np.linspace(0.3 * m, 1.6 * m, 105)
        law = Folded(alpha, beta, 1.6 * m / min(a + b) + 5)
        diffs = [law.cdf(*a, x) - law.cdf(*b, x) for x in xs]
        k = int(np.argmax(diffs))
        pos = [float(x) for x, d in zip(xs, diffs) if d > REVERSAL_TOL]
        row = {"alpha": alpha, "beta": beta, "balanced": a, "uneven": b, "m": round(float(m), 4),
               "max_difference": float(f"{diffs[k]:.4g}"), "at": round(float(xs[k]), 3),
               "reversal_observed": bool(pos),
               "reversal_window": [round(min(pos), 2), round(max(pos), 2)] if pos else None}
        print(row, f"({time.time() - t0:.0f}s)", flush=True)
        out["scans"].append(row)
    s, u = 0.3, 0.2
    for alpha in GAP_CASES:
        m = s * np.tan(np.pi * alpha / 2)
        law = Folded(alpha, s, 1.2 * m / 0.25 + 5)
        k = np.pi * m**alpha
        lo, hi = m * (1 - u), m * (1 + u)
        lower_gap = k * (law.cdf(0.5, 0.5, lo) - law.cdf(0.25, 0.75, lo))
        upper_gap = k * (law.cdf(0.25, 0.75, hi) - law.cdf(0.5, 0.5, hi))
        row = {"alpha": alpha, "lower_gap": float(f"{lower_gap:.3g}"), "upper_gap": float(f"{upper_gap:.3g}"),
               "lower_limit": round((1 - s) * 25 / 156, 4), "upper_limit": round((1 - s) * 25 / 714, 4)}
        print(row, flush=True)
        out["normalised_gaps"].append(row)
    if args.output:
        with open(args.output, "w") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
