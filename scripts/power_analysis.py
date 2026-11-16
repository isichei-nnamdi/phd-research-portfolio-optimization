"""Minimum detectable effects (MDE) of the tests of H02-H04.

For a two-sided test at level 5% with 80% power, the smallest true difference the test would detect is
MDE = (z_0.975 + z_0.80) * SE, where SE is the standard error implied by each reported test statistic
(SE = |estimate / t|, or the half-width of the 95% interval divided by 1.96). The MDE scales with
1/sqrt(T), so the value for a longer test period of T' months is MDE * sqrt(T / T').
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"
MULTIPLIER = stats.norm.ppf(0.975) + stats.norm.ppf(0.80)   # about 2.80
EXTENDED_MONTHS = 120                                       # 2016-2025 with the calendar fix


def row(hypothesis, comparison, unit, estimate, se, months):
    mde = MULTIPLIER * se
    return {"hypothesis": hypothesis, "comparison": comparison, "unit": unit, "months": months,
            "estimate": estimate, "se": se, "mde": mde,
            "mde_extended": mde * np.sqrt(months / EXTENDED_MONTHS) if months < EXTENDED_MONTHS else np.nan}


def main() -> None:
    rows = []
    h02 = pd.read_csv(TABLES / "significance_h02_preselection.csv")
    for _, r in h02.iterrows():
        scale, unit = (1, "monthly IC") if r.metric == "ic" else (100, "monthly spread, pp")
        rows.append(row("H02", r.comparison, unit, r.mean_difference * scale,
                        abs(r.mean_difference / r.hac_t) * scale, int(r.months)))
    h03 = pd.read_csv(TABLES / "significance_h03_allocation.csv")
    for _, r in h03.iterrows():
        diff = r.sharpe_difference_annual
        rows.append(row("H03", r.comparison, "annual Sharpe ratio", diff, abs(diff / r.lw_hac_z), int(r.months)))
    h04 = pd.read_csv(TABLES / "sentiment_increment_metrics_2021_2025.csv").set_index("strategy")
    d = h04.loc["sentiment_increment_vs_price_only"]
    se = (d.hac_95ci_upper_annualized - d.hac_95ci_lower_annualized) / (2 * 1.96) * 100
    rows.append(row("H04", "Blend - price-only momentum", "annual return, pp",
                    d.annualized_mean_excess_return * 100, se, int(d.months)))
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "power_minimum_detectable_effects.csv", index=False)
    pd.set_option("display.width", 200)
    print(f"multiplier {MULTIPLIER:.3f}")
    print(out.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
