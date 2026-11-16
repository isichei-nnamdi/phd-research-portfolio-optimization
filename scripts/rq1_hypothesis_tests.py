"""Test H01 stock by stock: normality (Jarque-Bera), serial correlation (Ljung-Box Q(10)) and
conditional heteroskedasticity (ARCH-LM, 5 lags), with Holm adjustment across stocks.

H01 is rejected for a property if, after adjustment, the null is rejected at 5% for a majority of stocks.
Uses the cleaned daily log returns of rq4_journal_analysis.py (stocks with at least 500 returns).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rq4_journal_analysis import load  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "tables" / "rq4_journal"
MIN_OBS = 500


def main() -> None:
    _, _, ret, _, _, _ = load()
    rows = []
    for ticker in ret.columns:
        x = np.log1p(ret[ticker].dropna())
        if len(x) < MIN_OBS:
            continue
        jb = stats.jarque_bera(x)
        lb = acorr_ljungbox(x, lags=[10], return_df=True)["lb_pvalue"].iloc[0]
        arch_p = het_arch(x - x.mean(), nlags=5)[1]
        rows.append({"ticker": ticker, "n": len(x), "jb_stat": jb.statistic, "jb_p": jb.pvalue,
                     "lb10_p": lb, "arch5_p": arch_p})
    table = pd.DataFrame(rows)
    summary = []
    for test in ["jb_p", "lb10_p", "arch5_p"]:
        table[test + "_holm"] = multipletests(table[test], method="holm")[1]
        rejected = int((table[test + "_holm"] < 0.05).sum())
        summary.append({"test": test.replace("_p", ""), "stocks": len(table), "rejected_holm_5pct": rejected,
                        "share": rejected / len(table), "h01_component_rejected": rejected > len(table) / 2})
    table.to_csv(OUT / "h01_stock_tests.csv", index=False)
    summary = pd.DataFrame(summary)
    summary.to_csv(OUT / "h01_summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
