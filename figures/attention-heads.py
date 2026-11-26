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
I2 = [(1.0, 0.0), (0.0, 1.0)]
CHANGED_WQ = [(-1.0, 0.0), (0.0, 1.0)]
SCORES = [[sum(x[k] * y[k] for k in range(2)) for y in X] for x in X]
SCALED = [[value / math.sqrt(2) for value in row] for row in SCORES]
WEIGHTS = []
for i, row in enumerate(SCALED):
    exponentials = [math.exp(value) if j <= i else 0.0 for j, value in enumerate(row)]
    total = sum(exponentials)
    WEIGHTS.append([value / total for value in exponentials])
CHANGED_Q2 = tuple(sum(X[1][k] * CHANGED_WQ[k][j] for k in range(2)) for j in range(2))
CHANGED_SCORES = [sum(CHANGED_Q2[k] * x[k] for k in range(2)) for x in X]
CHANGED_SCALED = [value / math.sqrt(2) for value in CHANGED_SCORES]
CHANGED_EXPONENTIALS = [math.exp(value) for value in CHANGED_SCALED[:2]]
CHANGED_WEIGHTS = [value / sum(CHANGED_EXPONENTIALS) for value in CHANGED_EXPONENTIALS]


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


def arrow(ax, start, end, colour=GREY, width=1.2, both=False):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="<|-|>" if both else "-|>", mutation_scale=14,
                                 linewidth=width, color=colour, shrinkA=3, shrinkB=3))


def matrix(ax, cx, cy, data, cell_width=0.8, cell_height=0.55, colour=GREY, size=13):
    rows = len(data)
    columns = len(data[0])
    width = columns * cell_width
    height = rows * cell_height
    left = cx - width / 2
    bottom = cy - height / 2
    right = left + width
    top = bottom + height
    for i, row in enumerate(data):
        for j, value in enumerate(row):
            label(ax, left + (j + 0.5) * cell_width, top - (i + 0.5) * cell_height,
                  f"{value:.1f}", colour=colour, size=size, family=MONO)
    tick = 0.14
    ax.plot([left + tick, left, left, left + tick], [top, top, bottom, bottom], color=colour, linewidth=1.4)
    ax.plot([right - tick, right, right, right - tick], [top, top, bottom, bottom], color=colour, linewidth=1.4)
    return left, bottom, right, top


fig, ax = canvas(9.4, 5.6, (0, 10), (0, 6.4))
label(ax, 4.8, 6.02, "Sequence matrix $X$", size=18, weight="bold")
label(ax, 1.15, 5.15, "Token", size=14, weight="bold")
label(ax, 2.60, 5.15, "Row", size=14, weight="bold")
bounds = matrix(ax, 4.85, 3.30, X, cell_width=1.28, cell_height=0.90, colour=TEAL, size=18)
for i, token in enumerate(("The", "␣cat", "␣sat")):
    y = bounds[3] - (i + 0.5) * 0.90
    label(ax, 1.15, y, token, size=15, family=MONO)
    label(ax, 2.60, y, f"$\\mathbf{{x}}_{i + 1}$", colour=TEAL, size=16)
arrow(ax, (bounds[0], 4.95), (bounds[2], 4.95), GREY, both=True)
label(ax, 4.85, 5.35, "$d=2$ components", size=15)
arrow(ax, (6.90, bounds[1]), (6.90, bounds[3]), GREY, both=True)
label(ax, 7.25, 3.30, "$n=3$ positions", size=15, align="left")
box(ax, 3.35, 0.55, 3.0, 0.90, TEAL, fill=True, alpha=0.10)
label(ax, 4.85, 1.00, "$X\\in\\mathbb{R}^{3\\times2}$", colour=TEAL, size=19, weight="bold")
save(fig, "attention-input-shapes")


fig, ax = canvas(12.8, 6.8, (0, 14), (0, 8.0))
for cx, name, colour in ((2.75, "Q", TEAL), (7.00, "K", BRONZE), (11.25, "V", GREY)):
    long_name = {"Q": "Queries", "K": "Keys", "V": "Values"}[name]
    label(ax, cx, 7.52, f"{long_name} ${name}$", colour=colour, size=18, weight="bold")
    label(ax, cx, 6.83, f"$W_{name}=I_2\\in\\mathbb{{R}}^{{2\\times2}}$", colour=colour, size=16)
    matrix(ax, cx, 5.72, I2, cell_width=0.76, cell_height=0.58, colour=colour, size=15)
    arrow(ax, (cx, 5.02), (cx, 4.52), colour, width=1.4)
    label(ax, cx, 4.20, f"${name}=XW_{name}=X$", colour=colour, size=17)
    matrix(ax, cx, 2.77, X, cell_width=0.93, cell_height=0.62, colour=colour, size=14)
    label(ax, cx, 1.30, "$3\\times2$", colour=colour, size=17, weight="bold")
for x in (4.88, 9.13):
    ax.plot([x, x], [1.0, 7.25], color=FAINT, linewidth=1.0)
save(fig, "attention-qkv-projections")


fig, ax = canvas(11.6, 4.8, (0, 12), (0, 5.4))
label(ax, 1.0, 4.65, "Input row $i$", size=15, weight="bold")
label(ax, 4.0, 4.65, "Query projection", colour=TEAL, size=15, weight="bold")
label(ax, 8.0, 4.65, "Key projection", colour=BRONZE, size=15, weight="bold")
label(ax, 11.0, 4.65, "Input row $j$", size=15, weight="bold")
label(ax, 1.0, 3.85, "$\\mathbf{x}_i$", size=17)
label(ax, 4.0, 3.85, "$W_Q$", colour=TEAL, size=18)
label(ax, 8.0, 3.85, "$W_K$", colour=BRONZE, size=18)
label(ax, 11.0, 3.85, "$\\mathbf{x}_j$", size=17)
arrow(ax, (1.65, 3.85), (3.25, 3.85), TEAL, width=1.5)
arrow(ax, (4.65, 3.85), (5.55, 3.05), TEAL, width=1.5)
arrow(ax, (10.35, 3.85), (8.75, 3.85), BRONZE, width=1.5)
arrow(ax, (7.35, 3.85), (6.45, 3.05), BRONZE, width=1.5)
label(ax, 6.0, 2.80, "$W_QW_K^{\\top}$", size=21, weight="bold")
label(ax, 6.0, 2.05, "$\\mathbf{q}_i\\mathbf{k}_j^{\\top}=\\mathbf{x}_iW_QW_K^{\\top}\\mathbf{x}_j^{\\top}$", size=17)
box(ax, 0.65, 0.45, 4.75, 0.95, GREY, fill=True, alpha=0.09)
box(ax, 6.60, 0.45, 4.75, 0.95, TEAL, fill=True, alpha=0.12)
label(ax, 3.02, 1.02, "Opposed: $\\mathbf{q}_2\\mathbf{k}_1^{\\top}=-0.88$", size=17)
label(ax, 8.98, 1.02, "Aligned: $\\mathbf{q}_2\\mathbf{k}_2^{\\top}=1.16$", colour=TEAL, size=17)
save(fig, "attention-token-pair-interaction")


fig, ax = canvas(12.6, 5.4, (0, 13.2), (0, 6.0))
label(ax, 2.15, 5.50, "Key", size=16, weight="bold")
label(ax, 6.15, 5.50, "Dot product with $\\mathbf{q}_2=(1.0,0.4)$", size=14, weight="bold")
label(ax, 9.70, 5.50, "Raw score", size=14, weight="bold")
label(ax, 12.00, 5.50, "Scaled score", size=14, weight="bold")
calculations = (
    ("(1.0)(-0.8)+(0.4)(-0.2)", -0.88, SCALED[1][0]),
    ("(1.0)(1.0)+(0.4)(0.4)", 1.16, SCALED[1][1]),
    ("(1.0)(-0.5)+(0.4)(0.8)", -0.18, SCALED[1][2]),
)
for j, (calculation, raw, scaled) in enumerate(calculations):
    y = 4.45 - 1.45 * j
    colour = TEAL if j < 2 else GREY
    label(ax, 2.15, y, f"$\\mathbf{{k}}_{j + 1}=({X[j][0]:.1f},{X[j][1]:.1f})$", colour=colour, size=16)
    label(ax, 6.15, y, f"${calculation}$", colour=colour, size=15, family=MONO)
    label(ax, 9.70, y, f"$r_{{2{j + 1}}}={raw:.2f}$", colour=colour, size=15)
    label(ax, 12.00, y, f"$a_{{2{j + 1}}}\\approx{scaled:.3f}$", colour=colour, size=15)
    if j < 2:
        ax.plot([0.65, 12.70], [y - 0.73, y - 0.73], color=FAINT, linewidth=0.8)
save(fig, "attention-score-alignment")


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


fig, ax = canvas(9.8, 10.4, (0, 10), (0.2, 12.0))
centers = (10.65, 8.90, 7.15, 5.40, 3.65, 1.90)
titles = (
    "1. Query and keys",
    "2. Query-key dot products",
    "3. Scale by $1/\\sqrt{2}$",
    "4. Causal mask: $M[2,:]=(0,0,-\\infty)$",
    "5. Softmax over allowed entries",
    "6. Weighted value sum with $V=X$",
)
lines = (
    ("$\\mathbf{q}_2=(1.0,0.4)$", "$\\mathbf{k}_1=(-0.8,-0.2),\\ \\mathbf{k}_2=(1.0,0.4),\\ \\mathbf{k}_3=(-0.5,0.8)$"),
    ("$R[2,:]=(-0.88,1.16,-0.18)$",),
    ("$A[2,:]\\approx(-0.622,0.820,-0.127)$",),
    ("$B[2,:]\\approx(-0.622,0.820,-\\infty)$",),
    ("$P[2,:]\\approx(0.191,0.809,0)$",),
    ("$\\mathbf{o}_2=P[2,:]V$", "$\\mathbf{o}_2\\approx(0.656,0.285)$"),
)
for i, (cy, title, content) in enumerate(zip(centers, titles, lines)):
    colour = BRONZE if i == 5 else TEAL
    label(ax, 0.85, cy + 0.78, title, colour=colour, size=15, align="left", weight="bold")
    box(ax, 0.85, cy - 0.52, 8.30, 1.04, colour, fill=True, alpha=0.09, linewidth=1.3)
    if len(content) == 1:
        label(ax, 5.0, cy, content[0], colour=colour, size=16)
    else:
        label(ax, 5.0, cy + 0.23, content[0], colour=colour, size=15)
        label(ax, 5.0, cy - 0.23, content[1], colour=colour, size=14)
    if i < len(centers) - 1:
        arrow(ax, (9.15, cy), (9.15, centers[i + 1]), GREY, width=1.3)
save(fig, "attention-query-path")


fig, ax = canvas(13.8, 5.6, (0, 12.8), (0, 6.2))
label(ax, 1.25, 5.65, "Weight", size=15, weight="bold")
label(ax, 4.05, 5.65, "Value", size=15, weight="bold")
label(ax, 7.05, 5.65, "Weighted value", size=15, weight="bold")
label(ax, 11.05, 5.65, "Output", size=15, weight="bold")
for i, y in enumerate((4.45, 2.95, 1.45)):
    weight = WEIGHTS[2][i]
    value = X[i]
    contribution = (weight * value[0], weight * value[1])
    label(ax, 1.25, y, f"$\\alpha_{{3{i + 1}}}\\approx{weight:.3f}$", size=15)
    label(ax, 2.55, y, "$\\times$", size=17)
    label(ax, 4.05, y, f"$\\mathbf{{v}}_{i + 1}=({value[0]:.1f},{value[1]:.1f})$", size=15)
    label(ax, 5.60, y, "$\\approx$", size=17)
    label(ax, 7.15, y, f"$({contribution[0]:.3f},{contribution[1]:.3f})$", size=15, family=MONO)
    arrow(ax, (8.72, y), (9.72, 3.18 if i == 0 else 2.95 if i == 1 else 2.72), BRONZE, width=1.4)
box(ax, 9.77, 2.35, 2.58, 1.25, BRONZE, fill=True, alpha=0.10, linewidth=1.5)
output = tuple(sum(WEIGHTS[2][j] * X[j][k] for j in range(3)) for k in range(2))
label(ax, 11.06, 3.25, "$\\mathbf{o}_3$", colour=BRONZE, size=18, weight="bold")
label(ax, 11.06, 2.75, f"$({output[0]:.3f},{output[1]:.3f})$", colour=BRONZE, size=14, family=MONO)
save(fig, "attention-output-composition")


fig, ax = canvas(11.4, 6.8, (0, 11.8), (0, 7.8))
label(ax, 5.90, 7.43, "Constructed parameter change", size=18, weight="bold")
box(ax, 0.30, 1.20, 5.25, 5.65, TEAL, linewidth=1.3)
box(ax, 6.25, 1.20, 5.25, 5.65, BRONZE, linewidth=1.3)
label(ax, 2.925, 6.43, "Current projection", colour=TEAL, size=17, weight="bold")
label(ax, 8.875, 6.43, "Changed projection", colour=BRONZE, size=17, weight="bold")
label(ax, 2.925, 5.75, "$W_Q=I_2$", colour=TEAL, size=17)
label(ax, 7.05, 5.75, "$W_Q'=$", colour=BRONZE, size=17)
matrix(ax, 9.20, 5.75, CHANGED_WQ, cell_width=0.68, cell_height=0.48, colour=BRONZE, size=13)
label(ax, 2.925, 4.78, "$\\mathbf{q}_2=(1.0,0.4)$", colour=TEAL, size=16)
label(ax, 8.875, 4.78, "$\\mathbf{q}_2'=(-1.0,0.4)$", colour=BRONZE, size=16)
label(ax, 2.925, 3.88, "$(r_{21},r_{22})=(-0.88,1.16)$", colour=TEAL, size=16)
label(ax, 8.875, 3.88, "$(r'_{21},r'_{22})=(0.72,-0.84)$", colour=BRONZE, size=16)
label(ax, 2.925, 2.98, "$(a_{21},a_{22})\\approx(-0.622,0.820)$", colour=TEAL, size=15)
label(ax, 8.875, 2.98, "$(a'_{21},a'_{22})\\approx(0.509,-0.594)$", colour=BRONZE, size=15)
label(ax, 2.925, 1.98, "$(\\alpha_{21},\\alpha_{22})\\approx(0.191,0.809)$", colour=TEAL, size=15, weight="bold")
label(ax, 8.875, 1.98, "$(\\alpha'_{21},\\alpha'_{22})\\approx(0.751,0.249)$", colour=BRONZE, size=15, weight="bold")
arrow(ax, (5.66, 4.02), (6.14, 4.02), GREY, width=1.4)
label(ax, 5.90, 0.55, "$W_V'=W_V=I_2$, so every value vector stays fixed", size=17)
save(fig, "attention-qk-association")
