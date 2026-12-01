"""Decision procedure for simple baselines and one-component ablations."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle

from atlas.figures import save

TEAL, BRONZE, GREY = "#469ea8", "#b8874f", "#77736c"
plt.rcParams.update({
    "font.size": 14,
    "mathtext.fontset": "cm",
    "svg.fonttype": "path",
    "savefig.transparent": True,
})


def box(ax, x, y, width, height, text, colour=TEAL):
    ax.add_patch(Rectangle(
        (x, y), width, height, facecolor=colour, edgecolor=colour,
        linewidth=1.4, alpha=0.10, joinstyle="miter",
    ))
    ax.add_patch(Rectangle(
        (x, y), width, height, facecolor="none", edgecolor=colour,
        linewidth=1.4, joinstyle="miter",
    ))
    ax.text(x + width / 2, y + height / 2, text, color=colour,
            ha="center", va="center", fontweight="bold", linespacing=1.35)


def arrow(ax, start, end, colour=GREY):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=16,
        linewidth=1.4, color=colour, shrinkA=3, shrinkB=3,
    ))


fig, ax = plt.subplots(figsize=(12.4, 7.4))
ax.set_xlim(0, 14)
ax.set_ylim(0, 10)
ax.axis("off")

box(ax, 0.4, 6.4, 2.2, 1.3, "Research\nquestion")
box(ax, 3.2, 6.4, 2.5, 1.3, "Simple\nbaseline")
box(ax, 6.3, 6.4, 2.5, 1.3, "Proposed\nmethod", BRONZE)
box(ax, 9.4, 6.4, 3.1, 1.3, "Compare\noutcomes")

arrow(ax, (2.65, 7.05), (3.1, 7.05))
arrow(ax, (5.75, 7.05), (6.2, 7.05))
arrow(ax, (8.85, 7.05), (9.3, 7.05))

box(
    ax, 3.2, 8.35, 9.3, 0.75,
    "Same data  ·  same metric  ·  same compute budget", GREY,
)
for x in (4.45, 7.55, 10.95):
    arrow(ax, (x, 8.3), (x, 7.8), GREY)

diamond = Polygon(
    [(10.95, 5.45), (12.75, 4.35), (10.95, 3.25), (9.15, 4.35)],
    closed=True, facecolor=TEAL, edgecolor=TEAL, linewidth=1.4,
    alpha=0.10, joinstyle="miter",
)
ax.add_patch(diamond)
ax.add_patch(Polygon(
    [(10.95, 5.45), (12.75, 4.35), (10.95, 3.25), (9.15, 4.35)],
    closed=True, facecolor="none", edgecolor=TEAL, linewidth=1.4,
    joinstyle="miter",
))
ax.text(10.95, 4.35, "Added method\nneeded?", color=TEAL,
        ha="center", va="center", fontweight="bold", linespacing=1.35)
arrow(ax, (10.95, 6.3), (10.95, 5.55))

box(ax, 5.45, 3.7, 2.6, 1.3, "Accept the\nbaseline")
arrow(ax, (9.05, 4.35), (8.15, 4.35))
ax.text(8.58, 4.68, "No", color=GREY, ha="center", va="center",
        fontweight="bold")

box(ax, 9.55, 1.0, 2.8, 1.3, "Ablate one\ncomponent", BRONZE)
arrow(ax, (10.95, 3.15), (10.95, 2.4), BRONZE)
ax.text(11.28, 2.78, "Yes", color=BRONZE, ha="left", va="center",
        fontweight="bold")

box(ax, 5.45, 1.0, 2.6, 1.3, "Keep needed\nparts")
arrow(ax, (9.45, 1.65), (8.15, 1.65))

save(fig, "method-minimalism")
