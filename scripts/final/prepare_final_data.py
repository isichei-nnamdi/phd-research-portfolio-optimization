"""Final-run data for RQ2 and RQ3 (docs/final_run_protocol.md, section 1 and 3).

Differences from scripts/prepare_model_data.py (the prototype):
  * NGX trading-day calendar: dates on which no panel stock has a price (public holidays) are removed;
  * daily returns beyond +/-20% are set to missing, as in RQ1;
  * two liquidity features (60-session zero-return share and log Amihud ratio);
  * weekly and monthly return panels for the graph candidates.
Outputs go to data/processed/model_inputs_final/.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
OUT = PROCESSED / "model_inputs_final"
EXCLUDED_TICKERS = ["GSK"]           # depositary-receipt series, not the NGX-listed stock
ERROR_THRESHOLD = 0.20               # impossible under the +/-10% daily price limit
FEATURES = ["ret_1d", "mom_20d", "mom_60d", "vol_20d", "vol_60d", "volume_z_20d", "zero_ret_60d", "log_amihud_60d"]


def load_membership(tickers: list[str]) -> pd.DataFrame:
    spec = importlib.util.spec_from_file_location("ngx_data_downloader", ROOT / "scripts" / "ngx_data_downloader.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    members = module.MEMBERSHIP_DF.copy()
    members["Entry_Date"] = pd.to_datetime(members["Entry_Date"])
    members["Exit_Date"] = pd.to_datetime(members["Exit_Date"])
    return members.set_index("Symbol").reindex(tickers)


def load_panel(name: str) -> pd.DataFrame:
    frame = pd.read_csv(PROCESSED / name, index_col=0, parse_dates=True)
    return frame.apply(pd.to_numeric, errors="coerce").sort_index().drop(columns=EXCLUDED_TICKERS, errors="ignore")


def main() -> None:
    prices = load_panel("ngx_prices_wide.csv")
    volume = load_panel("ngx_volume_wide.csv").reindex(columns=prices.columns)
    # trading-day calendar: keep dates on which at least one stock has a price
    trading = prices.notna().any(axis=1)
    prices, volume = prices.loc[trading], volume.loc[trading]
    tickers = prices.columns.tolist()

    returns = prices.pct_change(fill_method=None).replace([np.inf, -np.inf], np.nan)
    screened = returns.abs() > ERROR_THRESHOLD
    returns = returns.mask(screened)

    members = load_membership(tickers)
    missing = members.index[members["Entry_Date"].isna()].tolist()
    if missing:
        raise ValueError(f"no membership record for {missing}")
    dates = prices.index
    active = pd.DataFrame({t: (dates >= members.loc[t, "Entry_Date"]) & (dates <= members.loc[t, "Exit_Date"])
                           for t in tickers}, index=dates)
    active &= prices.notna()

    features = {}
    for t in tickers:
        p = prices[t].where(active[t])
        r = returns[t].where(active[t])
        v = np.log1p(volume[t].where(active[t]).clip(lower=0))
        traded_value = (prices[t] * volume[t]).where(active[t])
        amihud = (r.abs() / traded_value.replace(0, np.nan)) * 1e6
        features[(t, "ret_1d")] = r.shift(1)
        features[(t, "mom_20d")] = p.pct_change(20, fill_method=None).shift(1)
        features[(t, "mom_60d")] = p.pct_change(60, fill_method=None).shift(1)
        features[(t, "vol_20d")] = r.rolling(20, min_periods=15).std().shift(1)
        features[(t, "vol_60d")] = r.rolling(60, min_periods=40).std().shift(1)
        features[(t, "volume_z_20d")] = ((v - v.rolling(20, min_periods=15).mean())
                                        / v.rolling(20, min_periods=15).std()).shift(1)
        features[(t, "zero_ret_60d")] = (r == 0).astype(float).where(r.notna()).rolling(60, min_periods=40).mean().shift(1)
        features[(t, "log_amihud_60d")] = np.log1p(amihud.rolling(60, min_periods=40).mean()).shift(1)
    feature_panel = pd.concat(features, axis=1)
    feature_panel.columns = pd.MultiIndex.from_tuples(feature_panel.columns, names=["ticker", "feature"])

    # monthly snapshots: signal = last trading day of each month, label = next calendar month's return
    month = dates.to_period("M")
    signal_dates = pd.Series(dates, index=dates).groupby(month).max()
    monthly_returns = (1 + returns).groupby(month).prod(min_count=1) - 1
    rows = []
    for period, signal_date in signal_dates.items():
        nxt = period + 1
        if nxt not in monthly_returns.index:
            continue
        label = monthly_returns.loc[nxt]
        f = feature_panel.loc[signal_date]
        for t in tickers:
            ok = bool(active.loc[signal_date, t]) and pd.notna(label[t])
            row = {"signal_date": signal_date, "target_month": str(nxt), "ticker": t,
                   "active_at_signal": bool(active.loc[signal_date, t]),
                   "label_next_month_return": float(label[t]) if ok else np.nan}
            row.update({k: f[t][k] for k in FEATURES})
            rows.append(row)
    snapshots = pd.DataFrame(rows)
    snapshots["feature_valid"] = snapshots[FEATURES].notna().all(axis=1)
    eligible = snapshots["active_at_signal"] & snapshots["label_next_month_return"].notna()
    snapshots["label_rank"] = np.nan
    snapshots.loc[eligible, "label_rank"] = (snapshots.loc[eligible].groupby("target_month")["label_next_month_return"]
                                             .rank(pct=True))

    weekly_returns = (1 + returns).resample("W-FRI").prod(min_count=1) - 1
    OUT.mkdir(parents=True, exist_ok=True)
    returns.to_csv(OUT / "simple_returns_daily.csv")
    active.to_csv(OUT / "active_mask_daily.csv")
    weekly_returns.to_csv(OUT / "simple_returns_weekly.csv")
    monthly_returns.to_timestamp(how="end").to_csv(OUT / "simple_returns_monthly.csv")
    snapshots.to_csv(OUT / "monthly_stock_snapshots.csv", index=False)

    usable = snapshots[snapshots.feature_valid & eligible].groupby("target_month").size()
    test = usable[usable.index >= "2016-01"]
    print(f"stocks {len(tickers)}; trading days {len(dates)} (removed {int((~trading).sum())} non-trading dates)")
    print(f"returns screened out: {int(screened.sum().sum())}")
    print(f"test months 2016-2025 with >=5 usable stocks: {(test >= 5).sum()} of {len(test)}; "
          f"median usable stocks {int(test.median())}")


if __name__ == "__main__":
    main()
