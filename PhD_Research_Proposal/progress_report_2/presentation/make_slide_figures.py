"""Slide-sized figures for the Progress Report 2 presentation.

Drawn at the size they appear on a 16:9 Beamer slide, with one message per chart: the series being
discussed is coloured, context series are grey, and values are labelled directly.
Run from the repository root:
    .venv/Scripts/python.exe PhD_Research_Proposal/progress_report_2/presentation/make_slide_figures.py
"""
import sys
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TABLES = ROOT / "results" / "tables"
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
from rq4_journal_analysis import BANKS, active_mask, load  # noqa: E402

# Deck palette (matches the Beamer theme): focus, contrast, secondary, context
TEAL, GOLD, NAVY, GREY = "#1F7A7A", "#C98A00", "#1B3A57", "#A3ABB3"
INK, MUTED = "#22282E", "#6B7480"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "font.size": 7.5,
    "axes.titlesize": 7.5, "axes.labelsize": 7.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": MUTED, "axes.grid": True, "axes.axisbelow": True, "grid.color": "#E6E8EB",
    "grid.linewidth": 0.6, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "axes.labelcolor": INK, "legend.frameon": False, "lines.linewidth": 1.6, "pdf.fonttype": 42,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)


# 1. Two-tier market: zero-return share by year, banks vs other sectors
prices, volume, ret, flags, members, fx = load()
mask = active_mask(ret.index, ret.columns, members)
zero = (ret == 0).astype(float).where(ret.notna() & mask).groupby(ret.index.year).mean()
banks = zero[[c for c in zero.columns if c in BANKS]].median(axis=1) * 100
other = zero[[c for c in zero.columns if c not in BANKS]].median(axis=1) * 100
fig, ax = plt.subplots(figsize=(3.5, 2.35))
ax.axvspan(2017.5, 2025.5, color="#F3F4F6", zorder=0)
ax.plot(other.index, other, color=GOLD, marker="o", ms=3)
ax.plot(banks.index, banks, color=NAVY, marker="o", ms=3, ls="--")
ax.annotate(f"Other sectors  {other.iloc[-1]:.0f}%", (other.index[-1], other.iloc[-1]), xytext=(6, 0),
            textcoords="offset points", va="center", fontsize=7, color=INK)
ax.annotate(f"Banks  {banks.iloc[-1]:.0f}%", (banks.index[-1], banks.iloc[-1]), xytext=(6, 0),
            textcoords="offset points", va="center", fontsize=7, color=INK)
ax.text(2017.7, 95, "From 2018: two tiers", fontsize=7, color=MUTED, va="top")
ax.set_ylabel("Days with no price change (%)")
ax.set_ylim(0, 100)
ax.set_xlim(2011.6, 2028.6)
ax.set_xticks(range(2012, 2026, 2))
save(fig, "zero_returns")

# 2. Hidden co-movement: mean pairwise correlation by sampling frequency
corr = pd.read_csv(TABLES / "rq4_journal" / "correlation_by_frequency.csv", index_col=0)
vals = corr.loc[["daily", "weekly", "monthly"], "mean"].to_numpy()
fig, ax = plt.subplots(figsize=(2.2, 1.95))
bars = ax.bar(["Daily", "Weekly", "Monthly"], vals, color=[GREY, GREY, TEAL], width=0.6)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.006, f"{v:.2f}", ha="center", fontsize=7.5)
ax.set_ylabel("Avg. correlation")
ax.set_ylim(0, 0.28)
ax.grid(axis="x", visible=False)
save(fig, "comovement")

# 3. Currency: Sharpe ratio of the NGX composite in naira and in US dollars vs benchmarks
cb = pd.read_csv(TABLES / "rq4_journal" / "composite_vs_benchmarks_by_period.csv")
full = cb[cb.period.str.startswith("Full")].set_index("market")
order = [("NGX composite, naira", "NGX EW composite (NGN)", GREY),
         ("NGX composite, US$", "NGX EW composite (USD)", GOLD),
         ("S&P 500, US$", "S&P 500", NAVY),
         ("MSCI EM, US$", "MSCI EM (EEM)", GREY)]
fig, ax = plt.subplots(figsize=(2.45, 1.95))
y = np.arange(len(order))[::-1]
for yi, (label, key, color) in zip(y, order):
    v = full.loc[key, "sharpe"]
    ax.barh(yi, v, color=color, height=0.6)
    ax.text(v + 0.03, yi, f"{v:.2f}", va="center", fontsize=7.5)
ax.set_yticks(y, [o[0] for o in order])
ax.set_xlabel("Sharpe ratio, 2012-2025")
ax.set_xlim(0, 1.95)
ax.grid(axis="y", visible=False)
save(fig, "currency")

# 4. Pre-selection: mean monthly IC with 95% confidence intervals
lv = pd.read_csv(TABLES / "significance_h02_ic_levels.csv").set_index("model")
models = [("GAT", "GAT", TEAL), ("Random\nForest", "RandomForest", NAVY), ("Momentum", "Momentum", GREY)]
fig, ax = plt.subplots(figsize=(2.95, 2.25))
labels = []
for i, (label, key, color) in enumerate(models):
    m, t = lv.loc[key, "mean_ic"], lv.loc[key, "hac_t"]
    half = 1.96 * abs(m / t)
    ax.bar(i, m, color=color, width=0.55)
    ax.errorbar(i, m, yerr=half, color=INK, capsize=4, lw=1.0)
    labels.append(f"{label}\n{m:+.3f}")
ax.axhline(0, color=MUTED, lw=1)
ax.set_xticks(range(3), labels)
ax.set_ylabel("Mean monthly rank IC")
ax.grid(axis="x", visible=False)
save(fig, "ic")

# 5. Allocation: stitched wealth paths and turnover in rebalancing months
m = pd.read_csv(TABLES / "ppo_walkforward_monthly_returns.csv")
m["month"] = pd.PeriodIndex(m.target_month, freq="M").to_timestamp(how="end")
starts = set(m.groupby("test_year").target_month.min())
spec = [("PPO", "PPO agent", TEAL, "-"), ("EqualWeight", "Equal weight", GREY, "--"),
        ("MVO", "Minimum variance", GOLD, "-")]
fig, (a, b) = plt.subplots(1, 2, figsize=(3.6, 2.3), gridspec_kw={"width_ratios": [1.7, 1]})
ends = []
for key, label, color, ls in spec:
    s = m[m.strategy == key].set_index("month")
    w = (1 + s.net_return).cumprod()
    a.plot(w.index, w, color=color, ls=ls, lw=1.8 if key != "PPO" else 2.2, zorder=3 if key == "PPO" else 2)
    ends.append((w.iloc[-1], label))
a.set_ylabel("Growth of 1 naira")
a.xaxis.set_major_locator(mdates.YearLocator(2))
a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
a.set_title("Wealth after costs", loc="left", fontsize=7.5)
a.legend([l for _, l, _, _ in spec], loc="upper left", fontsize=6.5, handlelength=1.6)
turn = m[~m.target_month.isin(starts)].groupby("strategy").turnover.mean() * 100
keys = ["PPO", "MVO", "EqualWeight"]
bars = b.bar(["PPO", "Min.\nvar.", "Equal\nwt."], [turn[k] for k in keys], color=[TEAL, GOLD, GREY], width=0.6)
for bar, k in zip(bars, keys):
    b.text(bar.get_x() + bar.get_width() / 2, turn[k] + 0.8, f"{turn[k]:.1f}%", ha="center", fontsize=7)
b.set_title("Monthly trading", loc="left", fontsize=7.5)
b.set_ylim(0, 38)
b.grid(axis="x", visible=False)
save(fig, "allocation")

# 6. Sentiment: growth of one naira, 2021-2025
s = pd.read_csv(TABLES / "sentiment_increment_monthly_returns_2021_2025.csv")
s["month"] = pd.PeriodIndex(s.month, freq="M").to_timestamp(how="end")
fig, ax = plt.subplots(figsize=(3.6, 2.35))
ends = []
for key, label, color, ls in [("price_only_momentum", "Momentum only", NAVY, "-"),
                              ("momentum_plus_sentiment", "Momentum + news sentiment", GOLD, "--"),
                              ("equal_weight", "Equal weight", GREY, "-.")]:
    w = (1 + s[s.strategy == key].set_index("month").portfolio_return).cumprod()
    ax.plot(w.index, w, color=color, ls=ls)
    ends.append((w.iloc[-1], w.index[-1], label))
# end labels, spread vertically so that close values stay legible
previous = None
for y, x, label in sorted(ends, reverse=True):
    ypos = y if previous is None else min(y, previous - 0.95)
    ax.annotate(f"{label}  {y:.1f}x", (x, y), xytext=(x + pd.Timedelta(days=40), ypos),
                textcoords="data", va="center", fontsize=7, annotation_clip=False)
    previous = ypos
ax.set_ylabel("Growth of 1 naira")
ax.set_xlim(s.month.min(), s.month.max() + pd.Timedelta(days=640))
ax.set_xticks(pd.to_datetime([f"{y}-01-01" for y in range(2021, 2027)]), [str(y) for y in range(2021, 2027)])
ax.spines["bottom"].set_bounds(mdates.date2num(s.month.min()), mdates.date2num(s.month.max()))
save(fig, "sentiment")
print("slide figures written to", OUT)
