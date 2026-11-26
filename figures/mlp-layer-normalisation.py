"""Figures for MLP blocks and layer normalisation."""
from fractions import Fraction

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from atlas.figures import save

TEAL, BRONZE, GREY, FAINT = "#469ea8", "#b8874f", "#77736c", "#d6d0c7"
plt.rcParams.update({
    "font.size": 12,
    "mathtext.fontset": "cm",
    "svg.fonttype": "path",
    "savefig.transparent": True,
})


def label(ax, x, y, text, colour=GREY, size=14, weight=None):
    ax.text(x, y, text, color=colour, fontsize=size, ha="center", va="center", fontweight=weight)


def box(ax, x, y, width, height, colour):
    ax.add_patch(Rectangle(
        (x, y), width, height,
        facecolor=colour, edgecolor=colour, linewidth=1.3,
        alpha=0.10, joinstyle="miter",
    ))
    ax.add_patch(Rectangle(
        (x, y), width, height,
        facecolor="none", edgecolor=colour, linewidth=1.3, joinstyle="miter",
    ))


def arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=16,
        linewidth=1.4, color=GREY, shrinkA=3, shrinkB=3,
    ))


fig, ax = plt.subplots(figsize=(10.0, 4.2))
ax.set_xlim(0, 14)
ax.set_ylim(0.7, 6.8)
ax.axis("off")
for x, heading in ((1.8, "Input vector"), (7.0, "Shared MLP"), (12.2, "Output vector")):
    label(ax, x, 6.25, heading, size=15, weight="bold")
for row, y in enumerate((4.9, 3.35, 1.8), start=1):
    box(ax, 0.5, y - 0.48, 2.6, 0.96, TEAL)
    box(ax, 5.5, y - 0.48, 3.0, 0.96, BRONZE)
    box(ax, 10.9, y - 0.48, 2.6, 0.96, TEAL)
    label(ax, 1.8, y, rf"$\mathbf{{x}}_{row}$", TEAL, size=17)
    label(ax, 7.0, y, r"$f$", BRONZE, size=18)
    label(ax, 12.2, y, rf"$f(\mathbf{{x}}_{row})$", TEAL, size=17)
    arrow(ax, (3.15, y), (5.45, y))
    arrow(ax, (8.55, y), (10.85, y))
save(fig, "mlp-position-wise")


VALUES = (Fraction(0), Fraction(1), Fraction(2))
MEAN = sum(VALUES) / len(VALUES)
DEVIATIONS = tuple(value - MEAN for value in VALUES)
SQUARED_DEVIATIONS = tuple(value * value for value in DEVIATIONS)
VARIANCE = sum(SQUARED_DEVIATIONS) / len(SQUARED_DEVIATIONS)
assert MEAN == 1
assert DEVIATIONS == (Fraction(-1), Fraction(0), Fraction(1))
assert SQUARED_DEVIATIONS == (Fraction(1), Fraction(0), Fraction(1))
assert VARIANCE == Fraction(2, 3)

fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.2), gridspec_kw={"wspace": 0.32})
fig.patch.set_alpha(0)
positions = range(len(VALUES))
for ax in axes:
    ax.set_facecolor("none")
    ax.set_xlim(-0.6, 2.9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(FAINT)
    ax.spines["bottom"].set_color(FAINT)
    ax.tick_params(axis="both", colors=GREY, labelsize=12, length=3, color=FAINT)
    ax.grid(axis="y", color=FAINT, linewidth=0.7, alpha=0.55)
    ax.set_axisbelow(True)

left, right = axes
left.bar(positions, [float(value) for value in VALUES], width=0.55, color=TEAL)
left.axhline(float(MEAN), color=BRONZE, linewidth=1.5, linestyle=(0, (5, 3)))
left.set_ylim(0, 2.35)
left.set_yticks([0, 1, 2])
left.set_xticks(list(positions), [rf"$x_{k}$" for k in range(1, 4)])
left.set_title("Components", color=GREY, fontsize=15, pad=14)
left.set_ylabel("Value", color=GREY, fontsize=12, labelpad=8)
for x, value in enumerate(VALUES):
    left.text(x, float(value) + 0.09, str(value), color=TEAL, fontsize=13, ha="center", va="bottom")
left.text(2.55, 1.10, r"$\mu=1$", color=BRONZE, fontsize=14, ha="center", va="bottom")

right.bar(positions, [float(value) for value in SQUARED_DEVIATIONS], width=0.55, color=BRONZE)
right.axhline(float(VARIANCE), color=TEAL, linewidth=1.5, linestyle=(0, (5, 3)))
right.set_ylim(0, 1.35)
right.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])
right.set_xticks(list(positions), [rf"$(x_{k}-\mu)^2$" for k in range(1, 4)])
right.set_title("Squared deviations", color=GREY, fontsize=15, pad=14)
for x, value in enumerate(SQUARED_DEVIATIONS):
    right.text(x, float(value) + 0.055, str(value), color=BRONZE, fontsize=13, ha="center", va="bottom")
right.text(1.0, 0.72, r"$\sigma^2=\frac{2}{3}$", color=TEAL, fontsize=14, ha="center", va="bottom")
save(fig, "layer-normalisation-mean-variance")
