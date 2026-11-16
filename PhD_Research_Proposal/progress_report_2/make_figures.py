"""Figures for Chapter Four of Progress Report 2 that are not taken from the papers.

Reads results/tables (GSK excluded; daily exchange rate). Run from the repository root:
    .venv/Scripts/python.exe PhD_Research_Proposal/progress_report_2/make_figures.py
Figures reused unchanged: RQ1 figures 1-3 and 5 from the journal manuscript, and the sentiment
figures from the IndabaX 2027 paper (both read by main.tex through \\graphicspath).
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TABLES = ROOT / "results" / "tables"
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)

# Same validated palette and style as the journal figures; every series also has a line style or label.
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, MUTED, BAND = "#1f1f1e", "#6b6a64", "#ecebe7"
plt.rcParams.update({
    "font.family": "serif", "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.labelcolor": INK,
    "legend.frameon": False, "lines.linewidth": 1.6,
})
MODELS = [("GAT", BLUE), ("Momentum", ORANGE), ("RandomForest", AQUA)]
STRATEGIES = [("PPO", BLUE, "-"), ("MVO", ORANGE, "--"), ("EqualWeight", AQUA, "-.")]
LABEL = {"RandomForest": "Random Forest", "EqualWeight": "Equal weight", "MVO": "Minimum variance", "PPO": "PPO"}

# Figure: growth of one unit, NGX composite in naira and in US dollars (daily rate) vs global benchmarks
comp = pd.read_csv(TABLES / "rq4_journal" / "composite_daily_returns.csv", index_col=0, parse_dates=True)
bench = {}
for name, f in [("S&P 500", "sp500_benchmark.csv"), ("MSCI EM", "msci_em_benchmark.csv")]:
    x = pd.read_csv(ROOT / "data/raw/benchmarks" / f, skiprows=[1, 2], index_col=0, parse_dates=True)
    bench[name] = x["Close"].astype(float).pct_change().dropna().loc[comp.index[0]:comp.index[-1]]
series = [("NGX composite, naira", comp.ngn, BLUE, "-"), ("NGX composite, US dollars", comp.usd, ORANGE, "--"),
          ("S&P 500 (US dollars)", bench["S&P 500"], AQUA, "-."), ("MSCI EM ETF (US dollars)", bench["MSCI EM"], YELLOW, ":")]
fig, ax = plt.subplots(figsize=(6.6, 3.0))
for label, r, color, ls in series:
    w = (1 + r).cumprod()
    ax.plot(w.index, w, color=color, ls=ls, lw=1.5, label=label)
    ax.annotate(f"{w.iloc[-1]:.1f}x", (w.index[-1], w.iloc[-1]), xytext=(4, 0), textcoords="offset points",
                va="center", fontsize=7.5)
for a, b in [("2016-06-15", "2016-12-31"), ("2023-06-14", "2024-03-31")]:
    ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color=BAND, zorder=0)
ax.set_yscale("log")
ax.set_yticks([0.5, 1, 2, 5, 10, 20, 30], ["0.5", "1", "2", "5", "10", "20", "30"])
ax.set_ylabel("Growth of 1 unit (log scale)")
ax.legend(loc="upper left", fontsize=7.5)
fig.tight_layout()
fig.savefig(OUT / "fig_currency_wealth.pdf")

# Figure: annual mean information coefficient by model (RQ2)
g = pd.read_csv(TABLES / "gat_walkforward_metrics.csv")
years = sorted(g.test_year.unique())
fig, ax = plt.subplots(figsize=(6.6, 2.8))
width = 0.26
for k, (model, color) in enumerate(MODELS):
    v = g[g.model == model].set_index("test_year").loc[years, "mean_spearman_ic"]
    ax.bar(np.arange(len(years)) + (k - 1) * width, v, width=width * 0.92, color=color, label=LABEL.get(model, model))
ax.axhline(0, color=MUTED, lw=0.8)
ax.set_xticks(range(len(years)), years)
ax.set_ylabel("Mean monthly rank IC")
ax.legend(ncol=3, loc="upper left", fontsize=7.5)
fig.tight_layout()
fig.savefig(OUT / "fig_ic_by_year.pdf")

# Figure: stitched out-of-sample wealth and turnover of the allocation strategies (RQ3)
m = pd.read_csv(TABLES / "ppo_walkforward_monthly_returns.csv")
m["month"] = pd.PeriodIndex(m.target_month, freq="M").to_timestamp(how="end")
fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 4.2), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
starts = set(m.groupby("test_year").target_month.min())
ends = {}
for strategy, color, ls in STRATEGIES:
    s = m[m.strategy == strategy].set_index("month")
    w = (1 + s.net_return).cumprod()
    a.plot(w.index, w, color=color, ls=ls, label=LABEL[strategy])
    ends[strategy] = (w.index[-1], w.iloc[-1], color)
    t = s[~s.target_month.isin(starts)].turnover * 100
    b.plot(t.index, t, color=color, ls=ls, lw=1.1, marker="o", ms=2)
# end labels, spread vertically so that nearly equal values stay legible
previous = None
for strategy, (x, y, color) in sorted(ends.items(), key=lambda kv: kv[1][1]):
    ypos = y if previous is None else max(y, previous + 0.18)
    a.annotate(f"{LABEL[strategy]} {y:.2f}x", (x, y), xytext=(x + pd.Timedelta(days=25), ypos),
               textcoords="data", va="center", fontsize=7, color=INK, annotation_clip=False, ha="left")
    previous = ypos
a.set_ylabel("Growth of 1 naira\n(net of 10 bps)")
a.legend(loc="upper left", fontsize=7.5)
b.set_ylabel("Turnover (%)")
fig.tight_layout()
fig.savefig(OUT / "fig_allocation_wealth.pdf")

# Figure: CAGR at different transaction-cost levels (RQ3)
c = pd.read_csv(TABLES / "ppo_walkforward_cost_sensitivity.csv")
fig, ax = plt.subplots(figsize=(4.6, 2.8))
for strategy, color, ls in STRATEGIES:
    s = c[c.strategy == strategy].sort_values("one_way_cost_bps")
    ax.plot(s.one_way_cost_bps, s.cagr * 100, color=color, ls=ls, marker="o", ms=3.5, label=LABEL[strategy])
ax.set_xlabel("Cost per unit traded (basis points)")
ax.set_ylabel("CAGR (%)")
ax.set_xticks([5, 10, 25, 50])
ax.legend(fontsize=7.5)
fig.tight_layout()
fig.savefig(OUT / "fig_cost_sensitivity.pdf")
print("figures written to", OUT)
