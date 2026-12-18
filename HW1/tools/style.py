"""Shared matplotlib style for the HW1 report figures.
Sized for an IEEE two-column page: single column = 3.5 in, double column = 7.16 in,
8 pt text (7 pt legends), so figures are placed at 100 % scale with \\columnwidth / \\textwidth."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# categorical slots in fixed order (validated default palette, light mode)
C = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']
TEXT = '#191919'
TEXT2 = '#444444'
GRID = '#e3e3e3'
W1, W2 = 3.5, 7.16      # IEEE single / double column width (in)

plt.rcParams.update({
    'figure.dpi': 110, 'savefig.dpi': 300, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.02,
    'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.titlesize': 8, 'axes.labelsize': 8,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 7, 'legend.handlelength': 1.6,
    'legend.borderaxespad': 0.3, 'legend.labelspacing': 0.25, 'legend.columnspacing': 1.0,
    'axes.edgecolor': '#9c9c9c', 'axes.labelcolor': TEXT, 'xtick.color': TEXT2, 'ytick.color': TEXT2,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.5, 'axes.linewidth': 0.6,
    'lines.linewidth': 1.1, 'lines.markersize': 3, 'legend.frameon': False,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlepad': 3,
    'pdf.fonttype': 42,
})


def note(ax, txt, xy=(0.02, 0.95), **kw):
    ax.text(*xy, txt, transform=ax.transAxes, va='top', ha='left', color=TEXT, fontsize=7,
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='#cfcfcf', lw=0.5), **kw)


def save(fig, figdir, name):
    """Save <name>.pdf (vector, used by the LaTeX report) and <name>.png; no tool names in the metadata."""
    fig.savefig(os.path.join(figdir, name + '.pdf'), metadata={'Creator': None, 'Producer': None, 'Author': None, 'CreationDate': None})
    fig.savefig(os.path.join(figdir, name + '.png'), metadata={'Software': None})
    plt.close(fig)
