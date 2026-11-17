"""The four figures of section 19.1, Vector arithmetic.

Colours read on both the light and the dark page: u in turquoise, v in bronze, results in cinnabar, and a mid-grey
grid and text. Backgrounds are transparent.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

from atlas.figures import save

U, V, R, GREY = "#469ea8", "#b8874f", "#c0675c", "#8f8a82"
plt.rcParams.update({"font.size": 12, "mathtext.fontset": "cm", "svg.fonttype": "path", "savefig.transparent": True})


def arrow(ax, start, end, colour, dashed=False, width=2.2):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=16, lw=width, color=colour,
                                 linestyle=(0, (5, 4)) if dashed else "-", shrinkA=0, shrinkB=0))


def label(ax, xy, text, colour, dx=0.0, dy=0.0):
    ax.text(xy[0] + dx, xy[1] + dy, text, color=colour, ha="center", va="center", fontsize=15)


def canvas(width, height, xlim, ylim, grid=False):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    if grid:
        for x in range(int(xlim[0]) + 1, int(xlim[1]) + 1):
            ax.plot([x, x], ylim, color=GREY, lw=0.6, alpha=0.35)
        for y in range(int(ylim[0]) + 1, int(ylim[1]) + 1):
            ax.plot(xlim, [y, y], color=GREY, lw=0.6, alpha=0.35)
    return fig, ax


# 1. Tip to tail, and the parallelogram: both orders reach the same point.
fig, ax = canvas(5.2, 3.6, (-0.6, 6.8), (-0.6, 4.6))
O, u, v = (0, 0), (4, 1), (2, 3)
s = (u[0] + v[0], u[1] + v[1])
arrow(ax, O, u, U)
arrow(ax, u, s, V)
arrow(ax, O, v, V, dashed=True, width=1.6)
arrow(ax, v, s, U, dashed=True, width=1.6)
arrow(ax, O, s, R, width=2.6)
ax.plot(*O, "o", color=GREY, ms=5)
label(ax, (2, 0.5), r"$\mathbf{u}$", U, dy=-0.45)
label(ax, (5, 2.5), r"$\mathbf{v}$", V, dx=0.45)
label(ax, (1, 1.5), r"$\mathbf{v}$", V, dx=-0.45)
label(ax, (4, 3.5), r"$\mathbf{u}$", U, dy=0.4)
label(ax, (3, 2), r"$\mathbf{u}+\mathbf{v}$", R, dx=0.55, dy=-0.15)
save(fig, "vector-addition-parallelogram")

# 2. Scaling: the same direction for a positive factor, the opposite one for a negative factor.
fig, ax = canvas(6.4, 1.5, (-0.4, 9.2), (-0.6, 1.6))
d = (1.2, 0.6)
for x0, c, text in ((0.0, 1.0, r"$\mathbf{v}$"), (1.8, 2.0, r"$2\mathbf{v}$"), (4.6, 0.5, r"$\frac{1}{2}\mathbf{v}$")):
    end = (x0 + c * d[0], c * d[1])
    arrow(ax, (x0, 0), end, V)
    label(ax, ((x0 + end[0]) / 2, end[1] / 2), text, V, dx=-0.2, dy=0.45)
start = (8.6, 0.9)
end = (start[0] - 1.5 * d[0], start[1] - 1.5 * d[1])
arrow(ax, start, end, R)
label(ax, ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2), r"$-1.5\,\mathbf{v}$", R, dx=0.25, dy=-0.5)
save(fig, "vector-scaling")

# 3. The difference: from the tip of v to the tip of u, when both start at one point.
fig, ax = canvas(4.6, 3.4, (-0.6, 5.2), (-1.4, 3.6))
O, u, v = (0, 0), (4, 3), (3, -0.6)
arrow(ax, O, u, U)
arrow(ax, O, v, V)
arrow(ax, v, u, R, width=2.6)
ax.plot(*O, "o", color=GREY, ms=5)
label(ax, (2, 1.5), r"$\mathbf{u}$", U, dx=-0.35, dy=0.3)
label(ax, (1.5, -0.3), r"$\mathbf{v}$", V, dy=-0.4)
label(ax, (3.5, 1.2), r"$\mathbf{u}-\mathbf{v}$", R, dx=0.95)
save(fig, "vector-difference")

# 4. Components: v = 3 e1 + 2 e2, a step along e1 and then along e2.
fig, ax = canvas(4.8, 3.6, (-0.8, 4.6), (-0.8, 3.0), grid=True)
ax.plot([-0.8, 4.6], [0, 0], color=GREY, lw=1.0)
ax.plot([0, 0], [-0.8, 3.0], color=GREY, lw=1.0)
arrow(ax, (0, 0), (1, 0), U, width=2.8)
arrow(ax, (0, 0), (0, 1), U, width=2.8)
label(ax, (0.5, 0), r"$\mathbf{e}_1$", U, dy=-0.35)
label(ax, (0, 0.5), r"$\mathbf{e}_2$", U, dx=-0.4)
arrow(ax, (0, 0), (3, 0), V, dashed=True, width=1.6)
arrow(ax, (3, 0), (3, 2), V, dashed=True, width=1.6)
label(ax, (2, 0), r"$3\mathbf{e}_1$", V, dy=0.35)
label(ax, (3, 1), r"$2\mathbf{e}_2$", V, dx=0.5)
arrow(ax, (0, 0), (3, 2), R, width=2.6)
label(ax, (1.5, 1), r"$\mathbf{v}$", R, dx=-0.25, dy=0.35)
save(fig, "vector-components-plane")
