"""Significance tests for H02 (GAT pre-selection) and H03 (PPO allocation) on the walk-forward results.

H02: no difference in monthly Spearman IC (and top-minus-bottom quintile spread) between GAT and each
     baseline. Paired Newey-West (HAC) t-test on the monthly differences.
H03: no difference in Sharpe ratio between PPO and each allocation baseline, on monthly net returns at
     10 bps. Jobson-Korkie test with the Memmel (2003) correction, the Ledoit-Wolf (2008) HAC test, and
     a circular block-bootstrap confidence interval for the Sharpe difference.
Two comparisons per hypothesis; p-values are Holm-adjusted within each hypothesis.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from scipy.stats import spearmanr
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.sandwich_covariance import cov_hac

ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "results" / "tables"
PREDICTIONS_PATH = TABLE_DIR / "gat_walkforward_predictions.csv"
GAT_METRICS_PATH = TABLE_DIR / "gat_walkforward_metrics.csv"
PPO_MONTHLY_PATH = TABLE_DIR / "ppo_walkforward_monthly_returns.csv"
MODELS = ["GAT", "Momentum", "RandomForest"]
HAC_LAGS = 3            # as in the sentiment ablation (analyze_sentiment_increment.py)
BLOCK_LENGTH = 3
BOOTSTRAP_DRAWS = 10_000
SEED = 42


def load_predictions() -> pd.DataFrame:
    """Return predictions with a model column.

    Older runs of train_gat_walkforward.py wrote no model column; within each test year the rows are
    the GAT, Momentum and Random Forest blocks in that order, each of equal length.
    """
    predictions = pd.read_csv(PREDICTIONS_PATH)
    if "model" in predictions:
        return predictions
    parts = []
    for _, fold in predictions.groupby("test_year", sort=False):
        size, remainder = divmod(len(fold), len(MODELS))
        assert remainder == 0, "fold rows are not three equal model blocks"
        fold = fold.copy()
        fold["model"] = np.repeat(MODELS, size)
        parts.append(fold)
    return pd.concat(parts, ignore_index=True)


def monthly_ranking_metrics(predictions: pd.DataFrame) -> pd.DataFrame:
    """Monthly IC and quintile spread per model, using the same rules as metric_row() in training."""
    rows = []
    valid = predictions.dropna(subset=["prediction", "label"])
    for (model, year, period), group in valid.groupby(["model", "test_year", "target_period"]):
        if len(group) < 5:
            continue
        count = max(1, int(np.ceil(len(group) * 0.20)))
        ranked = group.sort_values("prediction", ascending=False)
        rows.append({
            "model": model, "test_year": year, "target_period": period,
            "ic": spearmanr(group["prediction"], group["label"]).statistic,
            "spread": ranked.head(count)["label"].mean() - ranked.tail(count)["label"].mean(),
        })
    return pd.DataFrame(rows)


def check_against_published(monthly: pd.DataFrame) -> float:
    """Largest gap between recomputed and published annual mean IC/spread (should be ~0)."""
    annual = monthly.groupby(["test_year", "model"])[["ic", "spread"]].mean()
    published = pd.read_csv(GAT_METRICS_PATH).set_index(["test_year", "model"])
    published = published[["mean_spearman_ic", "mean_top_bottom_spread"]]
    published.columns = ["ic", "spread"]
    return float((annual - published.loc[annual.index]).abs().max().max())


def hac_mean_test(x: np.ndarray) -> tuple[float, float, float]:
    """Mean, Newey-West t-statistic and two-sided p-value for H0: E[x] = 0."""
    model = sm.OLS(x, np.ones((len(x), 1))).fit()
    se = float(np.sqrt(cov_hac(model, nlags=min(HAC_LAGS, len(x) - 1))[0, 0]))
    t = x.mean() / se
    return float(x.mean()), float(t), float(2 * stats.t.sf(abs(t), df=len(x) - 1))


def sharpe(r: np.ndarray) -> float:
    return float(r.mean() / r.std(ddof=1))


def jobson_korkie_memmel(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Jobson-Korkie (1981) test of equal Sharpe ratios with the Memmel (2003) correction."""
    n = len(a)
    sa, sb = sharpe(a), sharpe(b)
    rho = np.corrcoef(a, b)[0, 1]
    variance = (2 - 2 * rho + 0.5 * (sa**2 + sb**2 - 2 * sa * sb * rho**2)) / n
    z = (sa - sb) / np.sqrt(variance)
    return float(z), float(2 * stats.norm.sf(abs(z)))


def ledoit_wolf_hac(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Ledoit and Wolf (2008) HAC test of equal Sharpe ratios (delta method, Bartlett kernel)."""
    n = len(a)
    u = np.column_stack([a, b, a**2, b**2])
    mu_a, mu_b, g_a, g_b = u.mean(axis=0)
    centred = u - u.mean(axis=0)
    psi = centred.T @ centred / n
    for lag in range(1, HAC_LAGS + 1):
        weight = 1 - lag / (HAC_LAGS + 1)
        gamma = centred[lag:].T @ centred[:-lag] / n
        psi += weight * (gamma + gamma.T)
    psi *= n / (n - 4)
    var_a, var_b = g_a - mu_a**2, g_b - mu_b**2
    gradient = np.array([
        g_a / var_a**1.5, -g_b / var_b**1.5,
        -0.5 * mu_a / var_a**1.5, 0.5 * mu_b / var_b**1.5,
    ])
    se = np.sqrt(gradient @ psi @ gradient / n)
    diff = mu_a / np.sqrt(var_a) - mu_b / np.sqrt(var_b)
    z = diff / se
    return float(z), float(2 * stats.norm.sf(abs(z)))


def block_bootstrap_ci(a: np.ndarray, b: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    """95% percentile interval for the annualised Sharpe difference, circular block bootstrap."""
    n = len(a)
    blocks = int(np.ceil(n / BLOCK_LENGTH))
    draws = np.empty(BOOTSTRAP_DRAWS)
    for i in range(BOOTSTRAP_DRAWS):
        starts = rng.integers(0, n, size=blocks)
        idx = ((starts[:, None] + np.arange(BLOCK_LENGTH)) % n).ravel()[:n]
        draws[i] = (sharpe(a[idx]) - sharpe(b[idx])) * np.sqrt(12)
    low, high = np.percentile(draws, [2.5, 97.5])
    return float(low), float(high)


def test_h02(monthly: pd.DataFrame) -> pd.DataFrame:
    wide_ic = monthly.pivot_table(index="target_period", columns="model", values="ic")
    wide_spread = monthly.pivot_table(index="target_period", columns="model", values="spread")
    rows = []
    for baseline in ["Momentum", "RandomForest"]:
        for metric, wide in (("ic", wide_ic), ("spread", wide_spread)):
            pair = wide[["GAT", baseline]].dropna()
            diff = (pair["GAT"] - pair[baseline]).to_numpy()
            mean, t, p = hac_mean_test(diff)
            rows.append({
                "hypothesis": "H02", "metric": metric, "comparison": f"GAT - {baseline}", "months": len(diff),
                "gat_mean": pair["GAT"].mean(), "baseline_mean": pair[baseline].mean(),
                "mean_difference": mean, "hac_t": t, "p_value": p,
            })
    out = pd.DataFrame(rows)
    # Holm adjustment over the two baseline comparisons, separately for each metric
    out["p_holm"] = out.groupby("metric")["p_value"].transform(lambda p: multipletests(p, method="holm")[1])
    return out


def test_h02_levels(monthly: pd.DataFrame) -> pd.DataFrame:
    """Supplementary: is each model's mean monthly IC different from zero?"""
    rows = []
    for model, group in monthly.groupby("model"):
        mean, t, p = hac_mean_test(group["ic"].to_numpy())
        rows.append({"model": model, "months": len(group), "mean_ic": mean, "hac_t": t, "p_value": p})
    return pd.DataFrame(rows)


def test_h03(rng: np.random.Generator) -> pd.DataFrame:
    monthly = pd.read_csv(PPO_MONTHLY_PATH)
    returns = monthly.pivot_table(index="target_month", columns="strategy", values="net_return")
    # Each annual fold starts from cash, so its first month has full turnover for every strategy
    fold_starts = set(monthly.groupby("test_year")["target_month"].min())
    turnover = monthly.loc[~monthly["target_month"].isin(fold_starts)].pivot_table(
        index="target_month", columns="strategy", values="turnover")
    rows = []
    for baseline in ["MVO", "EqualWeight"]:
        pair = returns[["PPO", baseline]].dropna()
        a, b = pair["PPO"].to_numpy(), pair[baseline].to_numpy()
        # Supplementary: mean monthly turnover difference, excluding fold-start months
        turns = turnover[["PPO", baseline]].dropna()
        turnover_diff, turnover_t, turnover_p = hac_mean_test((turns["PPO"] - turns[baseline]).to_numpy())
        jk_z, jk_p = jobson_korkie_memmel(a, b)
        lw_z, lw_p = ledoit_wolf_hac(a, b)
        ci_low, ci_high = block_bootstrap_ci(a, b, rng)
        rows.append({
            "hypothesis": "H03", "comparison": f"PPO - {baseline}", "months": len(a),
            "ppo_sharpe_annual": sharpe(a) * np.sqrt(12), "baseline_sharpe_annual": sharpe(b) * np.sqrt(12),
            "sharpe_difference_annual": (sharpe(a) - sharpe(b)) * np.sqrt(12),
            "jk_memmel_z": jk_z, "jk_memmel_p": jk_p, "lw_hac_z": lw_z, "lw_hac_p": lw_p,
            "bootstrap_ci_low": ci_low, "bootstrap_ci_high": ci_high,
            "turnover_difference": turnover_diff, "turnover_hac_t": turnover_t, "turnover_p": turnover_p,
        })
    out = pd.DataFrame(rows)
    out["lw_hac_p_holm"] = multipletests(out["lw_hac_p"], method="holm")[1]
    out["jk_memmel_p_holm"] = multipletests(out["jk_memmel_p"], method="holm")[1]
    return out


def main() -> None:
    rng = np.random.default_rng(SEED)
    monthly = monthly_ranking_metrics(load_predictions())
    gap = check_against_published(monthly)
    print(f"Recomputed vs published annual IC/spread, largest absolute gap: {gap:.2e}")
    if gap > 1e-9:
        raise RuntimeError("Recomputed ranking metrics do not match gat_walkforward_metrics.csv")

    h02 = test_h02(monthly)
    h02_levels = test_h02_levels(monthly)
    h03 = test_h03(rng)
    h02.to_csv(TABLE_DIR / "significance_h02_preselection.csv", index=False)
    h02_levels.to_csv(TABLE_DIR / "significance_h02_ic_levels.csv", index=False)
    h03.to_csv(TABLE_DIR / "significance_h03_allocation.csv", index=False)
    monthly.to_csv(TABLE_DIR / "gat_walkforward_monthly_ranking_metrics.csv", index=False)

    pd.set_option("display.width", 200)
    print("\nH02: GAT versus baselines (paired Newey-West t-tests on monthly differences)")
    print(h02.round(4).to_string(index=False))
    print("\nSupplementary: mean monthly IC against zero")
    print(h02_levels.round(4).to_string(index=False))
    print("\nH03: PPO versus baselines (monthly net returns at 10 bps)")
    print(h03.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
