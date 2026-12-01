"""Certified CDF differences on a grid of thresholds (angular-endpoint method, case 'chen'),
written to results/crossing-grid.tsv and plotted to figures/crossing-intervals.pdf.
Run from the package root: python3 -E -s code/crossing_figure.py
"""
from fractions import Fraction
from pathlib import Path

from matplotlib import pyplot as plt

from finite_witness import CASES, Law, count, histograms


def main():
    c = CASES["chen"]
    low, high, total = histograms(Law(c["alpha"], c["beta"]), c["angles"], 1024)
    rows = []
    for j in range(50, 71):
        t = Fraction(j, 4)
        balanced_lower = count(high, 3, 2, t)
        balanced_upper = count(low, 3, 2, t)
        uneven_lower = count(high, 4, 1, t)
        uneven_upper = count(low, 4, 1, t)
        lower = (balanced_lower - uneven_upper) * 10**7 // total**2
        upper = -((uneven_lower - balanced_upper) * 10**7 // total**2)
        rows.append((float(t), lower, upper))
    root = Path(__file__).resolve().parent.parent
    (root / "results").mkdir(exist_ok=True)
    (root / "figures").mkdir(exist_ok=True)
    (root / "results" / "crossing-grid.tsv").write_text(
        "threshold\tlower_difference_times_1e7\tupper_difference_times_1e7\n"
        + "".join(f"{t}\t{l}\t{u}\n" for t, l, u in rows))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(6.5, 2.85), layout="constrained")
    ax.axhline(0, color="#5b565e", lw=.85)
    for t, l, u in rows:
        colour = "#007970" if l > 0 else "#933d68" if u < 0 else "#66606c"
        ax.vlines(t, l / 10**5, u / 10**5, color=colour, lw=2.1)
        ax.hlines([l / 10**5, u / 10**5], t - 0.044, t + 0.044, color=colour, lw=1)
    ax.set(xlabel="Threshold x", ylabel="F_(3/5,2/5)(x) - F_(4/5,1/5)(x)\n(percentage points)", xlim=(12.3, 17.7))
    ax.grid(axis="y", alpha=.14)
    fig.savefig(root / "figures" / "crossing-intervals.pdf", metadata={"CreationDate": None, "Author": "Anonymous"})
    fig.savefig(root / "figures" / "crossing-intervals.png", dpi=200, metadata={"Author": "Anonymous"})


if __name__ == "__main__":
    main()
