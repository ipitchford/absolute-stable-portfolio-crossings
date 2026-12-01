"""Exact rational checks for the limiting tail coefficients (Theorem 2.1) and the many-crossing
construction (Proposition 2.4). Uses only fractions.Fraction; every check raises SystemExit on failure.
Usage: python3 check_crossing_blocks.py [--output results/blocks.json]
"""
import argparse
import json
import sys
from fractions import Fraction as Q


def check(condition, message):
    if not condition:
        sys.exit("CHECK FAILED: " + message)


def lower(weights, offset):
    return sum((w / offset - w / (2 * w - offset) for w in weights if w > offset), Q(0))


def upper(weights, offset):
    return sum((w / (2 * w + offset) for w in weights), Q(0))


def compare_blocks(blocks):
    sizes = [Q(8**k) for k in range(blocks)]
    total = 2 * sum(sizes)
    balanced = [w / total for w in sizes for _ in range(2)]
    uneven = [w * factor / total for w in sizes for factor in (Q(1, 2), Q(3, 2))]
    check(sum(balanced) == sum(uneven) == 1, "weights sum to one")
    # Signs are for the balanced CDF minus the uneven CDF. A larger lower-tail offset u gives a
    # smaller threshold m(1-u), so offsets are listed in decreasing order (increasing thresholds).
    offsets = sorted((w * factor / total for w in sizes for factor in (Q(1, 3), Q(5, 4))), reverse=True)
    check(0 < min(offsets) < max(offsets) < 1, "offsets in (0,1)")
    deltas = [lower(balanced, u) - lower(uneven, u) for u in offsets]
    u = min(balanced + uneven) / 2
    deltas.append(upper(uneven, u) - upper(balanced, u))
    check(all(x != 0 for x in deltas), "nonzero limiting differences")
    check(all(x * y < 0 for x, y in zip(deltas, deltas[1:])), "alternating signs")
    check(len(deltas) - 1 == 2 * blocks, "number of sign changes")
    check(deltas[0] < 0, "first (smallest-threshold) sign negative")
    print(f"{2 * blocks:2d} components: {len(deltas):2d} alternating signs, {len(deltas) - 1} crossings forced in the limit argument")
    return len(deltas) - 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output")
    args = p.parse_args()
    a, b, u = [Q(1, 2)] * 2, [Q(1, 4), Q(3, 4)], Q(1, 5)
    check(lower(a, u) == Q(15, 4) and lower(b, u) == Q(140, 39), "lower coefficients 15/4, 140/39")
    check(upper(a, u) == Q(5, 6) and upper(b, u) == Q(95, 119), "upper coefficients 5/6, 95/119")
    check(lower(a, u) - lower(b, u) == Q(25, 156), "lower margin 25/156")
    check(upper(a, u) - upper(b, u) == Q(25, 714), "upper margin 25/714")
    z = Q(5, 4)
    check(-(Q(3, 2) / z - Q(3, 2) / (3 - z)) == Q(-12, 35), "D(5/4) = -12/35")
    check(Q(5, 4) * Q(1, 7) == Q(5, 28) and Q(5, 28) < Q(12, 35), "5/28 < 12/35")
    crossings = {2 * k: compare_blocks(k) for k in range(1, 13)}
    print("ALL CHECKS PASSED")
    if args.output:
        with open(args.output, "w") as f:
            json.dump({"margins": {"lower": "25/156", "upper": "25/714"},
                       "crossings_forced_by_dimension": crossings}, f, indent=1)


if __name__ == "__main__":
    main()
