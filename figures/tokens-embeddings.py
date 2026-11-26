"""Figures for Tokens, embedding and unembedding, with one consistent five-token toy model."""
import math

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, Rectangle

from atlas.figures import save

TEAL, BRONZE, RED, GREY, FAINT = "#469ea8", "#b8874f", "#c0675c", "#77736c", "#d6d0c7"
MONO = "DejaVu Sans Mono"
font_manager.fontManager.addfont("web/vendor/sternbild/1.0.0/fonts/IBMPlexSansCondensed-Regular.ttf")
PLEX = font_manager.FontProperties(fname="web/vendor/sternbild/1.0.0/fonts/IBMPlexSansCondensed-Regular.ttf").get_name()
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
fig, ax = canvas(10.8, 2.2, (0, 12), (0, 3))
label(ax, 1.4, 2.35, "Text", GREY, size=14, family=PLEX)
label(ax, 1.4, 1.45, "The cat sat", GREY, size=17, family=MONO)
arrow(ax, (2.75, 1.45), (4.15, 1.45), TEAL, width=1.8)
label(ax, 3.45, 2.05, "Embed", TEAL, size=15, family=PLEX)
box(ax, 4.35, 0.4, 2.6, 2.05, "#24231f", fill=True, alpha=1.0)
label(ax, 5.65, 1.45, "Transformer", "#e8e0d0", size=17, family=PLEX)
arrow(ax, (7.15, 1.45), (8.45, 1.45), BRONZE, width=1.8)
label(ax, 7.8, 2.05, "Unembed vector", BRONZE, size=15, family=PLEX)
label(ax, 10.15, 2.35, "Next-token distribution", BRONZE, size=13, family=PLEX)
for row, (token, width) in enumerate(((".", 1.55), ("cat", 0.58), ("dog", 0.84), ("sat", 0.66), ("The", 1.08))):
    y = 1.85 - row * 0.34
    label(ax, 8.8, y, token, GREY, size=11, align="left", family=MONO)
    ax.add_patch(Rectangle((9.45, y - 0.1), width, 0.2, facecolor=BRONZE if row == 0 else TEAL,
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
