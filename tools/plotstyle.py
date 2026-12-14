"""Shared matplotlib style for the PIC homework figures (static report figures).
Categorical order (validated light-mode palette): blue, orange, aqua, yellow.
Contrast WARN for orange/aqua/yellow is relieved by legends + distinct line styles + tables."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

C = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17']
LS = ['-', '--', '-.', ':', (0, (5, 1, 1, 1)), (0, (1, 1))]
INK = '#2b2b2b'
INK2 = '#6b6b6b'
GRID = '#e3e3e3'


def setup():
    plt.rcParams.update({
        'figure.dpi': 110, 'savefig.dpi': 160, 'font.size': 9,
        'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
        'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
        'axes.spines.top': False, 'axes.spines.right': False,
        'lines.linewidth': 1.6, 'legend.frameon': False, 'legend.fontsize': 8,
        'axes.titlesize': 9.5, 'axes.titleweight': 'bold', 'text.color': INK,
    })


def style(i):
    return dict(color=C[i % len(C)], linestyle=LS[i % len(LS)])


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)
