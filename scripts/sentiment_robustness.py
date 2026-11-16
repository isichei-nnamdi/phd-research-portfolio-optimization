"""Robustness grid for the RQ3 news-sentiment ablation.

Re-runs the portfolio test in scripts/analyze_sentiment_increment.py while varying
(i) the weight on the sentiment rank in the blended score and (ii) the headline
look-back window. Everything else (universe, momentum signal, top-quintile
selection, equal weighting, HAC test with 3 lags) is identical. The baseline cell
(weight 0.5, 30 days) must reproduce the published result before the grid is
reported.

Output: results/tables/sentiment_robustness_grid.csv
Run:    .venv/Scripts/python.exe scripts/sentiment_robustness.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import cov_hac

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_sentiment_increment import (  # noqa: E402
    EXCLUDED_TICKERS, MIN_MOMENTUM_OBSERVATIONS, MOMENTUM_LOOKBACK, RETURNS_PATH, TABLE_DIR, TOP_FRACTION,
    load_ticker_sentiment,
)

WEIGHTS = (0.25, 0.5, 0.75, 1.0)   # weight on the sentiment rank (1.0 = sentiment only)
LOOKBACKS = (14, 30, 60, 90)       # calendar days of headlines before each month
PERIODS = {"2021-2025": ("2021-01", "2025-12"), "2012-2025": (None, None)}


def hac_test(diff: pd.Series) -> tuple[float, float, float, float]:
    model = sm.OLS(diff.to_numpy(), np.ones((len(diff), 1))).fit()
    se = float(np.sqrt(cov_hac(model, nlags=min(3, len(diff) - 1))[0, 0]))
    mean = diff.mean()
    return mean * 12, (mean - 1.96 * se) * 12, (mean + 1.96 * se) * 12, mean / se


def cagr(r: pd.Series) -> float:
    return float((1 + r).prod() ** (12 / len(r)) - 1)


def sharpe(r: pd.Series) -> float:
    return float(r.mean() * 12 / (r.std(ddof=1) * np.sqrt(12)))


def main() -> None:
    daily = pd.read_csv(RETURNS_PATH, index_col=0, parse_dates=True).apply(pd.to_numeric, errors="coerce")
    daily = daily.sort_index().replace([np.inf, -np.inf], np.nan).drop(columns=EXCLUDED_TICKERS, errors="ignore")
    tickers = daily.columns.astype(str).tolist()
    articles, _ = load_ticker_sentiment(tickers)
    monthly = (1 + daily).groupby(daily.index.to_period("M")).prod(min_count=1) - 1

    rows = []
    for period, (start, end) in PERIODS.items():
        months = monthly.index
        if start:
            months = months[(months >= pd.Period(start, "M")) & (months <= pd.Period(end, "M"))]
        for lookback in LOOKBACKS:
            series = {"price_only": [], **{w: [] for w in WEIGHTS}}
            index = []
            for month in months:
                current = monthly.loc[month].dropna()
                if current.empty:
                    continue
                start_day = month.start_time
                signal_end = start_day - pd.Timedelta(days=1)
                hist = daily.loc[:signal_end, tickers].tail(MOMENTUM_LOOKBACK)
                mom = hist.apply(lambda c: (1 + c.dropna()).prod() - 1
                                 if c.notna().sum() >= MIN_MOMENTUM_OBSERVATIONS else np.nan)
                eligible = current.index.intersection(mom.dropna().index)
                if not len(eligible):
                    continue
                mom_rank = mom.loc[eligible].rank(pct=True)
                recent = articles.loc[articles["date"].between(start_day - pd.Timedelta(days=lookback), signal_end)]
                sent_rank = recent.groupby("ticker")["sentiment"].mean().reindex(eligible).rank(pct=True).fillna(0.5)
                k = max(1, math.ceil(len(eligible) * TOP_FRACTION))
                index.append(month)
                series["price_only"].append(float(current.loc[mom_rank.nlargest(k).index].mean()))
                for w in WEIGHTS:
                    score = (1 - w) * mom_rank + w * sent_rank
                    series[w].append(float(current.loc[score.nlargest(k).index].mean()))
            base = pd.Series(series["price_only"], index=index)
            for w in WEIGHTS:
                r = pd.Series(series[w], index=index)
                ann, lo, hi, t = hac_test(r - base)
                rows.append({"period": period, "lookback_days": lookback, "sentiment_weight": w,
                             "months": len(r), "cagr": cagr(r), "sharpe": sharpe(r),
                             "price_only_cagr": cagr(base), "price_only_sharpe": sharpe(base),
                             "annual_excess": ann, "ci_low": lo, "ci_high": hi, "hac_t": t})

    grid = pd.DataFrame(rows)
    check = grid.query("period == '2021-2025' and lookback_days == 30 and sentiment_weight == 0.5").iloc[0]
    published = pd.read_csv(TABLE_DIR / "sentiment_increment_metrics_2021_2025.csv").set_index("strategy")
    assert abs(check.hac_t - published.loc["sentiment_increment_vs_price_only", "hac_t_stat"]) < 1e-9, "baseline mismatch"
    grid.to_csv(TABLE_DIR / "sentiment_robustness_grid.csv", index=False)
    print("Baseline cell reproduces the published HAC t =", round(check.hac_t, 3))
    print(grid.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
