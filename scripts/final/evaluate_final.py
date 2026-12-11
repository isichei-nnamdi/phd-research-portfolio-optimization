"""Evaluate the final RQ2/RQ3 runs exactly as fixed in docs/final_run_protocol.md.

Reads results/final/gat_scores.csv, ppo_weights.json and allocation_benchmarks.json; writes result tables to
results/final/ and prints a summary. No choice here depends on test-year results: the graph and K are chosen on
validation years only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import spearmanr
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "final"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "final"))
from significance_tests import block_bootstrap_ci, hac_mean_test, jobson_korkie_memmel, ledoit_wolf_hac, sharpe  # noqa: E402
from train_ppo_final import capped_weights  # noqa: E402

CANDIDATES = ["gat_weekly", "gat_monthly", "gat_sector"]
K_GRID = [8, 10, 15]
MDE_MULTIPLIER = stats.norm.ppf(0.975) + stats.norm.ppf(0.80)
COSTS_BPS = [5, 10, 25, 50]


def monthly_metrics(scores: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (year, split, model, month), g in scores.groupby(["test_year", "split", "model", "target_month"]):
        g = g.dropna(subset=["score", "label"])
        if len(g) < 5:
            continue
        k = max(1, int(np.ceil(len(g) * 0.2)))
        r = g.sort_values("score", ascending=False)
        rows.append({"test_year": year, "split": split, "model": model, "month": month,
                     "ic": spearmanr(g.score, g.label).statistic,
                     "spread": r.head(k).label.mean() - r.tail(k).label.mean()})
    return pd.DataFrame(rows)


def paired_tests(wide: pd.DataFrame, base: str, others: list[str], unit_scale: float = 1.0) -> list[dict]:
    rows = []
    for other in others:
        pair = wide[[base, other]].dropna()
        mean, t, p = hac_mean_test((pair[base] - pair[other]).to_numpy())
        rows.append({"comparison": f"{base} - {other}", "months": len(pair), "mean_difference": mean * unit_scale,
                     "hac_t": t, "p_value": p, "mde": MDE_MULTIPLIER * abs(mean / t) * unit_scale if t else np.nan})
    return rows


def main() -> None:
    raw = pd.read_csv(RES / "gat_scores.csv")
    # seed-averaged score per stock and month
    scores = raw.groupby(["test_year", "split", "model", "target_month", "ticker"], as_index=False).agg(
        label=("label", "first"), score=("score", "mean"))
    metrics = monthly_metrics(scores)

    # --- graph selection on the validation year, per fold
    val = metrics[(metrics.split == "validation") & metrics.model.isin(CANDIDATES)]
    choice = val.groupby(["test_year", "model"]).ic.mean().unstack()
    selected = choice.idxmax(axis=1)
    choice["selected"] = selected
    choice.to_csv(RES / "graph_selection.csv")
    sel_rows = [scores[(scores.test_year == y) & (scores.model == m)].assign(model="gat_selected") for y, m in selected.items()]
    scores = pd.concat([scores] + sel_rows, ignore_index=True)
    metrics = pd.concat([metrics, monthly_metrics(pd.concat(sel_rows))], ignore_index=True)

    test = metrics[metrics.split == "test"]
    summary = test.groupby("model").agg(months=("ic", "size"), mean_ic=("ic", "mean"), mean_spread=("spread", "mean"))
    levels = []
    for model, g in test.groupby("model"):
        mean, t, p = hac_mean_test(g.ic.to_numpy())
        levels.append({"model": model, "mean_ic": mean, "hac_t": t, "p_value": p})
    summary = summary.join(pd.DataFrame(levels).set_index("model")[["hac_t", "p_value"]])
    summary.to_csv(RES / "rq2_summary.csv")

    ic_wide = test.pivot_table(index="month", columns="model", values="ic")
    sp_wide = test.pivot_table(index="month", columns="model", values="spread")
    h02 = []
    for metric, wide, scale in (("ic", ic_wide, 1.0), ("spread_pp", sp_wide, 100.0)):
        for r in paired_tests(wide, "gat_selected", ["momentum", "random_forest", "gat_none"], scale):
            h02.append({"metric": metric, **r})
    h02 = pd.DataFrame(h02)
    h02["p_holm"] = h02.groupby("metric").p_value.transform(lambda p: multipletests(p, method="holm")[1])
    h02.to_csv(RES / "h02_tests.csv", index=False)

    # --- K selection on the validation year: Sharpe of the equal-weight GAT top-K portfolio
    sel = scores[scores.model == "gat_selected"]
    kchoice = {}
    for y in sorted(sel.test_year.unique()):
        v = sel[(sel.test_year == y) & (sel.split == "validation")]
        sr = {}
        for k in K_GRID:
            rets = v.groupby("target_month").apply(lambda g: g.nlargest(k, "score").label.mean(), include_groups=False)
            sr[k] = rets.mean() / rets.std(ddof=1) if rets.std(ddof=1) > 0 else -np.inf
        kchoice[y] = max(sr, key=sr.get)
    pd.Series(kchoice, name="K").to_csv(RES / "k_selection.csv")

    # --- allocation strategies on the test months
    bench = json.loads((RES / "allocation_benchmarks.json").read_text())
    ppo = json.loads((RES / "ppo_weights.json").read_text())
    tickers = bench["tickers"]
    pw = pd.DataFrame(ppo["rows"])
    ppo_avg = {m: np.mean(np.vstack(g.weights.tolist()), axis=0) for m, g in pw.groupby("month")}
    test_scores = sel[sel.split == "test"].set_index(["target_month", "ticker"]).score
    records = []
    for y in sorted({b["test_year"] for b in bench["months"]}):
        prev = {s: np.zeros(len(tickers)) for s in ["ppo", "integrated", "gat_topk_ew", "mvo", "ew"]}
        for b in [b for b in bench["months"] if b["test_year"] == y]:
            month, elig, ret = b["month"], np.array(b["eligible"]), np.array(b["ret"])
            s = test_scores.reindex([(month, t) for t in tickers]).to_numpy()
            ranked = np.where(elig & np.isfinite(s), s, -np.inf)
            k = kchoice[y]
            top = np.zeros(len(tickers), bool)
            top[np.argsort(-ranked)[:k]] = True
            top &= np.isfinite(ranked)
            w = {"ppo": ppo_avg[month],
                 "integrated": capped_weights(ppo_avg[month], top),
                 "gat_topk_ew": capped_weights(np.ones(len(tickers)), top),
                 "mvo": np.array(b["mvo"]), "ew": np.array(b["ew"])}
            for name, wt in w.items():
                records.append({"test_year": y, "month": month, "strategy": name, "k": k,
                                "gross": float(wt @ ret), "turnover": float(np.abs(wt - prev[name]).sum()),
                                "fold_start": not prev[name].any()})
                prev[name] = wt
    alloc = pd.DataFrame(records)
    alloc.to_csv(RES / "allocation_monthly.csv", index=False)

    perf = []
    for cost in COSTS_BPS:
        for name, g in alloc.groupby("strategy"):
            net = g.gross - g.turnover * cost / 10_000
            wealth = (1 + net).cumprod()
            vol = net.std(ddof=1) * np.sqrt(12)
            perf.append({"strategy": name, "cost_bps": cost, "months": len(net),
                         "cagr": wealth.iloc[-1] ** (12 / len(net)) - 1, "volatility": vol,
                         "sharpe": net.mean() * 12 / vol, "max_drawdown": (wealth / wealth.cummax() - 1).min(),
                         "turnover_all": g.turnover.mean(), "turnover_rebalancing": g.loc[~g.fold_start, "turnover"].mean()})
    perf = pd.DataFrame(perf)
    perf.to_csv(RES / "rq3_performance.csv", index=False)

    net10 = alloc.assign(net=alloc.gross - alloc.turnover * 0.001).pivot_table(index="month", columns="strategy", values="net")
    rng = np.random.default_rng(42)
    comps = [("ppo", "mvo"), ("ppo", "ew"), ("integrated", "mvo"), ("integrated", "ew"), ("integrated", "gat_topk_ew")]
    h03 = []
    for a, b in comps:
        x, z = net10[a].to_numpy(), net10[b].to_numpy()
        jk_z, jk_p = jobson_korkie_memmel(x, z)
        lw_z, lw_p = ledoit_wolf_hac(x, z)
        lo, hi = block_bootstrap_ci(x, z, rng)
        diff = (sharpe(x) - sharpe(z)) * np.sqrt(12)
        h03.append({"comparison": f"{a} - {b}", "months": len(x), "sharpe_a": sharpe(x) * np.sqrt(12),
                    "sharpe_b": sharpe(z) * np.sqrt(12), "difference": diff, "jk_p": jk_p, "lw_z": lw_z, "lw_p": lw_p,
                    "ci_low": lo, "ci_high": hi, "mde": MDE_MULTIPLIER * abs(diff / lw_z) if lw_z else np.nan})
    h03 = pd.DataFrame(h03)
    h03["lw_p_holm"] = multipletests(h03.lw_p, method="holm")[1]
    h03["jk_p_holm"] = multipletests(h03.jk_p, method="holm")[1]
    h03.to_csv(RES / "h03_tests.csv", index=False)

    # --- PPO convergence: mean episode reward, first vs last 10% of episodes
    logs = json.loads((RES / "ppo_training_rewards.json").read_text())
    conv = []
    for key, rewards in logs.items():
        r = np.array(rewards)
        n = max(1, len(r) // 10)
        conv.append({"fold_seed": key, "episodes": len(r), "first_10pct": r[:n].mean(), "last_10pct": r[-n:].mean()})
    pd.DataFrame(conv).to_csv(RES / "ppo_convergence.csv", index=False)

    pd.set_option("display.width", 220)
    print("Graph selected per fold:", selected.to_dict())
    print("K selected per fold:", kchoice)
    print("\nRQ2 test-period summary\n", summary.round(4).to_string())
    print("\nH02\n", h02.round(4).to_string(index=False))
    print("\nRQ3 performance at 10 bps\n", perf[perf.cost_bps == 10].round(4).to_string(index=False))
    print("\nH03\n", h03.round(4).to_string(index=False))
    c = pd.DataFrame(conv)
    print(f"\nPPO convergence: mean reward first 10% {c.first_10pct.mean():.3f}, last 10% {c.last_10pct.mean():.3f}; "
          f"improved in {(c.last_10pct > c.first_10pct).sum()} of {len(c)} runs")


if __name__ == "__main__":
    main()
