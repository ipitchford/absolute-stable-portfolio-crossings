"""Schematic of what is proved about (SD) for folded S1 stable laws in the (alpha, |beta|) plane.
Proven-true regions are drawn exactly from their formulas; the proven-false statement is qualitative
(a left neighbourhood of alpha = 1 for each fixed 0 < |beta| < 1) and is marked by the two certified points.
Run from the package root: python3 -E -s code/phase_figure.py
"""
from pathlib import Path

import numpy as np
from matplotlib import pyplot as plt
from mpmath import findroot, mp, pi, sin

mp.dps = 30
ALPHA_LOW = float(findroot(lambda a: a / sin(pi * a) ** 2 - 1, 0.69))  # Simon's bound gives alpha_* >= this


def main():
    root = Path(__file__).resolve().parent.parent
    (root / "figures").mkdir(exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(6.2, 4.4), layout="constrained")
    a = np.linspace(1e-3, 0.9999, 2000)
    s_ic = np.tan(np.pi * a / 6) / np.tan(np.pi * a / 2)
    ax.axvspan(0, ALPHA_LOW, color="#d4ece9", lw=0,
               label=r"(SD) for every $\beta$: $\alpha\leq 0.688$ (Simon's criterion)")
    ax.axvspan(ALPHA_LOW, 0.75, color="#ece6ee", lw=0, label=r"the threshold $\alpha_*$ lies in this band")
    ax.fill_between(a, 0, s_ic, color="#7fc4bd", lw=0, label=r"(SD) via inverted concavity: angle $\leq\pi/6$")
    ax.plot([0, 1], [1, 1], color="#007970", lw=2.5, label=r"(SD) holds: $|\beta|=1$")
    ax.plot([0.99, 0.98], [0.3, 0.6], "o", color="#933d68", ms=6,
            label=r"(SD) fails: certified crossings ($\alpha$=0.99 and 0.98)")
    ax.annotate("(SD) fails as $\\alpha\\to1$\nfor each fixed $0<|\\beta|<1$", xy=(0.993, 0.45), xytext=(0.72, 0.52),
                arrowprops=dict(arrowstyle="->", color="#933d68"), color="#933d68", fontsize=8)
    ax.set(xlim=(0, 1), ylim=(0, 1.05), xlabel=r"stability index $\alpha$", ylabel=r"skewness $|\beta|$")
    fig.legend(loc="outside lower center", ncol=1, fontsize=7.5, frameon=False)
    fig.savefig(root / "figures" / "phase-picture.pdf", metadata={"CreationDate": None, "Author": "Anonymous"})
    fig.savefig(root / "figures" / "phase-picture.png", dpi=200, metadata={"Author": "Anonymous"})
    print(f"alpha lower bound from Simon's inequality: {ALPHA_LOW:.10f}")


if __name__ == "__main__":
    main()
