"""Figures for the journal version of the NGX characterisation paper (RQ4).

Reads results/tables/rq4_journal (written by scripts/rq4_journal_analysis.py) plus the cleaned
panel. Run from the repository root:
    .venv/Scripts/python.exe paper/journal_submission/rq4_ngx_characterisation/make_figures.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from rq4_journal_analysis import BANKS, active_mask, load  # noqa: E402

TABLES = ROOT / "results" / "tables" / "rq4_journal"
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)

# Validated categorical palette (light surface); every series also has a line style or direct label.
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, MUTED, BAND = "#1f1f1e", "#6b6a64", "#ecebe7"
plt.rcParams.update({
    "font.family": "serif", "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.labelcolor": INK,
    "legend.frameon": False, "lines.linewidth": 1.6,
})
EVENTS = [("2016-01-01", "2016-12-31", "2016\nrecession"), ("2020-02-15", "2020-05-31", "COVID-19"),
          ("2023-06-14", "2024-03-31", "FX\nunification")]


def shade(ax, label=True):
    for a, b, text in EVENTS:
        ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color=BAND, zorder=0)
        if label:
            ax.text(pd.Timestamp(a), ax.get_ylim()[1], text, fontsize=6.8, color=MUTED, va="top", ha="left")


prices, volume, ret, flags, members, fx = load()
mask = active_mask(ret.index, ret.columns, members)

# Figure 1: zero-return share by year, banks vs other stocks (thin-trading divergence).
zero = (ret == 0).astype(float).where(ret.notna() & mask).groupby(ret.index.year).mean()
banks = zero[[c for c in zero.columns if c in BANKS]].median(axis=1)
other = zero[[c for c in zero.columns if c not in BANKS]].median(axis=1)
fig, ax = plt.subplots(figsize=(6.6, 2.7))
ax.plot(banks.index, banks * 100, color=BLUE, marker="o", ms=4, label="Banks (median)")
ax.plot(other.index, other * 100, color=ORANGE, marker="s", ms=4, ls="--", label="Other sectors (median)")
for s, txt in [(banks, "Banks"), (other, "Other sectors")]:
    ax.annotate(f"{txt}: {s.iloc[-1] * 100:.0f}%", (s.index[-1], s.iloc[-1] * 100), xytext=(5, 0),
                textcoords="offset points", va="center", fontsize=7.5)
ax.set_ylabel("Trading days with zero return (%)")
ax.set_ylim(0, 100)
ax.set_xlim(2011.6, 2027.2)
ax.set_xticks(range(2012, 2026, 2))
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig(OUT / "fig1_zero_returns.pdf")

# Figure 2: pairwise correlations by sampling frequency.
pairs = pd.read_csv(TABLES / "correlation_pairs_by_frequency.csv", index_col=[0, 1])
is_bank = np.array([a in BANKS and b in BANKS for a, b in pairs.index])
fig, ax = plt.subplots(figsize=(6.6, 2.7))
labels = ["Daily", "Weekly", "Monthly"]
for i, col in enumerate(["daily", "weekly", "monthly"]):
    v = pairs[col].dropna()
    b = pairs[col][is_bank].dropna()
    ax.boxplot(v, positions=[i], widths=0.45, showfliers=False, patch_artist=True,
               boxprops=dict(facecolor="#d7e6f8", edgecolor=BLUE), medianprops=dict(color=BLUE, lw=1.6),
               whiskerprops=dict(color=BLUE), capprops=dict(color=BLUE))
    jitter = np.random.default_rng(i).uniform(-0.08, 0.08, len(b))
    ax.scatter(i + 0.38 + jitter, b, s=9, color=ORANGE, edgecolor="white", linewidth=0.4, zorder=3,
               label="Bank-bank pairs" if i == 0 else None)
    ax.text(i, v.quantile(0.75) + 0.02, f"mean {v.mean():.2f}", ha="center", fontsize=7.5)
ax.axhline(0, color=MUTED, lw=0.8)
ax.set_xticks(range(3), labels)
ax.set_xlim(-0.5, 2.7)
ax.set_ylabel("Pairwise return correlation")
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig(OUT / "fig2_correlation_frequency.pdf")

# Figure 3: rolling average pairwise correlation and composite volatility (two panels, one axis each).
rc = pd.read_csv(TABLES / "rolling_correlation.csv", index_col=0, parse_dates=True).dropna()
fig, (a, b) = plt.subplots(2, 1, figsize=(6.6, 3.9), sharex=True)
a.plot(rc.index, rc.avg_corr, color=BLUE, lw=1.3)
a.set_ylabel("Avg. pairwise\ncorrelation")
a.set_ylim(0, rc.avg_corr.max() * 1.25)
shade(a)
b.plot(rc.index, rc.composite_vol * 100, color=ORANGE, lw=1.3)
b.set_ylabel("Composite vol.\n(% p.a.)")
b.set_ylim(0, rc.composite_vol.max() * 125)
shade(b, label=False)
fig.tight_layout()
fig.savefig(OUT / "fig3_rolling_correlation.pdf")

# Figure 4: growth of one unit, NGX composite in naira and in US dollars vs global benchmarks.
comp = pd.read_csv(TABLES / "composite_daily_returns.csv", index_col=0, parse_dates=True)
bench = {}
for name, f in [("S&P 500", "sp500_benchmark.csv"), ("MSCI EM (EEM)", "msci_em_benchmark.csv")]:
    x = pd.read_csv(ROOT / "data/raw/benchmarks" / f, skiprows=[1, 2], index_col=0, parse_dates=True)
    bench[name] = x["Close"].astype(float).pct_change().dropna().loc[comp.index[0]:comp.index[-1]]
series = [("NGX composite, naira", comp.ngn, BLUE, "-"), ("NGX composite, US dollars", comp.usd, ORANGE, "--"),
          ("S&P 500 (US dollars)", bench["S&P 500"], AQUA, "-."), ("MSCI EM ETF (US dollars)", bench["MSCI EM (EEM)"], YELLOW, ":")]
fig, ax = plt.subplots(figsize=(6.6, 3.0))
for label, r, color, ls in series:
    w = (1 + r).cumprod()
    ax.plot(w.index, w, color=color, ls=ls, lw=1.5, label=label)
    ax.annotate(f"{w.iloc[-1]:.1f}x", (w.index[-1], w.iloc[-1]), xytext=(4, 0), textcoords="offset points",
                va="center", fontsize=7.5)
ax.set_yscale("log")
ax.set_yticks([0.5, 1, 2, 5, 10, 20, 30], ["0.5", "1", "2", "5", "10", "20", "30"])
ax.set_ylabel("Growth of 1 unit (log scale)")
shade(ax)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.88), fontsize=7.5)
fig.tight_layout()
fig.savefig(OUT / "fig4_currency_wealth.pdf")

# Figure 5: daily correlation matrix (monthly sampling would drop short histories), sorted by sector.
from rq4_journal_analysis import SECTOR_OF  # noqa: E402
c = pd.read_csv(TABLES / "correlation_matrix_daily.csv", index_col=0)
order = sorted(c.index, key=lambda t: (SECTOR_OF[t] != "Financial", SECTOR_OF[t], t))
c = c.loc[order, order]
fig, ax = plt.subplots(figsize=(6.6, 5.9))
im = ax.imshow(c.values, cmap="Blues", vmin=0, vmax=0.6)
ax.set_xticks(range(len(c)), c.columns, rotation=90, fontsize=5.8)
ax.set_yticks(range(len(c)), c.index, fontsize=5.8)
ax.grid(False)
edges = np.flatnonzero([SECTOR_OF[a] != SECTOR_OF[b] for a, b in zip(order[:-1], order[1:])]) + 0.5
for e in edges:
    ax.axhline(e, color="white", lw=1.2)
    ax.axvline(e, color="white", lw=1.2)
cb = fig.colorbar(im, ax=ax, shrink=0.75, pad=0.02)
cb.set_label("Daily return correlation (values below 0 shown as 0)")
fig.tight_layout()
fig.savefig(OUT / "fig5_correlation_matrix.pdf")
print("figures written to", OUT)

# Appendix table: stock-level statistics.
s = pd.read_csv(TABLES / "stock_level_statistics.csv").sort_values(["sector", "ticker"])
short = {"Financial": "Fin", "Consumer": "Cons", "Oil & Gas": "O\&G", "Industrial": "Ind", "ICT": "ICT",
         "Conglomerate & Agro": "C\&A"}
lines = [r"\begin{small}", r"\setlength{\tabcolsep}{2.6pt}",
         r"\begin{longtable}{llrrrrrrrrrr}",
         r"\caption{Stock-level statistics, daily returns, 2012--2025. Vol: annualised volatility; $\nu$: Student-$t$ tail index; "
         r"Zero: share of zero-return days; M/M: median/mean volume; Pers.: GARCH(1,1) persistence; $\gamma$: GJR asymmetry "
         r"($^{*}$ significant at 5\%); $z^{*}$: robust VR(2) statistic.}\label{tab:appendix}\\",
         r"\toprule", r"Stock & Sec. & Obs. & Vol (\%) & Skew & Ex.\ kurt & $\nu$ & Zero (\%) & M/M & Pers. & $\gamma$ & $z^{*}$ \\",
         r"\midrule", r"\endfirsthead", r"\toprule",
         r"Stock & Sec. & Obs. & Vol (\%) & Skew & Ex.\ kurt & $\nu$ & Zero (\%) & M/M & Pers. & $\gamma$ & $z^{*}$ \\",
         r"\midrule", r"\endhead", r"\bottomrule", r"\endfoot"]
for _, r in s.iterrows():
    star = "$^{*}$" if r.gjr_gamma_p < 0.05 else ""
    lines.append(f"{r.ticker} & {short[r.sector]} & {r.n} & {r.ann_vol*100:.1f} & {r['skew']:.2f} & {r.exkurt:.2f} & "
                 f"{r.t_nu:.2f} & {r.zero_ret*100:.1f} & {r.med_mean:.2f} & {r.g_persist:.3f} & {r.gjr_gamma:.3f}{star} & "
                 f"{r.vr2_z:.2f} \\\\")
lines += [r"\end{longtable}", r"\end{small}"]
(HERE / "appendix_table.tex").write_text("\n".join(lines).replace(" -", " $-$") + "\n", encoding="utf-8")
