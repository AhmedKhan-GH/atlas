"""Objects and evidence links in a research brief."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from atlas.figures import save

TEAL, BRONZE, GREY = "#469ea8", "#b8874f", "#77736c"
plt.rcParams.update({
    "font.size": 14,
    "savefig.transparent": True,
    "svg.fonttype": "path",
})


def box(ax, x, y, width, height, title, detail, colour):
    ax.add_patch(Rectangle(
        (x, y), width, height, facecolor=colour, edgecolor=colour,
        linewidth=1.4, alpha=0.10, joinstyle="miter",
    ))
    ax.add_patch(Rectangle(
        (x, y), width, height, facecolor="none", edgecolor=colour,
        linewidth=1.4, joinstyle="miter",
    ))
    ax.text(x + width / 2, y + height * 0.66, title, color=colour,
            fontsize=16, ha="center", va="center", fontweight="bold")
    ax.text(x + width / 2, y + height * 0.31, detail, color=GREY,
            fontsize=12.5, ha="center", va="center")


def arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=16,
        linewidth=1.4, color=GREY, shrinkA=3, shrinkB=3,
    ))


fig, ax = plt.subplots(figsize=(12.4, 8.2))
ax.set_xlim(0, 15)
ax.set_ylim(0, 11)
ax.axis("off")

box(ax, 4.8, 8.2, 5.4, 1.8, "North star", "Behavior that ultimately matters", TEAL)
box(ax, 0.3, 4.6, 4.1, 1.8, "Research question", "A question evidence can answer", BRONZE)
box(ax, 5.4, 4.6, 4.1, 1.8, "Proxy task", "A smaller measurable study", TEAL)
box(ax, 10.6, 4.6, 4.1, 1.8, "Metric and baseline", "Prediction before outcomes", BRONZE)
box(ax, 5.4, 0.7, 4.1, 1.8, "Proxy limitations", "Ways evidence can diverge", GREY)

arrow(ax, (7.5, 8.1), (7.5, 6.55))
arrow(ax, (4.45, 5.5), (5.3, 5.5))
arrow(ax, (9.65, 5.5), (10.5, 5.5))
arrow(ax, (7.5, 4.5), (7.5, 2.6))

save(fig, "research-design-links")
