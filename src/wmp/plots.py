"""Shared chart style and figure saving.

Figures are saved as SVG in `reports/figures/<notebook>/` (one folder per notebook, see D-015).
The SVG output is made deterministic (no date, fixed ids), so running a notebook again does not
change a figure in git unless its data changed.
"""

import matplotlib as mpl
import matplotlib.pyplot as plt

from wmp.paths import FIGURES

# Categorical colours, always used in this order (validated reference palette, light mode)
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]
# Neutral colours for "unknown" or residual categories
UNKNOWN_GREY = "#a3a29c"
OTHER_GREY = "#52514e"
TEXT = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
GRID = "#e5e4e0"


def apply_style():
    """Matplotlib defaults for every chart: thin, quiet axes and a light horizontal grid."""
    mpl.rcParams.update({
        "figure.dpi": 110,
        "font.size": 9,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelcolor": TEXT_SECONDARY,
        "axes.edgecolor": GRID,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": TEXT_SECONDARY,
        "ytick.color": TEXT_SECONDARY,
        "legend.frameon": False,
        "svg.hashsalt": "wmp",  # fixed ids inside the SVG
        "svg.fonttype": "none",  # keep text as text (searchable, editable)
    })


def save_figure(fig, notebook, name):
    """Save `fig` as `reports/figures/<notebook>/<name>.svg` and return the path."""
    folder = FIGURES / notebook
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.svg"
    fig.savefig(path, format="svg", bbox_inches="tight", metadata={"Date": None})
    return path
