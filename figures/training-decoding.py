"""Figures for Training objective, sampling and chat templates."""
import math

import matplotlib.pyplot as plt
import numpy as np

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
LOGITS = [math.log(8), math.log(4), math.log(2), 0.0, 0.0]


def probabilities(temperature):
    weights = [math.exp(logit / temperature) for logit in LOGITS]
    total = sum(weights)
    return [weight / total for weight in weights]


BASE = probabilities(1.0)
HALF = probabilities(0.5)
assert math.isclose(sum(BASE), 1.0)
assert math.isclose(sum(HALF), 1.0)
for actual, expected in zip(BASE, [0.5, 0.25, 0.125, 0.0625, 0.0625]):
    assert math.isclose(actual, expected)
for actual, expected in zip(HALF, [32 / 43, 8 / 43, 2 / 43, 1 / 86, 1 / 86]):
    assert math.isclose(actual, expected)


def finish_axes(ax):
    ax.set_facecolor("none")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(FAINT)
    ax.spines["bottom"].set_color(FAINT)
    ax.tick_params(colors=GREY, labelsize=11, length=3, color=FAINT)
    ax.grid(color=FAINT, linewidth=0.6, alpha=0.55)
    ax.set_axisbelow(True)


# The loss is a decreasing function of the probability assigned to the observed target.
fig, ax = plt.subplots(figsize=(8.8, 4.8))
fig.patch.set_alpha(0)
finish_axes(ax)
p = np.linspace(0.02, 1.0, 500)
ax.plot(p, -np.log(p), color=TEAL, linewidth=2.4)
ax.set_xlim(0, 1.03)
ax.set_ylim(0, 4.15)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0.25", "0.50", "0.75", "1"])
ax.set_yticks([0, 1, 2, 3, 4])
ax.set_xlabel("Target probability", color=GREY, fontsize=13, labelpad=10)
ax.set_ylabel("Negative log-likelihood", color=GREY, fontsize=13, labelpad=10)
for value, colour in ((1 / 16, RED), (1 / 2, BRONZE)):
    loss = -math.log(value)
    ax.plot([value, value], [0, loss], color=colour, linewidth=1.1, linestyle=(0, (4, 3)))
    ax.plot([0, value], [loss, loss], color=colour, linewidth=1.1, linestyle=(0, (4, 3)))
    ax.scatter([value], [loss], s=52, color=colour, zorder=3)
ax.text(0.14, 3.18, "probability 1/16\nloss = ln 16 ≈ 2.772589", color=RED, fontsize=12,
        ha="left", va="center", linespacing=1.45)
ax.text(0.55, 1.25, "probability 1/2\nloss = ln 2 ≈ 0.693147", color=BRONZE, fontsize=12,
        ha="left", va="center", linespacing=1.45)
save(fig, "target-probability-loss")


# Dividing the same logits by one half sharpens the distribution without reordering tokens.
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8), sharey=True, gridspec_kw={"wspace": 0.16})
fig.patch.set_alpha(0)
y = np.arange(len(TOKENS))
colours = [BRONZE] + [TEAL] * 4
for index, (ax, values, title) in enumerate(zip(
        axes, [BASE, HALF], ["Temperature τ = 1", "Temperature τ = 1/2"])):
    ax.set_facecolor("none")
    ax.barh(y, values, color=colours, height=0.58)
    ax.invert_yaxis()
    ax.set_xlim(0, 0.86)
    ax.set_xticks([0, 0.25, 0.5, 0.75], ["0", "0.25", "0.50", "0.75"])
    ax.set_title(title, color=GREY, fontsize=14, pad=14)
    ax.set_xlabel("Probability", color=GREY, fontsize=12, labelpad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(FAINT)
    ax.tick_params(axis="x", colors=GREY, labelsize=10, length=3, color=FAINT)
    ax.tick_params(axis="y", length=0, pad=9, colors=GREY)
    ax.grid(axis="x", color=FAINT, linewidth=0.6, alpha=0.55)
    ax.set_axisbelow(True)
    for row, value in enumerate(values):
        ax.text(value + 0.014, row, f"{100 * value:.2f}%", color=colours[row], fontsize=11,
                va="center", ha="left", family=MONO)
axes[0].set_yticks(y, TOKENS, family=MONO, fontsize=13, color=GREY)
save(fig, "temperature-comparison")
