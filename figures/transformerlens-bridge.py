"""Canonical cache keys for residual states and block outputs."""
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

ROWS = [
    (10.0, "Initial residual state", r"$\mathbf{r}_p^{(0)}$", "blocks.0.hook_in", TEAL, "state"),
    (8.0, "Attention branch output", r"$\mathbf{a}_p$", "blocks.0.attn.hook_out", BRONZE, "branch"),
    (6.0, "Intermediate state", r"$\mathbf{r}_p^{\mathrm{mid}}$", "blocks.0.ln2.hook_in", TEAL, "state"),
    (4.0, "MLP branch output", r"$\mathbf{m}_p$", "blocks.0.mlp.hook_out", BRONZE, "branch"),
    (2.0, "Block output state", r"$\mathbf{r}_p^{(1)}$", "blocks.0.hook_out", TEAL, "state"),
]


def box(ax, x, y, width, height, colour):
    ax.add_patch(Rectangle(
        (x, y), width, height, facecolor=colour, edgecolor=colour,
        linewidth=1.4, alpha=0.10, joinstyle="miter",
    ))
    ax.add_patch(Rectangle(
        (x, y), width, height, facecolor="none", edgecolor=colour,
        linewidth=1.4, joinstyle="miter",
    ))


def arrow(ax, start, end, colour=GREY):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=16,
        linewidth=1.4, color=colour, shrinkA=3, shrinkB=3,
    ))


fig, ax = plt.subplots(figsize=(13.2, 9.0))
ax.set_xlim(0, 15)
ax.set_ylim(1.1, 12.0)
ax.axis("off")

ax.text(4.3, 11.55, "Chapter 1 tensor at [b, p, :]", color=GREY,
        fontsize=16, ha="center", va="center", fontweight="bold")
ax.text(11.7, 11.55, "Canonical cache key", color=GREY,
        fontsize=16, ha="center", va="center", fontweight="bold")

for y, label, symbol, key, colour, kind in ROWS:
    x, width = (4.3, 4.3) if kind == "state" else (0.2, 3.5)
    box(ax, x, y, width, 1.25, colour)
    label_size = 13 if kind == "state" else 12
    ax.text(x + width / 2, y + 0.82, label, color=colour, fontsize=label_size,
            ha="center", va="center", fontweight="bold")
    ax.text(x + width / 2, y + 0.34, symbol, color=colour, fontsize=17,
            ha="center", va="center")
    ax.text(9.2, y + 0.625, key, color=GREY, fontsize=14,
            ha="left", va="center", family="monospace")

arrow(ax, (6.45, 9.95), (6.45, 7.35))
arrow(ax, (6.45, 5.95), (6.45, 3.35))
arrow(ax, (3.75, 8.625), (6.35, 8.625), BRONZE)
arrow(ax, (3.75, 4.625), (6.35, 4.625), BRONZE)
ax.text(6.65, 8.625, "+", color=GREY, fontsize=23,
        ha="left", va="center")
ax.text(6.65, 4.625, "+", color=GREY, fontsize=23,
        ha="left", va="center")

save(fig, "transformerlens-bridge")
