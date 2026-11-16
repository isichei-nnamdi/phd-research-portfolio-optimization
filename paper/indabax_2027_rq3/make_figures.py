"""Figures for the RQ3 sentiment paper, built from ../../results/tables.

Run from the repository root:  .venv/Scripts/python.exe paper/indabax_2027_rq3/make_figures.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import TwoSlopeNorm

HERE = Path(__file__).resolve().parent
TABLES = HERE.parents[1] / 'results' / 'tables'
OUT = HERE / 'figures'
OUT.mkdir(exist_ok=True)

NAVY, GOLD, GREEN, GREY = '#003366', '#C49A00', '#006633', '#8a96a3'
plt.rcParams.update({
    'font.family': 'serif', 'font.size': 9, 'axes.titlesize': 9.5, 'axes.labelsize': 9,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
    'grid.color': '#e6e6e6', 'grid.linewidth': 0.6, 'legend.frameon': False,
})

# ── Figure 1: news coverage by year ─────────────────────────────────────────
cov = pd.read_csv(TABLES / 'historical_sentiment_coverage_by_year.csv')
fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.6))
colors = [NAVY if c >= 42 else GREY for c in cov.trading_day_coverage_pct]
a.bar(cov.year, cov.unique_articles, color=colors, width=0.75)
a.set_title('(a) Unique headlines per year')
a.set_xticks(range(2012, 2026, 2))
b.plot(cov.year, cov.trading_day_coverage_pct, color=NAVY, marker='o', ms=3.5, lw=1.6)
b.axhline(42, color='#CC2200', ls='--', lw=0.9)
b.text(2012.2, 44, '42%: 2021 onwards', color='#CC2200', fontsize=7.5)
b.set_ylim(0, 100)
b.set_title('(b) Trading days with at least one headline (%)')
b.set_xticks(range(2012, 2026, 2))
fig.tight_layout()
fig.savefig(OUT / 'fig1_coverage.pdf')

# ── Figure 2: cumulative wealth, 2021-2025 ─────────────────────────────────
m = pd.read_csv(TABLES / 'sentiment_increment_monthly_returns_2021_2025.csv')
w = (1 + m.pivot(index='month', columns='strategy', values='portfolio_return')).cumprod()
x = pd.PeriodIndex(w.index, freq='M').to_timestamp()
fig, ax = plt.subplots(figsize=(7.0, 2.8))
ax.plot(x, w.price_only_momentum, color=GREEN, lw=1.7, label='Price-only momentum')
ax.plot(x, w.momentum_plus_sentiment, color=GOLD, lw=1.7, ls='--', label='Momentum + sentiment')
ax.plot(x, w.equal_weight, color=NAVY, lw=1.4, ls=':', label='Equal weight')
for col in ['price_only_momentum', 'momentum_plus_sentiment', 'equal_weight']:
    ax.annotate(f'{w[col].iloc[-1]:.2f}x', (x[-1], w[col].iloc[-1]), xytext=(4, 0),
                textcoords='offset points', va='center', fontsize=7.5)
ax.set_ylabel('Growth of 1 naira')
ax.legend(loc='upper left')
fig.tight_layout()
fig.savefig(OUT / 'fig2_wealth.pdf')

# ── Figure 3: robustness grid of HAC t-statistics ──────────────────────────
g = pd.read_csv(TABLES / 'sentiment_robustness_grid.csv')
fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharey=True)
norm = TwoSlopeNorm(vmin=-3.0, vcenter=0.0, vmax=3.0)
for ax, period in zip(axes, ['2021-2025', '2012-2025']):
    t = g[g.period == period].pivot(index='lookback_days', columns='sentiment_weight', values='hac_t')
    im = ax.imshow(t.values, cmap='RdBu', norm=norm, aspect='auto', origin='lower')
    for i in range(t.shape[0]):
        for j in range(t.shape[1]):
            v = t.values[i, j]
            ax.text(j, i, f'{v:.2f}' + ('*' if abs(v) > 1.96 else ''), ha='center', va='center',
                    fontsize=7.5, color='white' if abs(v) > 1.8 else 'black')
    ax.set_xticks(range(t.shape[1]), [f'{c:g}' for c in t.columns])
    ax.set_yticks(range(t.shape[0]), [f'{r}' for r in t.index])
    ax.set_xlabel('Weight on sentiment rank')
    ax.set_title(f'{period}')
    ax.grid(False)
axes[0].set_ylabel('Look-back (days)')
cb = fig.colorbar(im, ax=axes, shrink=0.9, pad=0.02)
cb.set_label('HAC t (sentiment - price-only)')
fig.savefig(OUT / 'fig3_robustness.pdf', bbox_inches='tight')
print('figures written to', OUT)
