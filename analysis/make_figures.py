"""Make Figures 1 to 4 for the half lab report (floral scent and bumblebee behavior).

Usage
    python make_figures.py                      # reads ./data, writes ../figures
    python make_figures.py DATA_DIR OUT_DIR     # custom folders

Needs numpy, pandas, scipy, matplotlib.

Input files (same columns for the real data as for the placeholders)
    placeholder_counts_long.csv        one row per trial: bee, presentation, flower, scent_level,
                                       n_extensions, n_antennae_touches, extension_times_s, touch_times_s
    placeholder_event_timestamps.csv   one row per event: bee, presentation, flower, scent_level,
                                       event (antennae_touch or PER_extension), time_s

The counts in ./data are simulated placeholders. Replace the two files with the real
scored data (keep the file names and columns, or edit the two read_csv lines below) and rerun.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'data'
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / 'figures'
OUT.mkdir(parents=True, exist_ok=True)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def apply_figure_style(font='DejaVu Sans', sizes=(20, 18, 18)):
    """Open frame, outward ticks, frameless legends, vector-friendly PDF fonts."""
    big, mid, small = sizes
    plt.rcParams.update({
        'font.family': font, 'font.size': mid,
        'axes.labelsize': big, 'axes.titlesize': big, 'axes.titlelocation': 'left', 'axes.titleweight': 'normal',
        'legend.fontsize': mid, 'legend.frameon': False,
        'xtick.labelsize': small, 'ytick.labelsize': small,
        'xtick.direction': 'out', 'ytick.direction': 'out',
        'axes.spines.top': False, 'axes.spines.right': False,
        'savefig.dpi': 400, 'savefig.bbox': 'tight',
        'pdf.fonttype': 42, 'ps.fonttype': 42,
    })


def panel_letter(ax, letter, dx=-0.18, dy=1.02, case='lower'):
    """Bold panel letter just outside the top-left corner of an axes."""
    ax.text(dx, dy, letter.upper() if case == 'upper' else letter.lower(), transform=ax.transAxes,
            fontweight='bold', fontsize=plt.rcParams['font.size'] + 1, ha='left', va='bottom')


import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from scipy import stats

avail = {f.name for f in fm.fontManager.ttflist}
FONT = next((n for n in ["Arial", "Helvetica", "Liberation Sans", "Nimbus Sans", "DejaVu Sans"] if n in avail), "DejaVu Sans")
def style():
    plt.rcdefaults()
    apply_figure_style(font=FONT, sizes=(20, 18, 18))
    plt.rcParams.update({'axes.linewidth': 1.8, 'xtick.major.width': 1.8, 'ytick.major.width': 1.8,
                         'xtick.major.size': 7, 'ytick.major.size': 7, 'axes.labelweight': 'bold'})
ev = pd.read_csv(DATA / 'placeholder_event_timestamps.csv')
tr = pd.read_csv(DATA / 'placeholder_counts_long.csv')
levels, flowers, bees = [0, 50, 100], ['Lavender', 'Rose'], ['B1', 'B2', 'B3']
FC = {'Lavender': {0: '#C3B1E1', 50: '#8A66C2', 100: '#4A2A87'}, 'Rose': {0: '#F4B0C3', 50: '#DD5A85', 100: '#9B1D4B'}}
BM = {'B1': 'o', 'B2': 's', 'B3': '^'}
BEE_OFF = {'B1': -0.1, 'B2': 0.0, 'B3': 0.1}; FL_OFF = {'Lavender': -0.25, 'Rose': 0.25}
GREY, MS = '#444444', 17
darker = lambda c, k=0.62: tuple(x * k for x in to_rgb(c))
bee_h = lambda ms=MS: [Line2D([], [], marker=BM[b], ls='', color=GREY, ms=ms, mec='white', mew=1.4, label=f'Bee {b[1]}') for b in bees]
flower_h = lambda ms=MS: [Line2D([], [], marker='o', ls='', color=FC['Lavender'][50], ms=ms, label='Lavender flower'),
                          Line2D([], [], marker='o', ls='', color=FC['Rose'][50], ms=ms, label='Rose flower')]
def check(fig, out):
    fig.savefig(OUT / out)
    print('saved', OUT / out)
    plt.close(fig)
def pad_y(ax, lo, hi, nonneg=False):
    ax.set_ylim(lo - 1, hi + 1); ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    if nonneg: ax.set_yticks([t for t in ax.get_yticks() if 0 <= t <= hi + 1])
    for t in ax.get_yticklabels(): t.set_fontweight('bold')

# figure_1_raw_timeline.pdf
# 1. Each panel is one flower and scent level; each bee has one 60 s trial, shown as two lanes (touches above, extensions below).
# 2. Marks sit at each event's timestamp and are colored by flower, darker with higher scent level. Data are simulated placeholders (18 trials).
style()
center = {'B1': 4.0, 'B2': 2.0, 'B3': 0.0}; DT, DP = 0.5, -0.5
fig, axes = plt.subplots(2, 3, figsize=(13.33, 7.5), sharex=True, sharey=True, gridspec_kw=dict(hspace=0.16, wspace=0.05, left=0.115, right=0.99, top=0.93, bottom=0.2))
for i, f in enumerate(flowers):
    for j, s in enumerate(levels):
        ax = axes[i, j]
        for b in bees:
            c = center[b]
            for off in (DT, DP): ax.hlines(c + off, 0, 60, color='#E3E3E3', lw=1.6, zorder=1)
            e = ev[(ev.flower == f) & (ev.scent_level == s) & (ev.bee == b)]
            t = e[e.event == 'antennae_touch'].time_s.values; p = e[e.event == 'PER_extension'].time_s.values
            ax.plot(t, np.full(len(t), c + DT), '|', color=FC[f][s], ms=17, mew=3.0, zorder=2)
            ax.plot(p, np.full(len(p), c + DP), 'o', color=FC[f][s], ms=12, mec='white', mew=1.2, zorder=3)
        ax.set_xlim(-2, 62); ax.set_ylim(-1.1, 5.1); ax.set_xticks([0, 20, 40, 60])
        for t_ in ax.get_xticklabels(): t_.set_fontweight('bold')
        ax.set_yticks([center[b] for b in bees]); ax.set_yticklabels(['Bee 1', 'Bee 2', 'Bee 3'], fontweight='bold'); ax.tick_params(axis='y', length=0)
        if i == 0: ax.set_title(f'Scent level {s}', fontweight='bold')
        if j == 0: ax.set_ylabel(f, fontweight='bold', labelpad=8)
        if i == 1: ax.set_xlabel('Time in trial (s)', fontweight='bold')
fig.align_ylabels(axes[:, 0])
h = [Line2D([], [], marker='|', ls='', color=GREY, ms=17, mew=3.0, label='Antennae touch'), Line2D([], [], marker='o', ls='', color=GREY, ms=12, label='Proboscis extension')]
fig.legend(handles=h, loc='lower center', ncol=2, bbox_to_anchor=(0.56, 0.0), columnspacing=3, prop={'weight': 'bold'}, handletextpad=0.6)
check(fig, 'figure_1_raw_timeline.pdf')

# figure_2_counts_by_scent.pdf
# 1. Each dot is one bee's count in its single 60 s trial. Within each scent level, the left column is the lavender flower and the right column is the rose flower.
# 2. The line in each column is the mean of the 3 bees, in the column's color. The y-axis extends 1 count above the highest and below the lowest value. Data are simulated placeholders (18 trials).
f2 = lambda col, f, s: tr[(tr.flower == f) & (tr.scent_level == s)].set_index('bee')[col]
style()
fig, axes = plt.subplots(2, 1, figsize=(13.33, 7.5), sharex=True, gridspec_kw=dict(hspace=0.14, left=0.13, right=0.99, top=0.97, bottom=0.2))
for ax, col, lab in zip(axes, ['n_extensions', 'n_antennae_touches'], ['Proboscis extensions\nper trial', 'Antennae touches\nper trial']):
    vals = []
    for x in (0.5, 1.5): ax.axvline(x, color='#A8A8A8', lw=1.8, ls=(0, (2, 3)), zorder=0)
    for i, g in enumerate(levels):
        for f in flowers:
            d = f2(col, f, g); xc = i + FL_OFF[f]; vals += list(d.values)
            ax.hlines(d.mean(), xc - 0.17, xc + 0.17, color=FC[f][g], lw=4, zorder=2, capstyle='butt')
            for b in bees: ax.plot(xc + BEE_OFF[b], d[b], BM[b], color=FC[f][g], ms=MS, mec='white', mew=1.4, zorder=3, clip_on=False)
    pad_y(ax, min(vals + [0]), max(vals), nonneg=True)
    ax.set_xticks(range(3)); ax.set_xlim(-0.5, 2.5); ax.spines['bottom'].set_position(('outward', 6)); ax.set_ylabel(lab, fontweight='bold')
axes[1].set_xticklabels(levels, fontweight='bold'); axes[0].tick_params(labelbottom=False)
axes[1].set_xlabel('Scent level', fontweight='bold'); fig.align_ylabels(axes)
panel_letter(axes[0], 'A', dx=-0.115, dy=1.0, case='upper'); panel_letter(axes[1], 'B', dx=-0.115, dy=1.0, case='upper')
fig.legend(handles=flower_h() + bee_h() + [Line2D([], [], color=GREY, lw=4, label='Mean')], loc='lower center', ncol=6,
           bbox_to_anchor=(0.56, 0.0), columnspacing=1.0, handletextpad=0.7, prop={'weight': 'bold'}, handlelength=1.8)
check(fig, 'figure_2_counts_by_scent.pdf')

# figure_3_change_from_baseline.pdf
# 1. For each bee and flower, the count at scent 50 or 100 minus the same bee's count at scent 0 (no scent) for that flower (one 60 s trial each).
# 2. Each bar is one bee's change; within every column the bars are Bee 1, Bee 2 and Bee 3 from left to right. The dashed line in each column is the mean change of those 3 bees. A short stub marks a change of exactly zero; the dark line marks no change. The y-axis extends 1 count beyond the largest and smallest change. Data are simulated placeholders.
BEE_OFF3 = {'B1': -0.14, 'B2': 0.0, 'B3': 0.14}; BW = 0.125
MEAN_LW, MEAN_DASH = 2.4, (0, (5, 2.5))
def change(col, f, s):
    d = tr[tr.flower == f].pivot(index='bee', columns='scent_level', values=col)
    return d[s] - d[0]
groups = [50, 100]
style()
fig, axes = plt.subplots(2, 1, figsize=(13.33, 7.5), sharex=True, gridspec_kw=dict(hspace=0.14, left=0.13, right=0.99, top=0.97, bottom=0.2))
for ax, col, lab in zip(axes, ['n_extensions', 'n_antennae_touches'], ['Change in PER\nvs no scent', 'Change in touches\nvs no scent']):
    vals = []
    ax.axvline(0.5, color='#A8A8A8', lw=1.8, ls=(0, (2, 3)), zorder=0)
    for i, g in enumerate(groups):
        for f in flowers:
            d = change(col, f, g); xc = i + FL_OFF[f]
            for b in bees:
                v = d[b]; vals.append(v); x = xc + BEE_OFF3[b]
                ax.bar(x, v, width=BW, color=FC[f][g], zorder=2)
                if v == 0: ax.hlines(0, x - BW / 2, x + BW / 2, color=FC[f][g], lw=7, zorder=4, capstyle='butt')
            ax.plot([xc - 0.25, xc + 0.25], [d.mean()] * 2, color=darker(FC[f][g]), lw=MEAN_LW, ls=MEAN_DASH, dash_capstyle='butt', zorder=5)
    ax.axhline(0, color='#222222', lw=1.8, zorder=3)
    pad_y(ax, min(vals + [0]), max(vals + [0]))
    ax.set_xticks(range(2)); ax.set_xlim(-0.5, 1.5)
    ax.spines['bottom'].set_visible(False); ax.tick_params(axis='x', length=0); ax.set_ylabel(lab, fontweight='bold')
axes[1].set_xticklabels(['50 vs 0', '100 vs 0'], fontweight='bold'); axes[0].tick_params(labelbottom=False)
axes[1].set_xlabel('Scent level (compared with 0)', fontweight='bold'); fig.align_ylabels(axes)
panel_letter(axes[0], 'A', dx=-0.115, dy=1.0, case='upper'); panel_letter(axes[1], 'B', dx=-0.115, dy=1.0, case='upper')
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=FC['Lavender'][50], label='Lavender'),
                    plt.Rectangle((0, 0), 1, 1, color=FC['Rose'][50], label='Rose'),
                    Line2D([], [], ls='', label='Bars: Bee 1, 2, 3'),
                    Line2D([], [], color='#444444', lw=MEAN_LW, ls=MEAN_DASH, dash_capstyle='butt', label='Mean of 3 bees')], loc='lower center', ncol=4,
           bbox_to_anchor=(0.56, 0.0), columnspacing=1.6, handletextpad=0.6, prop={'weight': 'bold'}, handlelength=3.2)
check(fig, 'figure_3_change_from_baseline.pdf')

# figure_4_touches_vs_extensions.pdf
# 1. Each point is one 60 s trial (18 trials): antennae touches on the x-axis, proboscis extensions on the y-axis.
# 2. Points are colored by flower (darker = higher scent level) with one marker per bee. Trials with identical counts sit side by side. The dashed line is the least-squares line and R squared is the share of variation in extensions that it accounts for; the 18 trials are not independent (3 bees). The y-axis extends 1 count above the highest and below the lowest value.
style()
lr = stats.linregress(tr.n_antennae_touches, tr.n_extensions)
r2 = lr.rvalue ** 2
fig, ax = plt.subplots(figsize=(13.33, 7.5), gridspec_kw=dict(left=0.1, right=0.99, top=0.96, bottom=0.27))
xs = np.array([0, tr.n_antennae_touches.max()])
ax.plot(xs, lr.intercept + lr.slope * xs, '--', color='#777777', lw=2.2, zorder=1)
seen = {}
for _, r in tr.iterrows():
    k = (r.n_antennae_touches, r.n_extensions); n = seen.get(k, 0); seen[k] = n + 1
    tot = ((tr.n_antennae_touches == k[0]) & (tr.n_extensions == k[1])).sum()
    ax.plot(k[0] + (n - (tot - 1) / 2) * 0.32, k[1], BM[r.bee], color=FC[r.flower][r.scent_level], ms=MS, mec='white', mew=1.4, zorder=3, clip_on=False)
ax.set_xlim(-0.8, tr.n_antennae_touches.max() + 0.8)
pad_y(ax, 0, tr.n_extensions.max(), nonneg=True)
ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=8))
for t in ax.get_xticklabels(): t.set_fontweight('bold')
ax.set_xlabel('Antennae touches per trial', fontweight='bold'); ax.set_ylabel('Proboscis extensions per trial', fontweight='bold')
ax.text(0.01, 0.97, f'R² = {r2:.2f}', transform=ax.transAxes, ha='left', va='top', fontweight='bold', fontsize=plt.rcParams['font.size'])
fig.legend(handles=flower_h() + bee_h() + [Line2D([], [], ls='', label='Darker = higher scent')], loc='lower center', ncol=6,
           bbox_to_anchor=(0.55, 0.0), columnspacing=1.0, handletextpad=0.5, prop={'weight': 'bold'}, handlelength=1.8)
check(fig, 'figure_4_touches_vs_extensions.pdf')
print('R2', round(r2, 3))
