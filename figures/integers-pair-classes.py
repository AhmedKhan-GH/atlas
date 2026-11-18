"""The figure of the section Integers and arithmetic: the classes of pairs of natural numbers.

Colours read on both the light and the dark page: classes with a > b in turquoise, with a < b in bronze, the class
of 0 in cinnabar, and a mid-grey frame and text. Backgrounds are transparent.
"""
import matplotlib.pyplot as plt

from atlas.figures import save

POS, NEG, ZERO, GREY = "#469ea8", "#b8874f", "#c0675c", "#8f8a82"
plt.rcParams.update({"font.size": 12, "mathtext.fontset": "cm", "svg.fonttype": "path", "savefig.transparent": True})

N = 6  # pairs (a, b) with 0 <= a, b <= N - 1

fig, ax = plt.subplots(figsize=(4.6, 4.4))
ax.set_aspect("equal")
ax.set_xlim(-1.4, N - 0.1)
ax.set_ylim(-1.4, N - 0.1)
ax.axis("off")

# Axes as light arrows along the left and bottom edges.
for start, end in (((-0.95, -0.95), (N - 0.2, -0.95)), ((-0.95, -0.95), (-0.95, N - 0.2))):
    ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.1, shrinkA=0, shrinkB=0))
ax.text(N - 0.2, -1.3, r"$a$", color=GREY, ha="center", va="center", fontsize=14)
ax.text(-1.3, N - 0.2, r"$b$", color=GREY, ha="center", va="center", fontsize=14)

for k in range(-(N - 1), N):  # the class of the pairs with a - b = k
    colour = ZERO if k == 0 else POS if k > 0 else NEG
    points = [(a, a - k) for a in range(N) if 0 <= a - k < N]
    (x0, y0), (x1, y1) = points[0], points[-1]
    ax.plot([x0, x1], [y0, y1], color=colour, lw=1.4, alpha=0.55 if k else 0.9, solid_capstyle="round")
    ax.plot(*zip(*points), "o", color=colour, ms=5.2)
    # Name each class by its integer where it meets an edge of the grid.
    text = rf"${k}$" if k >= 0 else rf"$-{-k}$"
    if k >= 0:
        ax.text(x0, y0 - 0.38, text, color=colour, ha="center", va="center", fontsize=11)
    else:
        ax.text(x0 - 0.38, y0, text, color=colour, ha="center", va="center", fontsize=11)

save(fig, "integers-pair-classes")
