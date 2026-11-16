"""Build a cleaned daily naira-per-US-dollar series from Yahoo Finance (NGN=X), 2012-2025.

The macro panel's NGN_USD series is the World Bank annual average interpolated to daily frequency,
which misses the timing of devaluations (e.g. June 2023). Yahoo's daily series has the right levels
but contains isolated bad ticks (e.g. one-day jumps of about 100x that reverse). A tick is treated as
bad if it lies more than 20% from the centred 11-day rolling median; bad ticks are dropped and the
previous valid rate is carried forward. Genuine devaluations persist, so they move the median too.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "external" / "ngn_usd_daily.csv"
TOLERANCE = 0.20
WINDOW = 11
# Yahoo sometimes switches for a few days between the CBN official quote and the investors' window
# quote (e.g. 306 vs 356 in June 2019). A jump larger than JUMP that returns to within REVERT of its
# starting level within LOOKAHEAD days is treated as a temporary quote switch and removed.
JUMP, REVERT, LOOKAHEAD = 0.08, 0.03, 10


def drop_reverting_blocks(series: pd.Series) -> pd.Series:
    values = series.to_numpy(copy=True)
    i = 1
    while i < len(values):
        start = values[i - 1]
        if abs(values[i] / start - 1) > JUMP:
            ahead = values[i:i + LOOKAHEAD + 1]
            back = np.flatnonzero(np.abs(ahead / start - 1) < REVERT)
            if back.size:
                values[i:i + back[0]] = np.nan
                i += back[0]
                continue
        i += 1
    return pd.Series(values, index=series.index, name=series.name).ffill()


def main() -> None:
    raw = yf.download("NGN=X", start="2011-12-01", end="2026-01-01", progress=False, auto_adjust=False)["Close"].squeeze()
    raw = raw.dropna().astype(float)
    median = raw.rolling(WINDOW, center=True, min_periods=3).median()
    bad = (raw / median - 1).abs() > TOLERANCE
    clean = drop_reverting_blocks(raw.where(~bad).ffill())
    clean = clean.loc["2012-01-01":"2025-12-31"]
    clean.name = "NGN_USD"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    clean.to_frame().to_csv(OUT, index_label="Date")
    change = np.log(clean).diff().abs()
    print(f"{len(clean)} days; {int(bad.sum())} bad ticks removed; saved {OUT}")
    print("largest remaining daily moves:")
    print((change.sort_values(ascending=False).head(8) * 100).round(1).to_string())


if __name__ == "__main__":
    main()
