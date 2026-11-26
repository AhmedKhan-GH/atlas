"""Schematic of code and data movement in local and remote nnsight traces."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from atlas.figures import save

TEAL, BRONZE, GREY = "#469ea8", "#b8874f", "#77736c"
plt.rcParams.update({
    "font.size": 13,
    "svg.fonttype": "path",
    "savefig.transparent": True,
})


def rectangle(ax, x, y, width, height, colour, fill=False, linewidth=1.4):
    ax.add_patch(Rectangle(
        (x, y), width, height,
        facecolor=colour if fill else "none",
        edgecolor=colour,
        linewidth=linewidth,
        alpha=0.10 if fill else 1.0,
        joinstyle="miter",
    ))
    if fill:
        ax.add_patch(Rectangle(
            (x, y), width, height,
            facecolor="none", edgecolor=colour,
            linewidth=linewidth, joinstyle="miter",
        ))


def arrow(ax, start, end, colour=GREY):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=16,
        linewidth=1.5, color=colour, shrinkA=3, shrinkB=3,
    ))


def label(ax, x, y, text, colour=GREY, size=13, weight=None):
    ax.text(
        x, y, text, color=colour, fontsize=size,
        ha="center", va="center", fontweight=weight,
    )


fig, ax = plt.subplots(figsize=(11.5, 7.0))
ax.set_xlim(0, 13)
ax.set_ylim(0, 10)
ax.axis("off")

label(ax, 6.5, 9.55, "Local execution", size=16, weight="bold")
rectangle(ax, 0.4, 6.1, 12.2, 2.9, GREY)
label(ax, 1.55, 8.55, "Local process", size=13, weight="bold")
for x, width, text, colour in (
    (0.9, 3.0, "Inputs and\ntrace source", TEAL),
    (5.0, 3.1, "Local weights and\nforward pass", BRONZE),
    (9.2, 2.9, "Saved values", TEAL),
):
    rectangle(ax, x, 6.65, width, 1.25, colour, fill=True)
    label(ax, x + width / 2, 7.275, text, colour=colour, size=14)
arrow(ax, (3.95, 7.275), (4.9, 7.275))
arrow(ax, (8.15, 7.275), (9.1, 7.275))

label(ax, 6.5, 5.45, "Remote execution through NDIF", size=16, weight="bold")
rectangle(ax, 0.4, 0.45, 5.6, 4.45, GREY)
rectangle(ax, 7.0, 0.45, 5.6, 4.45, GREY)
label(ax, 3.2, 4.45, "Local process", size=13, weight="bold")
label(ax, 9.8, 4.45, "NDIF server", size=13, weight="bold")

rectangle(ax, 0.95, 2.55, 4.5, 1.2, TEAL, fill=True)
label(ax, 3.2, 3.15, "Inputs and trace source", colour=TEAL, size=14)
rectangle(ax, 0.95, 0.85, 4.5, 0.9, TEAL, fill=True)
label(ax, 3.2, 1.3, "Saved values", colour=TEAL, size=14)
rectangle(ax, 7.55, 1.55, 4.5, 1.5, BRONZE, fill=True)
label(ax, 9.8, 2.3, "Hosted weights and\nforward pass", colour=BRONZE, size=14)

arrow(ax, (5.55, 3.15), (7.45, 2.75), BRONZE)
label(ax, 6.5, 3.45, "Request", colour=BRONZE, size=12)
arrow(ax, (7.45, 1.65), (5.55, 1.3), TEAL)
label(ax, 6.5, 1.1, "Saved values only", colour=TEAL, size=12)

save(fig, "nnsight-tracing")
