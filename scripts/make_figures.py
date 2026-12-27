"""Draw the three README figures from lap_shear_data.csv.

Run from the repository folder:  python scripts/make_figures.py
The images are saved in the folder "figures".
"""
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # draw to files, no window needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "figures"
BLUE, ORANGE, GREY, STEEL = "#0072B2", "#C04F00", "#595959", "#C9D1D9"
COLORS = {"A": BLUE, "B": ORANGE}
MARKERS = {"A": "o", "B": "s"}

plt.rcParams.update({
    "font.size": 11, "axes.titlesize": 12, "axes.titlelocation": "left",
    "axes.labelsize": 11, "xtick.labelsize": 10, "ytick.labelsize": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "savefig.dpi": 200, "savefig.bbox": "tight", "figure.facecolor": "white",
})


def load_data():
    """Read the CSV and add the strength: force divided by bonded area."""
    data = pd.read_csv(HERE / "data" / "lap_shear_data.csv")
    area = data["width_mm"] * data["overlap_mm"]
    data["strength_MPa"] = data["max_force_N"] / area
    return data


def draw_specimen():
    """Sketch of the test: side view (top) and top view (bottom)."""
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.set_xlim(-2.2, 12.2)
    ax.set_ylim(-3.6, 3.1)
    ax.axis("off")

    # Side view: two metal strips with a thin adhesive layer between them
    ax.add_patch(Rectangle((0, 1.35), 6, 0.35, fc=STEEL, ec=GREY))
    ax.add_patch(Rectangle((4, 0.85), 6, 0.35, fc=STEEL, ec=GREY))
    ax.add_patch(Rectangle((4, 1.2), 2, 0.15, fc=ORANGE, ec="none"))
    ax.text(0, 2.05, "Side view", color=GREY)
    ax.annotate("adhesive", xy=(5, 1.28), xytext=(7.2, 2.05), color=ORANGE,
                va="center", arrowprops=dict(arrowstyle="-", color=ORANGE))

    # Top view: the bonded area is where the strips overlap
    ax.add_patch(Rectangle((0, -2.3), 6, 1.6, fc=STEEL, ec=GREY))
    ax.add_patch(Rectangle((4, -2.3), 6, 1.6, fc=STEEL, ec=GREY))
    ax.add_patch(Rectangle((4, -2.3), 2, 1.6, fc=ORANGE, ec=GREY, alpha=0.75))
    ax.text(0, -0.45, "Top view", color=GREY)
    ax.annotate("", xy=(4, -2.6), xytext=(6, -2.6),
                arrowprops=dict(arrowstyle="<->", color="black"))
    ax.text(5, -2.8, "overlap (about 12.5 mm)", ha="center", va="top")
    ax.annotate("", xy=(3.6, -2.3), xytext=(3.6, -0.7),
                arrowprops=dict(arrowstyle="<->", color="black"))
    ax.text(3.4, -1.5, "width\n(about 25 mm)", ha="right", va="center")

    # Pulling force, drawn in both views
    for left, right in ((1.525, 1.025), (-1.5, -1.5)):
        ax.annotate("", xy=(-1.5, left), xytext=(-0.1, left),
                    arrowprops=dict(arrowstyle="-|>", color="black", lw=2))
        ax.annotate("", xy=(11.5, right), xytext=(10.1, right),
                    arrowprops=dict(arrowstyle="-|>", color="black", lw=2))
        ax.text(-1.65, left, "F", ha="right", va="center")
        ax.text(11.65, right, "F", ha="left", va="center")
    return fig


def draw_strength(data):
    """Every specimen as one point, with mean and standard deviation beside."""
    fig, ax = plt.subplots(figsize=(6, 4))
    for i, (batch, values) in enumerate(data.groupby("batch")["strength_MPa"]):
        values = np.sort(values)
        spread = np.tile([-0.06, 0.06], len(values))[: len(values)]
        ax.scatter(i - 0.12 + spread, values, s=38, color=COLORS[batch],
                   marker=MARKERS[batch], alpha=0.65, linewidths=0)
        mean, sd = values.mean(), values.std(ddof=1)
        ax.errorbar(i + 0.14, mean, yerr=sd, fmt="D", ms=8, capsize=5, lw=2,
                    color=COLORS[batch])
        ax.text(i + 0.21, mean, f"{mean:.2f} ± {sd:.2f}", va="center",
                color=COLORS[batch])
    ax.set_xticks([0, 1], ["Batch A", "Batch B"])
    ax.set_xlim(-0.45, 1.75)
    ax.set_ylim(15, 20.5)
    ax.set_yticks(range(15, 21))
    ax.grid(axis="y", color="#E5E5E5")
    ax.set_axisbelow(True)
    ax.set_ylabel("Lap shear strength (MPa)")
    ax.set_title("Batch B is weaker than batch A")
    return fig


def shuffled_differences(data):
    """Difference A - B for every possible way to deal 16 values into 8 + 8."""
    values = data["strength_MPa"].to_numpy()
    n = len(values)
    n_a = int((data["batch"] == "A").sum())
    total = values.sum()
    sums = np.array([values[list(c)].sum() for c in combinations(range(n), n_a)])
    return sums / n_a - (total - sums) / (n - n_a)


def draw_chance(data):
    """How big would the difference be if the labels A and B meant nothing?"""
    means = data.groupby("batch")["strength_MPa"].mean()
    measured = means["A"] - means["B"]
    diffs = shuffled_differences(data)
    extreme = int((np.abs(diffs) >= abs(measured) - 1e-9).sum())
    print(f"measured difference: {measured:.2f} MPa")
    print(f"shuffles at least as extreme: {extreme} of {len(diffs)}")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(diffs, bins=np.arange(-2.4, 2.41, 0.15), color="#8A8A8A",
            edgecolor="white")
    ax.axvline(measured, ymax=0.62, color=ORANGE, lw=2.5)
    ax.text(measured, ax.get_ylim()[1] * 0.66, f"measured:\n{measured:.2f} MPa",
            color=ORANGE, ha="center", va="bottom")
    ax.set_xlim(-2.6, 2.6)
    ax.set_xlabel("Difference between the two groups, A − B (MPa)")
    ax.set_ylabel("Number of shuffles")
    ax.set_title("Shuffling the labels almost never gives such a big difference")
    return fig


def main():
    data = load_data()
    OUT.mkdir(exist_ok=True)
    figures = {"specimen": draw_specimen(), "strength": draw_strength(data),
               "chance": draw_chance(data)}
    for name, fig in figures.items():
        fig.savefig(OUT / f"{name}.png")
        plt.close(fig)
    print("saved:", ", ".join(f"figures/{n}.png" for n in figures))
    return figures


if __name__ == "__main__":
    main()
