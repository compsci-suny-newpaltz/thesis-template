#!/usr/bin/env python3
"""Writes the two example image files of the template with matplotlib.

    .venv/bin/python -m pip install matplotlib
    .venv/bin/python tools/make_example_figures.py

(.venv is the Python folder that INSTALL.md sets up for the checker; on
Windows the program is .venv\\Scripts\\python.)

It writes
    figures/example-plot.pdf    a plot made by a program, included as a PDF file
    figures/example-image.png   a placeholder that stands for a photograph or a screenshot

Use the function plot() as the pattern for your own plots. The settings that matter for the thesis:

- the width of the figure in inches is the width at which it is included, so the type inside it is
  not scaled: the text block is 6.5 inches wide, and the examples use 0.84 of it;
- the type inside the plot is 9 to 10 points, a little smaller than the 12 points of the text;
- pdf.fonttype 42 embeds the fonts in the PDF, which an accessible PDF requires;
- the colors are the blue and the orange of the color style "standard" of thesis-setup.tex, and the two
  lines also differ in dash pattern;
- the file has no date in it, so writing it again does not change it.
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

FIGURES = Path(__file__).resolve().parent.parent / "figures"

# The palette of thesis-setup.tex.
INK = "#1A202C"
BLUE = "#0F76D2"
ORANGE = "#C87A0A"
GRAY = "#5C6066"

TEXT_WIDTH_IN = 6.5

plt.rcParams.update({
    "pdf.fonttype": 42,
    "font.family": "serif",
    "font.serif": ["Times New Roman", "TeX Gyre Termes", "Liberation Serif", "DejaVu Serif"],
    "font.size": 9.5,
    "axes.edgecolor": INK,
    "axes.labelcolor": INK,
    "axes.linewidth": 0.7,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "grid.color": "#C8CACD",
    "grid.linewidth": 0.4,
    "legend.frameon": False,
})


def plot() -> None:
    steps = list(range(0, 51))
    series_a = [0.20 + 0.80 * math.exp(-s / 7) for s in steps]
    series_b = [0.25 + 0.75 * math.exp(-s / 25) for s in steps]

    fig, ax = plt.subplots(figsize=(0.84 * TEXT_WIDTH_IN, 2.5))
    ax.plot(steps, series_a, color=BLUE, linewidth=1.3, linestyle="-", label="Series A")
    ax.plot(steps, series_b, color=ORANGE, linewidth=1.3, linestyle="--", label="Series B")
    ax.set_xlabel("Step")
    ax.set_ylabel("Sample value")
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 1.05)
    ax.grid(axis="y")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper right")
    fig.tight_layout(pad=0.3)
    fig.savefig(FIGURES / "example-plot.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    print("wrote figures/example-plot.pdf")


def placeholder() -> None:
    fig = plt.figure(figsize=(6, 3.75), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor="#ECEEF1", edgecolor="none"))
    ax.plot([0.01, 0.99], [0.015, 0.985], color=GRAY, linewidth=1.2)
    ax.plot([0.01, 0.99], [0.985, 0.015], color=GRAY, linewidth=1.2)
    ax.add_patch(plt.Rectangle((0.005, 0.008), 0.99, 0.984, fill=False, edgecolor=INK, linewidth=2.5))
    ax.text(0.5, 0.5, "Placeholder image", ha="center", va="center", fontsize=22, color=INK,
            bbox={"facecolor": "#ECEEF1", "edgecolor": "none", "pad": 8})
    fig.savefig(FIGURES / "example-image.png", dpi=200, metadata={"Software": None})
    plt.close(fig)
    print("wrote figures/example-image.png")


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    plot()
    placeholder()
