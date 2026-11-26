"""Figures for Attention heads and causal masking."""
import math

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from atlas.figures import save

TEAL, BRONZE, GREY, FAINT = "#469ea8", "#b8874f", "#77736c", "#d6d0c7"
MONO = "DejaVu Sans Mono"
plt.rcParams.update({
    "font.size": 13,
    "mathtext.fontset": "cm",
    "svg.fonttype": "path",
    "savefig.transparent": True,
})

X = [(-0.8, -0.2), (1.0, 0.4), (-0.5, 0.8)]
SCORES = [[sum(x[k] * y[k] for k in range(2)) for y in X] for x in X]
SCALED = [[value / math.sqrt(2) for value in row] for row in SCORES]
WEIGHTS = []
for i, row in enumerate(SCALED):
    exponentials = [math.exp(value) if j <= i else 0.0 for j, value in enumerate(row)]
    total = sum(exponentials)
    WEIGHTS.append([value / total for value in exponentials])


def canvas(width, height, xlim, ylim):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def label(ax, x, y, text, colour=GREY, size=13, align="center", family=None, weight=None, rotation=0):
    ax.text(x, y, text, color=colour, fontsize=size, ha=align, va="center", family=family,
            fontweight=weight, rotation=rotation)


def box(ax, x, y, width, height, colour=FAINT, fill=False, alpha=0.12, linewidth=1.2):
    ax.add_patch(Rectangle((x, y), width, height, facecolor=colour if fill else "none", edgecolor=colour,
                           linewidth=linewidth, alpha=alpha if fill else 1.0, joinstyle="miter"))


def arrow(ax, start, end, colour=GREY, width=1.2):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=14, linewidth=width,
                                 color=colour, shrinkA=3, shrinkB=3))


fig, ax = canvas(8.2, 5.8, (0, 9.4), (0, 7.0))
cell = 1.62
x0 = 3.25
y_top = 5.55
label(ax, 5.68, 6.48, "Key position $j$", size=16, weight="bold")
label(ax, 0.72, 3.33, "Query position $i$", size=16, weight="bold", rotation=90)
for j in range(3):
    label(ax, x0 + (j + 0.5) * cell, 5.94, str(j + 1), size=16, family=MONO, weight="bold")
for i in range(3):
    y = y_top - (i + 1) * cell
    label(ax, 2.67, y + cell / 2, str(i + 1), size=16, family=MONO, weight="bold")
    for j in range(3):
        allowed = j <= i
        colour = TEAL if allowed else FAINT
        box(ax, x0 + j * cell, y, cell, cell, colour, fill=True, alpha=0.13 if allowed else 0.20)
        text = f"{SCORES[i][j]:.2f}" if allowed else "masked"
        label(ax, x0 + (j + 0.5) * cell, y + cell / 2, text,
              colour=TEAL if allowed else GREY, size=17 if allowed else 13,
              family=MONO if allowed else None, weight="bold" if allowed else None)
save(fig, "attention-causal-mask")


fig, ax = canvas(13.8, 5.6, (0, 12.8), (0, 6.2))
label(ax, 1.25, 5.65, "Weight", size=15, weight="bold")
label(ax, 4.05, 5.65, "Value", size=15, weight="bold")
label(ax, 7.05, 5.65, "Weighted value", size=15, weight="bold")
label(ax, 11.05, 5.65, "Output", size=15, weight="bold")
for i, y in enumerate((4.45, 2.95, 1.45)):
    weight = WEIGHTS[2][i]
    value = X[i]
    contribution = (weight * value[0], weight * value[1])
    label(ax, 1.25, y, f"$\\alpha_{{3{i + 1}}}\\approx{weight:.6f}$", size=15)
    label(ax, 2.55, y, "$\\times$", size=17)
    label(ax, 4.05, y, f"$\\mathbf{{v}}_{i + 1}=({value[0]:.1f},{value[1]:.1f})$", size=15)
    label(ax, 5.60, y, "$\\approx$", size=17)
    label(ax, 7.15, y, f"$({contribution[0]:.6f},{contribution[1]:.6f})$", size=15, family=MONO)
    arrow(ax, (8.72, y), (9.72, 3.18 if i == 0 else 2.95 if i == 1 else 2.72), BRONZE, width=1.4)
box(ax, 9.77, 2.35, 2.58, 1.25, BRONZE, fill=True, alpha=0.10, linewidth=1.5)
output = tuple(sum(WEIGHTS[2][j] * X[j][k] for j in range(3)) for k in range(2))
label(ax, 11.06, 3.25, "$\\mathbf{o}_3$", colour=BRONZE, size=18, weight="bold")
label(ax, 11.06, 2.75, f"$({output[0]:.6f},{output[1]:.6f})$", colour=BRONZE, size=14, family=MONO)
save(fig, "attention-output-composition")
