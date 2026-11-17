"""The four figures of section 19.2, Magnitude and direction, in the colours of section 19.1's figures."""
import math

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch

from atlas.figures import save

U, V, R, GREY = "#469ea8", "#b8874f", "#c0675c", "#8f8a82"
plt.rcParams.update({"font.size": 12, "mathtext.fontset": "cm", "svg.fonttype": "path", "savefig.transparent": True})


def arrow(ax, start, end, colour, dashed=False, width=2.2):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=16, lw=width, color=colour,
                                 linestyle=(0, (5, 4)) if dashed else "-", shrinkA=0, shrinkB=0))


def line(ax, start, end, colour=GREY, dashed=False, width=1.2):
    ax.plot([start[0], end[0]], [start[1], end[1]], color=colour, lw=width, linestyle=(0, (4, 3)) if dashed else "-")


def label(ax, xy, text, colour, dx=0.0, dy=0.0, size=14):
    ax.text(xy[0] + dx, xy[1] + dy, text, color=colour, ha="center", va="center", fontsize=size)


def canvas(width, height, xlim, ylim):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def corner(ax, at, a, b, size=0.25):
    """A right-angle marker at `at` between the unit directions a and b."""
    p1 = (at[0] + a[0] * size, at[1] + a[1] * size)
    p2 = (p1[0] + b[0] * size, p1[1] + b[1] * size)
    p3 = (at[0] + b[0] * size, at[1] + b[1] * size)
    ax.plot([p1[0], p2[0], p3[0]], [p1[1], p2[1], p3[1]], color=GREY, lw=1.0)


# 1. Magnitude in space: two right-angled triangles, drawn in an oblique projection.
def proj(x, y, z):
    return (1.1 * y - 0.8 * x * math.cos(math.radians(35)), z - 0.8 * x * math.sin(math.radians(35)))


fig, ax = canvas(5.6, 4.2, (-2.6, 4.6), (-1.9, 3.6))
O, Rx, Qf, P = (0, 0, 0), (2.2, 0, 0), (2.2, 3, 0), (2.2, 3, 2.6)
for end in ((3.4, 0, 0), (0, 3.9, 0), (0, 0, 3.3)):
    line(ax, proj(*O), proj(*end), GREY, width=1.0)
label(ax, proj(3.7, 0, 0), r"$x$", GREY, size=12)
label(ax, proj(0, 4.15, 0), r"$y$", GREY, size=12)
label(ax, proj(0, 0, 3.55), r"$z$", GREY, size=12)
for a, b in (((0, 3, 0), (2.2, 3, 0)), ((0, 3, 0), (0, 3, 2.6)), ((0, 0, 2.6), (2.2, 0, 2.6)), ((0, 0, 2.6), (0, 3, 2.6)),
             ((2.2, 0, 0), (2.2, 0, 2.6)), ((2.2, 0, 2.6), (2.2, 3, 2.6)), ((0, 3, 2.6), (2.2, 3, 2.6))):
    line(ax, proj(*a), proj(*b), GREY, dashed=True, width=0.7)
line(ax, proj(*O), proj(*Rx), U, width=2.2)
line(ax, proj(*Rx), proj(*Qf), U, width=2.2)
line(ax, proj(*O), proj(*Qf), V, dashed=True, width=1.8)
line(ax, proj(*Qf), proj(*P), U, width=2.2)
arrow(ax, proj(*O), proj(*P), R, width=2.6)
label(ax, proj(1.1, 0, 0), r"$|v_1|$", U, dx=-0.45, dy=-0.05)
label(ax, proj(2.2, 1.5, 0), r"$|v_2|$", U, dy=-0.32)
label(ax, proj(2.2, 3, 1.3), r"$|v_3|$", U, dx=0.42, dy=0.45)
label(ax, proj(1.1, 1.5, 0), r"$|OQ|$", V, dx=0.35, dy=0.22, size=12)
label(ax, proj(1.1, 1.5, 1.3), r"$\|\mathbf{v}\|$", R, dx=-0.5, dy=0.3)
label(ax, proj(*O), r"$O$", GREY, dx=-0.25, dy=0.2, size=12)
label(ax, proj(*Qf), r"$Q$", GREY, dx=0.3, dy=-0.15, size=12)
label(ax, proj(*P), r"$P$", GREY, dx=0.3, dy=0.15, size=12)
save(fig, "magnitude-space-pythagoras")

# 2. The triangle inequality: the direct step against the two steps in turn.
fig, ax = canvas(4.4, 3.6, (-0.6, 5.0), (-0.8, 4.6))
A, B, C = (0, 0), (3, 1), (4, 4)
arrow(ax, A, B, U)
arrow(ax, B, C, V)
arrow(ax, A, C, R, width=2.6)
ax.plot(*A, "o", color=GREY, ms=5)
label(ax, (1.5, 0.5), r"$\mathbf{u}$", U, dy=-0.4)
label(ax, (3.5, 2.5), r"$\mathbf{v}$", V, dx=0.4)
label(ax, (2, 2), r"$\mathbf{u} + \mathbf{v}$", R, dx=-0.6, dy=0.25)
save(fig, "magnitude-triangle-inequality")

# 3. Normalising: vectors of different magnitudes scaled onto the unit circle.
fig, ax = canvas(5.0, 3.6, (-1.7, 2.5), (-1.35, 1.6))
t = [i * 2 * math.pi / 200 for i in range(201)]
ax.plot([math.cos(a) for a in t], [math.sin(a) for a in t], color=GREY, lw=1.0)
line(ax, (-1.6, 0), (2.4, 0), GREY, width=0.8)
line(ax, (0, -1.3), (0, 1.5), GREY, width=0.8)
s5 = math.sqrt(5)
arrow(ax, (0, 0), (2, 1), V)
arrow(ax, (0, 0), (2 / s5, 1 / s5), R, width=2.6)
arrow(ax, (0, 0), (-0.6, 0.8), R, width=2.6)
arrow(ax, (0, 0), (-0.3, 0.4), V, width=2.0)
label(ax, (2, 1), r"$\mathbf{v}$", V, dx=0.2, dy=0.12)
label(ax, (2 / s5, 1 / s5), r"$\mathbf{v}/\|\mathbf{v}\|$", R, dx=0.45, dy=-0.33, size=13)
label(ax, (-0.3, 0.4), r"$\mathbf{w}$", V, dx=-0.3, dy=-0.12)
label(ax, (-0.6, 0.8), r"$\mathbf{w}/\|\mathbf{w}\|$", R, dx=-0.62, dy=0.22, size=13)
save(fig, "direction-unit-vector")

# 4. Direction in the plane: magnitude and angle give the components.
fig, ax = canvas(5.2, 3.5, (-1.7, 2.7), (-1.3, 1.85))
ax.plot([math.cos(a) for a in t], [math.sin(a) for a in t], color=GREY, lw=1.0)
line(ax, (-1.3, 0), (2.6, 0), GREY, width=0.8)
line(ax, (0, -1.3), (0, 1.7), GREY, width=0.8)
th = math.pi / 6
vx, vy = 2.5 * math.cos(th), 2.5 * math.sin(th)
arrow(ax, (0, 0), (vx, vy), V)
arrow(ax, (0, 0), (math.cos(th), math.sin(th)), R, width=2.6)
line(ax, (vx, 0), (vx, vy), U, dashed=True, width=1.6)
line(ax, (0, 0), (vx, 0), U, width=2.0)
corner(ax, (vx, 0), (-1, 0), (0, 1), size=0.14)
ax.add_patch(Arc((0, 0), 0.9, 0.9, theta1=0, theta2=30, color=GREY, lw=1.0))
label(ax, (0.62, 0.16), r"$\theta$", GREY, size=13)
label(ax, (vx, vy), r"$\mathbf{v}$", V, dx=0.18, dy=0.12)
label(ax, (math.cos(th), math.sin(th)), r"$(\cos\theta, \sin\theta)$", R, dx=0.62, dy=-0.2, size=12)
label(ax, (vx * 0.72, 0), r"$\|\mathbf{v}\|\cos\theta$", U, dy=-0.25, size=12)
label(ax, (vx, vy / 2), r"$\|\mathbf{v}\|\sin\theta$", U, dx=0.55, size=12)
save(fig, "direction-angle-plane")

# 5. The vectors of norm one in the plane under three norms, with a key on the right.
fig, ax = canvas(5.8, 4.0, (-1.45, 3.1), (-1.45, 1.45))
line(ax, (-1.4, 0), (1.4, 0), GREY, width=0.8)
line(ax, (0, -1.4), (0, 1.4), GREY, width=0.8)
ax.plot([math.cos(a) for a in t], [math.sin(a) for a in t], color=R, lw=2.2)
ax.plot([1, 0, -1, 0, 1], [0, 1, 0, -1, 0], color=U, lw=2.2)
ax.plot([1, -1, -1, 1, 1], [1, 1, -1, -1, 1], color=V, lw=2.2)
for y, text, colour in ((0.6, r"$\|\mathbf{v}\|_\infty = 1$", V), (0.0, r"$\|\mathbf{v}\|_2 = 1$", R), (-0.6, r"$\|\mathbf{v}\|_1 = 1$", U)):
    ax.plot([1.55, 1.85], [y, y], color=colour, lw=2.2)
    ax.text(1.98, y, text, color=colour, ha="left", va="center", fontsize=13)
save(fig, "norm-unit-balls")

# 6. The smallest vector on a line under three norms: each norm's ball grown until it touches x1 + 2 x2 = 2.
fig, ax = canvas(5.6, 4.4, (-1.2, 2.7), (-1.15, 1.55))
line(ax, (-1.15, 0), (2.65, 0), GREY, width=0.8)
line(ax, (0, -1.1), (0, 1.5), GREY, width=0.8)
ax.plot([-0.9, 2.6], [1.45, -0.3], color=GREY, lw=1.6)
label(ax, (2.05, -0.1), r"$x_1 + 2x_2 = 2$", GREY, dx=0.0, dy=-0.25, size=12)
ax.plot([1, 0, -1, 0, 1], [0, 1, 0, -1, 0], color=U, lw=2.0)
r2 = 2 / math.sqrt(5)
ax.plot([r2 * math.cos(a) for a in t], [r2 * math.sin(a) for a in t], color=R, lw=2.0)
c = 2 / 3
ax.plot([c, -c, -c, c, c], [c, c, -c, -c, c], color=V, lw=2.0)
for (x, y), colour in (((0, 1), U), ((0.4, 0.8), R), ((c, c), V)):
    ax.plot(x, y, "o", color=colour, ms=7, zorder=5)
label(ax, (0, 1), r"$(0, 1)$", U, dx=-0.3, dy=0.32, size=12)
label(ax, (0.4, 0.8), r"$(\frac{2}{5}, \frac{4}{5})$", R, dx=0.12, dy=0.42, size=12)
label(ax, (c, c), r"$(\frac{2}{3}, \frac{2}{3})$", V, dx=0.62, dy=0.1, size=12)
save(fig, "norm-sparsity")
