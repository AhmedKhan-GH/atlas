"""Figures for Tokens, embedding and unembedding, with one consistent five-token toy model."""
import math

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from atlas.figures import save

TEAL, BRONZE, RED, GREY, FAINT = "#469ea8", "#b8874f", "#c0675c", "#77736c", "#d6d0c7"
MONO = "DejaVu Sans Mono"
plt.rcParams.update({
    "font.size": 12,
    "mathtext.fontset": "cm",
    "svg.fonttype": "path",
    "savefig.transparent": True,
})

TOKENS = [".", "␣cat", "␣dog", "␣sat", "The"]
EMBEDDING = [(0.2, -0.4), (1.0, 0.4), (0.9, 0.6), (-0.5, 0.8), (-0.8, -0.2)]
UNEMBEDDING = [(1.0, -0.5), (0.2, 0.8), (0.4, 0.5), (-0.3, 0.2), (0.1, -0.2)]
HIDDEN = (0.6, -0.8)
LOGITS = [round(u[0] * HIDDEN[0] + u[1] * HIDDEN[1], 2) for u in UNEMBEDDING]
EXPONENTIALS = [math.exp(z - max(LOGITS)) for z in LOGITS]
PROBABILITIES = [value / sum(EXPONENTIALS) for value in EXPONENTIALS]


def canvas(width, height, xlim, ylim):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def label(ax, x, y, text, colour=GREY, size=12, align="center", family=None, weight=None):
    ax.text(x, y, text, color=colour, fontsize=size, ha=align, va="center", family=family, fontweight=weight)


def box(ax, x, y, width, height, colour=FAINT, fill=False, alpha=0.12):
    ax.add_patch(Rectangle((x, y), width, height, facecolor=colour if fill else "none", edgecolor=colour,
                           linewidth=1.2, alpha=alpha if fill else 1.0, joinstyle="miter"))


def arrow(ax, start, end, colour=GREY, width=1.2):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13, linewidth=width,
                                 color=colour, shrinkA=3, shrinkB=3))


# The complete map from text to a next-token distribution, with the transformer as a black box.
fig, ax = canvas(11.0, 2.7, (0, 14.5), (0, 3.4))
panels = ((0.35, 1.9), (3.0, 1.8), (5.65, 2.2), (8.75, 1.8), (11.4, 2.75))
for x, width in panels:
    box(ax, x, 0.35, width, 2.65, FAINT, fill=False)
arrow(ax, (2.35, 1.68), (2.85, 1.68), GREY, width=1.4)
arrow(ax, (4.9, 1.68), (5.5, 1.68), GREY, width=1.4)
arrow(ax, (7.95, 1.68), (8.6, 1.68), GREY, width=1.4)
arrow(ax, (10.65, 1.68), (11.25, 1.68), GREY, width=1.4)
label(ax, 8.28, 2.3, "new vector", GREY, size=10)
label(ax, 1.3, 2.55, "Text", GREY, size=12, weight="bold")
label(ax, 1.3, 1.55, "The cat sat", GREY, size=13, family=MONO)
label(ax, 3.9, 2.55, "Embed", TEAL, size=12, weight="bold")
for row in range(3):
    y = 1.95 - row * 0.48
    for column in range(2):
        box(ax, 3.45 + column * 0.52, y - 0.14, 0.34, 0.28, TEAL, fill=True, alpha=0.12 + row * 0.08)
label(ax, 3.9, 0.7, "token vectors", GREY, size=10)
box(ax, 5.65, 0.35, 2.2, 2.65, "#24231f", fill=True, alpha=1.0)
label(ax, 6.75, 2.15, "TRANSFORMER", "#e8e0d0", size=12, weight="bold")
label(ax, 6.75, 1.45, "black box", "#c1baaa", size=11)
label(ax, 9.65, 2.55, "Unembed", BRONZE, size=12, weight="bold")
for row in range(3):
    for column in range(2):
        box(ax, 9.25 + column * 0.52, 1.95 - row * 0.48, 0.34, 0.28, BRONZE, fill=True, alpha=0.10 + row * 0.08)
label(ax, 9.65, 0.7, "vocabulary scores", GREY, size=10)
label(ax, 12.78, 2.55, "Next-token distribution", BRONZE, size=11, weight="bold")
for row, (token, width) in enumerate(((".", 1.15), ("cat", 0.45), ("dog", 0.62), ("sat", 0.50), ("The", 0.82))):
    y = 2.02 - row * 0.36
    label(ax, 11.58, y, token, GREY, size=9, align="left", family=MONO)
    ax.add_patch(Rectangle((12.15, y - 0.09), width, 0.18, facecolor=BRONZE if row == 0 else TEAL,
                           edgecolor="none", alpha=0.9))
save(fig, "text-embedding-transformer-unembedding")


# Tokenization preserves the order of the pieces and replaces each piece with its vocabulary index.
fig, ax = canvas(9.2, 3.0, (0, 12), (0, 4.6))
label(ax, 0.3, 3.8, "Text", size=13, align="left", weight="bold")
label(ax, 3.0, 3.8, "The cat sat", size=17, align="left", family=MONO)
label(ax, 0.3, 2.5, "Tokens", size=13, align="left", weight="bold")
for x, token, width in ((3.0, "The", 1.55), (5.0, "␣cat", 1.8), (7.25, "␣sat", 1.8)):
    box(ax, x, 2.08, width, 0.84, TEAL, fill=True, alpha=0.10)
    label(ax, x + width / 2, 2.5, token, TEAL, size=15, family=MONO)
label(ax, 0.3, 1.15, "Token IDs", size=13, align="left", weight="bold")
for x, token_id in ((3.0, "4"), (5.0, "1"), (7.25, "3")):
    box(ax, x + 0.28, 0.73, 0.98, 0.84, BRONZE, fill=True, alpha=0.12)
    label(ax, x + 0.77, 1.15, token_id, BRONZE, size=16, family=MONO)
    arrow(ax, (x + 0.77, 2.02), (x + 0.77, 1.63), GREY)
save(fig, "text-to-token-ids")


# Embedding lookup selects complete rows; it performs no arithmetic on token IDs.
fig, ax = canvas(10.0, 4.6, (0, 12), (-0.4, 6.6))
label(ax, 0.3, 6.15, "Vocabulary", size=12, align="left", weight="bold")
label(ax, 3.45, 6.15, "Embedding E", size=12, weight="bold")
label(ax, 8.3, 6.15, "Sequence X", size=12, weight="bold")
selected = {0: None, 1: (1, BRONZE), 2: None, 3: (3, RED), 4: (1, TEAL)}
for row, token in enumerate(TOKENS):
    y = 5.25 - row
    highlight = selected[row]
    if highlight:
        _, colour = highlight
        box(ax, 2.45, y - 0.37, 2.55, 0.76, colour, fill=True, alpha=0.12)
    label(ax, 0.3, y, f"{row}   {token}", GREY, size=13, align="left", family=MONO)
    label(ax, 3.25, y, f"{EMBEDDING[row][0]:>5.1f}", GREY, size=13, family=MONO)
    label(ax, 4.25, y, f"{EMBEDDING[row][1]:>5.1f}", GREY, size=13, family=MONO)
for column, (token_id, colour, position) in enumerate(((4, TEAL, "$x_1$"), (1, BRONZE, "$x_2$"), (3, RED, "$x_3$"))):
    y = 4.75 - 1.5 * column
    box(ax, 7.0, y - 0.42, 3.45, 0.86, colour, fill=True, alpha=0.10)
    label(ax, 7.35, y, position, colour, size=14)
    values = EMBEDDING[token_id]
    label(ax, 8.55, y, f"{values[0]:>5.1f}", colour, size=14, family=MONO)
    label(ax, 9.65, y, f"{values[1]:>5.1f}", colour, size=14, family=MONO)
    source_y = 5.25 - token_id
    arrow(ax, (5.15, source_y), (6.85, y), colour, width=1.5)
label(ax, 8.7, 0.05, "one row per position", GREY, size=11)
save(fig, "embedding-lookup")


# Unembedding applies every output row to the same hidden state.
fig, ax = canvas(9.8, 4.7, (0, 12), (-0.4, 6.8))
label(ax, 0.35, 6.25, "Token", size=13, align="left", weight="bold")
label(ax, 3.4, 6.25, "Output row of U", size=13, weight="bold")
label(ax, 6.65, 6.25, "Hidden state", size=13, weight="bold")
label(ax, 9.4, 6.25, "Logit", size=13, weight="bold")
for row, token in enumerate(TOKENS):
    y = 5.35 - row
    colour = BRONZE if row == 0 else TEAL
    if row == 0:
        box(ax, 0.2, y - 0.38, 10.8, 0.78, colour, fill=True, alpha=0.10)
    u = UNEMBEDDING[row]
    label(ax, 0.35, y, token, GREY, size=13, align="left", family=MONO)
    label(ax, 3.4, y, f"({u[0]:.1f}, {u[1]:.1f})", GREY, size=13, family=MONO)
    label(ax, 5.7, y, "·", GREY, size=14)
    label(ax, 6.75, y, "(0.6, −0.8)", GREY, size=13, family=MONO)
    label(ax, 8.1, y, "=", GREY, size=13)
    label(ax, 9.4, y, f"{LOGITS[row]:.2f}", colour, size=14, family=MONO, weight="bold")
label(ax, 6.6, 0.05, "multiply matching components, then add", GREY, size=11)
save(fig, "unembedding-scores")


# Softmax turns relative scores into a normalized distribution without changing their order.
fig, axes = plt.subplots(1, 2, figsize=(10.0, 3.8), gridspec_kw={"wspace": 0.42})
fig.patch.set_alpha(0)
y = list(range(len(TOKENS)))
for ax in axes:
    ax.set_facecolor("none")
    ax.set_yticks(y, TOKENS, family=MONO, fontsize=12, color=GREY)
    ax.invert_yaxis()
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(FAINT)
    ax.tick_params(axis="y", length=0, pad=10, colors=GREY)
    ax.tick_params(axis="x", colors=GREY, labelsize=10, length=3, color=FAINT)
    ax.grid(axis="x", color=FAINT, linewidth=0.6, alpha=0.55)
    ax.set_axisbelow(True)
colours = [BRONZE] + [TEAL] * 4
axes[0].barh(y, LOGITS, color=colours, height=0.55)
axes[0].axvline(0, color=GREY, linewidth=0.8)
axes[0].set_xlim(-0.95, 1.25)
axes[0].set_title("Logits", color=GREY, fontsize=14, pad=16)
axes[0].set_xlabel("unnormalized score", color=GREY, fontsize=11, labelpad=10)
for index, value in enumerate(LOGITS):
    label_x = value + 0.04 if value >= 0 else 0.04
    axes[0].text(label_x, index, f"{value:.2f}", color=colours[index],
                 fontsize=11, va="center", ha="left", family=MONO)
axes[1].barh(y, PROBABILITIES, color=colours, height=0.55)
axes[1].set_xlim(0, 0.55)
axes[1].set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5], ["0", "0.1", "0.2", "0.3", "0.4", "0.5"])
axes[1].set_title("Probabilities", color=GREY, fontsize=14, pad=16)
axes[1].set_xlabel("softmax probability", color=GREY, fontsize=11, labelpad=10)
for index, value in enumerate(PROBABILITIES):
    axes[1].text(value + 0.012, index, f"{100 * value:.1f}%", color=colours[index], fontsize=11,
                 va="center", ha="left", family=MONO)
save(fig, "logits-to-probabilities")
