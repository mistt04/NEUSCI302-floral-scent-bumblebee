"""Print every number quoted in the Results section of the half lab report.

Usage
    python summary_stats.py                # reads ./data
    python summary_stats.py DATA_DIR

Needs numpy, pandas, scipy. Reads the same two files as make_figures.py.
The counts in ./data are simulated placeholders until the real data replace them.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'data'
tr = pd.read_csv(DATA / 'placeholder_counts_long.csv')
ev = pd.read_csv(DATA / 'placeholder_event_timestamps.csv')
EXT, TCH = 'n_extensions', 'n_antennae_touches'

print('== Counts across scent levels ==')
for col in (EXT, TCH):
    print(col, 'mean by flower x scent level:', tr.groupby(['flower', 'scent_level'])[col].mean().round(2).to_dict())
    print(col, 'min', tr[col].min(), 'max', tr[col].max(), 'total', tr[col].sum(), 'by bee', tr.groupby('bee')[col].sum().to_dict())
zero = tr[tr[EXT] == 0]
print('trials with no extension:', len(zero), 'of', len(tr), 'by scent level', zero.groupby('scent_level').size().to_dict())

print('\n== Change from the no-scent trial (per bee, then mean) ==')
for col in (EXT, TCH):
    for flower in ('Lavender', 'Rose'):
        d = tr[tr.flower == flower].pivot(index='bee', columns='scent_level', values=col)
        for level in (50, 100):
            ch = d[level] - d[0]
            print(col, flower, f'{level} vs 0:', ch.tolist(), 'mean', round(ch.mean(), 2))

print('\n== Timing within each trial ==')
key = ['bee', 'flower', 'scent_level']
first_ext = ev[ev.event == 'PER_extension'].groupby(key).time_s.min()
first_touch = ev[ev.event == 'antennae_touch'].groupby(key).time_s.min()
print('first touch: n', len(first_touch), 'median', round(first_touch.median(), 1), 'range', first_touch.min(), 'to', first_touch.max())
print('first extension: n', len(first_ext), 'median', round(first_ext.median(), 1), 'range', first_ext.min(), 'to', first_ext.max())
print('first extension by scent level: median', first_ext.groupby('scent_level').median().round(1).to_dict(),
      'trials', first_ext.groupby('scent_level').size().to_dict())
gaps = []
for _, d in ev.groupby(key):
    touches = d[d.event == 'antennae_touch'].time_s.values
    for e in d[d.event == 'PER_extension'].time_s.values:
        gaps.append(e - touches[touches < e].max())
print('touch-to-extension gap (s): n', len(gaps), 'min', round(min(gaps), 1), 'max', round(max(gaps), 1), 'median', round(float(np.median(gaps)), 1))

print('\n== Relationship between touches and extensions ==')
lr = stats.linregress(tr[TCH], tr[EXT])
print('mean touches per trial', round(tr[TCH].mean(), 2), 'mean extensions per trial', round(tr[EXT].mean(), 2))
print('least-squares slope', round(lr.slope, 3), 'intercept', round(lr.intercept, 3), 'R2', round(lr.rvalue ** 2, 3))
print('trials with touches and no extension:', int(((tr[EXT] == 0) & (tr[TCH] > 0)).sum()))
print('most extensions:', tr.loc[tr[EXT].idxmax(), ['bee', 'flower', 'scent_level', EXT, TCH]].to_dict())
print('most touches:', tr.loc[tr[TCH].idxmax(), ['bee', 'flower', 'scent_level', EXT, TCH]].to_dict())
