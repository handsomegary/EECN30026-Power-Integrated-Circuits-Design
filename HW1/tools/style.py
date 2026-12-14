"""Shared matplotlib style for the HW1 report figures (static PDF figures)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# categorical slots in fixed order (validated default palette, light mode)
C = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']
TEXT = '#191919'
TEXT2 = '#666666'
GRID = '#e3e3e3'

plt.rcParams.update({
    'figure.dpi': 110, 'savefig.dpi': 200, 'savefig.bbox': 'tight',
    'font.size': 9, 'axes.titlesize': 10, 'axes.labelsize': 9,
    'axes.edgecolor': '#9c9c9c', 'axes.labelcolor': TEXT, 'xtick.color': TEXT2, 'ytick.color': TEXT2,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
    'lines.linewidth': 1.6, 'legend.frameon': False, 'legend.fontsize': 8,
    'axes.spines.top': False, 'axes.spines.right': False,
})


def note(ax, txt, xy=(0.02, 0.95), **kw):
    ax.text(*xy, txt, transform=ax.transAxes, va='top', ha='left', color=TEXT, fontsize=8,
            bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#cfcfcf', lw=0.6), **kw)
