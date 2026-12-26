"""Figures for the DLI 2027 paper from the final-run outputs in results/final."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "final"
OUT = ROOT / "paper" / "dli2027" / "figures"
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, MUTED = "#1f1f1e", "#6b6a64"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 8,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True,
    "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "legend.frameon": False, "legend.fontsize": 7,
})


def monthly_ic() -> pd.DataFrame:
    d = pd.read_csv(RES / "gat_scores.csv")
    d = d[d.split == "test"].groupby(["test_year", "model", "target_month", "ticker"], as_index=False)[["score", "label"]].mean()
    ic = (d.groupby(["test_year", "model", "target_month"])
          .apply(lambda g: g.score.rank().corr(g.label.rank()) if len(g) >= 5 else np.nan, include_groups=False)
          .rename("ic").reset_index())
    sel = pd.read_csv(RES / "graph_selection.csv").set_index("test_year")["selected"]
    chosen = ic[ic.model == ic.test_year.map(sel)].assign(model="gat_selected")
    return pd.concat([ic, chosen]).pivot_table(index="target_month", columns="model", values="ic")


def fig_ic(ic: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(3.3, 2.1))
    x = pd.to_datetime(ic.index)
    series = [("gat_none", "GAT, graph-free", ORANGE), ("random_forest", "Random Forest", AQUA),
              ("gat_selected", "GAT, selected graph", BLUE), ("momentum", "Momentum", YELLOW)]
    for col, label, colour in series:
        y = ic[col].cumsum()
        ax.plot(x, y, color=colour, lw=1.5, label=label)
        ax.annotate(f"{y.iloc[-1]:.1f}", (x[-1], y.iloc[-1]), xytext=(3, 0), textcoords="offset points",
                    va="center", fontsize=6.5, color=INK)
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.set_ylabel("Cumulative monthly IC")
    ax.legend(loc="upper left")
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "cumulative_ic.pdf")
    plt.close(fig)


def fig_wealth() -> None:
    a = pd.read_csv(RES / "allocation_monthly.csv")
    a["net"] = a.gross - 0.0010 * a.turnover
    wealth = (1 + a.pivot(index="month", columns="strategy", values="net")).cumprod()
    x = pd.to_datetime(wealth.index)
    fig, ax = plt.subplots(figsize=(3.3, 2.1))
    series = [("integrated", "Integrated (GAT + PPO)", BLUE, "-"), ("gat_topk_ew", "GAT top-$K$, equal weight", AQUA, "-"),
              ("mvo", "Minimum variance", YELLOW, "-"), ("ppo", "PPO", ORANGE, "-"), ("ew", "Equal weight", MUTED, "--")]
    for col, label, colour, ls in series:
        ax.plot(x, wealth[col], color=colour, lw=1.4, ls=ls, label=label)
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 5, 10, 20])
    ax.set_yticklabels(["1", "2", "5", "10", "20"])
    ax.set_ylabel("Wealth of NGN 1 (log scale)")
    ax.legend(loc="upper left")
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "wealth.pdf")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fig_ic(monthly_ic())
    fig_wealth()
    print("figures written to", OUT)
