"""Residual states and the direct path for one transformer position."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from atlas.figures import save

TEAL, BRONZE, GREY = "#469ea8", "#b8874f", "#77736c"
plt.rcParams.update({
    "font.size": 14,
    "mathtext.fontset": "cm",
    "svg.fonttype": "path",
    "savefig.transparent": True,
})

INITIAL = (0.4, -0.6)
ATTENTION = (0.7, 0.2)
MLP = (-0.3, 0.5)
AFTER_ATTENTION = tuple(r + a for r, a in zip(INITIAL, ATTENTION))
FINAL = tuple(r + m for r, m in zip(AFTER_ATTENTION, MLP))


def box(ax, x, y, width, height, colour):
    ax.add_patch(Rectangle(
        (x, y), width, height, facecolor=colour, edgecolor=colour,
        linewidth=1.4, alpha=0.10, joinstyle="miter",
    ))
    ax.add_patch(Rectangle(
        (x, y), width, height, facecolor="none", edgecolor=colour,
        linewidth=1.4, joinstyle="miter",
    ))


def arrow(ax, start, end, colour=GREY, width=1.4):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=16,
        linewidth=width, color=colour, shrinkA=3, shrinkB=3,
    ))


def state(ax, y, name, values, colour):
    box(ax, 1.0, y, 5.0, 1.5, colour)
    ax.text(3.5, y + 1.02, name, color=colour, fontsize=15,
            ha="center", va="center", fontweight="bold")
    ax.text(
        3.5, y + 0.43,
        rf"$({values[0]:.1f},\ {values[1]:.1f})$",
        color=colour, fontsize=18, ha="center", va="center",
    )


fig, ax = plt.subplots(figsize=(10.8, 9.2))
ax.set_xlim(0, 13)
ax.set_ylim(1.8, 12.2)
ax.axis("off")

state(ax, 10.0, r"Initial state $\mathbf{r}_t^{(0)}$", INITIAL, TEAL)
state(ax, 6.4, r"After attention $\mathbf{r}_t^{(1)}$", AFTER_ATTENTION, BRONZE)
state(ax, 2.8, r"Final state $\mathbf{r}_t^{(2)}$", FINAL, TEAL)

arrow(ax, (3.5, 9.95), (3.5, 8.0))
ax.text(6.35, 8.95, "Attention update", color=GREY, fontsize=15,
        ha="left", va="center", fontweight="bold")
ax.text(6.35, 8.35, r"$+\ \mathbf{a}_t=(0.7,\ 0.2)$", color=GREY,
        fontsize=17, ha="left", va="center")

arrow(ax, (3.5, 6.35), (3.5, 4.4))
ax.text(6.35, 5.35, "MLP update", color=GREY, fontsize=15,
        ha="left", va="center", fontweight="bold")
ax.text(6.35, 4.75, r"$+\ \mathbf{m}_t=(-0.3,\ 0.5)$", color=GREY,
        fontsize=17, ha="left", va="center")

box(ax, 8.6, 2.8, 3.6, 1.5, BRONZE)
ax.text(10.4, 3.55, r"Unembedding $U$", color=BRONZE, fontsize=16,
        ha="center", va="center", fontweight="bold")
arrow(ax, (6.05, 3.55), (8.5, 3.55), BRONZE, width=1.6)

ax.plot([6.0, 10.4], [10.75, 10.75], color=TEAL, linewidth=1.6,
        solid_capstyle="butt", solid_joinstyle="miter")
arrow(ax, (10.4, 10.75), (10.4, 4.4), TEAL, width=1.6)
ax.text(8.2, 11.35, "Direct path", color=TEAL, fontsize=15,
        ha="center", va="center", fontweight="bold")

save(fig, "residual-states")
